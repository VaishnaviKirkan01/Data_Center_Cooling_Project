
import os
from datetime import datetime

from sqlalchemy import (
    create_engine,
    Integer,
    Float,
    String,
    DateTime,
    Text,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    sessionmaker,
    Mapped,
    mapped_column,
)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./cooling_ann.db")

connect_args = (
    {"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


class Reading(Base):
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    inlet: Mapped[float] = mapped_column(Float)
    outlet: Mapped[float] = mapped_column(Float)
    power: Mapped[float] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(30), default="api")


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True
    )
    current_temp: Mapped[float] = mapped_column(Float)
    predicted_30m: Mapped[float] = mapped_column(Float)
    risk: Mapped[str] = mapped_column(String(20))
    model_mode: Mapped[str] = mapped_column(String(20))


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
    severity: Mapped[str] = mapped_column(String(20))
    message: Mapped[str] = mapped_column(Text)
    temperature: Mapped[float] = mapped_column(Float)
    acknowledged: Mapped[int] = mapped_column(Integer, default=0)


class SensorAnomaly(Base):
    __tablename__ = "sensor_anomalies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    detected_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True
    )

    reading_timestamp: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    sensor: Mapped[str] = mapped_column(String(50))

    anomaly_type: Mapped[str] = mapped_column(String(50))

    severity: Mapped[str] = mapped_column(String(20))

    message: Mapped[str] = mapped_column(Text)

    value: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    acknowledged: Mapped[int] = mapped_column(
        Integer, default=0
    )


def init_db():
    Base.metadata.create_all(bind=engine)
