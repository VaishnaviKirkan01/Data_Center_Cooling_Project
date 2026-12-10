import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REFERENCE_PATH = PROJECT_ROOT / "data" / "processed" / "splits" / "train.csv"
CURRENT_PATH = PROJECT_ROOT / "data" / "processed" / "splits" / "test.csv"
DB_PATH = PROJECT_ROOT / "backend" / "drift_monitoring.db"
TARGET_COLUMNS = {"is_canceled", "degradation", "booking_date"}
PSI_EPSILON = 1e-6


def _load_frames():
    if not REFERENCE_PATH.exists() or not CURRENT_PATH.exists():
        raise FileNotFoundError(
            "Drift datasets were not found. Expected data/processed/splits/train.csv "
            "and data/processed/splits/test.csv in the project root."
        )
    reference = pd.read_csv(REFERENCE_PATH)
    current = pd.read_csv(CURRENT_PATH)
    if reference.empty or current.empty:
        raise ValueError("Reference and current datasets must both contain rows.")
    return reference, current


def _psi(reference_counts, current_counts):
    ref = np.asarray(reference_counts, dtype=float)
    cur = np.asarray(current_counts, dtype=float)
    ref = ref / max(ref.sum(), 1.0)
    cur = cur / max(cur.sum(), 1.0)
    ref = np.clip(ref, PSI_EPSILON, None)
    cur = np.clip(cur, PSI_EPSILON, None)
    return float(np.sum((cur - ref) * np.log(cur / ref)))


def _numeric_psi(reference, current):
    ref = pd.to_numeric(reference, errors="coerce")
    cur = pd.to_numeric(current, errors="coerce")
    valid_ref = ref.dropna()
    if valid_ref.empty:
        return 0.0
    edges = np.unique(np.quantile(valid_ref, np.linspace(0, 1, 11)))
    if len(edges) < 2:
        edges = np.array([valid_ref.iloc[0] - 0.5, valid_ref.iloc[0] + 0.5])
    else:
        edges[0] = -np.inf
        edges[-1] = np.inf
    ref_bins = pd.Series(pd.cut(ref, bins=edges, include_lowest=True), index=ref.index, dtype="object")
    cur_bins = pd.Series(pd.cut(cur, bins=edges, include_lowest=True), index=cur.index, dtype="object")
    ref_bins = ref_bins.where(ref_bins.notna(), "__MISSING__")
    cur_bins = cur_bins.where(cur_bins.notna(), "__MISSING__")
    labels = list(dict.fromkeys(list(ref_bins.unique()) + list(cur_bins.unique())))
    return _psi([(ref_bins == label).sum() for label in labels],
                [(cur_bins == label).sum() for label in labels])


def _categorical_psi(reference, current):
    ref = reference.astype("string").fillna("__MISSING__")
    cur = current.astype("string").fillna("__MISSING__")
    top = ref.value_counts().head(25).index
    ref = ref.where(ref.isin(top), "__OTHER__")
    cur = cur.where(cur.isin(top), "__OTHER__")
    labels = list(dict.fromkeys(list(ref.unique()) + list(cur.unique())))
    return _psi([(ref == label).sum() for label in labels],
                [(cur == label).sum() for label in labels])


def _ks_pvalue(reference, current):
    try:
        from scipy.stats import ks_2samp
        ref = pd.to_numeric(reference, errors="coerce").dropna()
        cur = pd.to_numeric(current, errors="coerce").dropna()
        if len(ref) < 2 or len(cur) < 2:
            return None
        return float(ks_2samp(ref, cur).pvalue)
    except Exception:
        return None


def _init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS drift_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                payload TEXT NOT NULL
            )
        """)


def run_drift_scan():
    reference, current = _load_frames()
    excluded = TARGET_COLUMNS
    features = [
        col for col in reference.columns
        if col in current.columns and col not in excluded
    ]
    if not features:
        raise ValueError("No comparable feature columns were found.")

    rows = []
    for feature in features:
        ref_col, cur_col = reference[feature], current[feature]
        numeric = pd.api.types.is_numeric_dtype(ref_col) and pd.api.types.is_numeric_dtype(cur_col)
        psi = _numeric_psi(ref_col, cur_col) if numeric else _categorical_psi(ref_col, cur_col)
        missing_ref = float(ref_col.isna().mean())
        missing_cur = float(cur_col.isna().mean())
        ks_p_value = _ks_pvalue(ref_col, cur_col) if numeric else None
        rows.append({
            "feature": feature,
            "feature_type": "numeric" if numeric else "categorical",
            "psi": round(psi, 6),
            "missing_rate_reference": round(missing_ref, 6),
            "missing_rate_current": round(missing_cur, 6),
            "missing_rate_change": round(missing_cur - missing_ref, 6),
            "ks_p_value": round(ks_p_value, 8) if ks_p_value is not None else None,
            "status": "high" if psi >= 0.25 else ("moderate" if psi >= 0.10 else "low")
        })

    rows.sort(key=lambda x: x["psi"], reverse=True)
    psi_values = [r["psi"] for r in rows]
    avg_psi = float(np.mean(psi_values))
    max_psi = float(np.max(psi_values))
    high = sum(r["status"] == "high" for r in rows)
    moderate = sum(r["status"] == "moderate" for r in rows)
    current_missing = float(current[features].isna().mean().mean())
    # Transparent heuristic score, not a trained model output.
    health_score = max(0, min(100, round(100 - min(avg_psi * 100, 45)
                       - min(high * 3, 30) - min(current_missing * 100, 25), 1)))
    result = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "data_mode": "offline_historical_split_comparison",
        "reference_dataset": "data/processed/splits/train.csv",
        "current_dataset": "data/processed/splits/test.csv",
        "reference_rows": int(len(reference)),
        "current_rows": int(len(current)),
        "features_checked": len(features),
        "average_psi": round(avg_psi, 6),
        "maximum_psi": round(max_psi, 6),
        "high_drift_features": high,
        "moderate_drift_features": moderate,
        "current_missing_rate": round(current_missing, 6),
        "health_score": health_score,
        "health_score_note": "Transparent heuristic indicator based on PSI severity and current missingness; not a calibrated probability.",
        "thresholds": {"low_below": 0.10, "moderate_from": 0.10, "high_from": 0.25},
        "features": rows,
        "interpretation": "Offline comparison of the supplied historical training and test splits. This is not live production telemetry."
    }
    _init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("INSERT INTO drift_scans (created_at, payload) VALUES (?, ?)",
                     (result["created_at"], json.dumps(result)))
    return result


def get_drift_history(limit=10):
    _init_db()
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, created_at, payload FROM drift_scans ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [{"id": row[0], "created_at": row[1], "result": json.loads(row[2])} for row in rows]
