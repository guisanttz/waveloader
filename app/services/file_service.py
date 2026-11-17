"""
File management, directory validation, file opening, and temporary file cleanup.
"""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional, Tuple

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices

from app.utils.logger import get_logger
from app.utils.path_utils import (
    check_dir_writable,
    check_disk_space,
    get_default_download_directory,
    get_unique_filepath,
    sanitize_filename,
)

logger = get_logger("file_service")


class FileService:
    """Manages file storage, safe paths, temporary working dirs, and OS file opening."""

    @staticmethod
    def get_temp_dir() -> Path:
        """Controlled application temporary directory."""
        temp_dir = Path(tempfile.gettempdir()) / "waveloader_tmp"
        temp_dir.mkdir(parents=True, exist_ok=True)
        return temp_dir

    @classmethod
    def clean_temp_dir(cls) -> None:
        """Remove leftover temporary files."""
        temp_dir = cls.get_temp_dir()
        if temp_dir.exists():
            for item in temp_dir.iterdir():
                try:
                    if item.is_file():
                        item.unlink(missing_ok=True)
                    elif item.is_dir():
                        shutil.rmtree(item, ignore_errors=True)
                except Exception:
                    pass

    @classmethod
    def prepare_destination(
        cls,
        dest_folder: Path,
        raw_filename: str,
        video_title: str,
        extension: str = ".mp4",
    ) -> Tuple[Optional[Path], Optional[str]]:
        """
        Validate destination folder, sanitize filename, and resolve unique path.
        Returns: (final_path, error_message)
        """
        # Validate folder
        if not dest_folder or not Path(dest_folder).exists():
            dest_folder = get_default_download_directory()

        if not check_dir_writable(dest_folder):
            return None, "Sem permissões de escrita na pasta selecionada. Escolhe outra pasta."

        # Verify disk space (at least 200MB)
        has_space, free_bytes = check_disk_space(dest_folder, required_bytes=200 * 1024 * 1024)
        if not has_space:
            mb_free = free_bytes / (1024 * 1024)
            return None, f"Espaço em disco insuficiente ({mb_free:.1f} MB livres). Liberta espaço e tenta novamente."

        # Determine filename
        chosen_name = raw_filename.strip() if raw_filename else video_title
        sanitized = sanitize_filename(chosen_name)
        if not sanitized:
            sanitized = "video"

        final_path = get_unique_filepath(dest_folder, sanitized, extension)
        return final_path, None

    @staticmethod
    def open_folder_in_explorer(folder_or_file: Path | str) -> bool:
        """
        Open the target folder in Windows File Explorer and select the file if applicable.
        """
        target = Path(folder_or_file)
        if not target.exists():
            target = target.parent

        try:
            if target.is_file():
                # On Windows, select the specific file in Explorer
                os.system(f'explorer /select,"{target}"')
                return True
            else:
                return QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))
        except Exception as e:
            logger.error("Failed to open Explorer: %s", e)
            try:
                return QDesktopServices.openUrl(QUrl.fromLocalFile(str(target.parent if target.is_file() else target)))
            except Exception:
                return False

    @staticmethod
    def open_file_with_default_app(file_path: Path | str) -> bool:
        """Open the downloaded video with Windows default media player."""
        p = Path(file_path)
        if not p.exists():
            return False
        return QDesktopServices.openUrl(QUrl.fromLocalFile(str(p)))
