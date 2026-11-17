"""
Background worker thread for non-blocking video analysis.
"""

from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from app.models.video_info import VideoInfo
from app.services.video_analyzer import VideoAnalyzer
from app.utils.logger import get_logger

logger = get_logger("analysis_worker")


class AnalysisWorker(QThread):
    """Asynchronous worker for extracting video metadata."""

    analysis_started = Signal()
    analysis_success = Signal(VideoInfo)
    analysis_failed = Signal(str)
    thumbnail_ready = Signal(bytes)

    def __init__(self, url: str, platform: str, parent=None):
        super().__init__(parent)
        self.url = url
        self.platform = platform
        self._is_cancelled = False

    def cancel(self):
        self._is_cancelled = True

    def run(self):
        logger.info("Starting background analysis worker for: %s", self.url)
        self.analysis_started.emit()

        video_info, error = VideoAnalyzer.analyze(self.url, self.platform)

        if self._is_cancelled:
            logger.info("Analysis was cancelled.")
            return

        if error or not video_info:
            self.analysis_failed.emit(error or "Não foi possível analisar o vídeo.")
            return

        # Emit parsed video info immediately
        self.analysis_success.emit(video_info)

        # Download thumbnail asynchronously if available
        if video_info.thumbnail_url and not self._is_cancelled:
            thumb_data = VideoAnalyzer.fetch_thumbnail_bytes(video_info.thumbnail_url)
            if thumb_data and not self._is_cancelled:
                self.thumbnail_ready.emit(thumb_data)
