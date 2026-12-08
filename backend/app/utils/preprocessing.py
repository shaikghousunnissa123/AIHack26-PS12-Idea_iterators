"""CSV loading, validation, timestamp parsing, and resampling utilities."""

from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

EXPECTED_OPTIONAL_COLUMNS = [
    "Lagging_Current_Reactive.Power_kVarh",
    "Leading_Current_Reactive_Power_kVarh",
    "CO2(tCO2)",
    "Lagging_Current_Power_Factor",
    "Leading_Current_Power_Factor",
    "NSM",
    "WeekStatus",
    "Day_of_week",
    "Load_Type",
]


def parse_timestamps(series: pd.Series) -> pd.Series:
    """Parse timestamps supporting ISO8601 and DD/MM/YYYY HH:MM formats."""
    parsed = pd.to_datetime(series, errors="coerce", dayfirst=False)
    if parsed.isna().mean() > 0.2:
        parsed_dayfirst = pd.to_datetime(series, errors="coerce", dayfirst=True)
        if parsed_dayfirst.isna().sum() < parsed.isna().sum():
            parsed = parsed_dayfirst
    return parsed


def load_and_validate_dataframe(csv_path: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load a CSV file, validate required columns, and compute quality diagnostics."""
    try:
        raw_df = pd.read_csv(csv_path)
    except Exception as exc:
        raise ValueError(f"Failed to parse CSV: {exc}") from exc

    if raw_df.empty:
        raise ValueError("CSV file contains no rows.")

    # Normalize column name lookup for date and Usage_kWh
    col_map = {c.strip(): c for c in raw_df.columns}
    raw_df.columns = [c.strip() for c in raw_df.columns]

    if "date" not in raw_df.columns:
        raise ValueError("Missing required 'date' column.")
    if "Usage_kWh" not in raw_df.columns:
        raise ValueError("Missing required 'Usage_kWh' column.")

    df = raw_df.copy()
    df["date"] = parse_timestamps(df["date"])
    invalid_timestamps = int(df["date"].isna().sum())

    df["Usage_kWh"] = pd.to_numeric(df["Usage_kWh"], errors="coerce")
    invalid_usage = int(df["Usage_kWh"].isna().sum())
    negative_usage = int((df["Usage_kWh"] < 0).sum())

    missing_values = {col: int(df[col].isna().sum()) for col in df.columns}
    duplicate_rows = int(df.duplicated().sum())
    duplicate_timestamps = int(df["date"].dropna().duplicated().sum())

    # Drop rows with unparseable timestamps or NaN Usage_kWh in processed copy, sort chronologically
    clean_df = df.dropna(subset=["date", "Usage_kWh"]).copy()
    if clean_df.empty:
        raise ValueError("No valid rows remain after validating 'date' and 'Usage_kWh'.")

    clean_df = clean_df.sort_values("date").reset_index(drop=True)

    # Detect sampling interval in minutes
    diffs = clean_df["date"].diff().dropna().dt.total_seconds() / 60.0
    positive_diffs = diffs[diffs > 0]
    interval_minutes = float(positive_diffs.median()) if not positive_diffs.empty else 60.0

    # Derive time helper columns if missing
    if "Day_of_week" not in clean_df.columns:
        clean_df["Day_of_week"] = clean_df["date"].dt.day_name()
    if "WeekStatus" not in clean_df.columns:
        clean_df["WeekStatus"] = np.where(clean_df["date"].dt.dayofweek >= 5, "Weekend", "Weekday")

    diagnostics = {
        "row_count_raw": int(len(raw_df)),
        "row_count_valid": int(len(clean_df)),
        "invalid_timestamps": invalid_timestamps,
        "invalid_usage_values": invalid_usage,
        "negative_usage_values": negative_usage,
        "duplicate_rows": duplicate_rows,
        "duplicate_timestamps": duplicate_timestamps,
        "missing_values": missing_values,
        "interval_minutes": round(interval_minutes, 2),
        "date_range": {
            "start": clean_df["date"].min().isoformat(),
            "end": clean_df["date"].max().isoformat(),
        },
        "columns": [
            {"name": str(col), "dtype": str(raw_df[col].dtype)} for col in raw_df.columns
        ],
        "optional_columns_present": [c for c in EXPECTED_OPTIONAL_COLUMNS if c in raw_df.columns],
    }
    return clean_df, diagnostics


def aggregate_energy(df: pd.DataFrame, freq: str = "h") -> pd.DataFrame:
    """Aggregate Usage_kWh to hourly ('h') or daily ('D') energy totals."""
    work = df[["date", "Usage_kWh"]].copy()
    work = work.set_index("date").sort_index()
    agg = work.resample(freq)["Usage_kWh"].sum(min_count=1).dropna().reset_index()
    agg = agg.rename(columns={"date": "timestamp", "Usage_kWh": "usage_kwh"})
    return agg
