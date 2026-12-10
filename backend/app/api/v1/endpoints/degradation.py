
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.degradation_service import predict_degradation
from app.services.history_service import (
    initialize_history_table,
    save_prediction,
    get_recent_predictions
)

router = APIRouter()

# Create the SQLite history table
initialize_history_table()


class DegradationInput(BaseModel):
    window_number: int = Field(ge=0)
    f1_change: float
    prediction_count: int = Field(ge=0)
    missing_rate: float = Field(ge=0, le=1)
    avg_psi: float = Field(ge=0)
    max_psi: float = Field(ge=0)
    prediction_mean: float
    prediction_std: float = Field(ge=0)
    low_confidence_rate: float = Field(ge=0, le=1)
    model_age_days: int = Field(ge=0)


@router.post("/predict")
def predict(data: DegradationInput):
    try:
        result = predict_degradation(data.model_dump())

        # Save successful prediction to SQLite
        save_prediction(result)

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/history")
def prediction_history():
    try:
        records = get_recent_predictions(limit=5)

        return {
            "total": len(records),
            "history": records
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
