
from pathlib import Path

# ==========================================
# DATA CENTER COOLING PREDICTOR
# AUTOMATIC PROJECT STRUCTURE CREATION
# ==========================================

PROJECT_NAME = "data-center-cooling-predictor"

BASE_DIR = Path(PROJECT_NAME)

# ==========================================
# FOLDER STRUCTURE
# ==========================================

folders = [

    # Dataset
    "data/raw",
    "data/processed",
    "data/synthetic",
    "data/predictions",

    # Notebooks
    "notebooks",

    # Machine Learning
    "ml/preprocessing",
    "ml/features",
    "ml/models",
    "ml/training",
    "ml/evaluation",
    "ml/inference",
    "ml/artifacts",

    # Backend
    "backend/app/api/routes",
    "backend/app/services",
    "backend/app/database",
    "backend/app/schemas",
    "backend/app/utils",

    # Frontend
    "frontend/src/components",
    "frontend/src/pages",
    "frontend/src/services",
    "frontend/src/styles",

    # MQTT
    "mqtt",

    # Alerts
    "alerts",

    # MLOps
    "mlops",

    # Monitoring
    "monitoring/prometheus",
    "monitoring/grafana",

    # Testing
    "tests",

    # Deployment
    "deployment"
]

# ==========================================
# FILES
# ==========================================

files = [

    # Root files
    "README.md",
    ".env",
    ".env.example",
    ".gitignore",
    "docker-compose.yml",

    # Notebooks
    "notebooks/01_data_understanding.ipynb",
    "notebooks/02_eda.ipynb",
    "notebooks/03_data_preprocessing.ipynb",
    "notebooks/04_feature_engineering.ipynb",
    "notebooks/05_ann_experiments.ipynb",
    "notebooks/06_model_evaluation.ipynb",

    # ML preprocessing
    "ml/__init__.py",
    "ml/preprocessing/__init__.py",
    "ml/preprocessing/clean_data.py",
    "ml/preprocessing/handle_missing_values.py",
    "ml/preprocessing/outlier_detection.py",
    "ml/preprocessing/scaling.py",

    # ML features
    "ml/features/__init__.py",
    "ml/features/lag_features.py",
    "ml/features/rolling_features.py",
    "ml/features/feature_builder.py",

    # ML models
    "ml/models/__init__.py",
    "ml/models/ann_model.py",
    "ml/models/baseline_model.py",
    "ml/models/model_config.py",

    # ML training
    "ml/training/__init__.py",
    "ml/training/train.py",
    "ml/training/callbacks.py",
    "ml/training/hyperparameter_tuning.py",

    # ML evaluation
    "ml/evaluation/__init__.py",
    "ml/evaluation/evaluate.py",
    "ml/evaluation/metrics.py",
    "ml/evaluation/prediction_plots.py",

    # ML inference
    "ml/inference/__init__.py",
    "ml/inference/predict.py",

    # Backend
    "backend/requirements.txt",
    "backend/app/__init__.py",
    "backend/app/main.py",
    "backend/app/config.py",

    # API routes
    "backend/app/api/__init__.py",
    "backend/app/api/routes/__init__.py",
    "backend/app/api/routes/health.py",
    "backend/app/api/routes/sensors.py",
    "backend/app/api/routes/predictions.py",
    "backend/app/api/routes/alerts.py",
    "backend/app/api/routes/analytics.py",
    "backend/app/api/routes/model_metrics.py",

    # Backend services
    "backend/app/services/__init__.py",
    "backend/app/services/prediction_service.py",
    "backend/app/services/alert_service.py",
    "backend/app/services/analytics_service.py",
    "backend/app/services/sensor_service.py",

    # Database
    "backend/app/database/__init__.py",
    "backend/app/database/connection.py",
    "backend/app/database/models.py",
    "backend/app/database/repositories.py",

    # Schemas
    "backend/app/schemas/__init__.py",
    "backend/app/schemas/sensor_schema.py",
    "backend/app/schemas/prediction_schema.py",
    "backend/app/schemas/alert_schema.py",

    # Utilities
    "backend/app/utils/__init__.py",
    "backend/app/utils/logger.py",
    "backend/app/utils/exceptions.py",

    # Frontend
    "frontend/package.json",
    "frontend/index.html",
    "frontend/src/main.jsx",
    "frontend/src/App.jsx",

    # Frontend components
    "frontend/src/components/TemperatureCard.jsx",
    "frontend/src/components/CoolingHealthCard.jsx",
    "frontend/src/components/PredictionChart.jsx",
    "frontend/src/components/SensorTable.jsx",
    "frontend/src/components/AlertPanel.jsx",

    # Frontend pages
    "frontend/src/pages/Dashboard.jsx",
    "frontend/src/pages/Predictions.jsx",
    "frontend/src/pages/HistoricalAnalytics.jsx",
    "frontend/src/pages/Alerts.jsx",
    "frontend/src/pages/ModelPerformance.jsx",

    # Frontend services and styles
    "frontend/src/services/api.js",
    "frontend/src/styles/dashboard.css",

    # MQTT
    "mqtt/sensor_simulator.py",
    "mqtt/mqtt_publisher.py",
    "mqtt/mqtt_subscriber.py",
    "mqtt/mqtt_config.py",

    # Alerts
    "alerts/threshold_engine.py",
    "alerts/risk_calculator.py",
    "alerts/email_notification.py",

    # MLOps
    "mlops/mlflow_tracking.py",
    "mlops/drift_detection.py",
    "mlops/retraining_pipeline.py",
    "mlops/model_registry.py",

    # Monitoring
    "monitoring/prometheus/prometheus.yml",

    # Testing
    "tests/test_preprocessing.py",
    "tests/test_ann.py",
    "tests/test_prediction_api.py",
    "tests/test_database.py",
    "tests/test_alerts.py",

    # Deployment
    "deployment/Dockerfile.backend",
    "deployment/Dockerfile.frontend",
    "deployment/Dockerfile.ml"
]

# ==========================================
# CREATE FOLDERS
# ==========================================

print("\nCreating project folders...\n")

for folder in folders:

    folder_path = BASE_DIR / folder

    folder_path.mkdir(parents=True, exist_ok=True)

    print(f"[FOLDER CREATED] {folder}")

# ==========================================
# CREATE FILES
# ==========================================

print("\nCreating project files...\n")

for file in files:

    file_path = BASE_DIR / file

    file_path.parent.mkdir(parents=True, exist_ok=True)

    # Do not overwrite existing files
    if not file_path.exists():

        file_path.touch()

        print(f"[FILE CREATED] {file}")

    else:

        print(f"[EXISTS] {file}")

# ==========================================
# COMPLETION
# ==========================================

print("\n" + "=" * 50)

print("PROJECT STRUCTURE CREATED SUCCESSFULLY!")

print("=" * 50)

print(f"\nProject Location: {BASE_DIR.resolve()}")

print(f"Total Folders: {len(folders)}")

print(f"Total Files: {len(files)}")

print("\nNext Step: Start implementing the ML pipeline.")
