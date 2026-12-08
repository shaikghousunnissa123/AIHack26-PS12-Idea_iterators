"""Tariff-aware load optimisation service."""

from typing import Any

from fastapi import HTTPException, status
import pandas as pd

from backend.app.services.data_service import load_active_dataframe
from backend.app.services.settings_service import get_settings, get_tariff_for_hour
from backend.app.utils.preprocessing import aggregate_energy
from ml.optimisation.optimizer import optimise_hourly_schedule


def run_load_optimisation(
    max_shiftable_pct: float | None = None,
    min_hourly_load_kwh: float | None = None,
    max_hourly_load_kwh: float | None = None,
    target_date: str | None = None,
) -> dict[str, Any]:
    cfg = get_settings()
    constraints = dict(cfg.get("optimisation_constraints", {}))
    if max_shiftable_pct is not None:
        constraints["max_shiftable_pct"] = max_shiftable_pct
    if min_hourly_load_kwh is not None:
        constraints["min_hourly_load_kwh"] = min_hourly_load_kwh
    if max_hourly_load_kwh is not None:
        constraints["max_hourly_load_kwh"] = max_hourly_load_kwh

    df, _, record = load_active_dataframe()
    hourly = aggregate_energy(df, "h")
    if hourly.empty:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No hourly data available for optimisation.")

    if target_date:
        day_ts = pd.to_datetime(target_date, errors="coerce")
        if pd.isna(day_ts):
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")
        day_df = hourly[hourly["timestamp"].dt.date == day_ts.date()]
        if day_df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for date {target_date}.")
        profile_mode = f"date:{target_date}"
    else:
        # Use average hourly profile across dataset (0..23)
        hourly["hour"] = hourly["timestamp"].dt.hour
        avg_by_hour = hourly.groupby("hour")["usage_kwh"].mean().reset_index()
        day_df = avg_by_hour
        profile_mode = "average_24h_profile"

    schedule_input: list[dict[str, Any]] = []
    if "timestamp" in day_df.columns:
        for _, row in day_df.iterrows():
            hr = int(pd.Timestamp(row["timestamp"]).hour)
            period, rate = get_tariff_for_hour(hr, cfg)
            schedule_input.append(
                {
                    "hour": hr,
                    "label": f"{hr:02d}:00",
                    "usage_kwh": float(row["usage_kwh"]),
                    "period": period,
                    "rate_per_kwh": rate,
                }
            )
    else:
        for _, row in day_df.iterrows():
            hr = int(row["hour"])
            period, rate = get_tariff_for_hour(hr, cfg)
            schedule_input.append(
                {
                    "hour": hr,
                    "label": f"{hr:02d}:00",
                    "usage_kwh": float(row["usage_kwh"]),
                    "period": period,
                    "rate_per_kwh": rate,
                }
            )

    try:
        result = optimise_hourly_schedule(schedule_input, constraints)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    result["dataset"] = record["filename"]
    result["profile_mode"] = profile_mode
    result["currency"] = cfg.get("tariffs", {}).get("currency", "INR")
    return result
