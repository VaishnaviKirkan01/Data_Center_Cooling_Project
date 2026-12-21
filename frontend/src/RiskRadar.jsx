
import { useState, useEffect } from "react";
import {
  Activity,
  BrainCircuit,
  ShieldAlert,
  Sparkles,
  LoaderCircle,
  AlertTriangle,
  CheckCircle2
} from "lucide-react";

const initialValues = {
  window_number: "10",
  f1_change: "-0.04",
  prediction_count: "500",
  missing_rate: "0.02",
  avg_psi: "0.12",
  max_psi: "0.20",
  prediction_mean: "0.35",
  prediction_std: "0.18",
  low_confidence_rate: "0.25",
  model_age_days: "30"
};

const fields = [
  ["window_number", "Window Number"],
  ["f1_change", "F1 Change"],
  ["prediction_count", "Prediction Count"],
  ["missing_rate", "Missing Rate"],
  ["avg_psi", "Average PSI"],
  ["max_psi", "Maximum PSI"],
  ["prediction_mean", "Prediction Mean"],
  ["prediction_std", "Prediction Std"],
  ["low_confidence_rate", "Low Confidence Rate"],
  ["model_age_days", "Model Age (Days)"]
];

export default function RiskRadar() {
  const [values, setValues] = useState(initialValues);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [history, setHistory] = useState([]);

  // Load saved predictions from SQLite
  useEffect(() => {
    async function loadHistory() {
      try {
        const response = await fetch(
          "http://127.0.0.1:8000/api/degradation/history"
        );

        if (!response.ok) {
          throw new Error("Failed to load prediction history");
        }

        const data = await response.json();
        setHistory(data.history);
      } catch (error) {
        console.error("History loading error:", error);
      }
    }

    loadHistory();
  }, []);

  // Update input fields
  function updateValue(key, value) {
    setValues(previous => ({
      ...previous,
      [key]: value
    }));

    setResult(null);
    setError("");
  }

  // Predict degradation risk
  async function predictRisk() {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const inputData = {};

      for (const [key, value] of Object.entries(values)) {
        if (value.trim() === "") {
          throw new Error(`Please enter a value for ${key}`);
        }

        const number = Number(value);

        if (!Number.isFinite(number)) {
          throw new Error(`Invalid value for ${key}`);
        }

        inputData[key] = number;
      }

      const response = await fetch(
        "http://127.0.0.1:8000/api/degradation/predict",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify(inputData)
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Prediction request failed"
        );
      }

      setResult(data);

      // Refresh history from SQLite
      try {
        const historyResponse = await fetch(
          "http://127.0.0.1:8000/api/degradation/history"
        );

        if (historyResponse.ok) {
          const historyData = await historyResponse.json();
          setHistory(historyData.history);
        }
      } catch (historyError) {
        console.error("History refresh error:", historyError);
      }

    } catch (err) {
      setError(
        err.message || "Unable to connect to the backend."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="panel risk-radar-panel">

      <div className="panel-heading">
        <div>
          <div className="eyebrow">PREDICTIVE MONITORING</div>
          <h2>Degradation Risk Radar</h2>
        </div>

        <span className="chart-period">LIVE MODEL API</span>
      </div>

      {/* Prediction inputs and result */}
      <div className="risk-radar-content">

        <div className="risk-inputs">
          <p className="risk-intro">
            Enter monitoring signals to evaluate model degradation
            using the trained Random Forest classifier.
          </p>

          <div className="risk-fields">
            {fields.map(([key, label]) => (
              <label className="risk-field" key={key}>
                <span>{label}</span>

                <input
                  type="number"
                  step="any"
                  value={values[key]}
                  onChange={event =>
                    updateValue(key, event.target.value)
                  }
                />
              </label>
            ))}
          </div>

          <button
            className="risk-predict-button"
            onClick={predictRisk}
            disabled={loading}
          >
            {loading ? (
              <>
                <LoaderCircle size={16} className="risk-spinner" />
                Analyzing signals...
              </>
            ) : (
              <>
                <Activity size={16} />
                Predict Degradation Risk
              </>
            )}
          </button>

          {error && (
            <p className="risk-error">{error}</p>
          )}
        </div>

        {/* Prediction result and gauge */}
        <div className="risk-result-placeholder">

          <div className="risk-orbit">
            <div className="risk-orbit-inner">
              <BrainCircuit size={38} />
              <span>AI</span>
            </div>
          </div>

          {result ? (
            <>
              {/* AI Degradation Alert */}
              <div
                className={`risk-alert ${
                  result.prediction === 1
                    ? "risk-alert-danger"
                    : "risk-alert-safe"
                }`}
                role="status"
              >
                {result.prediction === 1 ? (
                  <AlertTriangle size={22} />
                ) : (
                  <CheckCircle2 size={22} />
                )}

                <div className="risk-alert-content">
                  <strong>
                    {result.prediction === 1
                      ? "DEGRADATION ALERT"
                      : "SYSTEM STATUS: NORMAL"}
                  </strong>

                  <span>
                    {result.prediction === 1
                      ? "The model predicts degradation. Investigate recent performance, data quality and drift signals."
                      : "The model did not predict degradation for these inputs. Continue monitoring model performance."}
                  </span>
                </div>
              </div>

              <h3>{result.status}</h3>

              {/* Probability Gauge */}
              <div
                className="risk-gauge"
                style={{
                  background: `conic-gradient(
                    ${result.prediction === 1
                      ? "#ff647c"
                      : "#38d9f5"}
                    ${result.degradation_probability * 100}%,
                    #26364d 0
                  )`
                }}
              >
                <div className="risk-gauge-inner">
                  <strong>
                    {(result.degradation_probability * 100).toFixed(2)}%
                  </strong>

                  <span>DEGRADATION</span>
                </div>
              </div>

              <p>
                Estimated degradation probability from your trained
                Random Forest model.
              </p>

              <div className="risk-model-note">
                <Sparkles size={15} />
                <span>
                  {result.model} · Class {result.prediction}
                </span>
              </div>
            </>
          ) : (
            <>
              <div className="risk-status">
                <ShieldAlert size={17} />
                <span>Model connected</span>
              </div>

              <h3>Ready for prediction</h3>

              <p>
                Submit your monitoring inputs to receive an actual
                prediction from the trained model.
              </p>

              <div className="risk-model-note">
                <Sparkles size={15} />
                <span>degradation_prediction_rf.joblib</span>
              </div>
            </>
          )}

        </div>
      </div>

      {/* Recent Predictions */}
      <div className="risk-history">

        <div className="panel-heading">
          <div>
            <div className="eyebrow">MODEL ACTIVITY</div>
            <h2>Recent Predictions</h2>
          </div>

          <span className="chart-period">
            {history.length} RECORDS
          </span>
        </div>

        {history.length === 0 ? (
          <p className="history-empty">
            No predictions recorded yet. Run your first model prediction.
          </p>
        ) : (
          <div className="history-list">

            {history.map(item => (
              <div className="history-item" key={item.id}>

                <div className="history-indicator">
                  <Activity size={16} />
                </div>

                <div className="history-details">
                  <strong>
                    {item.prediction === 1
                      ? "Degradation predicted"
                      : "No degradation predicted"}
                  </strong>

                  <span>{item.created_at}</span>
                </div>

                <div className="history-probability">
                  {(item.degradation_probability * 100).toFixed(2)}%
                </div>

              </div>
            ))}

          </div>
        )}

      </div>

    </section>
  );
}
