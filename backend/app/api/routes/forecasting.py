"""AI Forecasting API routes."""

from fastapi import APIRouter, Query

from backend.app.schemas.forecast_schema import ForecastPredictRequest, ForecastTrainRequest
from backend.app.services import forecast_service

router = APIRouter(prefix="/api/forecasting", tags=["AI Forecasting"])


@router.post("/train")
def train_forecast(payload: ForecastTrainRequest = ForecastTrainRequest()):
    return forecast_service.train_model(granularity=payload.granularity)


@router.post("/predict")
def predict_forecast(payload: ForecastPredictRequest = ForecastPredictRequest()):
    return forecast_service.get_forecast(granularity=payload.granularity, horizon=payload.horizon)


@router.get("/predict")
def predict_forecast_get(
    granularity: str = Query(default="hourly", pattern="^(hourly|daily)$"),
    horizon: int | None = Query(default=None, ge=1, le=168),
):
    return forecast_service.get_forecast(granularity=granularity, horizon=horizon)


@router.get("/status")
def forecast_status(granularity: str = Query(default="hourly", pattern="^(hourly|daily)$")):
    return forecast_service.get_model_status(granularity=granularity)
