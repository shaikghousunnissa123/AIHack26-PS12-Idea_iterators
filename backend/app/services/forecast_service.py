"""AI Forecasting service bridging dataset aggregation and Joblib ML models."""

from pathlib import Path
from typing import Any

from fastapi import HTTPException, status

from backend.app.config import settings
from backend.app.services.data_service import load_active_dataframe
from backend.app.services.settings_service import get_settings
from backend.app.utils.preprocessing import aggregate_energy
from ml.forecasting.predict import load_cached_model, predict_future
from ml.forecasting.train import train_forecast_model


def _model_path(granularity: str) -> Path:
    return settings.SAVED_MODELS_DIR / f"forecast_{granularity}.joblib"


def train_model(granularity: str = "hourly") -> dict[str, Any]:
    df, _, record = load_active_dataframe()
    freq = "h" if granularity == "hourly" else "D"
    series_df = aggregate_energy(df, freq=freq)

    try:
        result = train_forecast_model(
            series_df=series_df,
            granularity=granularity,
            model_path=_model_path(granularity),
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    result["dataset"] = record["filename"]
    return result


def get_forecast(granularity: str = "hourly", horizon: int | None = None) -> dict[str, Any]:
    cfg = get_settings()
    if horizon is None:
        horizon = int(
            cfg.get("forecast_horizon_hours", 24)
            if granularity == "hourly"
            else cfg.get("forecast_horizon_days", 7)
        )

    df, _, record = load_active_dataframe()
    freq = "h" if granularity == "hourly" else "D"
    series_df = aggregate_energy(df, freq=freq)

    model_path = _model_path(granularity)
    try:
        result = predict_future(
            series_df=series_df,
            granularity=granularity,
            horizon=horizon,
            model_path=model_path,
        )
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No trained {granularity} model found. Call POST /api/forecasting/train first.",
        ) from exc

    result["dataset"] = record["filename"]
    result["horizon"] = horizon
    return result


def get_model_status(granularity: str = "hourly") -> dict[str, Any]:
    path = _model_path(granularity)
    if not path.exists():
        return {
            "granularity": granularity,
            "training_status": "not_trained",
            "model_name": None,
            "metrics": None,
        }
    artifact = load_cached_model(path)
    return {
        "granularity": granularity,
        "training_status": "trained",
        "model_name": artifact.get("model_name"),
        "trained_at": artifact.get("trained_at"),
        "train_samples": artifact.get("train_samples"),
        "test_samples": artifact.get("test_samples"),
        "metrics": artifact.get("metrics"),
    }
