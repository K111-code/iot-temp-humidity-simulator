"""
db.py — tiny SQLite helper for storing simulated sensor readings.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "sensor_data.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def insert_reading(device_id, temperature, humidity, timestamp):
    conn = get_conn()
    conn.execute(
        "INSERT INTO readings (device_id, temperature, humidity, timestamp) "
        "VALUES (?, ?, ?, ?)",
        (device_id, temperature, humidity, timestamp),
    )
    conn.commit()
    conn.close()


def get_latest(limit=50):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM readings ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows][::-1]  # oldest -> newest for charting
