"""Pydantic schemas for Energy Monitoring API."""

from pydantic import BaseModel, Field


class EnergyPoint(BaseModel):
    timestamp: str
    usage_kwh: float
    is_simulated: bool = False


class SimulatedReadingInput(BaseModel):
    usage_kwh: float | None = Field(default=None, ge=0, description="Optional override; auto-generated from historical pattern if omitted.")
    load_type: str | None = None
    machine_status: str | None = None


class SimulatedReadingResponse(BaseModel):
    timestamp: str
    usage_kwh: float
    load_type: str | None = None
    machine_status: str | None = None
    is_simulated: bool = True
    note: str
