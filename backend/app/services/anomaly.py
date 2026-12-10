
from datetime import datetime, timedelta
from statistics import median

from sqlalchemy.orm import Session
from sqlalchemy import desc

from ..database.core import Reading, SensorAnomaly


# Rule-based monitoring thresholds
STALE_AFTER_MINUTES = 15
TEMPERATURE_SPIKE_WARNING = 2.0
TEMPERATURE_SPIKE_CRITICAL = 4.0
POWER_CHANGE_WARNING = 30.0
POWER_CHANGE_HIGH = 50.0
DUPLICATE_WINDOW_MINUTES = 15


def _normalise_time(value):
    """Convert timestamps to comparable local-naive datetimes."""
    if value.tzinfo is not None:
        return value.replace(tzinfo=None)
    return value


def _already_recorded(db, sensor, anomaly_type, now):
    """Avoid repeatedly storing the same active anomaly."""
    cutoff = now - timedelta(minutes=DUPLICATE_WINDOW_MINUTES)

    return (
        db.query(SensorAnomaly)
        .filter(
            SensorAnomaly.sensor == sensor,
            SensorAnomaly.anomaly_type == anomaly_type,
            SensorAnomaly.detected_at >= cutoff,
        )
        .first()
        is not None
    )


def _record_anomaly(
    db,
    sensor,
    anomaly_type,
    severity,
    message,
    value,
    reading_timestamp,
    now,
):
    if _already_recorded(db, sensor, anomaly_type, now):
        return None

    anomaly = SensorAnomaly(
        detected_at=now,
        reading_timestamp=reading_timestamp,
        sensor=sensor,
        anomaly_type=anomaly_type,
        severity=severity,
        message=message,
        value=value,
        acknowledged=0,
    )

    db.add(anomaly)
    db.flush()

    return anomaly


def scan_sensor_anomalies(db: Session):
    """
    Inspect recent sensor readings and persist newly detected anomalies.

    This is rule-based monitoring, not a trained ML anomaly model.
    """

    now = datetime.now()

    readings = (
        db.query(Reading)
        .order_by(desc(Reading.timestamp))
        .limit(8)
        .all()
    )

    if not readings:
        return []

    latest = readings[0]
    previous = readings[1:]
    latest_time = _normalise_time(latest.timestamp)

    detected = []

    # 1. Stale sensor detection
    age_minutes = (
        now - latest_time
    ).total_seconds() / 60

    if age_minutes > STALE_AFTER_MINUTES:
        severity = "CRITICAL" if age_minutes > 60 else "HIGH"

        anomaly = _record_anomaly(
            db=db,
            sensor="ALL",
            anomaly_type="STALE_READING",
            severity=severity,
            message=(
                f"No new sensor reading received for "
                f"{age_minutes:.1f} minutes."
            ),
            value=round(age_minutes, 2),
            reading_timestamp=latest.timestamp,
            now=now,
        )

        if anomaly:
            detected.append(anomaly)

    # 2. Invalid sensor values
    sensor_values = {
        "INLET": latest.inlet,
        "OUTLET": latest.outlet,
        "POWER": latest.power,
    }

    for sensor, value in sensor_values.items():
        invalid = (
            value is None
            or not isinstance(value, (int, float))
            or not float("-inf") < value < float("inf")
        )

        if sensor in ("INLET", "OUTLET"):
            invalid = invalid or value <= 0

        if sensor == "POWER":
            invalid = invalid or value < 0

        if invalid:
            anomaly = _record_anomaly(
                db=db,
                sensor=sensor,
                anomaly_type="INVALID_READING",
                severity="CRITICAL",
                message=f"Invalid {sensor.lower()} sensor value detected.",
                value=value,
                reading_timestamp=latest.timestamp,
                now=now,
            )

            if anomaly:
                detected.append(anomaly)

    # 3. Temperature spike detection
    if previous:
        previous_inlet = previous[0].inlet
        temperature_change = latest.inlet - previous_inlet

        if temperature_change >= TEMPERATURE_SPIKE_WARNING:
            severity = (
                "CRITICAL"
                if temperature_change >= TEMPERATURE_SPIKE_CRITICAL
                else "HIGH"
            )

            anomaly = _record_anomaly(
                db=db,
                sensor="INLET",
                anomaly_type="TEMPERATURE_SPIKE",
                severity=severity,
                message=(
                    f"Inlet temperature increased by "
                    f"{temperature_change:.2f} °C "
                    f"between consecutive readings."
                ),
                value=round(temperature_change, 3),
                reading_timestamp=latest.timestamp,
                now=now,
            )

            if anomaly:
                detected.append(anomaly)

    # 4. Unusual power consumption detection
    previous_power = [
        reading.power
        for reading in previous
        if reading.power is not None and reading.power > 0
    ]

    if previous_power and latest.power is not None:
        baseline_power = median(previous_power)

        if baseline_power > 0:
            power_change = (
                abs(latest.power - baseline_power)
                / baseline_power
            ) * 100

            if power_change >= POWER_CHANGE_WARNING:
                severity = (
                    "HIGH"
                    if power_change >= POWER_CHANGE_HIGH
                    else "WARNING"
                )

                direction = (
                    "increased"
                    if latest.power > baseline_power
                    else "decreased"
                )

                anomaly = _record_anomaly(
                    db=db,
                    sensor="POWER",
                    anomaly_type="POWER_ANOMALY",
                    severity=severity,
                    message=(
                        f"Power consumption {direction} by "
                        f"{power_change:.1f}% compared with "
                        f"the recent median baseline."
                    ),
                    value=round(power_change, 2),
                    reading_timestamp=latest.timestamp,
                    now=now,
                )

                if anomaly:
                    detected.append(anomaly)

    db.commit()

    return detected
