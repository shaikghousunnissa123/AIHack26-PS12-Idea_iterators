"""Load Optimisation, Savings, and CO2 API routes."""

from fastapi import APIRouter, Query

from backend.app.schemas.optimisation_schema import OptimisationRequest
from backend.app.services import emission_service, optimisation_service, savings_service

router = APIRouter(prefix="/api/optimisation", tags=["Load Optimisation & Savings"])


@router.post("/run")
def run_optimisation(payload: OptimisationRequest = OptimisationRequest()):
    return optimisation_service.run_load_optimisation(
        max_shiftable_pct=payload.max_shiftable_pct,
        min_hourly_load_kwh=payload.min_hourly_load_kwh,
        max_hourly_load_kwh=payload.max_hourly_load_kwh,
        target_date=payload.date,
    )


@router.get("/run")
def get_optimisation(date: str | None = Query(default=None)):
    return optimisation_service.run_load_optimisation(target_date=date)


@router.get("/savings")
def get_savings(date: str | None = Query(default=None)):
    return savings_service.get_savings_summary(target_date=date)


@router.get("/emissions")
def get_emissions(date: str | None = Query(default=None)):
    return emission_service.get_emissions_summary(target_date=date)
