"""Pydantic schemas for Data Management API."""

from typing import Any
from pydantic import BaseModel


class DatasetInfo(BaseModel):
    filename: str
    stored_path: str
    processed_path: str | None = None
    row_count: int
    interval_minutes: float | None = None
    is_active: bool = False
    uploaded_at: str | None = None


class DatasetUploadResponse(BaseModel):
    status: str
    message: str
    dataset: DatasetInfo
    diagnostics: dict[str, Any]


class DatasetPreviewResponse(BaseModel):
    filename: str
    rows: list[dict[str, Any]]
    total_rows: int
    preview_count: int


class SelectDatasetRequest(BaseModel):
    filename: str
