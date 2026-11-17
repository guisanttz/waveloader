"""
Download progress display component with real metrics, state label, and cancel/open actions.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.models.download_status import DownloadProgressData, DownloadState
from app.services.file_service import FileService


class DownloadProgress(QFrame):
    """Visual download monitor with progress bar, detailed metrics, and actions."""

    cancel_requested = Signal()
    reset_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("subCard")
        self.last_completed_file: Optional[Path] = None
        self._setup_ui()
        self.hide()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Header row: Status description + Percentage
        top_row = QHBoxLayout()
        self.status_label = QLabel("A preparar...")
        self.status_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #E5E5E7;")
        top_row.addWidget(self.status_label)

        top_row.addStretch()

        self.percent_label = QLabel("0%")
        self.percent_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #60A5FA;")
        top_row.addWidget(self.percent_label)

        main_layout.addLayout(top_row)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        main_layout.addWidget(self.progress_bar)

        # Detailed metrics row: Size, Speed, ETA
        self.metrics_row = QHBoxLayout()
        self.metrics_row.setSpacing(16)

        self.size_label = QLabel("")
        self.size_label.setStyleSheet("color: #8A8A93; font-size: 12px;")
        self.metrics_row.addWidget(self.size_label)

        self.speed_label = QLabel("")
        self.speed_label.setStyleSheet("color: #8A8A93; font-size: 12px;")
        self.metrics_row.addWidget(self.speed_label)

        self.metrics_row.addStretch()

        self.eta_label = QLabel("")
        self.eta_label.setStyleSheet("color: #8A8A93; font-size: 12px;")
        self.metrics_row.addWidget(self.eta_label)

        main_layout.addLayout(self.metrics_row)

        # Action Buttons Row
        self.actions_layout = QHBoxLayout()
        self.actions_layout.setSpacing(10)

        # Cancel button (active during download)
        self.cancel_btn = QPushButton("Cancelar")
        self.cancel_btn.setObjectName("cancelButton")
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.clicked.connect(self.cancel_requested.emit)
        self.actions_layout.addWidget(self.cancel_btn)

        # Post-download action buttons (shown upon completion)
        self.open_file_btn = QPushButton("Reproduzir vídeo")
        self.open_file_btn.setObjectName("successButton")
        self.open_file_btn.setCursor(Qt.PointingHandCursor)
        self.open_file_btn.clicked.connect(self._on_play_video)
        self.open_file_btn.hide()
        self.actions_layout.addWidget(self.open_file_btn)

        self.open_folder_btn = QPushButton("Abrir pasta de destino")
        self.open_folder_btn.setObjectName("secondaryButton")
        self.open_folder_btn.setCursor(Qt.PointingHandCursor)
        self.open_folder_btn.clicked.connect(self._on_open_folder)
        self.open_folder_btn.hide()
        self.actions_layout.addWidget(self.open_folder_btn)

        self.actions_layout.addStretch()

        self.new_download_btn = QPushButton("Descarregar outro vídeo")
        self.new_download_btn.setObjectName("secondaryButton")
        self.new_download_btn.setCursor(Qt.PointingHandCursor)
        self.new_download_btn.clicked.connect(self.reset_requested.emit)
        self.new_download_btn.hide()
        self.actions_layout.addWidget(self.new_download_btn)

        main_layout.addLayout(self.actions_layout)

    def start_download(self):
        """Prepare UI for active download."""
        self.progress_bar.setValue(0)
        self.progress_bar.setObjectName("")
        self.progress_bar.style().unpolish(self.progress_bar)
        self.progress_bar.style().polish(self.progress_bar)

        self.percent_label.setText("0%")
        self.percent_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #60A5FA;")
        self.status_label.setText("A iniciar download...")
        self.status_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #E5E5E7;")

        self.size_label.setText("")
        self.speed_label.setText("")
        self.eta_label.setText("")

        self.cancel_btn.show()
        self.cancel_btn.setEnabled(True)
        self.open_file_btn.hide()
        self.open_folder_btn.hide()
        self.new_download_btn.hide()

        self.show()

    def update_progress(self, data: DownloadProgressData):
        """Update metrics in real-time."""
        self.progress_bar.setValue(int(data.percent))
        self.percent_label.setText(f"{data.percent:.1f}%")

        if data.message:
            self.status_label.setText(data.message)

        self.size_label.setText(data.size_display)
        self.speed_label.setText(data.speed_display)
        self.eta_label.setText(data.eta_display)

    def set_completed(self, file_path: str):
        """Transition to finished state."""
        self.last_completed_file = Path(file_path)
        self.progress_bar.setValue(100)
        self.progress_bar.setObjectName("successProgress")
        self.progress_bar.style().unpolish(self.progress_bar)
        self.progress_bar.style().polish(self.progress_bar)

        self.percent_label.setText("100%")
        self.percent_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #46A880;")
        self.status_label.setText("Vídeo descarregado com sucesso!")
        self.status_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #46A880;")

        self.speed_label.setText("")
        self.eta_label.setText("")
        if self.last_completed_file.exists():
            size_mb = self.last_completed_file.stat().st_size / (1024 * 1024)
            self.size_label.setText(f"Tamanho final: {size_mb:.1f} MB")

        self.cancel_btn.hide()
        self.open_file_btn.show()
        self.open_folder_btn.show()
        self.new_download_btn.show()

    def set_cancelled(self):
        """Transition to cancelled state."""
        self.status_label.setText("Download cancelado pelo utilizador.")
        self.status_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #D6AE62;")
        self.cancel_btn.hide()
        self.new_download_btn.show()

    def set_error(self, message: str):
        """Transition to error state."""
        self.status_label.setText(message)
        self.status_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #D9534F;")
        self.cancel_btn.hide()
        self.new_download_btn.show()

    def _on_play_video(self):
        if self.last_completed_file and self.last_completed_file.exists():
            FileService.open_file_with_default_app(self.last_completed_file)

    def _on_open_folder(self):
        if self.last_completed_file:
            FileService.open_folder_in_explorer(self.last_completed_file)
