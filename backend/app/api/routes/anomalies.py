"""Anomaly Detection API routes."""

from fastapi import APIRouter, Query

from backend.app.schemas.anomaly_schema import AnomalyDetectRequest
from backend.app.services import anomaly_service

router = APIRouter(prefix="/api/anomalies", tags=["Anomaly Detection"])


@router.post("/detect")
def detect_anomalies_post(payload: AnomalyDetectRequest = AnomalyDetectRequest()):
    return anomaly_service.run_anomaly_detection(
        sensitivity=payload.sensitivity,
        granularity=payload.granularity,
    )


@router.get("/detect")
def detect_anomalies_get(
    sensitivity: float | None = Query(default=None, gt=0.001, le=0.5),
    granularity: str = Query(default="hourly", pattern="^(hourly|daily)$"),
):
    return anomaly_service.run_anomaly_detection(
        sensitivity=sensitivity,
        granularity=granularity,
    )
