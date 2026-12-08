"""Pydantic schemas for AI Forecasting API."""

from pydantic import BaseModel, Field


class ForecastTrainRequest(BaseModel):
    granularity: str = Field(default="hourly", pattern="^(hourly|daily)$")


class ForecastPredictRequest(BaseModel):
    granularity: str = Field(default="hourly", pattern="^(hourly|daily)$")
    horizon: int | None = Field(default=None, ge=1, le=168)


class ForecastMetrics(BaseModel):
    mae: float
    rmse: float
    mape: float | None = None
    mape_note: str | None = None
    test_samples: int


class ForecastPoint(BaseModel):
    timestamp: str
    predicted_kwh: float


class EvaluationPoint(BaseModel):
    timestamp: str
    actual_kwh: float
    predicted_kwh: float
