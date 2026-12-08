"""Time-series feature engineering without data leakage."""

import numpy as np
import pandas as pd


def build_time_features(series_df: pd.DataFrame, granularity: str = "hourly") -> tuple[pd.DataFrame, list[str]]:
    """Build lag and calendar features from a chronologically sorted DataFrame with ['timestamp', 'usage_kwh']."""
    df = series_df.sort_values("timestamp").reset_index(drop=True).copy()
    ts = pd.to_datetime(df["timestamp"])

    df["dayofweek"] = ts.dt.dayofweek
    df["day"] = ts.dt.day
    df["month"] = ts.dt.month
    df["is_weekend"] = (ts.dt.dayofweek >= 5).astype(int)

    if granularity == "hourly":
        df["hour"] = ts.dt.hour
        df["sin_hour"] = np.sin(2 * np.pi * df["hour"] / 24.0)
        df["cos_hour"] = np.cos(2 * np.pi * df["hour"] / 24.0)
        df["lag_1"] = df["usage_kwh"].shift(1)
        df["lag_2"] = df["usage_kwh"].shift(2)
        df["lag_24"] = df["usage_kwh"].shift(24)
        # Shifted rolling mean to prevent target leakage
        df["rolling_mean_6"] = df["usage_kwh"].shift(1).rolling(6, min_periods=1).mean()
        feature_cols = [
            "hour", "dayofweek", "day", "month", "is_weekend",
            "sin_hour", "cos_hour", "lag_1", "lag_2", "lag_24", "rolling_mean_6",
        ]
    else:
        df["lag_1"] = df["usage_kwh"].shift(1)
        df["lag_2"] = df["usage_kwh"].shift(2)
        df["lag_7"] = df["usage_kwh"].shift(7)
        df["rolling_mean_7"] = df["usage_kwh"].shift(1).rolling(7, min_periods=1).mean()
        feature_cols = [
            "dayofweek", "day", "month", "is_weekend",
            "lag_1", "lag_2", "lag_7", "rolling_mean_7",
        ]

    df = df.dropna(subset=feature_cols + ["usage_kwh"]).reset_index(drop=True)
    return df, feature_cols
