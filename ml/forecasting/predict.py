"""Load cached Joblib forecasting model and generate recursive future predictions."""

from pathlib import Path
import time
from typing import Any

import joblib
import numpy as np
import pandas as pd

_MODEL_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}


def load_cached_model(model_path: Path) -> dict[str, Any]:
    if not model_path.exists():
        raise FileNotFoundError(f"Trained model not found at '{model_path}'. Please train the model first.")
    mtime = model_path.stat().st_mtime
    key = str(model_path)
    cached = _MODEL_CACHE.get(key)
    if cached and cached[0] == mtime:
        return cached[1]
    artifact = joblib.load(model_path)
    _MODEL_CACHE[key] = (mtime, artifact)
    return artifact


def predict_future(
    series_df: pd.DataFrame,
    granularity: str,
    horizon: int,
    model_path: Path,
) -> dict[str, Any]:
    """Generate step-by-step future predictions without retraining."""
    start_time = time.perf_counter()
    artifact = load_cached_model(model_path)
    model = artifact["model"]
    feature_cols: list[str] = artifact["feature_cols"]

    work = series_df.sort_values("timestamp").reset_index(drop=True).copy()
    history_vals = work["usage_kwh"].astype(float).tolist()
    last_ts = pd.Timestamp(work["timestamp"].iloc[-1])

    step_delta = pd.Timedelta(hours=1) if granularity == "hourly" else pd.Timedelta(days=1)
    predictions: list[dict[str, Any]] = []

    for step in range(1, horizon + 1):
        next_ts = last_ts + step * step_delta
        lag_1 = history_vals[-1] if len(history_vals) >= 1 else 0.0
        lag_2 = history_vals[-2] if len(history_vals) >= 2 else lag_1

        row: dict[str, Any] = {
            "dayofweek": next_ts.dayofweek,
            "day": next_ts.day,
            "month": next_ts.month,
            "is_weekend": int(next_ts.dayofweek >= 5),
            "lag_1": lag_1,
            "lag_2": lag_2,
        }
        if granularity == "hourly":
            lag_24 = history_vals[-24] if len(history_vals) >= 24 else lag_1
            rolling_6 = float(np.mean(history_vals[-6:])) if history_vals else 0.0
            row.update(
                {
                    "hour": next_ts.hour,
                    "sin_hour": float(np.sin(2 * np.pi * next_ts.hour / 24.0)),
                    "cos_hour": float(np.cos(2 * np.pi * next_ts.hour / 24.0)),
                    "lag_24": lag_24,
                    "rolling_mean_6": rolling_6,
                }
            )
        else:
            lag_7 = history_vals[-7] if len(history_vals) >= 7 else lag_1
            rolling_7 = float(np.mean(history_vals[-7:])) if history_vals else 0.0
            row.update(
                {
                    "lag_7": lag_7,
                    "rolling_mean_7": rolling_7,
                }
            )

        X_step = pd.DataFrame([row])[feature_cols]
        pred_val = max(0.0, float(model.predict(X_step)[0]))
        history_vals.append(pred_val)
        predictions.append(
            {
                "timestamp": next_ts.strftime("%Y-%m-%d") if granularity == "daily" else next_ts.isoformat(),
                "predicted_kwh": round(pred_val, 3),
            }
        )

    elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
    return {
        "model_name": artifact["model_name"],
        "granularity": granularity,
        "training_status": "trained",
        "trained_at": artifact["trained_at"],
        "metrics": artifact["metrics"],
        "evaluation_series": artifact["evaluation_series"],
        "predictions": predictions,
        "processing_time_ms": elapsed_ms,
    }
