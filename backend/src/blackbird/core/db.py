"""SQLite storage for BlackBird. Personal, educational, and legitimate research use only."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Any

from .security import EncryptionManager


class Database:
    def __init__(self, db_path: Path, encryption: EncryptionManager) -> None:
        self.db_path = db_path
        self.encryption = encryption
        self._lock = Lock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS scrape_jobs (
                    id TEXT PRIMARY KEY,
                    input_url TEXT NOT NULL,
                    status TEXT NOT NULL,
                    payload BLOB,
                    error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def create_job(self, job_id: str, input_url: str) -> None:
        now = datetime.now(tz=timezone.utc).isoformat()
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT INTO scrape_jobs(id, input_url, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (job_id, input_url, "queued", now, now),
            )
            conn.commit()

    def update_job(
        self,
        job_id: str,
        status: str,
        payload: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> None:
        now = datetime.now(tz=timezone.utc).isoformat()
        encrypted_payload = self.encryption.encrypt_dict(payload) if payload is not None else None
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                UPDATE scrape_jobs
                SET status = ?, payload = COALESCE(?, payload), error = ?, updated_at = ?
                WHERE id = ?
                """,
                (status, encrypted_payload, error, now, job_id),
            )
            conn.commit()

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM scrape_jobs WHERE id = ?", (job_id,)).fetchone()
        if row is None:
            return None
        payload = self.encryption.decrypt_dict(row["payload"])
        return {
            "id": row["id"],
            "input_url": row["input_url"],
            "status": row["status"],
            "error": row["error"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "payload": payload,
        }

    def list_jobs(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, input_url, status, error, created_at, updated_at FROM scrape_jobs ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def search_jobs(self, query: str, limit: int = 50) -> list[dict[str, Any]]:
        q = f"%{query}%"
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, input_url, status, error, created_at, updated_at
                FROM scrape_jobs
                WHERE id LIKE ? OR input_url LIKE ? OR status LIKE ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (q, q, q, limit),
            ).fetchall()
        return [dict(row) for row in rows]
