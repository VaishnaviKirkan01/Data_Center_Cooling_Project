
import json
import joblib
import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DegradeGuard | ML Degradation Monitor",
    page_icon="🛡️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "degradation_prediction_rf.joblib"
FEATURE_PATH = BASE_DIR / "models" / "degradation_feature_columns.json"
DATA_PATH = BASE_DIR / "data" / "processed" / "simulated_monitoring_dataset.csv"
IMPORTANCE_PATH = BASE_DIR / "data" / "processed" / "degradation_feature_importance.csv"

# --------------------------------------------------
# 2. LOAD MODEL AND DATA
# --------------------------------------------------

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

@st.cache_data
def load_importance():
    return pd.read_csv(IMPORTANCE_PATH)

model = load_model()

with open(FEATURE_PATH, "r") as file:
    feature_columns = json.load(file)

data = load_data()
importance = load_importance()

# --------------------------------------------------
# 3. TITLE
# --------------------------------------------------

st.title("🛡️ DegradeGuard")

st.caption(
    "ML model degradation prediction and monitoring workspace using a Random Forest risk classifier"
)

st.info(
    "Demonstration mode: predictions use a controlled simulated monitoring "
    "dataset. They are not live production monitoring results."
)

# --------------------------------------------------
# 4. SIDEBAR
# --------------------------------------------------

st.sidebar.header("Monitoring Controls")

scenario_options = ["All"] + sorted(
    data["scenario_type"].dropna().unique().tolist()
)

selected_scenario = st.sidebar.selectbox(
    "Select monitoring scenario",
    scenario_options
)

if selected_scenario == "All":
    filtered_data = data.copy()
else:
    filtered_data = data[
        data["scenario_type"] == selected_scenario
    ].copy()

# --------------------------------------------------
# 5. MODEL PERFORMANCE
# --------------------------------------------------

st.header("Model Performance")

col1, col2, col3 = st.columns(3)

col1.metric("Model", "Random Forest")
col2.metric("Test F1 Score", "0.8780")
col3.metric("Test PR-AUC", "0.9560")

# --------------------------------------------------
# 6. RISK PREDICTION
# --------------------------------------------------

st.header("Degradation Risk Prediction")

st.write(
    "Select a monitoring record to inspect its predicted degradation risk."
)

record_index = st.selectbox(
    "Select monitoring record",
    filtered_data.index.tolist()
)

selected_record = filtered_data.loc[[record_index]]

input_data = selected_record[feature_columns]

probability = model.predict_proba(input_data)[0][1]
prediction = model.predict(input_data)[0]

col1, col2 = st.columns(2)

col1.metric(
    "Degradation Risk Probability",
    f"{probability:.2%}"
)

if probability >= 0.70:
    risk_status = "High Risk"
elif probability >= 0.40:
    risk_status = "Medium Risk"
else:
    risk_status = "Low Risk"

col2.metric("Risk Status", risk_status)

st.progress(float(probability))

st.caption(
    "Demonstration thresholds: Low < 40%, Medium 40–70%, High ≥ 70%. "
    "These thresholds are illustrative, not production-calibrated."
)


# --------------------------------------------------
# CUSTOM MONITORING INPUTS
# --------------------------------------------------

st.header("🧪 Custom Degradation Risk Prediction")

st.write(
    "Enter monitoring indicators to estimate degradation risk "
    "using the trained Random Forest model."
)

st.caption(
    "Input ranges are based on the simulated training dataset. "
    "This is a demonstration prediction, not a live production alert."
)

with st.form("custom_risk_prediction"):

    st.subheader("Monitoring Window")

    window_number = st.number_input(
        "Window Number",
        min_value=0,
        max_value=20,
        value=10,
        step=1
    )

    prediction_count = st.number_input(
        "Prediction Count",
        min_value=150,
        max_value=1000,
        value=574,
        step=1
    )

    model_age_days = st.number_input(
        "Model Age (Days)",
        min_value=0,
        max_value=140,
        value=70,
        step=1
    )

    st.subheader("Performance Indicators")

    f1_change = st.number_input(
        "F1 Score Change",
        min_value=-0.1889,
        max_value=0.0767,
        value=-0.0037,
        step=0.001,
        format="%.4f"
    )

    missing_rate = st.number_input(
        "Missing Rate",
        min_value=0.0,
        max_value=0.0376,
        value=0.0087,
        step=0.001,
        format="%.4f"
    )

    st.subheader("Data Drift Indicators")

    avg_psi = st.number_input(
        "Average PSI",
        min_value=0.0,
        max_value=0.3254,
        value=0.0751,
        step=0.001,
        format="%.4f"
    )

    max_psi = st.number_input(
        "Maximum PSI",
        min_value=0.0,
        max_value=0.6574,
        value=0.1936,
        step=0.001,
        format="%.4f"
    )

    st.subheader("Prediction Distribution")

    prediction_mean = st.number_input(
        "Prediction Mean",
        min_value=0.2150,
        max_value=0.6214,
        value=0.3721,
        step=0.001,
        format="%.4f"
    )

    prediction_std = st.number_input(
        "Prediction Standard Deviation",
        min_value=0.1092,
        max_value=0.3375,
        value=0.2408,
        step=0.001,
        format="%.4f"
    )

    low_confidence_rate = st.number_input(
        "Low Confidence Rate",
        min_value=0.0047,
        max_value=0.3640,
        value=0.1365,
        step=0.001,
        format="%.4f"
    )

    predict_button = st.form_submit_button(
        "Predict Degradation Risk",
        use_container_width=True
    )

if predict_button:

    custom_input = pd.DataFrame(
        [[
            window_number,
            f1_change,
            prediction_count,
            missing_rate,
            avg_psi,
            max_psi,
            prediction_mean,
            prediction_std,
            low_confidence_rate,
            model_age_days
        ]],
        columns=feature_columns
    )

    custom_probability = model.predict_proba(
        custom_input
    )[0][1]

    st.subheader("Custom Prediction Result")

    result_col1, result_col2 = st.columns(2)

    result_col1.metric(
        "Degradation Risk Probability",
        f"{custom_probability:.2%}"
    )

    if custom_probability >= 0.70:
        custom_status = "High Risk"
        st.error("High degradation risk predicted.")

    elif custom_probability >= 0.40:
        custom_status = "Medium Risk"
        st.warning("Medium degradation risk predicted.")

    else:
        custom_status = "Low Risk"
        st.success("Low degradation risk predicted.")

    result_col2.metric(
        "Risk Status",
        custom_status
    )

    st.progress(float(custom_probability))

    st.caption(
        "Risk thresholds are illustrative and have not been "
        "calibrated for production use."
    )


    # ----------------------------------------------
    # RISK EXPLANATION
    # ----------------------------------------------

    st.subheader("Why does the model predict this risk?")

    explanation = importance.copy()
    explanation.columns = explanation.columns.str.strip().str.lower()

    explanation = explanation.sort_values(
        "importance",
        ascending=False
    )

    st.write("Top three globally important monitoring indicators:")

    top_features = explanation.head(3)

    for _, row in top_features.iterrows():
        st.write(
            f"**{row['feature']}** — "
            f"Importance: {row['importance']:.2%}"
        )

    st.info(
        "These are overall model feature-importance scores. "
        "They do not identify the exact reason for this individual prediction."
    )

    # ----------------------------------------------
    # RECOMMENDED ACTIONS
    # ----------------------------------------------

    st.subheader("Recommended Monitoring Actions")

    if custom_probability >= 0.70:

        st.error("High Risk: Investigate the model and data pipeline.")

        st.write("""
        - Review features with unusually high PSI.
        - Investigate missing values and data-quality problems.
        - Check prediction confidence and distribution changes.
        - Verify recent model, data, or pipeline changes.
        - Evaluate model performance when actual labels become available.
        """)

    elif custom_probability >= 0.40:

        st.warning("Medium Risk: Increase monitoring frequency.")

        st.write("""
        - Review drift indicators.
        - Monitor low-confidence predictions.
        - Compare current metrics with the reference period.
        - Check incoming data quality.
        """)

    else:

        st.success("Low Risk: Continue routine monitoring.")

        st.write("""
        - Continue regular monitoring.
        - Track PSI and missing-value rates.
        - Reassess performance when new labels become available.
        """)

    # ----------------------------------------------
    # DOWNLOAD PREDICTION REPORT
    # ----------------------------------------------

    report = custom_input.copy()

    report["degradation_probability"] = custom_probability
    report["risk_status"] = custom_status

    csv_report = report.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Prediction Report (CSV)",
        data=csv_report,
        file_name="degradation_risk_prediction.csv",
        mime="text/csv"
    )


    with st.expander("View submitted monitoring values"):
        st.dataframe(custom_input, use_container_width=True)


# --------------------------------------------------
# 7. MONITORING FEATURES
# --------------------------------------------------

st.header("Monitoring Indicators")

indicators = [
    ("Prediction Count", "prediction_count"),
    ("Missing Rate", "missing_rate"),
    ("Average PSI", "avg_psi"),
    ("Maximum PSI", "max_psi"),
    ("Low Confidence Rate", "low_confidence_rate"),
    ("Model Age (Days)", "model_age_days")
]

cols = st.columns(3)

for i, (label, column) in enumerate(indicators):
    value = selected_record.iloc[0][column]

    if "rate" in column:
        display_value = f"{value:.2%}"
    else:
        display_value = f"{value:.4f}" if isinstance(value, float) else str(value)

    cols[i % 3].metric(label, display_value)

# --------------------------------------------------
# 8. MONITORING TRENDS
# --------------------------------------------------

st.header("Monitoring Trends")

trend_data = (
    filtered_data.groupby("window_number", as_index=False)
    .agg(
        avg_psi=("avg_psi", "mean"),
        missing_rate=("missing_rate", "mean"),
        low_confidence_rate=("low_confidence_rate", "mean"),
        f1_change=("f1_change", "mean")
    )
)

fig = px.line(
    trend_data,
    x="window_number",
    y=["avg_psi", "missing_rate", "low_confidence_rate"],
    title="Monitoring Indicators Across Windows",
    labels={
        "window_number": "Monitoring Window",
        "value": "Indicator Value",
        "variable": "Indicator"
    }
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# 9. FEATURE IMPORTANCE
# --------------------------------------------------

st.header("Feature Importance")

# Normalize CSV column names
importance.columns = importance.columns.str.strip().str.lower()

fig_importance = px.bar(
    importance.sort_values("importance", ascending=True),
    x="importance",
    y="feature",
    orientation="h",
    title="Random Forest Feature Importance",
    labels={
        "importance": "Importance Score",
        "feature": "Feature"
    }
)

st.plotly_chart(fig_importance, use_container_width=True)

# --------------------------------------------------
# 10. DATA TABLE
# --------------------------------------------------

st.header("Monitoring Records")

st.dataframe(
    filtered_data.head(100),
    use_container_width=True
)

st.success("Monitoring dashboard loaded successfully.")


# --------------------------------------------------
# 11. MONITORING ALERT HISTORY
# --------------------------------------------------

st.header("🚨 Monitoring Alert History")

st.caption(
    "Alert history generated by applying the trained model "
    "to the available simulated monitoring records."
)

# Prepare model inputs for all filtered records
alert_inputs = filtered_data[feature_columns]

# Predict degradation probabilities
alert_probabilities = model.predict_proba(alert_inputs)[:, 1]

# Create alert history
alert_history = filtered_data[
    ["scenario_id", "scenario_type", "window_number"]
].copy()

alert_history["degradation_probability"] = alert_probabilities

def assign_risk(probability):
    if probability >= 0.70:
        return "High Risk"
    elif probability >= 0.40:
        return "Medium Risk"
    return "Low Risk"

alert_history["risk_status"] = (
    alert_history["degradation_probability"].apply(assign_risk)
)

# Summary counts
risk_counts = alert_history["risk_status"].value_counts()

high_count = int(risk_counts.get("High Risk", 0))
medium_count = int(risk_counts.get("Medium Risk", 0))
low_count = int(risk_counts.get("Low Risk", 0))

total_count = len(alert_history)

# Display summary
alert_col1, alert_col2, alert_col3, alert_col4 = st.columns(4)

alert_col1.metric("Total Records", total_count)
alert_col2.metric("High Risk", high_count)
alert_col3.metric("Medium Risk", medium_count)
alert_col4.metric("Low Risk", low_count)

# Display alert table
st.subheader("Detailed Alert Records")

st.dataframe(
    alert_history.sort_values(
        "degradation_probability",
        ascending=False
    ),
    use_container_width=True
)

# Download alert history
alert_csv = alert_history.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Alert History (CSV)",
    data=alert_csv,
    file_name="monitoring_alert_history.csv",
    mime="text/csv"
)
