from datetime import datetime, timedelta
import os, math, random
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc
from .schemas import PredictionRequest, SimulationRequest
from .database import init_db, SessionLocal, Reading, Prediction, Alert
from .database.core import SensorAnomaly
from .services.anomaly import scan_sensor_anomalies
from .predictor import CoolingPredictor
from .services import risk_for
from .services.core import get_thresholds, update_thresholds
from pydantic import BaseModel, Field
app = FastAPI(
    title="Data Center Cooling ANN API",
    version="1.0.0",
    description="30-minute server inlet temperature forecasting using the supplied trained ANN."
)
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware, allow_origins=[x.strip() for x in origins],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)
predictor = CoolingPredictor()

class RiskThresholdRequest(BaseModel):
    warning: float = Field(gt=0, lt=100)
    high: float = Field(gt=0, lt=100)
    critical: float = Field(gt=0, lt=100)

@app.on_event("startup")
def startup():
    init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def row_dict(r):
    return {"id": r.id, "timestamp": r.timestamp.isoformat(), "inlet": r.inlet,
            "outlet": r.outlet, "power": r.power, "source": r.source}

@app.get("/")
def root():
    return {"name": "Data Center Cooling ANN API", "docs": "/docs", "model_ready": predictor.ready}

@app.get("/api/health")
def health():
    return {"status": "ok", "model_ready": predictor.ready,
            "model_mode": "trained_ann" if predictor.ready else "not_loaded",
            "model_message": None if predictor.ready else predictor.error,
            "forecast_horizon_minutes": 30, "lookback_steps": 12, "raw_rows_required": 14, "feature_count": 8}

@app.post("/api/predict")
def predict(payload: PredictionRequest, db: Session = Depends(get_db)):
    rows = sorted(payload.history, key=lambda r: r.timestamp)
    if any(r.inlet <= 0 or r.outlet <= 0 or r.power < 0 for r in rows):
        raise HTTPException(422, "Temperatures must be positive and power cannot be negative.")
    if not predictor.ready:
        raise HTTPException(503, detail={"message": "Trained ANN artifacts are not loaded. Copy cooling_ann.keras, scaler_X.pkl and scaler_y.pkl into backend/model.", "reason": predictor.error})
    try:
        value = predictor.predict(rows)
    except Exception as exc:
        raise HTTPException(422, str(exc))
    current = float(rows[-1].inlet)
    risk = risk_for(value)
    for r in rows:
        db.add(Reading(timestamp=r.timestamp, inlet=r.inlet, outlet=r.outlet, power=r.power, source="api"))
    record = Prediction(current_temp=current, predicted_30m=value, risk=risk, model_mode="trained_ann")
    db.add(record)
    if risk != "NORMAL":
        db.add(Alert(severity=risk, message=f"Predicted inlet temperature in 30 minutes: {value:.2f} °C", temperature=value))
    db.commit()
    return {"current_temperature": current, "predicted_30m": round(value, 3),
            "predicted_60m": None, "risk": risk, "model_mode": "trained_ann",
            "forecast_timestamp": (rows[-1].timestamp + timedelta(minutes=30)).isoformat(),
            "model_note": "The supplied notebook trains a single 30-minute output. No 60-minute ANN output is available."}

@app.post("/api/simulate")
def simulate(payload: SimulationRequest, db: Session = Depends(get_db)):
    # Explicitly labelled test data. It is not a measurement from a real data center.
    now = datetime.now().replace(second=0, microsecond=0)
    rows = []
    for i in range(payload.count):
        t = now - timedelta(minutes=5 * (payload.count - 1 - i))
        inlet = payload.base_inlet + payload.trend * i + random.uniform(-0.18, 0.18)
        outlet = inlet + 4.2 + random.uniform(-0.25, 0.25)
        power = 10.5 + 0.12 * i + random.uniform(-0.3, 0.3)
        rows.append({"timestamp": t.isoformat(), "inlet": round(inlet, 3),
                     "outlet": round(outlet, 3), "power": round(max(0, power), 3)})
        db.add(Reading(timestamp=t, inlet=inlet, outlet=outlet, power=power, source="simulated"))
    db.commit()
    return {"source": "SIMULATED", "history": rows,
            "notice": "Synthetic sensor values for interface testing only; not real facility telemetry."}

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    latest = db.query(Reading).order_by(desc(Reading.timestamp)).first()
    last_prediction = db.query(Prediction).order_by(desc(Prediction.created_at)).first()
    recent_alerts = db.query(Alert).order_by(desc(Alert.created_at)).limit(5).all()
    return {
        "model_ready": predictor.ready,
        "current_temperature": latest.inlet if latest else None,
        "latest_prediction": last_prediction.predicted_30m if last_prediction else None,
        "latest_risk": last_prediction.risk if last_prediction else "NO DATA",
        "latest_source": latest.source if latest else None,
        "readings_count": db.query(Reading).count(),
        "predictions_count": db.query(Prediction).count(),
        "alerts_count": db.query(Alert).count(),
        "alerts": [{"id": a.id, "severity": a.severity, "message": a.message,
                    "temperature": a.temperature, "created_at": a.created_at.isoformat(),
                    "acknowledged": bool(a.acknowledged)} for a in recent_alerts]
    }

@app.get("/api/history")
def history(limit: int = 100, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 500))
    rows = db.query(Reading).order_by(desc(Reading.timestamp)).limit(limit).all()
    return [row_dict(r) for r in reversed(rows)]

@app.get("/api/alerts")
def alerts(limit: int = 100, db: Session = Depends(get_db)):
    rows = db.query(Alert).order_by(desc(Alert.created_at)).limit(max(1, min(limit, 500))).all()
    return [{"id": a.id, "severity": a.severity, "message": a.message,
             "temperature": a.temperature, "created_at": a.created_at.isoformat(),
             "acknowledged": bool(a.acknowledged)} for a in rows]

@app.get("/api/metrics")
def metrics():
    return {"model_type": "Artificial Neural Network (ANN)",
            "framework": "TensorFlow / Keras", "problem_type": "Single-output regression",
            "forecast_horizon": "30 minutes", "lookback": "12 × 5-minute steps",
            "input_features": 8, "flattened_input": 96,
            "mae_c": 0.9499616026878357, "rmse_c": 1.1758576428509173,
            "r2": 0.6456370949745178,
            "source": "Values reported by the uploaded training notebook; not recomputed by this API.",
            "model_ready": predictor.ready}

@app.post("/api/alerts/{alert_id}/acknowledge")
def acknowledge(alert_id: int, db: Session = Depends(get_db)):
    alert = db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(404, "Alert not found")
    alert.acknowledged = 1
    db.commit()
    return {"success": True, "id": alert_id}

@app.get("/api/risk-settings")
def read_risk_settings():
    return get_thresholds()


@app.put("/api/risk-settings")
def save_risk_settings(payload: RiskThresholdRequest):
    try:
        thresholds = update_thresholds(
            warning=payload.warning,
            high=payload.high,
            critical=payload.critical,
        )
        return {
            "success": True,
            "message": "Risk thresholds updated successfully.",
            "thresholds": thresholds,
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


# --------------------------------------------------
# SENSOR HEALTH AND ANOMALY MONITORING
# --------------------------------------------------

@app.get("/api/sensor-health")
def sensor_health(db: Session = Depends(get_db)):
    latest = (
        db.query(Reading)
        .order_by(desc(Reading.timestamp))
        .first()
    )

    if latest is None:
        return {
            "overall_status": "NO DATA",
            "message": "No sensor readings are available.",
            "monitoring_method": "Rule-based",
            "age_minutes": None,
            "source": None,
            "sensors": [
                {"sensor": "INLET", "status": "NO DATA", "value": None, "unit": "°C"},
                {"sensor": "OUTLET", "status": "NO DATA", "value": None, "unit": "°C"},
                {"sensor": "POWER", "status": "NO DATA", "value": None, "unit": ""}
            ]
        }

    age_minutes = max(
        0,
        (datetime.now().timestamp() - latest.timestamp.timestamp()) / 60
    )

    is_stale = age_minutes > 15

    sensor_values = [
        ("INLET", latest.inlet, "°C"),
        ("OUTLET", latest.outlet, "°C"),
        ("POWER", latest.power, "")
    ]

    sensors = []

    for name, value, unit in sensor_values:
        invalid = (
            value is None
            or (name in ("INLET", "OUTLET") and value <= 0)
            or (name == "POWER" and value < 0)
        )

        if invalid:
            status = "INVALID"
        elif is_stale:
            status = "STALE"
        else:
            status = "HEALTHY"

        sensors.append({
            "sensor": name,
            "status": status,
            "value": value,
            "unit": unit
        })

    if any(s["status"] == "INVALID" for s in sensors):
        overall_status = "INVALID"
        message = "One or more sensor measurements are invalid."
    elif is_stale:
        overall_status = "STALE"
        message = "The latest sensor reading is older than 15 minutes."
    else:
        overall_status = "HEALTHY"
        message = "All available sensor readings are valid and recent."

    return {
        "overall_status": overall_status,
        "message": message,
        "monitoring_method": "Rule-based",
        "age_minutes": round(age_minutes, 2),
        "source": latest.source,
        "sensors": sensors
    }


@app.get("/api/anomalies")
def get_anomalies(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    rows = (
        db.query(SensorAnomaly)
        .order_by(desc(SensorAnomaly.detected_at))
        .limit(max(1, min(limit, 500)))
        .all()
    )

    return [
        {
            "id": a.id,
            "detected_at": a.detected_at.isoformat(),
            "reading_timestamp": (
                a.reading_timestamp.isoformat()
                if a.reading_timestamp else None
            ),
            "sensor": a.sensor,
            "type": a.anomaly_type,
            "severity": a.severity,
            "message": a.message,
            "value": a.value,
            "acknowledged": bool(a.acknowledged)
        }
        for a in rows
    ]


@app.post("/api/anomalies/scan")
def run_anomaly_scan(db: Session = Depends(get_db)):
    try:
        detected = scan_sensor_anomalies(db)

        return {
            "success": True,
            "new_anomalies_count": len(detected),
            "message": "Sensor anomaly scan completed."
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Anomaly scan failed: {str(exc)}"
        )


@app.post("/api/anomalies/{anomaly_id}/acknowledge")
def acknowledge_anomaly(
    anomaly_id: int,
    db: Session = Depends(get_db)
):
    anomaly = db.get(SensorAnomaly, anomaly_id)

    if anomaly is None:
        raise HTTPException(
            status_code=404,
            detail="Sensor anomaly not found."
        )

    anomaly.acknowledged = True
    db.commit()

    return {
        "success": True,
        "id": anomaly_id,
        "message": "Sensor anomaly acknowledged."
    }
