"""Production and shifting constraints validation for load optimisation."""

from typing import Any


def validate_optimisation_constraints(constraints: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize optimisation constraints."""
    max_shiftable_pct = float(constraints.get("max_shiftable_pct", 25.0))
    min_hourly = float(constraints.get("min_hourly_load_kwh", 10.0))
    max_hourly = float(constraints.get("max_hourly_load_kwh", 5000.0))

    if not (0.0 <= max_shiftable_pct <= 80.0):
        raise ValueError("max_shiftable_pct must be between 0 and 80.")
    if min_hourly < 0:
        raise ValueError("min_hourly_load_kwh cannot be negative.")
    if min_hourly > max_hourly:
        raise ValueError("min_hourly_load_kwh cannot exceed max_hourly_load_kwh.")

    return {
        "max_shiftable_pct": max_shiftable_pct,
        "min_hourly_load_kwh": min_hourly,
        "max_hourly_load_kwh": max_hourly,
        "shift_from_periods": constraints.get("shift_from_periods", ["peak"]),
        "allowed_target_periods": constraints.get("allowed_target_periods", ["off_peak", "normal"]),
    }
