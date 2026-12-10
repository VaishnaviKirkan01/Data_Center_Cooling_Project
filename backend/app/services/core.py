
import json
import math
import os
from pathlib import Path

SETTINGS_FILE = Path(__file__).resolve().parents[2] / "risk_settings.json"

DEFAULT_THRESHOLDS = {
    "warning": float(os.getenv("WARNING_TEMP_C", "28")),
    "high": float(os.getenv("HIGH_TEMP_C", "30")),
    "critical": float(os.getenv("CRITICAL_TEMP_C", "32")),
}


def get_thresholds():
    """Load saved thresholds, or use the environment defaults."""
    if SETTINGS_FILE.exists():
        try:
            saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            thresholds = {
                "warning": float(saved["warning"]),
                "high": float(saved["high"]),
                "critical": float(saved["critical"]),
            }
            validate_thresholds(thresholds)
            return thresholds
        except (ValueError, TypeError, KeyError, json.JSONDecodeError):
            pass

    return DEFAULT_THRESHOLDS.copy()


def validate_thresholds(thresholds):
    values = [
        thresholds["warning"],
        thresholds["high"],
        thresholds["critical"],
    ]

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Thresholds must be finite numbers.")

    if not (
        thresholds["warning"] < thresholds["high"]
        < thresholds["critical"]
    ):
        raise ValueError(
            "Thresholds must be in ascending order: "
            "warning < high < critical."
        )


def update_thresholds(warning, high, critical):
    """Validate and permanently save custom risk thresholds."""
    thresholds = {
        "warning": float(warning),
        "high": float(high),
        "critical": float(critical),
    }

    validate_thresholds(thresholds)

    SETTINGS_FILE.write_text(
        json.dumps(thresholds, indent=4),
        encoding="utf-8",
    )

    return thresholds


def risk_for(temp: float):
    thresholds = get_thresholds()

    if temp >= thresholds["critical"]:
        return "CRITICAL"

    if temp >= thresholds["high"]:
        return "HIGH"

    if temp >= thresholds["warning"]:
        return "WARNING"

    return "NORMAL"
