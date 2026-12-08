"""CO2 emissions and reduction estimation service."""

from typing import Any

from backend.app.services.anomaly_service import run_anomaly_detection
from backend.app.services.data_service import load_active_dataframe
from backend.app.services.optimisation_service import run_load_optimisation
from backend.app.services.settings_service import get_settings


def get_emissions_summary(target_date: str | None = None) -> dict[str, Any]:
    cfg = get_settings()
    ef = float(cfg.get("emission_factor_kg_per_kwh", 0.82))

    df, _, record = load_active_dataframe()
    opt = run_load_optimisation(target_date=target_date)

    baseline_kwh = sum(row["usage_kwh"] for row in opt["schedule"])
    optimised_kwh = sum(row["optimised_kwh"] for row in opt["schedule"])

    baseline_co2_kg = round(baseline_kwh * ef, 3)
    # Shifting load across hours does not reduce CO2 under a flat grid emission factor.
    optimised_co2_kg = round(optimised_kwh * ef, 3)
    shift_co2_reduction_kg = round(max(0.0, baseline_co2_kg - optimised_co2_kg), 3)

    # Estimate potential CO2 reduction only if abnormal spike excess kWh were eliminated
    potential_waste_kwh = 0.0
    try:
        anom = run_anomaly_detection(granularity="hourly")
        for item in anom["anomalies"]:
            if item["difference_kwh"] > 0 and item["anomaly_type"] in {
                "unusual_spike",
                "possible_idle_consumption",
                "heuristic_possible_idle_spike",
            }:
                potential_waste_kwh += item["difference_kwh"]
    except Exception:
        potential_waste_kwh = 0.0

    # Average per day if profile_mode is average_24h_profile
    total_days = max(1, df["date"].dt.date.nunique())
    daily_avoidable_kwh = potential_waste_kwh / total_days if opt["profile_mode"] == "average_24h_profile" else 0.0
    potential_co2_reduction_from_waste_kg = round(daily_avoidable_kwh * ef, 3)

    return {
        "dataset": record["filename"],
        "profile_mode": opt["profile_mode"],
        "emission_factor_kg_per_kwh": ef,
        "baseline_kwh": round(baseline_kwh, 3),
        "optimised_kwh": round(optimised_kwh, 3),
        "baseline_co2_kg": baseline_co2_kg,
        "optimised_co2_kg": optimised_co2_kg,
        "co2_reduction_from_load_shift_kg": shift_co2_reduction_kg,
        "potential_co2_reduction_from_waste_elimination_kg": potential_co2_reduction_from_waste_kg,
        "dataset_co2_column_present": "CO2(tCO2)" in df.columns,
        "assumptions": [
            f"Grid emission factor used: {ef} kg CO2/kWh (configurable in Settings; distinct from dataset CO2(tCO2) column).",
            "Time-shifting electricity under a flat emission factor saves cost in INR but does not reduce CO2 by itself.",
            "Potential CO2 reduction is estimated separately from avoidable spike/idle-time excess kWh.",
        ],
    }
