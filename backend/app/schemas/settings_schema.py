"""Pydantic schemas for Settings & Configuration API."""

from pydantic import BaseModel, Field


class TariffPeriod(BaseModel):
    period: str = Field(pattern="^(off_peak|normal|peak)$")
    start_time: str = Field(pattern=r"^\d{2}:\d{2}$")
    end_time: str = Field(pattern=r"^\d{2}:\d{2}$")
    rate_per_kwh: float = Field(gt=0)


class TariffSettings(BaseModel):
    off_peak_rate: float = Field(gt=0)
    normal_rate: float = Field(gt=0)
    peak_rate: float = Field(gt=0)
    currency: str = "INR"
    periods: list[TariffPeriod]


class OptimisationConstraintsSettings(BaseModel):
    max_shiftable_pct: float = Field(ge=0, le=80)
    min_hourly_load_kwh: float = Field(ge=0)
    max_hourly_load_kwh: float = Field(gt=0)
    allowed_target_periods: list[str]
    shift_from_periods: list[str]


class AppSettingsPayload(BaseModel):
    tariffs: TariffSettings
    emission_factor_kg_per_kwh: float = Field(gt=0, le=5.0)
    forecast_horizon_hours: int = Field(ge=1, le=168)
    forecast_horizon_days: int = Field(ge=1, le=30)
    anomaly_sensitivity: float = Field(gt=0.001, le=0.5)
    data_refresh_interval_seconds: int = Field(ge=5, le=3600)
    optimisation_constraints: OptimisationConstraintsSettings
