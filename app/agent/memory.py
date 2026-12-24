import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone


class BusinessMemory:

    def __init__(self, db_path="business_memory.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(
            parents=True, exist_ok=True
        )
        self._initialize()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _initialize(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS business_memory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    memory_key TEXT NOT NULL UNIQUE,
                    memory_value TEXT NOT NULL,
                    metadata TEXT,
                    updated_at TEXT NOT NULL
                )
            """)

    def remember(self, key, value, metadata=None):
        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        with self._connect() as conn:
            conn.execute("""
                INSERT INTO business_memory (
                    memory_key,
                    memory_value,
                    metadata,
                    updated_at
                )
                VALUES (?, ?, ?, ?)
                ON CONFLICT(memory_key)
                DO UPDATE SET
                    memory_value = excluded.memory_value,
                    metadata = excluded.metadata,
                    updated_at = excluded.updated_at
            """, (
                key,
                value,
                json.dumps(metadata or {}),
                timestamp
            ))

        return {"success": True, "key": key}

    def recall(self, key):
        with self._connect() as conn:
            row = conn.execute("""
                SELECT memory_key, memory_value,
                       metadata, updated_at
                FROM business_memory
                WHERE memory_key = ?
            """, (key,)).fetchone()

        if not row:
            return None

        return {
            "key": row[0],
            "value": row[1],
            "metadata": json.loads(row[2] or "{}"),
            "updated_at": row[3]
        }

    def search(self, keyword):
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT memory_key, memory_value,
                       metadata, updated_at
                FROM business_memory
                WHERE memory_key LIKE ?
                   OR memory_value LIKE ?
                ORDER BY updated_at DESC
            """, (f"%{keyword}%", f"%{keyword}%")).fetchall()

        return [
            {
                "key": row[0],
                "value": row[1],
                "metadata": json.loads(row[2] or "{}"),
                "updated_at": row[3]
            }
            for row in rows
        ]

    def forget(self, key):
        with self._connect() as conn:
            cursor = conn.execute("""
                DELETE FROM business_memory
                WHERE memory_key = ?
            """, (key,))

        return {"success": cursor.rowcount > 0}
