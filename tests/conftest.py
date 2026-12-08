"""Pytest fixtures isolating DB, raw/processed uploads, and saved models in a temp dir."""

import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.config import settings
from backend.app.core.database import init_db
from backend.app.main import app
from backend.app.services import data_service
from scripts.generate_simulated_data import generate_steel_energy_csv


@pytest.fixture()
def client(tmp_path, monkeypatch):
    raw_dir = tmp_path / "raw"
    proc_dir = tmp_path / "processed"
    models_dir = tmp_path / "saved_models"
    db_path = tmp_path / "test_ps12.db"

    raw_dir.mkdir(parents=True, exist_ok=True)
    proc_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "RAW_DATA_DIR", raw_dir)
    monkeypatch.setattr(settings, "PROCESSED_DATA_DIR", proc_dir)
    monkeypatch.setattr(settings, "SAVED_MODELS_DIR", models_dir)
    monkeypatch.setattr(settings, "DB_PATH", db_path)
    data_service._DF_CACHE.clear()

    init_db(db_path)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def sample_csv_bytes(tmp_path) -> bytes:
    csv_path = generate_steel_energy_csv(tmp_path / "sample_steel.csv", days=30, seed=7)
    return csv_path.read_bytes()
