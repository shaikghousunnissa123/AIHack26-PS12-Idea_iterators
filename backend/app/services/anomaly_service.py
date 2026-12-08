"""Anomaly detection service using Isolation Forest and transparent explanations."""

from pathlib import Path
from typing import Any

from fastapi import HTTPException, status

from backend.app.config import settings
from backend.app.services.data_service import load_active_dataframe
from backend.app.services.settings_service import get_settings
from backend.app.utils.preprocessing import aggregate_energy
from ml.anomaly_detection.detect import detect_anomalies


def _anomaly_model_path(granularity: str) -> Path:
    return settings.SAVED_MODELS_DIR / f"anomaly_{granularity}.joblib"


def run_anomaly_detection(
    sensitivity: float | None = None,
    granularity: str = "hourly",
) -> dict[str, Any]:
    cfg = get_settings()
    sens = float(sensitivity if sensitivity is not None else cfg.get("anomaly_sensitivity", 0.05))

    df, _, record = load_active_dataframe()
    freq = "h" if granularity == "hourly" else "D"
    series_df = aggregate_energy(df, freq=freq)

    if len(series_df) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient {granularity} records ({len(series_df)}) for anomaly detection; need at least 10.",
        )

    # Check if optional ground-truth label column exists (only for precision calculation)
    gt_labels = None
    if "is_anomaly" in df.columns and granularity == "hourly":
        gt_series = df.set_index("date")["is_anomaly"].resample("h").max().reindex(series_df["timestamp"]).fillna(0)
        gt_labels = gt_series.to_numpy(dtype=int)

    machine_status_series = None
    if "machine_status" in df.columns and granularity == "hourly":
        machine_status_series = (
            df.set_index("date")["machine_status"]
            .resample("h")
            .first()
            .reindex(series_df["timestamp"])
            .reset_index(drop=True)
        )

    try:
        result = detect_anomalies(
            series_df=series_df,
            sensitivity=sens,
            model_path=_anomaly_model_path(granularity),
            machine_status_series=machine_status_series,
            ground_truth_labels=gt_labels,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    result["dataset"] = record["filename"]
    result["granularity"] = granularity
    return result
