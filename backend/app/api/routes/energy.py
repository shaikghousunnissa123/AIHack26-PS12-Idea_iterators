"""Energy Monitoring & Simulated Live Data API routes."""

from fastapi import APIRouter, Query

from backend.app.schemas.energy_schema import SimulatedReadingInput
from backend.app.services import energy_service

router = APIRouter(prefix="/api/energy", tags=["Energy Monitoring"])


@router.get("/summary")
def energy_summary(
    start_date: str | None = Query(default=None),
    end_date: str | None = Query(default=None),
):
    return energy_service.get_energy_summary(start_date=start_date, end_date=end_date)


@router.get("/series")
def energy_series(
    granularity: str = Query(default="hourly", pattern="^(raw|hourly|daily|monthly)$"),
    start_date: str | None = Query(default=None),
    end_date: str | None = Query(default=None),
    limit: int = Query(default=500, ge=1, le=5000),
):
    return energy_service.get_energy_series(
        granularity=granularity,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )


@router.post("/simulated")
def create_simulated_reading(payload: SimulatedReadingInput | None = None):
    return energy_service.generate_simulated_reading(payload)


@router.get("/simulated")
def list_simulated_readings(limit: int = Query(default=20, ge=1, le=100)):
    return {"readings": energy_service.get_latest_simulated_readings(limit=limit), "is_simulated": True}
