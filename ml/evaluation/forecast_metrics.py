"""Forecasting evaluation metrics (MAE, RMSE, safe MAPE)."""

import numpy as np


def calculate_forecast_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute MAE, RMSE, and safe MAPE (excluding zero actuals)."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    if len(y_true) == 0:
        return {"mae": 0.0, "rmse": 0.0, "mape": None, "mape_note": "No test samples.", "test_samples": 0}

    errors = y_true - y_pred
    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors ** 2)))

    non_zero_mask = y_true != 0
    zero_count = int((~non_zero_mask).sum())
    if non_zero_mask.any():
        mape = float(np.mean(np.abs(errors[non_zero_mask] / y_true[non_zero_mask])) * 100.0)
        mape_note = (
            f"Excluded {zero_count} zero-value samples from MAPE."
            if zero_count > 0
            else "Computed across all test samples."
        )
    else:
        mape = None
        mape_note = "MAPE unavailable because all actual values in test set are zero."

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "mape": round(mape, 2) if mape is not None else None,
        "mape_note": mape_note,
        "test_samples": int(len(y_true)),
    }
