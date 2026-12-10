
import sqlite3
from pathlib import Path

# Database location
BACKEND_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = BACKEND_DIR / "prediction_history.db"


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_history_table():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prediction INTEGER NOT NULL,
                degradation_probability REAL NOT NULL,
                status TEXT NOT NULL,
                model TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_prediction(result):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO prediction_history (
                prediction,
                degradation_probability,
                status,
                model
            )
            VALUES (?, ?, ?, ?)
        """, (
            result["prediction"],
            result["degradation_probability"],
            result["status"],
            result["model"]
        ))

        connection.commit()

    finally:
        connection.close()


def get_recent_predictions(limit=5):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM prediction_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        records = [dict(row) for row in cursor.fetchall()]

        return records

    finally:
        connection.close()
