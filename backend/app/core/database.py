
"""SQLite + SQLAlchemy database support for PS-12."""

import os

# Use SQLAlchemy's pure-Python runtime if Windows blocks its optional C extensions.
os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT_RUNTIME", "1")

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from backend.app.config import settings


DEFAULT_SETTINGS = {
    "tariffs": {
        "off_peak_rate": 5.0,
        "normal_rate": 8.0,
        "peak_rate": 12.0,
        "currency": "INR",
        "periods": [
            {"period": "off_peak", "start_time": "00:00", "end_time": "06:00", "rate_per_kwh": 5.0},
            {"period": "normal", "start_time": "06:00", "end_time": "18:00", "rate_per_kwh": 8.0},
            {"period": "peak", "start_time": "18:00", "end_time": "22:00", "rate_per_kwh": 12.0},
            {"period": "off_peak", "start_time": "22:00", "end_time": "23:59", "rate_per_kwh": 5.0},
        ],
    },
    "emission_factor_kg_per_kwh": float(settings.DEFAULT_EMISSION_FACTOR),
    "forecast_horizon_hours": 24,
    "forecast_horizon_days": 7,
    "anomaly_sensitivity": 0.05,
    "data_refresh_interval_seconds": 30,
    "optimisation_constraints": {
        "max_shiftable_pct": 25.0,
        "min_hourly_load_kwh": 10.0,
        "max_hourly_load_kwh": 5000.0,
        "allowed_target_periods": ["off_peak", "normal"],
        "shift_from_periods": ["peak"],
    },
}


class Base(DeclarativeBase):
    pass


_active_database_url = settings.DATABASE_URL


def _create_engine(db_url: str | None = None):
    url = db_url or _active_database_url
    connect_args = (
        {"check_same_thread": False, "timeout": 30}
        if url.startswith("sqlite")
        else {}
    )

    eng = create_engine(url, connect_args=connect_args, future=True)

    if url.startswith("sqlite"):
        @event.listens_for(eng, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA busy_timeout=30000")
            cursor.close()

    return eng


engine = _create_engine()

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def _sqlite_path_from_url(url: str) -> Path:
    if not url.startswith("sqlite:///"):
        raise RuntimeError(
            "PS-12 direct database services currently require a SQLite DATABASE_URL."
        )

    raw_path = url[len("sqlite:///"):]

    if raw_path == ":memory:":
        return Path(":memory:")

    return Path(raw_path)


def configure_database(db_url: str) -> None:
    """Reconfigure ORM and direct SQLite database connections."""
    global engine, SessionLocal, _active_database_url

    old_engine = engine
    _active_database_url = db_url
    engine = _create_engine(db_url)

    SessionLocal = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    old_engine.dispose()


@contextmanager
def get_db_connection():
    """Provide a SQLite connection with automatic commit and rollback."""
    db_path = _sqlite_path_from_url(_active_database_url)

    if str(db_path) != ":memory:":
        db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(
        str(db_path),
        timeout=30,
        check_same_thread=False,
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=30000")

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_db() -> Iterator[Session]:
    """FastAPI dependency yielding a SQLAlchemy session."""
    db = SessionLocal()

    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


@contextmanager
def db_session() -> Iterator[Session]:
    """Context manager for database operations."""
    db = SessionLocal()

    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db(db_path: str | Path | None = None) -> None:
    """Create ORM and service tables without deleting existing data."""

    if db_path is not None:
        path = Path(db_path).resolve()
        configure_database(f"sqlite:///{path.as_posix()}")

    import backend.app.core.models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    with get_db_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS uploaded_datasets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL UNIQUE,
                stored_path TEXT NOT NULL,
                processed_path TEXT,
                row_count INTEGER NOT NULL DEFAULT 0,
                interval_minutes REAL,
                columns_json TEXT NOT NULL DEFAULT '[]',
                is_active INTEGER NOT NULL DEFAULT 0,
                uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value_json TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS simulated_readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                usage_kwh REAL NOT NULL,
                load_type TEXT,
                machine_status TEXT,
                is_simulated INTEGER NOT NULL DEFAULT 1
            );
            """
        )
