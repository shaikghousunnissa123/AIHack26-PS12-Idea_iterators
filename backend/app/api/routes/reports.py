"""Reports and CSV/JSON export API routes."""

import csv
import io
from typing import Any

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from backend.app.services import (
    anomaly_service,
    emission_service,
    energy_service,
    forecast_service,
    optimisation_service,
    savings_service,
)

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def _build_full_report() -> dict[str, Any]:
    energy = energy_service.get_energy_summary()
    forecast_status = forecast_service.get_model_status("hourly")
    anomalies = anomaly_service.run_anomaly_detection(granularity="hourly")
    optimisation = optimisation_service.run_load_optimisation()
    savings = savings_service.get_savings_summary()
    emissions = emission_service.get_emissions_summary()

    return {
        "energy_summary": energy,
        "forecast_summary": forecast_status,
        "anomaly_summary": {
            "model_name": anomalies["model_name"],
            "anomaly_count": anomalies["anomaly_count"],
            "total_points_evaluated": anomalies["total_points_evaluated"],
            "evaluation": anomalies["evaluation"],
        },
        "optimisation_summary": {
            "original_cost_inr": optimisation["original_cost_inr"],
            "optimised_cost_inr": optimisation["optimised_cost_inr"],
            "estimated_savings_inr": optimisation["estimated_savings_inr"],
            "energy_shifted_kwh": optimisation["energy_shifted_kwh"],
            "recommendations": optimisation["recommendations"],
        },
        "cost_savings_summary": savings,
        "co2_summary": emissions,
    }


@router.get("/summary")
def report_summary():
    return _build_full_report()


@router.get("/export")
def export_report(format: str = Query(default="json", pattern="^(json|csv)$")):
    report = _build_full_report()
    if format == "json":
        return report

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["section", "metric", "value"])

    flat_sections = {
        "energy": {
            "total_kwh": report["energy_summary"].get("total_kwh"),
            "average_kwh": report["energy_summary"].get("average_kwh"),
            "max_kwh": report["energy_summary"].get("max_kwh"),
            "min_kwh": report["energy_summary"].get("min_kwh"),
        },
        "forecast": {
            "training_status": report["forecast_summary"].get("training_status"),
            "model_name": report["forecast_summary"].get("model_name"),
        },
        "anomaly": {
            "anomaly_count": report["anomaly_summary"].get("anomaly_count"),
            "total_points_evaluated": report["anomaly_summary"].get("total_points_evaluated"),
        },
        "savings": {
            "baseline_cost_inr": report["cost_savings_summary"].get("baseline_cost_inr"),
            "optimised_cost_inr": report["cost_savings_summary"].get("optimised_cost_inr"),
            "estimated_savings_inr": report["cost_savings_summary"].get("estimated_savings_inr"),
            "energy_shifted_kwh": report["cost_savings_summary"].get("energy_shifted_kwh"),
        },
        "co2": {
            "emission_factor_kg_per_kwh": report["co2_summary"].get("emission_factor_kg_per_kwh"),
            "baseline_co2_kg": report["co2_summary"].get("baseline_co2_kg"),
            "optimised_co2_kg": report["co2_summary"].get("optimised_co2_kg"),
            "potential_co2_reduction_from_waste_kg": report["co2_summary"].get("potential_co2_reduction_from_waste_elimination_kg"),
        },
    }
    for sec, metrics in flat_sections.items():
        for k, v in metrics.items():
            writer.writerow([sec, k, v])

    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ps12_energy_report.csv"},
    )
