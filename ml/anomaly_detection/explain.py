"""Transparent feature-comparison explanations for detected anomalies."""


def explain_anomaly_row(
    actual_kwh: float,
    expected_kwh: float,
    hour: int,
    is_weekend: int,
    anomaly_score: float,
    machine_status: str | None = None,
) -> dict:
    """Provide transparent heuristic explanation (Isolation Forest itself is non-causal)."""
    diff = actual_kwh - expected_kwh
    ratio = (actual_kwh / expected_kwh) if expected_kwh > 0 else 1.0

    contributing: list[str] = ["usage_kwh", "expected_hourly_baseline"]
    is_heuristic_idle = False

    if machine_status is not None and str(machine_status).lower() in {"idle", "off", "standby"} and actual_kwh > 0.2 * max(expected_kwh, 1.0):
        anomaly_type = "possible_idle_consumption"
        explanation = (
            f"Machine status '{machine_status}' with {actual_kwh:.2f} kWh usage "
            f"(baseline {expected_kwh:.2f} kWh). Flagged via feature comparison."
        )
        contributing.append("machine_status")
    elif machine_status is None and (hour < 6 or hour >= 22 or is_weekend == 1) and diff > 0 and ratio >= 1.5:
        anomaly_type = "heuristic_possible_idle_spike"
        is_heuristic_idle = True
        explanation = (
            f"Off-hours/weekend consumption ({actual_kwh:.2f} kWh vs expected {expected_kwh:.2f} kWh). "
            "Heuristic flag only: machine status is unavailable."
        )
        contributing.extend(["hour", "is_weekend"])
    elif diff >= 0:
        anomaly_type = "unusual_spike"
        explanation = (
            f"Consumption spike of +{diff:.2f} kWh ({ratio:.2f}x expected hourly baseline "
            f"of {expected_kwh:.2f} kWh)."
        )
    else:
        anomaly_type = "unusual_drop"
        explanation = (
            f"Consumption drop of {diff:.2f} kWh ({ratio:.2f}x expected hourly baseline "
            f"of {expected_kwh:.2f} kWh)."
        )

    abs_rel = abs(diff) / max(expected_kwh, 1.0)
    if abs_rel >= 0.75 or anomaly_score < -0.15:
        severity = "high"
    elif abs_rel >= 0.35 or anomaly_score < -0.05:
        severity = "medium"
    else:
        severity = "low"

    return {
        "anomaly_type": anomaly_type,
        "severity": severity,
        "explanation": explanation,
        "contributing_variables": contributing,
        "is_heuristic_idle": is_heuristic_idle,
    }
