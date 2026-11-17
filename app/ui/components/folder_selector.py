"""
Folder selector component with validation, disk space display, and native QFileDialog.
"""

from __future__ import annotations

import os
from pathlib import Path
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.config.settings import get_resource_path
from app.database.settings_repository import SettingsRepository
from app.services.file_service import FileService
from app.utils.path_utils import check_dir_writable, check_disk_space, get_default_download_directory


class FolderSelector(QFrame):
    """Destination directory selector with validation and disk space indicator."""

    folder_changed = Signal(Path)

    def __init__(self, settings_repo: SettingsRepository, parent=None):
        super().__init__(parent)
        self.setObjectName("subCard")
        self.settings_repo = settings_repo
        self.selected_folder = self.settings_repo.get_download_directory()
        self._setup_ui()
        self._update_display()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(10)

        # Header row
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)

        section_title = QLabel("Pasta de Destino")
        section_title.setObjectName("sectionTitle")
        header_layout.addWidget(section_title)

        header_layout.addStretch()

        self.space_label = QLabel("Espaço livre: --")
        self.space_label.setStyleSheet("color: #8A8A93; font-size: 12px;")
        header_layout.addWidget(self.space_label)

        main_layout.addLayout(header_layout)

        # Content row: Path display + "Escolher pasta" button + "Abrir"
        row_layout = QHBoxLayout()
        row_layout.setSpacing(10)

        # Folder icon
        folder_icon_lbl = QLabel()
        folder_icon_path = get_resource_path("resources/icons/folder.svg")
        if folder_icon_path.exists():
            folder_icon_lbl.setPixmap(
                QIcon(str(folder_icon_path)).pixmap(20, 20)
            )
        row_layout.addWidget(folder_icon_lbl)

        # Path display box
        self.path_label = QLabel(str(self.selected_folder))
        self.path_label.setStyleSheet(
            "background-color: #0D0D0F; border: 1px solid #242428; border-radius: 8px; "
            "padding: 8px 12px; color: #E5E5E7; font-family: 'Consolas', monospace; font-size: 12px;"
        )
        self.path_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        row_layout.addWidget(self.path_label, stretch=1)

        # Browse button
        self.browse_btn = QPushButton("Escolher pasta")
        self.browse_btn.setObjectName("secondaryButton")
        self.browse_btn.setCursor(Qt.PointingHandCursor)
        self.browse_btn.clicked.connect(self._on_choose_folder)
        row_layout.addWidget(self.browse_btn)

        # Quick Open button
        self.open_btn = QPushButton("Abrir")
        self.open_btn.setObjectName("secondaryButton")
        self.open_btn.setToolTip("Abrir pasta no Explorador de Ficheiros")
        self.open_btn.setCursor(Qt.PointingHandCursor)
        self.open_btn.clicked.connect(self._on_open_folder)
        row_layout.addWidget(self.open_btn)

        main_layout.addLayout(row_layout)

        # Error / Warning note
        self.error_note = QLabel("")
        self.error_note.setStyleSheet("color: #D9534F; font-size: 12px;")
        self.error_note.hide()
        main_layout.addWidget(self.error_note)

    def _on_choose_folder(self):
        """Open native Qt folder dialog."""
        start_dir = str(self.selected_folder) if self.selected_folder.exists() else str(get_default_download_directory())
        chosen = QFileDialog.getExistingDirectory(
            self,
            caption="Selecionar Pasta de Destino para Downloads",
            dir=start_dir,
            options=QFileDialog.ShowDirsOnly,
        )
        if chosen:
            chosen_path = Path(chosen).resolve()
            self.set_folder(chosen_path)

    def _on_open_folder(self):
        FileService.open_folder_in_explorer(self.selected_folder)

    def set_folder(self, folder: Path):
        self.selected_folder = folder
        self.settings_repo.set_download_directory(folder)
        self._update_display()
        self.folder_changed.emit(self.selected_folder)

    def _update_display(self):
        self.path_label.setText(str(self.selected_folder))

        # Check permissions
        is_writable = check_dir_writable(self.selected_folder)
        has_space, free_bytes = check_disk_space(self.selected_folder)

        if not is_writable:
            self.error_note.setText("Aviso: Sem permissão de escrita nesta pasta.")
            self.error_note.show()
        else:
            self.error_note.hide()

        free_gb = free_bytes / (1024 ** 3)
        if free_gb >= 1.0:
            self.space_label.setText(f"Espaço livre: {free_gb:.1f} GB")
        else:
            free_mb = free_bytes / (1024 ** 2)
            self.space_label.setText(f"Espaço livre: {free_mb:.0f} MB")

    def get_selected_folder(self) -> Path:
        return self.selected_folder
