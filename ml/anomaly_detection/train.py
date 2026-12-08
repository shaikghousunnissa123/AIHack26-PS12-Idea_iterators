"""Isolation Forest anomaly detection training and Joblib persistence."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def prepare_anomaly_features(series_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Prepare time and rolling-baseline features for Isolation Forest."""
    df = series_df.sort_values("timestamp").reset_index(drop=True).copy()
    ts = pd.to_datetime(df["timestamp"])
    df["hour"] = ts.dt.hour
    df["dayofweek"] = ts.dt.dayofweek
    df["is_weekend"] = (ts.dt.dayofweek >= 5).astype(int)

    # Expected baseline per (hour, is_weekend)
    baseline_map = df.groupby(["hour", "is_weekend"])["Usage_kWh" if "Usage_kWh" in df.columns else "usage_kwh"].median()
    usage_col = "Usage_kWh" if "Usage_kWh" in df.columns else "usage_kwh"

    df["expected_kwh"] = [
        float(baseline_map.get((h, w), df[usage_col].median()))
        for h, w in zip(df["hour"], df["is_weekend"])
    ]
    df["deviation_kwh"] = df[usage_col] - df["expected_kwh"]
    df["rolling_std"] = df[usage_col].rolling(6, min_periods=1).std().fillna(0.0)

    X = df[[usage_col, "hour", "is_weekend", "deviation_kwh", "rolling_std"]].rename(
        columns={usage_col: "usage_kwh"}
    )
    return df, X


def train_anomaly_model(
    series_df: pd.DataFrame,
    sensitivity: float,
    model_path: Path,
) -> dict[str, Any]:
    """Train Isolation Forest on historical energy patterns."""
    if len(series_df) < 10:
        raise ValueError("Need at least 10 records to train anomaly detection model.")

    _, X = prepare_anomaly_features(series_df)
    model = IsolationForest(
        n_estimators=100,
        contamination=float(sensitivity),
        random_state=42,
        n_jobs=1,
    )
    model.fit(X)

    artifact = {
        "model": model,
        "sensitivity": float(sensitivity),
        "feature_names": list(X.columns),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, model_path)
    return artifact
