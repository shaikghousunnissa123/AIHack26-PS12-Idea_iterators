"""Run Isolation Forest anomaly detection and return structured, explainable results."""

from pathlib import Path
import time
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml.anomaly_detection.explain import explain_anomaly_row
from ml.anomaly_detection.train import prepare_anomaly_features, train_anomaly_model
from ml.evaluation.anomaly_metrics import calculate_anomaly_precision


def detect_anomalies(
    series_df: pd.DataFrame,
    sensitivity: float,
    model_path: Path,
    machine_status_series: pd.Series | None = None,
    ground_truth_labels: np.ndarray | None = None,
) -> dict[str, Any]:
    """Detect anomalies using saved or freshly trained Isolation Forest."""
    start_time = time.perf_counter()

    if model_path.exists():
        artifact = joblib.load(model_path)
        if abs(artifact.get("sensitivity", sensitivity) - sensitivity) > 1e-6:
            artifact = train_anomaly_model(series_df, sensitivity, model_path)
    else:
        artifact = train_anomaly_model(series_df, sensitivity, model_path)

    model = artifact["model"]
    df_feat, X = prepare_anomaly_features(series_df)

    preds = model.predict(X)  # -1 = anomaly, 1 = normal
    scores = model.decision_function(X)  # lower = more anomalous

    anomalies: list[dict[str, Any]] = []
    usage_col = "Usage_kWh" if "Usage_kWh" in df_feat.columns else "usage_kwh"

    for idx, (pred, score) in enumerate(zip(preds, scores)):
        if pred != -1:
            continue
        row = df_feat.iloc[idx]
        actual = float(row[usage_col])
        expected = float(row["expected_kwh"])
        m_status = str(machine_status_series.iloc[idx]) if machine_status_series is not None else None

        details = explain_anomaly_row(
            actual_kwh=actual,
            expected_kwh=expected,
            hour=int(row["hour"]),
            is_weekend=int(row["is_weekend"]),
            anomaly_score=float(score),
            machine_status=m_status,
        )
        anomalies.append(
            {
                "timestamp": pd.Timestamp(row["timestamp"]).isoformat(),
                "actual_kwh": round(actual, 3),
                "expected_kwh": round(expected, 3),
                "difference_kwh": round(actual - expected, 3),
                "anomaly_score": round(float(score), 4),
                "severity": details["severity"],
                "anomaly_type": details["anomaly_type"],
                "explanation": details["explanation"],
                "contributing_variables": details["contributing_variables"],
                "is_heuristic_idle": details["is_heuristic_idle"],
            }
        )

    y_pred_bin = np.where(preds == -1, 1, 0)
    precision_info = calculate_anomaly_precision(ground_truth_labels, y_pred_bin)

    elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
    return {
        "model_name": "IsolationForest (CPU)",
        "sensitivity": sensitivity,
        "total_points_evaluated": int(len(df_feat)),
        "anomaly_count": len(anomalies),
        "anomalies": anomalies,
        "evaluation": precision_info,
        "limitation_note": (
            "Isolation Forest is an unsupervised outlier detector and does not directly provide causal explanations. "
            "Explanations are derived from transparent comparisons against expected hourly/weekend medians."
        ),
        "processing_time_ms": elapsed_ms,
    }
