"""Data Management API routes."""

from fastapi import APIRouter, File, Query, UploadFile

from backend.app.schemas.data_schema import SelectDatasetRequest
from backend.app.services import data_service

router = APIRouter(prefix="/api/data", tags=["Data Management"])


@router.post("/upload")
async def upload_dataset(file: UploadFile = File(...)):
    return await data_service.upload_csv_dataset(file)


@router.get("/datasets")
def list_datasets():
    return {"datasets": data_service.list_datasets()}


@router.post("/select")
def select_dataset(payload: SelectDatasetRequest):
    dataset = data_service.select_active_dataset(payload.filename)
    return {"status": "success", "active_dataset": dataset}


@router.get("/preview")
def preview_dataset(
    filename: str | None = Query(default=None),
    limit: int = Query(default=15, ge=1, le=50),
):
    return data_service.get_dataset_preview(filename=filename, limit=limit)


@router.get("/stats")
def dataset_stats(filename: str | None = Query(default=None)):
    return data_service.get_dataset_stats(filename=filename)


@router.get("/active")
def active_dataset():
    return {"active_dataset": data_service.get_active_dataset_record()}
