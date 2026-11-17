"""
Settings and download history dialog.
"""

from __future__ import annotations

from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.database.database import Database
from app.database.settings_repository import SettingsRepository
from app.services.ffmpeg_service import FFmpegService
from app.services.file_service import FileService


class SettingsDialog(QDialog):
    """Modal dialog managing app settings and browsing download history."""

    def __init__(self, settings_repo: SettingsRepository, db: Database, parent=None):
        super().__init__(parent)
        self.settings_repo = settings_repo
        self.db = db
        self.ffmpeg_service = FFmpegService()
        self.setWindowTitle("waveloader — Definições & Histórico")
        self.resize(650, 480)
        self.setModal(True)
        self._setup_ui()
        self._load_settings()
        self._load_history()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        # Tab Widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            "QTabWidget::pane { border: 1px solid #242428; background: #0D0D0F; border-radius: 8px; } "
            "QTabBar::tab { background: #1A1A1D; color: #8A8A93; padding: 8px 16px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 2px; } "
            "QTabBar::tab:selected { background: #0D0D0F; color: #60A5FA; font-weight: 600; border: 1px solid #242428; border-bottom: none; }"
        )

        # Tab 1: Settings
        settings_tab = QWidget()
        self._setup_settings_tab(settings_tab)
        self.tabs.addTab(settings_tab, "Definições Gerais")

        # Tab 2: History
        history_tab = QWidget()
        self._setup_history_tab(history_tab)
        self.tabs.addTab(history_tab, "Histórico de Downloads")

        main_layout.addWidget(self.tabs)

        # Bottom buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.save_btn = QPushButton("Guardar e Fechar")
        self.save_btn.setObjectName("primaryButton")
        self.save_btn.clicked.connect(self._save_and_close)
        btn_layout.addWidget(self.save_btn)

        main_layout.addLayout(btn_layout)

    def _setup_settings_tab(self, tab: QWidget):
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        # Download Directory
        dir_label = QLabel("Pasta de download padrão:")
        dir_label.setStyleSheet("color: #E5E5E7; font-weight: 600;")
        layout.addWidget(dir_label)

        dir_row = QHBoxLayout()
        self.dir_path_label = QLabel()
        self.dir_path_label.setStyleSheet(
            "background: #1A1A1D; border: 1px solid #242428; border-radius: 6px; padding: 6px 10px; color: #8A8A93;"
        )
        dir_row.addWidget(self.dir_path_label, stretch=1)

        self.change_dir_btn = QPushButton("Alterar...")
        self.change_dir_btn.setObjectName("secondaryButton")
        self.change_dir_btn.clicked.connect(self._choose_dir)
        dir_row.addWidget(self.change_dir_btn)
        layout.addLayout(dir_row)

        # Preferred Resolution
        res_row = QHBoxLayout()
        res_lbl = QLabel("Resolução preferida padrão:")
        res_lbl.setStyleSheet("color: #E5E5E7;")
        res_row.addWidget(res_lbl)

        self.res_combo = QComboBox()
        self.res_combo.addItems(["4K", "2K", "1080p", "720p", "480p", "360p"])
        res_row.addWidget(self.res_combo)
        res_row.addStretch()
        layout.addLayout(res_row)

        # Auto open folder checkbox
        self.auto_open_cb = QCheckBox("Abrir pasta de destino automaticamente após a conclusão")
        self.auto_open_cb.setStyleSheet("color: #E5E5E7; spacing: 8px;")
        layout.addWidget(self.auto_open_cb)

        # FFmpeg Status
        layout.addSpacing(8)
        ffmpeg_box = QFrame()
        ffmpeg_box.setObjectName("subCard")
        ff_layout = QVBoxLayout(ffmpeg_box)
        ff_layout.setContentsMargins(12, 10, 12, 10)

        ff_title = QLabel("Estado do FFmpeg")
        ff_title.setStyleSheet("font-weight: 600; color: #E5E5E7;")
        ff_layout.addWidget(ff_title)

        is_ff_ok = self.ffmpeg_service.is_available()
        ff_status = QLabel(
            f"FFmpeg detetado e operacional: {self.ffmpeg_service.ffmpeg_path}"
            if is_ff_ok
            else "FFmpeg não foi detetado no sistema."
        )
        ff_status.setStyleSheet("color: #46A880;" if is_ff_ok else "color: #D9534F;")
        ff_status.setWordWrap(True)
        ff_layout.addWidget(ff_status)

        layout.addWidget(ffmpeg_box)
        layout.addStretch()

    def _setup_history_tab(self, tab: QWidget):
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # History Table
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["Data", "Título", "Plataforma", "Qualidade", "Ação"])
        self.history_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.history_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.history_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.history_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.history_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        layout.addWidget(self.history_table)

        # History controls
        hist_btn_row = QHBoxLayout()
        self.clear_hist_btn = QPushButton("Limpar Histórico")
        self.clear_hist_btn.setObjectName("cancelButton")
        self.clear_hist_btn.clicked.connect(self._clear_history)
        hist_btn_row.addWidget(self.clear_hist_btn)
        hist_btn_row.addStretch()
        layout.addLayout(hist_btn_row)

    def _load_settings(self):
        self.current_dir = self.settings_repo.get_download_directory()
        self.dir_path_label.setText(str(self.current_dir))

        pref_res = self.settings_repo.get_preferred_resolution()
        idx = self.res_combo.findText(pref_res)
        if idx >= 0:
            self.res_combo.setCurrentIndex(idx)

        self.auto_open_cb.setChecked(self.settings_repo.get_auto_open_folder())

    def _load_history(self):
        records = self.db.get_history(limit=50)
        self.history_table.setRowCount(len(records))

        for row, rec in enumerate(records):
            date_item = QTableWidgetItem(str(rec.get("downloaded_at", ""))[:16])
            title_item = QTableWidgetItem(rec.get("title", ""))
            plat_item = QTableWidgetItem(rec.get("platform", "").title())
            qual_item = QTableWidgetItem(f"{rec.get('resolution', '')} ({rec.get('fps', 30)}fps)")

            self.history_table.setItem(row, 0, date_item)
            self.history_table.setItem(row, 1, title_item)
            self.history_table.setItem(row, 2, plat_item)
            self.history_table.setItem(row, 3, qual_item)

            # Action open folder button
            fpath = rec.get("file_path")
            btn = QPushButton("Abrir")
            btn.setObjectName("secondaryButton")
            btn.setFixedHeight(26)
            if fpath:
                btn.clicked.connect(lambda ch=False, p=fpath: FileService.open_folder_in_explorer(p))
            else:
                btn.setEnabled(False)
            self.history_table.setCellWidget(row, 4, btn)

    def _choose_dir(self):
        chosen = QFileDialog.getExistingDirectory(
            self,
            "Selecionar pasta padrão",
            str(self.current_dir),
        )
        if chosen:
            self.current_dir = Path(chosen)
            self.dir_path_label.setText(str(self.current_dir))

    def _clear_history(self):
        self.db.clear_history()
        self._load_history()

    def _save_and_close(self):
        self.settings_repo.set_download_directory(self.current_dir)
        self.settings_repo.set_preferred_resolution(self.res_combo.currentText())
        self.settings_repo.set_auto_open_folder(self.auto_open_cb.isChecked())
        self.accept()
