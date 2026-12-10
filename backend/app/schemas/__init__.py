from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class SensorRow(BaseModel):
    timestamp: datetime

    inlet: float = Field(
        ...,
        description="Server inlet temperature in °C"
    )

    outlet: float = Field(
        ...,
        description="Server outlet temperature in °C"
    )

    power: float = Field(
        ...,
        ge=0,
        description="Power consumption; same unit and scale as training data"
    )


class PredictionRequest(BaseModel):
    history: List[SensorRow] = Field(
        ...,
        min_length=14,
        max_length=14
    )


class SimulationRequest(BaseModel):
    count: int = Field(default=12, ge=12, le=120)
    base_inlet: float = 25.0
    trend: float = 0.04