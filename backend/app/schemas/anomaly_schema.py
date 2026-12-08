"""Pydantic schemas for Anomaly Detection API."""

from pydantic import BaseModel, Field


class AnomalyDetectRequest(BaseModel):
    sensitivity: float | None = Field(default=None, gt=0.001, le=0.5)
    granularity: str = Field(default="hourly", pattern="^(hourly|daily)$")


class AnomalyRecord(BaseModel):
    timestamp: str
    actual_kwh: float
    expected_kwh: float
    difference_kwh: float
    anomaly_score: float
    severity: str
    anomaly_type: str
    explanation: str
    contributing_variables: list[str]
    is_heuristic_idle: bool = False
