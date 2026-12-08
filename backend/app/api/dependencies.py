"""Shared FastAPI dependencies."""

from backend.app.services.settings_service import get_settings


def get_current_settings() -> dict:
    return get_settings()
