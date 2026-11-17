"""
SQLite local database for configuration and download history.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.utils.logger import get_logger

logger = get_logger("database")


def get_db_path() -> Path:
    """Return database file path in AppData or home directory."""
    app_data = os.getenv("APPDATA")
    if app_data:
        db_dir = Path(app_data) / "waveloader"
    else:
        db_dir = Path.home() / ".waveloader"
    db_dir.mkdir(parents=True, exist_ok=True)
    return db_dir / "waveloader.db"


class Database:
    """Manages SQLite operations."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or get_db_path()
        self.init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        """Create tables if they don't exist."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS settings (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS download_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        url TEXT NOT NULL,
                        platform TEXT NOT NULL,
                        resolution TEXT,
                        fps INTEGER,
                        file_path TEXT,
                        file_size INTEGER DEFAULT 0,
                        downloaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
                logger.info("Database initialized at %s", self.db_path)
        except Exception as e:
            logger.error("Failed to initialize database: %s", e)

    def set_setting(self, key: str, value: str) -> None:
        """Save a setting value."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                    (key, str(value)),
                )
                conn.commit()
        except Exception as e:
            logger.error("Error saving setting %s: %s", key, e)

    def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get a setting value."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
                row = cursor.fetchone()
                if row:
                    return row["value"]
        except Exception as e:
            logger.error("Error reading setting %s: %s", key, e)
        return default

    def add_history(
        self,
        title: str,
        url: str,
        platform: str,
        resolution: str,
        fps: int,
        file_path: str,
        file_size: int = 0,
    ) -> None:
        """Record completed download to history."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO download_history
                    (title, url, platform, resolution, fps, file_path, file_size)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (title, url, platform, resolution, fps, file_path, file_size),
                )
                conn.commit()
        except Exception as e:
            logger.error("Error adding download history: %s", e)

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieve recent download history."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT * FROM download_history ORDER BY downloaded_at DESC LIMIT ?",
                    (limit,),
                )
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error("Error retrieving download history: %s", e)
            return []

    def clear_history(self) -> None:
        """Clear download history."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM download_history")
                conn.commit()
        except Exception as e:
            logger.error("Error clearing download history: %s", e)
