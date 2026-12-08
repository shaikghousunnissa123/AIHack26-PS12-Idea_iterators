"""Application configuration loaded from environment variables."""

import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

# Resolve project root: C:\Users\ghous\OneDrive\Desktop\ps12
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"

load_dotenv(BACKEND_DIR / ".env")
load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "PS-12 Energy AI")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    _raw_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    CORS_ORIGINS: list[str] = [o.strip() for o in _raw_origins.split(",") if o.strip()]

    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "25"))
    MAX_UPLOAD_SIZE_BYTES: int = MAX_UPLOAD_SIZE_MB * 1024 * 1024

    DEFAULT_EMISSION_FACTOR: float = float(os.getenv("DEFAULT_EMISSION_FACTOR", "0.82"))

    # Directory paths
    DATA_DIR: Path = PROJECT_ROOT / "data"
    RAW_DATA_DIR: Path = DATA_DIR / "raw"
    PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
    SAMPLE_DATA_DIR: Path = DATA_DIR / "sample"
    TARIFF_CSV_PATH: Path = DATA_DIR / "tariff.csv"

    ML_DIR: Path = PROJECT_ROOT / "ml"
    SAVED_MODELS_DIR: Path = ML_DIR / "saved_models"

    # SQLite database at backend/energy_ai.db
    DB_PATH: Path = BACKEND_DIR / "energy_ai.db"
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH.as_posix()}")

    # Ephemeral fallback in dev if SESSION_SECRET_KEY is not set in .env
    SESSION_SECRET_KEY: str = os.getenv("SESSION_SECRET_KEY") or secrets.token_hex(32)
    COOKIE_NAME: str = "ps12_session"
    CSRF_COOKIE_NAME: str = "ps12_csrf"


settings = Settings()

for _dir in (
    settings.RAW_DATA_DIR,
    settings.PROCESSED_DATA_DIR,
    settings.SAVED_MODELS_DIR,
):
    _dir.mkdir(parents=True, exist_ok=True)
