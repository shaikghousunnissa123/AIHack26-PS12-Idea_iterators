"""Anomaly detection evaluation metrics (precision only when labelled events exist)."""

import numpy as np


def calculate_anomaly_precision(y_true_labels: np.ndarray | None, y_pred_anomaly: np.ndarray) -> dict:
    """Compute precision only if ground-truth binary labels are available."""
    if y_true_labels is None:
        return {
            "precision": None,
            "note": "Ground-truth anomaly labels are not present in this dataset; precision cannot be computed.",
        }

    y_true = np.asarray(y_true_labels, dtype=int)
    y_pred = np.asarray(y_pred_anomaly, dtype=int)
    tp = int(((y_true == 1) & (y_pred == 1)).sum())
    fp = int(((y_true == 0) & (y_pred == 1)).sum())
    precision = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
    return {
        "precision": round(precision, 4),
        "true_positives": tp,
        "false_positives": fp,
        "note": "Computed against labelled anomaly column in dataset.",
    }
