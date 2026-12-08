"""Settings persistence and tariff lookup service."""

import json
from copy import deepcopy
from typing import Any

from backend.app.core.database import DEFAULT_SETTINGS, get_db_connection, init_db
from backend.app.schemas.settings_schema import AppSettingsPayload


def get_settings() -> dict[str, Any]:
    init_db()
    with get_db_connection() as conn:
        row = conn.execute("SELECT value_json FROM app_settings WHERE key = 'config'").fetchone()
        if row:
            return json.loads(row["value_json"])
    return deepcopy(DEFAULT_SETTINGS)


def update_settings(payload: AppSettingsPayload) -> dict[str, Any]:
    init_db()
    data = payload.model_dump()
    if data["optimisation_constraints"]["min_hourly_load_kwh"] > data["optimisation_constraints"]["max_hourly_load_kwh"]:
        raise ValueError("min_hourly_load_kwh cannot exceed max_hourly_load_kwh.")

    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO app_settings (key, value_json, updated_at)
            VALUES ('config', ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET
                value_json = excluded.value_json,
                updated_at = CURRENT_TIMESTAMP
            """,
            (json.dumps(data),),
        )
    return data


def get_tariff_for_hour(hour: int, settings_dict: dict[str, Any] | None = None) -> tuple[str, float]:
    """Return (period_name, rate_per_kwh) for a given hour 0..23."""
    cfg = settings_dict or get_settings()
    tariffs = cfg.get("tariffs", DEFAULT_SETTINGS["tariffs"])
    periods = tariffs.get("periods", DEFAULT_SETTINGS["tariffs"]["periods"])
    hhmm = f"{hour:02d}:00"
    for p in periods:
        start = p["start_time"]
        end = p["end_time"]
        if start <= hhmm < end or (end == "23:59" and start <= hhmm <= end):
            rate_map = {
                "off_peak": tariffs.get("off_peak_rate", p["rate_per_kwh"]),
                "normal": tariffs.get("normal_rate", p["rate_per_kwh"]),
                "peak": tariffs.get("peak_rate", p["rate_per_kwh"]),
            }
            return p["period"], float(rate_map.get(p["period"], p["rate_per_kwh"]))
    return "normal", float(tariffs.get("normal_rate", 8.0))
