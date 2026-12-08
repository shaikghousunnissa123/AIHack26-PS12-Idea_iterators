"""SQLAlchemy ORM models for all 10 PS-12 Energy AI tables."""

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    datasets = relationship("Dataset", back_populates="user", cascade="all, delete-orphan")
    forecast_results = relationship("ForecastResult", back_populates="user", cascade="all, delete-orphan")
    anomaly_results = relationship("AnomalyResult", back_populates="user", cascade="all, delete-orphan")
    optimisation_results = relationship("OptimisationResult", back_populates="user", cascade="all, delete-orphan")
    tariff_setting = relationship("TariffSetting", back_populates="user", uselist=False, cascade="all, delete-orphan")
    emission_setting = relationship("EmissionSetting", back_populates="user", uselist=False, cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")
    activity_logs = relationship("ActivityLog", back_populates="user", cascade="all, delete-orphan")


class Dataset(Base):
    __tablename__ = "datasets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_name: Mapped[str] = mapped_column(String(255), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    processed_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    total_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_columns: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    interval_minutes: Mapped[float | None] = mapped_column(Float, nullable=True)
    columns_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    missing_values_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    duplicate_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    date_start: Mapped[str | None] = mapped_column(String(64), nullable=True)
    date_end: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    upload_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="valid", nullable=False)

    user = relationship("User", back_populates="datasets")
    energy_records = relationship("EnergyRecord", back_populates="dataset", cascade="all, delete-orphan")
    forecast_results = relationship("ForecastResult", back_populates="dataset", cascade="all, delete-orphan")
    anomaly_results = relationship("AnomalyResult", back_populates="dataset", cascade="all, delete-orphan")
    optimisation_results = relationship("OptimisationResult", back_populates="dataset", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_datasets_user_filename", "user_id", "filename"),
    )


class EnergyRecord(Base):
    __tablename__ = "energy_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dataset_id: Mapped[int] = mapped_column(Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    usage_kwh: Mapped[float] = mapped_column(Float, nullable=False)
    lagging_reactive_kvarh: Mapped[float | None] = mapped_column(Float, nullable=True)
    leading_reactive_kvarh: Mapped[float | None] = mapped_column(Float, nullable=True)
    co2_tco2: Mapped[float | None] = mapped_column(Float, nullable=True)
    lagging_power_factor: Mapped[float | None] = mapped_column(Float, nullable=True)
    leading_power_factor: Mapped[float | None] = mapped_column(Float, nullable=True)
    nsm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    week_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    day_of_week: Mapped[str | None] = mapped_column(String(32), nullable=True)
    load_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    dataset = relationship("Dataset", back_populates="energy_records")

    __table_args__ = (
        Index("ix_energy_records_dataset_ts", "dataset_id", "timestamp"),
        Index("ix_energy_records_load_type", "dataset_id", "load_type"),
    )


class ForecastResult(Base):
    __tablename__ = "forecast_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_id: Mapped[int] = mapped_column(Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True)
    forecast_type: Mapped[str] = mapped_column(String(32), nullable=False)
    forecast_timestamp: Mapped[str] = mapped_column(String(64), nullable=False)
    predicted_energy: Mapped[float] = mapped_column(Float, nullable=False)
    actual_energy: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_name: Mapped[str] = mapped_column(String(120), nullable=False)
    mae: Mapped[float | None] = mapped_column(Float, nullable=True)
    rmse: Mapped[float | None] = mapped_column(Float, nullable=True)
    mape: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="forecast_results")
    dataset = relationship("Dataset", back_populates="forecast_results")


class AnomalyResult(Base):
    __tablename__ = "anomaly_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_id: Mapped[int] = mapped_column(Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp: Mapped[str] = mapped_column(String(64), nullable=False)
    actual_energy: Mapped[float] = mapped_column(Float, nullable=False)
    expected_energy: Mapped[float] = mapped_column(Float, nullable=False)
    anomaly_score: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(String(32), nullable=False)
    anomaly_type: Mapped[str] = mapped_column(String(64), default="unusual_spike", nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    is_heuristic_idle: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="anomaly_results")
    dataset = relationship("Dataset", back_populates="anomaly_results")


class OptimisationResult(Base):
    __tablename__ = "optimisation_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_id: Mapped[int] = mapped_column(Integer, ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True)
    original_cost: Mapped[float] = mapped_column(Float, nullable=False)
    optimised_cost: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_savings: Mapped[float] = mapped_column(Float, nullable=False)
    recommended_shift_time: Mapped[str] = mapped_column(String(120), nullable=False)
    recommended_load: Mapped[float] = mapped_column(Float, nullable=False)
    recommendations_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="optimisation_results")
    dataset = relationship("Dataset", back_populates="optimisation_results")


class TariffSetting(Base):
    __tablename__ = "tariff_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    peak_rate: Mapped[float] = mapped_column(Float, default=12.0, nullable=False)
    normal_rate: Mapped[float] = mapped_column(Float, default=8.0, nullable=False)
    off_peak_rate: Mapped[float] = mapped_column(Float, default=5.0, nullable=False)
    peak_start_time: Mapped[str] = mapped_column(String(10), default="18:00", nullable=False)
    peak_end_time: Mapped[str] = mapped_column(String(10), default="22:00", nullable=False)
    periods_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    max_shiftable_pct: Mapped[float] = mapped_column(Float, default=25.0, nullable=False)
    min_hourly_load_kwh: Mapped[float] = mapped_column(Float, default=10.0, nullable=False)
    max_hourly_load_kwh: Mapped[float] = mapped_column(Float, default=5000.0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="tariff_setting")


class EmissionSetting(Base):
    __tablename__ = "emission_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    emission_factor: Mapped[float] = mapped_column(Float, default=0.82, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), default="kg CO2/kWh", nullable=False)
    forecast_horizon_hours: Mapped[int] = mapped_column(Integer, default=24, nullable=False)
    forecast_horizon_days: Mapped[int] = mapped_column(Integer, default=7, nullable=False)
    anomaly_sensitivity: Mapped[float] = mapped_column(Float, default=0.05, nullable=False)
    data_refresh_interval_seconds: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="emission_setting")


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    report_name: Mapped[str] = mapped_column(String(255), nullable=False)
    report_type: Mapped[str] = mapped_column(String(50), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="reports")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="activity_logs")
