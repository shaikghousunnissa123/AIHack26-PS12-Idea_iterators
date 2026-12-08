"""Settings & Configuration API routes."""

from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.settings_schema import AppSettingsPayload
from backend.app.services import settings_service

router = APIRouter(prefix="/api/settings", tags=["Settings"])


@router.get("")
def get_app_settings():
    return settings_service.get_settings()


@router.put("")
def update_app_settings(payload: AppSettingsPayload):
    try:
        updated = settings_service.update_settings(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return {"status": "success", "settings": updated}
