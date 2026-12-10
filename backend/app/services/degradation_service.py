
import json
from pathlib import Path

import joblib
import pandas as pd


# Locate the main project directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = PROJECT_ROOT / "models" / "degradation_prediction_rf.joblib"
FEATURE_PATH = PROJECT_ROOT / "models" / "degradation_feature_columns.json"


# Load the trained model and its exact feature order
model = joblib.load(MODEL_PATH)

with open(FEATURE_PATH, "r", encoding="utf-8") as file:
    FEATURE_COLUMNS = json.load(file)


def predict_degradation(input_data: dict) -> dict:
    """Predict degradation using the trained Random Forest model."""

    missing_features = [
        feature for feature in FEATURE_COLUMNS
        if feature not in input_data
    ]

    if missing_features:
        raise ValueError(
            f"Missing required features: {missing_features}"
        )

    # Preserve the exact feature order used during training
    input_df = pd.DataFrame(
        [[float(input_data[feature]) for feature in FEATURE_COLUMNS]],
        columns=FEATURE_COLUMNS
    )

    prediction = int(model.predict(input_df)[0])

    probabilities = model.predict_proba(input_df)[0]
    class_index = list(model.classes_).index(1)

    degradation_probability = float(probabilities[class_index])

    return {
        "prediction": prediction,
        "degradation_probability": round(
            degradation_probability, 4
        ),
        "status": (
            "Degradation predicted"
            if prediction == 1
            else "No degradation predicted"
        ),
        "model": "RandomForestClassifier"
    }
