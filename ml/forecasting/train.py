"""CPU-friendly forecasting model training with chronological split and Joblib persistence."""

from datetime import datetime, timezone
from pathlib import Path
import time
from typing import Any

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from ml.evaluation.forecast_metrics import calculate_forecast_metrics
from ml.forecasting.features import build_time_features

MODEL_NAME = "RandomForestRegressor (CPU)"


def train_forecast_model(
    series_df: pd.DataFrame,
    granularity: str,
    model_path: Path,
) -> dict[str, Any]:
    """Train a forecasting model on chronological train/test split and save via Joblib."""
    start_time = time.perf_counter()
    feat_df, feature_cols = build_time_features(series_df, granularity=granularity)

    min_required = 30 if granularity == "hourly" else 14
    if len(feat_df) < min_required:
        raise ValueError(
            f"Insufficient historical data for {granularity} forecasting: "
            f"need at least {min_required} feature rows, got {len(feat_df)}."
        )

    split_idx = max(int(len(feat_df) * 0.8), 1)
    if split_idx >= len(feat_df):
        split_idx = len(feat_df) - 1

    train_df = feat_df.iloc[:split_idx]
    test_df = feat_df.iloc[split_idx:]

    X_train = train_df[feature_cols]
    y_train = train_df["usage_kwh"]
    X_test = test_df[feature_cols]
    y_test = test_df["usage_kwh"]

    model = RandomForestRegressor(
        n_estimators=60,
        max_depth=12,
        random_state=42,
        n_jobs=1,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    metrics = calculate_forecast_metrics(y_test.to_numpy(), y_pred)

    evaluation_series = [
        {
            "timestamp": pd.Timestamp(ts).isoformat(),
            "actual_kwh": round(float(act), 3),
            "predicted_kwh": round(float(pred), 3),
        }
        for ts, act, pred in zip(test_df["timestamp"], y_test, y_pred)
    ][-100:]  # Keep last 100 evaluation points for lightweight JSON

    artifact = {
        "model": model,
        "model_name": MODEL_NAME,
        "granularity": granularity,
        "feature_cols": feature_cols,
        "metrics": metrics,
        "evaluation_series": evaluation_series,
        "train_samples": int(len(train_df)),
        "test_samples": int(len(test_df)),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, model_path)

    elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
    return {
        "status": "trained",
        "model_name": MODEL_NAME,
        "granularity": granularity,
        "train_samples": artifact["train_samples"],
        "test_samples": artifact["test_samples"],
        "metrics": metrics,
        "evaluation_series": evaluation_series,
        "trained_at": artifact["trained_at"],
        "processing_time_ms": elapsed_ms,
        "model_path": str(model_path),
    }
