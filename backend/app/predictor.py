import os
from pathlib import Path
import numpy as np
import joblib

class CoolingPredictor:
    def __init__(self):
        self.model = None
        self.scaler_x = None
        self.scaler_y = None
        self.error = None
        self.mode = "model"
        model_dir = Path(os.getenv("MODEL_DIR", "./model"))
        try:
            model_path = model_dir / "cooling_ann.keras"
            sx_path = model_dir / "scaler_X.pkl"
            sy_path = model_dir / "scaler_y.pkl"
            missing = [str(p) for p in (model_path, sx_path, sy_path) if not p.exists()]
            if missing:
                self.error = "Missing trained artifacts: " + ", ".join(missing)
                return
            # TensorFlow is imported only when model artifacts are available.
            import tensorflow as tf
            self.model = tf.keras.models.load_model(model_path, compile=False)
            self.scaler_x = joblib.load(sx_path)
            self.scaler_y = joblib.load(sy_path)
        except Exception as exc:
            self.error = f"Could not load trained model artifacts: {exc}"

    @property
    def ready(self):
        return self.model is not None and self.scaler_x is not None and self.scaler_y is not None

    def predict(self, rows):
        if not self.ready:
            raise RuntimeError(self.error or "ANN model is not loaded.")
        rows = sorted(rows, key=lambda r: r.timestamp)
        if len(rows) != 14:
            raise ValueError("Exactly 14 raw sensor rows are required: 2 rolling-average warm-up rows plus 12 model time steps.")
        feature_rows = []
        inlets = [float(r.inlet) for r in rows]
        powers = [float(r.power) for r in rows]
        for i, r in enumerate(rows):
            temp_difference = float(r.outlet) - float(r.inlet)
            inlet_avg = float(np.mean(inlets[max(0, i-2):i+1]))
            power_avg = float(np.mean(powers[max(0, i-2):i+1]))
            hour = r.timestamp.hour
            hour_sin = np.sin(2 * np.pi * hour / 24)
            hour_cos = np.cos(2 * np.pi * hour / 24)
            feature_rows.append([
                float(r.inlet), float(r.outlet), float(r.power),
                temp_difference, inlet_avg, power_avg,
                float(hour_sin), float(hour_cos)
            ])
        # The notebook creates rolling(3) features before slicing 12-step model windows.
        # Two leading raw rows warm up rolling averages; only the final 12 feature rows enter ANN.
        flat = np.asarray(feature_rows[-12:], dtype=np.float32).reshape(1, 96)
        scaled = self.scaler_x.transform(flat)
        pred_scaled = self.model.predict(scaled, verbose=0)
        prediction = self.scaler_y.inverse_transform(np.asarray(pred_scaled).reshape(-1, 1))[0, 0]
        return float(prediction)
