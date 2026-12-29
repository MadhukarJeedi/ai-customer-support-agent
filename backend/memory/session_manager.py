
# memory/session_manager.py

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Optional

from backend.config import DATABASE_PATH


class SessionManager:
    def __init__(self, database_path: Optional[str] = None) -> None:
        configured_path = database_path or DATABASE_PATH
        path = Path(configured_path)
        if not path.is_absolute():
            path = Path(__file__).resolve().parent.parent.parent / path

        self.database_path = str(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def _initialize_database(self) -> None:
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id)
                        ON DELETE CASCADE
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_messages_session_id
                ON messages(session_id, id)
                """
            )

    def create_session(self, session_id: str) -> dict:
        session_id = session_id.strip()
        if not session_id:
            return {
                "success": False,
                "session_id": "",
                "message": "Session ID is required.",
            }

        with self._connection() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO sessions(session_id, created_at) VALUES (?, ?)",
                (session_id, self._timestamp()),
            )

        return {
            "success": True,
            "session_id": session_id,
            "message": "Session created or continued successfully.",
        }

    def add_message(self, session_id: str, role: str, content: str) -> bool:
        session_id = session_id.strip()
        role = role.strip().lower()
        content = content.strip()

        if not session_id or not content or role not in {"user", "assistant"}:
            return False

        self.create_session(session_id)

        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO messages(session_id, role, content, timestamp)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, role, content, self._timestamp()),
            )
        return True

    def get_history(self, session_id: str) -> list[dict]:
        session_id = session_id.strip()
        if not session_id:
            return []

        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT role, content, timestamp
                FROM messages
                WHERE session_id = ?
                ORDER BY id ASC
                """,
                (session_id,),
            ).fetchall()

        return [
            {
                "role": row["role"],
                "content": row["content"],
                "timestamp": row["timestamp"],
            }
            for row in rows
        ]

    def clear_session(self, session_id: str) -> dict:
        session_id = session_id.strip()
        if not session_id:
            return {
                "success": False,
                "message": "Session ID is required.",
            }

        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM sessions WHERE session_id = ?",
                (session_id,),
            )

        if cursor.rowcount == 0:
            return {
                "success": False,
                "message": "Session not found.",
            }

        return {
            "success": True,
            "message": "Session cleared successfully.",
        }


session_manager = SessionManager()
