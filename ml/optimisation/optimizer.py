"""Tariff-aware load shifting optimisation engine respecting production constraints."""

from typing import Any

from ml.optimisation.constraints import validate_optimisation_constraints


def optimise_hourly_schedule(
    hourly_schedule: list[dict[str, Any]],
    constraints: dict[str, Any],
) -> dict[str, Any]:
    """
    Shift flexible load from expensive periods (e.g. peak) to cheaper periods (e.g. off_peak)
    while respecting min/max hourly load and max_shiftable_pct constraints.
    Each item in hourly_schedule must have: hour (0..23), label, usage_kwh, period, rate_per_kwh.
    """
    cfg = validate_optimisation_constraints(constraints)
    max_pct = cfg["max_shiftable_pct"] / 100.0
    min_load = cfg["min_hourly_load_kwh"]
    max_load = cfg["max_hourly_load_kwh"]
    shift_from = set(cfg["shift_from_periods"])
    allowed_targets = set(cfg["allowed_target_periods"])

    schedule = [dict(row) for row in hourly_schedule]
    for row in schedule:
        row["optimised_kwh"] = float(row["usage_kwh"])

    # Identify source hours (highest rate first) and target hours (lowest rate first)
    source_indices = sorted(
        [i for i, r in enumerate(schedule) if r["period"] in shift_from],
        key=lambda i: schedule[i]["rate_per_kwh"],
        reverse=True,
    )
    target_indices = sorted(
        [i for i, r in enumerate(schedule) if r["period"] in allowed_targets],
        key=lambda i: schedule[i]["rate_per_kwh"],
    )

    total_shifted_kwh = 0.0
    recommendations: list[str] = []

    for src_idx in source_indices:
        src = schedule[src_idx]
        available_to_shift = min(
            src["optimised_kwh"] * max_pct,
            max(0.0, src["optimised_kwh"] - min_load),
        )
        if available_to_shift <= 0.01:
            continue

        shifted_from_src = 0.0
        for tgt_idx in target_indices:
            tgt = schedule[tgt_idx]
            if tgt["rate_per_kwh"] >= src["rate_per_kwh"]:
                continue
            headroom = max(0.0, max_load - tgt["optimised_kwh"])
            if headroom <= 0.01:
                continue

            move_kwh = min(available_to_shift - shifted_from_src, headroom)
            if move_kwh <= 0.01:
                continue

            src["optimised_kwh"] -= move_kwh
            tgt["optimised_kwh"] += move_kwh
            shifted_from_src += move_kwh
            total_shifted_kwh += move_kwh

            recommendations.append(
                f"Shift {move_kwh:.2f} kWh from {src['label']} ({src['period']} @ ₹{src['rate_per_kwh']}/kWh) "
                f"to {tgt['label']} ({tgt['period']} @ ₹{tgt['rate_per_kwh']}/kWh)."
            )
            if shifted_from_src >= available_to_shift - 0.01:
                break

    original_cost = sum(r["usage_kwh"] * r["rate_per_kwh"] for r in schedule)
    optimised_cost = sum(r["optimised_kwh"] * r["rate_per_kwh"] for r in schedule)
    savings_inr = max(0.0, original_cost - optimised_cost)

    for r in schedule:
        r["usage_kwh"] = round(float(r["usage_kwh"]), 3)
        r["optimised_kwh"] = round(float(r["optimised_kwh"]), 3)
        r["original_cost_inr"] = round(r["usage_kwh"] * r["rate_per_kwh"], 2)
        r["optimised_cost_inr"] = round(r["optimised_kwh"] * r["rate_per_kwh"], 2)

    return {
        "schedule": schedule,
        "original_cost_inr": round(original_cost, 2),
        "optimised_cost_inr": round(optimised_cost, 2),
        "estimated_savings_inr": round(savings_inr, 2),
        "energy_shifted_kwh": round(total_shifted_kwh, 3),
        "recommendations": recommendations or ["No beneficial load shift found under current tariff and production constraints."],
        "constraints_applied": cfg,
        "assumptions": [
            "Demonstration production constraints applied because machine-level production schedules are not in the CSV.",
            f"At most {cfg['max_shiftable_pct']}% of peak-period load is treated as flexible/shiftable.",
            f"Hourly load is kept within [{min_load}, {max_load}] kWh.",
        ],
    }
