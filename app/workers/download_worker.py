"""
Background worker thread for non-blocking video downloading and progress reporting.
"""

from __future__ import annotations

from pathlib import Path
from PySide6.QtCore import QThread, Signal

from app.models.download_options import DownloadOptions
from app.models.download_status import DownloadProgressData
from app.services.download_manager import DownloadManager
from app.utils.logger import get_logger

logger = get_logger("download_worker")


class DownloadWorker(QThread):
    """Background worker executing video download and FFmpeg operations."""

    progress_updated = Signal(DownloadProgressData)
    download_finished = Signal(str)        # final filepath
    download_error = Signal(str)           # error description
    download_cancelled = Signal()

    def __init__(self, options: DownloadOptions, parent=None):
        super().__init__(parent)
        self.options = options
        self.manager = DownloadManager()

    def cancel(self):
        """Request immediate cancel."""
        logger.info("Signalling cancel to download manager...")
        self.manager.cancel()

    def run(self):
        logger.info("DownloadWorker started for URL: %s", self.options.url)

        def on_progress(data: DownloadProgressData):
            self.progress_updated.emit(data)

        success, error, final_path = self.manager.download(
            self.options,
            progress_callback=on_progress,
        )

        if success and final_path:
            self.download_finished.emit(str(final_path))
        elif "cancelado" in (error or "").lower():
            self.download_cancelled.emit()
        else:
            self.download_error.emit(error or "Erro durante o processamento do download.")
