"""Energy monitoring and simulated live reading service."""

from datetime import datetime, timezone
from typing import Any

import numpy as np
import pandas as pd

from backend.app.core.database import get_db_connection, init_db
from backend.app.schemas.energy_schema import SimulatedReadingInput
from backend.app.services.data_service import load_active_dataframe
from backend.app.utils.preprocessing import aggregate_energy


def _filter_by_date(df: pd.DataFrame, start_date: str | None, end_date: str | None) -> pd.DataFrame:
    work = df
    if start_date:
        start_ts = pd.to_datetime(start_date, errors="coerce")
        if pd.notna(start_ts):
            work = work[work["date"] >= start_ts]
    if end_date:
        end_ts = pd.to_datetime(end_date, errors="coerce")
        if pd.notna(end_ts):
            # Include full end day if date-only string provided
            if len(end_date.strip()) <= 10:
                end_ts = end_ts + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
            work = work[work["date"] <= end_ts]
    return work


def get_energy_summary(start_date: str | None = None, end_date: str | None = None) -> dict[str, Any]:
    df, diagnostics, record = load_active_dataframe()
    filtered = _filter_by_date(df, start_date, end_date)
    if filtered.empty:
        return {
            "dataset": record["filename"],
            "total_kwh": 0.0,
            "average_kwh": 0.0,
            "max_kwh": 0.0,
            "min_kwh": 0.0,
            "peak_periods": [],
            "latest_reading": None,
            "is_live_meter_connected": False,
        }

    hourly = aggregate_energy(filtered, "h")
    top_peaks = hourly.sort_values("usage_kwh", ascending=False).head(5)
    peak_periods = [
        {
            "timestamp": row["timestamp"].isoformat(),
            "usage_kwh": round(float(row["usage_kwh"]), 3),
        }
        for _, row in top_peaks.iterrows()
    ]

    latest_row = filtered.iloc[-1]
    return {
        "dataset": record["filename"],
        "interval_minutes": diagnostics["interval_minutes"],
        "record_count": int(len(filtered)),
        "total_kwh": round(float(filtered["Usage_kWh"].sum()), 3),
        "average_kwh": round(float(filtered["Usage_kWh"].mean()), 3),
        "max_kwh": round(float(filtered["Usage_kWh"].max()), 3),
        "min_kwh": round(float(filtered["Usage_kWh"].min()), 3),
        "peak_periods": peak_periods,
        "latest_reading": {
            "timestamp": latest_row["date"].isoformat(),
            "usage_kwh": round(float(latest_row["Usage_kWh"]), 3),
            "is_simulated": False,
            "source": "historical_dataset",
        },
        "is_live_meter_connected": False,
        "note": "Readings come from the uploaded historical dataset (no real factory meter connected).",
    }


def get_energy_series(
    granularity: str = "hourly",
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 500,
) -> dict[str, Any]:
    df, _, record = load_active_dataframe()
    filtered = _filter_by_date(df, start_date, end_date)
    if filtered.empty:
        return {"dataset": record["filename"], "granularity": granularity, "points": []}

    if granularity == "raw":
        work = filtered[["date", "Usage_kWh"]].tail(limit)
        points = [
            {"timestamp": row["date"].isoformat(), "usage_kwh": round(float(row["Usage_kWh"]), 3)}
            for _, row in work.iterrows()
        ]
    elif granularity == "daily":
        agg = aggregate_energy(filtered, "D").tail(limit)
        points = [
            {"timestamp": row["timestamp"].strftime("%Y-%m-%d"), "usage_kwh": round(float(row["usage_kwh"]), 3)}
            for _, row in agg.iterrows()
        ]
    elif granularity == "monthly":
        agg = aggregate_energy(filtered, "ME").tail(limit)
        points = [
            {"timestamp": row["timestamp"].strftime("%Y-%m"), "usage_kwh": round(float(row["usage_kwh"]), 3)}
            for _, row in agg.iterrows()
        ]
    else:
        agg = aggregate_energy(filtered, "h").tail(limit)
        points = [
            {"timestamp": row["timestamp"].isoformat(), "usage_kwh": round(float(row["usage_kwh"]), 3)}
            for _, row in agg.iterrows()
        ]

    # Simple trend direction comparing second half vs first half
    trend = "stable"
    if len(points) >= 4:
        mid = len(points) // 2
        first_avg = float(np.mean([p["usage_kwh"] for p in points[:mid]]))
        second_avg = float(np.mean([p["usage_kwh"] for p in points[mid:]]))
        if second_avg > first_avg * 1.05:
            trend = "increasing"
        elif second_avg < first_avg * 0.95:
            trend = "decreasing"

    return {
        "dataset": record["filename"],
        "granularity": granularity,
        "count": len(points),
        "trend": trend,
        "points": points,
    }


def generate_simulated_reading(payload: SimulatedReadingInput | None = None) -> dict[str, Any]:
    """Generate a realistic simulated reading based on historical hourly profile without modifying raw CSV."""
    init_db()
    now = datetime.now(timezone.utc)
    hour = now.hour

    usage_kwh = payload.usage_kwh if payload and payload.usage_kwh is not None else None
    load_type = payload.load_type if payload else None
    machine_status = payload.machine_status if payload else None

    if usage_kwh is None:
        try:
            df, _, _ = load_active_dataframe()
            same_hour = df[df["date"].dt.hour == hour]["Usage_kWh"]
            base_series = same_hour if not same_hour.empty else df["Usage_kWh"]
            mean_val = float(base_series.mean())
            std_val = float(base_series.std()) if len(base_series) > 1 else mean_val * 0.1
            rng = np.random.default_rng()
            usage_kwh = max(0.0, float(rng.normal(mean_val, max(std_val * 0.25, 0.5))))
            if not load_type and "Load_Type" in df.columns and not df["Load_Type"].dropna().empty:
                load_type = str(df["Load_Type"].dropna().mode().iloc[0])
        except Exception:
            usage_kwh = 45.0

    usage_kwh = round(float(usage_kwh), 3)
    ts_iso = now.isoformat()
    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO simulated_readings (timestamp, usage_kwh, load_type, machine_status, is_simulated)
            VALUES (?, ?, ?, ?, 1)
            """,
            (ts_iso, usage_kwh, load_type, machine_status),
        )

    return {
        "timestamp": ts_iso,
        "usage_kwh": usage_kwh,
        "load_type": load_type or "Simulated_Load",
        "machine_status": machine_status or "simulated",
        "is_simulated": True,
        "note": "Simulated demonstration reading generated from historical patterns (not a real factory meter).",
    }


def get_latest_simulated_readings(limit: int = 20) -> list[dict[str, Any]]:
    init_db()
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT timestamp, usage_kwh, load_type, machine_status, is_simulated FROM simulated_readings ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        {
            "timestamp": r["timestamp"],
            "usage_kwh": r["usage_kwh"],
            "load_type": r["load_type"],
            "machine_status": r["machine_status"],
            "is_simulated": bool(r["is_simulated"]),
        }
        for r in rows
    ]
