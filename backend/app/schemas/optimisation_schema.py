"""Pydantic schemas for Load Optimisation & Savings/CO2 API."""

from pydantic import BaseModel, Field


class OptimisationRequest(BaseModel):
    max_shiftable_pct: float | None = Field(default=None, ge=0, le=80)
    min_hourly_load_kwh: float | None = Field(default=None, ge=0)
    max_hourly_load_kwh: float | None = Field(default=None, gt=0)
    date: str | None = Field(default=None, description="Optional YYYY-MM-DD date to optimise; defaults to latest full day or average hourly profile.")
