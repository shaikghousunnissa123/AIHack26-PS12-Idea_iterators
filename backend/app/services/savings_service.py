"""Electricity cost savings calculation service."""

from typing import Any

from backend.app.services.optimisation_service import run_load_optimisation


def get_savings_summary(target_date: str | None = None) -> dict[str, Any]:
    opt = run_load_optimisation(target_date=target_date)
    baseline_cost = opt["original_cost_inr"]
    optimised_cost = opt["optimised_cost_inr"]
    savings = opt["estimated_savings_inr"]
    pct_savings = round((savings / baseline_cost) * 100.0, 2) if baseline_cost > 0 else 0.0

    return {
        "dataset": opt["dataset"],
        "profile_mode": opt["profile_mode"],
        "currency": opt["currency"],
        "baseline_cost_inr": baseline_cost,
        "optimised_cost_inr": optimised_cost,
        "estimated_savings_inr": savings,
        "savings_percentage": pct_savings,
        "energy_shifted_kwh": opt["energy_shifted_kwh"],
        "assumptions": opt["assumptions"],
    }
