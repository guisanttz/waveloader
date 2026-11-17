"""
High-level settings repository wrapping database operations.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from app.database.database import Database
from app.utils.path_utils import get_default_download_directory


class SettingsRepository:
    """Manages application settings persisted in SQLite."""

    KEY_DOWNLOAD_DIR = "download_dir"
    KEY_PREFERRED_RESOLUTION = "preferred_resolution"
    KEY_PREFERRED_FPS = "preferred_fps"
    KEY_AUTO_OPEN_DIR = "auto_open_dir"
    KEY_CONVERT_TO_MP4 = "convert_to_mp4"

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()

    def get_download_directory(self) -> Path:
        """Get the last used or default download directory."""
        saved_dir = self.db.get_setting(self.KEY_DOWNLOAD_DIR)
        if saved_dir:
            p = Path(saved_dir)
            if p.exists() and p.is_dir():
                return p
        default_dir = get_default_download_directory()
        return default_dir

    def set_download_directory(self, folder: Path | str) -> None:
        """Save selected download directory."""
        self.db.set_setting(self.KEY_DOWNLOAD_DIR, str(folder))

    def get_preferred_resolution(self) -> str:
        """Default target resolution."""
        return self.db.get_setting(self.KEY_PREFERRED_RESOLUTION, "1080p") or "1080p"

    def set_preferred_resolution(self, res: str) -> None:
        self.db.set_setting(self.KEY_PREFERRED_RESOLUTION, res)

    def get_preferred_fps(self) -> int:
        """Default target FPS."""
        val = self.db.get_setting(self.KEY_PREFERRED_FPS, "60")
        try:
            return int(val) if val else 60
        except ValueError:
            return 60

    def set_preferred_fps(self, fps: int) -> None:
        self.db.set_setting(self.KEY_PREFERRED_FPS, str(fps))

    def get_auto_open_folder(self) -> bool:
        """Whether to automatically open folder after download."""
        val = self.db.get_setting(self.KEY_AUTO_OPEN_DIR, "false")
        return val.lower() == "true"

    def set_auto_open_folder(self, auto_open: bool) -> None:
        self.db.set_setting(self.KEY_AUTO_OPEN_DIR, "true" if auto_open else "false")
