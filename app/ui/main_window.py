"""
Main desktop window for waveloader with landing page aesthetic and native Qt power.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.config.settings import (
    APP_DESCRIPTION,
    APP_NAME,
    APP_SUBTITLE,
    APP_TITLE,
    WINDOW_HEIGHT,
    WINDOW_MIN_HEIGHT,
    WINDOW_MIN_WIDTH,
    WINDOW_WIDTH,
    get_resource_path,
)
from app.database.database import Database
from app.database.settings_repository import SettingsRepository
from app.models.download_options import DownloadOptions
from app.models.download_status import DownloadProgressData
from app.models.video_info import VideoInfo
from app.services.file_service import FileService
from app.services.platform_detector import PlatformDetector
from app.ui.components.download_progress import DownloadProgress
from app.ui.components.download_settings import DownloadSettings
from app.ui.components.folder_selector import FolderSelector
from app.ui.components.header import AppHeader
from app.ui.components.platform_selector import PlatformSelector
from app.ui.components.status_message import StatusMessage
from app.ui.components.video_preview import VideoPreview
from app.ui.components.video_url_input import VideoUrlInput
from app.ui.dialogs.error_dialog import ErrorDialog
from app.ui.dialogs.settings_dialog import SettingsDialog
from app.utils.logger import get_logger
from app.utils.validators import is_valid_url
from app.workers.analysis_worker import AnalysisWorker
from app.workers.download_worker import DownloadWorker

logger = get_logger("main_window")


class MainWindow(QMainWindow):
    """Primary application window combining landing page aesthetics with desktop capabilities."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        # App Icon
        icon_path = get_resource_path("resources/icons/app.ico")
        if not icon_path.exists():
            icon_path = get_resource_path("resources/icons/app.png")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        # Repositories & State
        self.db = Database()
        self.settings_repo = SettingsRepository(self.db)
        self.current_video_info: Optional[VideoInfo] = None
        self.analysis_worker: Optional[AnalysisWorker] = None
        self.download_worker: Optional[DownloadWorker] = None

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        # Central Scroll Area (landing page layout)
        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setCentralWidget(scroll_area)

        container = QWidget()
        container.setObjectName("centralWidget")
        scroll_area.setWidget(container)

        page_layout = QVBoxLayout(container)
        page_layout.setContentsMargins(40, 24, 40, 36)
        page_layout.setSpacing(20)

        # 1. Header
        self.header = AppHeader()
        page_layout.addWidget(self.header)

        # 2. Hero Section
        hero_layout = QVBoxLayout()
        hero_layout.setSpacing(6)
        hero_layout.setAlignment(Qt.AlignCenter)

        hero_title = QLabel(APP_SUBTITLE)
        hero_title.setObjectName("titleLabel")
        hero_title.setAlignment(Qt.AlignCenter)
        hero_layout.addWidget(hero_title)

        hero_desc = QLabel(APP_DESCRIPTION)
        hero_desc.setObjectName("subtitleLabel")
        hero_desc.setAlignment(Qt.AlignCenter)
        hero_desc.setWordWrap(True)
        hero_layout.addWidget(hero_desc)

        page_layout.addLayout(hero_layout)
        page_layout.addSpacing(10)

        # 3. Main Interaction Card
        self.main_card = QFrame()
        self.main_card.setObjectName("mainCard")
        card_layout = QVBoxLayout(self.main_card)
        card_layout.setContentsMargins(28, 24, 28, 24)
        card_layout.setSpacing(18)

        # Platform selector
        self.platform_selector = PlatformSelector()
        card_layout.addWidget(self.platform_selector)

        # URL Input
        self.url_input = VideoUrlInput()
        card_layout.addWidget(self.url_input)

        # Status / Feedback Banner
        self.status_banner = StatusMessage()
        card_layout.addWidget(self.status_banner)

        # Video Preview (shown after analysis)
        self.video_preview = VideoPreview()
        card_layout.addWidget(self.video_preview)

        # Export Settings (Resolution, FPS, Filename)
        self.download_settings = DownloadSettings()
        card_layout.addWidget(self.download_settings)

        # Folder Selector
        self.folder_selector = FolderSelector(self.settings_repo)
        card_layout.addWidget(self.folder_selector)

        # Download Action Trigger Row
        self.download_action_frame = QFrame()
        action_layout = QHBoxLayout(self.download_action_frame)
        action_layout.setContentsMargins(0, 4, 0, 0)

        self.start_download_btn = QPushButton("Descarregar vídeo")
        self.start_download_btn.setObjectName("primaryButton")
        self.start_download_btn.setCursor(Qt.PointingHandCursor)
        self.start_download_btn.setFixedHeight(44)
        self.start_download_btn.setEnabled(False)  # enabled once video analyzed
        action_layout.addWidget(self.start_download_btn, stretch=1)

        card_layout.addWidget(self.download_action_frame)

        # Download Progress Card
        self.progress_panel = DownloadProgress()
        card_layout.addWidget(self.progress_panel)

        page_layout.addWidget(self.main_card)
        page_layout.addStretch()

    def _connect_signals(self):
        # Header
        self.header.settings_clicked.connect(self._open_settings_dialog)

        # Platform & URL
        self.url_input.analyze_requested.connect(self._start_video_analysis)
        self.url_input.platform_detected.connect(self.platform_selector.set_platform)
        self.platform_selector.platform_changed.connect(self._on_platform_manually_changed)

        # Download trigger
        self.start_download_btn.clicked.connect(self._start_download)

        # Progress actions
        self.progress_panel.cancel_requested.connect(self._cancel_download)
        self.progress_panel.reset_requested.connect(self._reset_for_new_download)

    def _open_settings_dialog(self):
        dlg = SettingsDialog(self.settings_repo, self.db, self)
        dlg.exec()
        # Refresh folder selector in case default was changed
        self.folder_selector.set_folder(self.settings_repo.get_download_directory())

    def _on_platform_manually_changed(self, platform_code: str):
        logger.info("Platform manually set to: %s", platform_code)

    def _start_video_analysis(self, raw_url: str):
        """Validate input and trigger background metadata analysis."""
        self.status_banner.hide()

        # Validate URL and platform
        platform, error = PlatformDetector.identify(raw_url)
        if error:
            self.status_banner.show_error(error)
            return

        self.platform_selector.set_platform(platform)
        self.url_input.set_loading(True)
        self.start_download_btn.setEnabled(False)

        # Terminate any previous analysis worker
        if self.analysis_worker and self.analysis_worker.isRunning():
            self.analysis_worker.cancel()
            self.analysis_worker.wait()

        self.analysis_worker = AnalysisWorker(raw_url, platform)
        self.analysis_worker.analysis_success.connect(self._on_analysis_success)
        self.analysis_worker.analysis_failed.connect(self._on_analysis_failed)
        self.analysis_worker.thumbnail_ready.connect(self.video_preview.set_thumbnail_bytes)
        self.analysis_worker.start()

    def _on_analysis_success(self, info: VideoInfo):
        self.url_input.set_loading(False)
        self.current_video_info = info
        logger.info("Video analyzed: %s (height: %s, fps: %s)", info.title, info.original_height, info.original_fps)

        # Display preview & settings
        self.video_preview.set_video_info(info)
        self.download_settings.populate_options(info)
        self.start_download_btn.setEnabled(True)
        self.status_banner.hide()

    def _on_analysis_failed(self, error_message: str):
        self.url_input.set_loading(False)
        self.current_video_info = None
        self.video_preview.hide()
        self.download_settings.hide()
        self.start_download_btn.setEnabled(False)
        self.status_banner.show_error(error_message)

    def _start_download(self):
        """Initiate video download and conversion."""
        if not self.current_video_info:
            return

        target_height = self.download_settings.get_selected_height()
        target_fps = self.download_settings.get_selected_fps()
        custom_name = self.download_settings.get_custom_filename()
        dest_folder = self.folder_selector.get_selected_folder()

        # Prepare and validate target file
        final_path, err = FileService.prepare_destination(
            dest_folder=dest_folder,
            raw_filename=custom_name,
            video_title=self.current_video_info.title,
            extension=".mp4",
        )

        if err or not final_path:
            self.status_banner.show_error(err or "Falha ao preparar ficheiro de destino.")
            return

        options = DownloadOptions(
            url=self.current_video_info.url,
            target_height=target_height,
            target_fps=target_fps,
            output_format="mp4",
            destination_folder=dest_folder,
            custom_filename=custom_name,
            final_filepath=final_path,
        )

        # Update UI state
        self.start_download_btn.setEnabled(False)
        self.url_input.setEnabled(False)
        self.download_settings.setEnabled(False)
        self.folder_selector.setEnabled(False)
        self.status_banner.hide()

        self.progress_panel.start_download()

        # Launch background download worker
        self.download_worker = DownloadWorker(options)
        self.download_worker.progress_updated.connect(self.progress_panel.update_progress)
        self.download_worker.download_finished.connect(self._on_download_finished)
        self.download_worker.download_error.connect(self._on_download_error)
        self.download_worker.download_cancelled.connect(self._on_download_cancelled)
        self.download_worker.start()

    def _cancel_download(self):
        """Cancel ongoing download worker."""
        if self.download_worker and self.download_worker.isRunning():
            self.download_worker.cancel()

    def _on_download_finished(self, final_filepath: str):
        """Download and postprocessing successfully concluded."""
        logger.info("Download completed successfully: %s", final_filepath)
        self.progress_panel.set_completed(final_filepath)

        # Save to database history
        p = Path(final_filepath)
        file_size = p.stat().st_size if p.exists() else 0
        if self.current_video_info:
            self.db.add_history(
                title=self.current_video_info.title,
                url=self.current_video_info.url,
                platform=self.current_video_info.platform,
                resolution=f"{self.download_settings.get_selected_height()}p",
                fps=self.download_settings.get_selected_fps(),
                file_path=final_filepath,
                file_size=file_size,
            )

        # Auto open folder if preference is set
        if self.settings_repo.get_auto_open_folder():
            FileService.open_folder_in_explorer(p)

        self._restore_inputs_after_operation()

    def _on_download_error(self, error_message: str):
        logger.error("Download failed: %s", error_message)
        self.progress_panel.set_error(error_message)
        self._restore_inputs_after_operation()

    def _on_download_cancelled(self):
        logger.info("Download was cancelled.")
        self.progress_panel.set_cancelled()
        self._restore_inputs_after_operation()

    def _restore_inputs_after_operation(self):
        self.start_download_btn.setEnabled(True)
        self.url_input.setEnabled(True)
        self.download_settings.setEnabled(True)
        self.folder_selector.setEnabled(True)

    def _reset_for_new_download(self):
        """Reset interface state to allow downloading another video."""
        self.current_video_info = None
        self.url_input.clear()
        self.url_input.setEnabled(True)
        self.video_preview.hide()
        self.download_settings.hide()
        self.progress_panel.hide()
        self.status_banner.hide()
        self.start_download_btn.setEnabled(False)
        self.platform_selector.set_platform("all")
