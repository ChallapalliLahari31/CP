"""SQLite storage for scaling event history."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from backend.config import settings


class ScalingHistoryDB:
    """Persists scaling decisions and applied events."""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or str(settings.resolve_path(settings.database_path))
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS scaling_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    previous_replicas INTEGER NOT NULL,
                    new_replicas INTEGER NOT NULL,
                    predicted_load REAL,
                    current_load REAL,
                    reason TEXT,
                    applied INTEGER DEFAULT 0
                )
            """)
            conn.commit()

    def add_event(
        self,
        previous_replicas: int,
        new_replicas: int,
        predicted_load: float,
        current_load: float,
        reason: str,
        applied: bool = False,
    ) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """INSERT INTO scaling_events
                   (timestamp, previous_replicas, new_replicas, predicted_load, current_load, reason, applied)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    datetime.utcnow().isoformat(),
                    previous_replicas,
                    new_replicas,
                    predicted_load,
                    current_load,
                    reason,
                    1 if applied else 0,
                ),
            )
            conn.commit()
            return cursor.lastrowid

    def get_history(self, limit: int = 50) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM scaling_events ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]
