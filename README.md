
# 🌡️ ThermalWatch – Data Center Cooling Failure Prediction

### AI-Powered Data Center Temperature Forecasting & Cooling Risk Monitoring

ThermalWatch is a Deep Learning-based Data Center Cooling Monitoring and Failure Prediction system designed to forecast server temperature and identify potential cooling risks before they become critical.

The project uses an Artificial Neural Network (ANN) trained on historical data center sensor readings to predict future temperatures 30 minutes ahead. It combines machine learning with a full-stack monitoring dashboard to support proactive cooling management and improve data center reliability.

---

## 🎯 Project Objectives

- Predict future server temperatures using historical sensor readings.
- Identify potential overheating and cooling-related risks.
- Monitor temperature trends through an interactive dashboard.
- Provide early warnings based on temperature thresholds.
- Support proactive data center cooling management.

## 🧠 Machine Learning Model

**Model:** Artificial Neural Network (ANN)

The model is trained using real-world data center sensor datasets from the Marconi HPC infrastructure.

### Dataset Processing
- Three Marconi sensor datasets.
- Selected monitoring node: `r065c01s01`.
- Sensor readings aggregated into 5-minute intervals.
- 12 historical time steps used as input.
- 8 input features per time step.
- Total input dimensions: 96 features.
- Prediction horizon: 30 minutes ahead.

### Model Architecture

| Layer | Configuration |
|---|---|
| Input Layer | 96 features |
| Hidden Layer 1 | 128 neurons |
| Hidden Layer 2 | 64 neurons |
| Hidden Layer 3 | 32 neurons |
| Output Layer | 1 neuron |

**Training Configuration:**
- Framework: TensorFlow / Keras
- Optimizer: Adam
- Loss Function: Mean Squared Error (MSE)
- Task: Temperature forecasting (Regression)

### Model Performance

| Evaluation Metric | Result |
|---|---:|
| MAE | 0.94996°C |
| RMSE | 1.17586°C |
| R² Score | 0.64564 |

The model achieves an MAE of approximately 0.95°C when forecasting future temperatures on the evaluated dataset.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Machine Learning | TensorFlow, Keras |
| Data Processing | Pandas, NumPy |
| Backend | FastAPI |
| Frontend | React.js, Vite |
| Database | PostgreSQL |
| API Server | Uvicorn |
| Communication | REST API |
| Monitoring | Interactive Dashboard |
| Development | Git, GitHub |

---

## 🏗️ System Architecture

The project follows a modular full-stack architecture.

1. **Data Collection:** Historical sensor readings from the Marconi data center infrastructure.
2. **Data Preprocessing:** Data cleaning, aggregation, feature engineering and normalization.
3. **Deep Learning:** ANN processes historical sensor data and predicts future temperatures.
4. **Backend API:** FastAPI handles model loading, prediction requests and cooling risk assessment.
5. **Frontend Dashboard:** React provides temperature monitoring, prediction visualization and risk indicators.
6. **Risk Detection:** Temperature thresholds categorize cooling conditions into different risk levels.

---

## 🚨 Cooling Risk Classification

ThermalWatch uses temperature thresholds to classify cooling conditions.

| Temperature | Risk Level |
|---|---|
| Below 28°C | Normal |
| 28°C – 29.99°C | Warning |
| 30°C – 31.99°C | High Risk |
| 32°C and above | Critical |

These are configurable project-level monitoring thresholds.

---

## 📂 Project Structure

```text
Data_Center_colling_Project/
│
├── backend/
│   ├── main.py
│   ├── model/
│   │   ├── cooling_ann.keras
│   │   ├── scaler_X.pkl
│   │   └── scaler_y.pkl
│   ├── database/
│   ├── services/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── README.md
└── .gitignore
```

*The model artifacts must be exported from the original training notebook and placed in `backend/model/` before prediction functionality can run.*

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Data_Center_colling_Project
```

### 2. Backend Setup

```bash
cd backend

python -m venv .venv
```

Activate the environment:

**Windows:**
```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start FastAPI:

```bash
uvicorn main:app --reload --port 8001
```

API documentation:

```text
http://127.0.0.1:8001/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

## 📊 Key Features

- ANN-based temperature forecasting.
- 30-minute-ahead temperature prediction.
- Historical sensor data analysis.
- Cooling risk classification.
- Temperature monitoring dashboard.
- REST API integration using FastAPI.
- Interactive React frontend.
- Modular backend architecture.

---

## 🔮 Future Enhancements

- Integration with live data center IoT sensors.
- MQTT-based real-time sensor communication.
- Advanced cooling failure detection.
- Automated cooling optimization.
- Predictive maintenance alerts.
- Docker-based deployment.
- Cloud-based monitoring and scalability.

---

## 💡 Project Significance

Data centers require continuous cooling to maintain optimal operating conditions and prevent equipment overheating.

ThermalWatch demonstrates how Artificial Intelligence and Deep Learning can be applied to data center infrastructure by forecasting server temperatures and identifying potential cooling risks.

The project aims to move from reactive temperature monitoring toward predictive and proactive cooling management.

---

## 👩‍💻 Author

**Vaishnavi Kirkan**

AI Engineering | Data Science | Machine Learning | Deep Learning

**GitHub:** [VaishnaviKirkan01](https://github.com/VaishnaviKirkan01)

---

⭐ If you find this project interesting, consider giving the repository a star!
