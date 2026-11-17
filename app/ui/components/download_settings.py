"""
Export settings component: resolution selector, FPS selector, format, and filename.
"""

from __future__ import annotations

from typing import Optional
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from app.config.settings import RESOLUTIONS, FPS_OPTIONS
from app.models.video_info import VideoInfo
from app.utils.path_utils import sanitize_filename


class DownloadSettings(QFrame):
    """Configuration panel for resolution, FPS, format, and custom output name."""

    settings_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("subCard")
        self.current_video_info: Optional[VideoInfo] = None
        self._setup_ui()
        self.hide()  # hidden initially until video analyzed

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(14)

        # Section Title
        section_label = QLabel("Configurações de Exportação")
        section_label.setObjectName("sectionTitle")
        main_layout.addWidget(section_label)

        # Grid for Options
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)

        # 1. Resolution
        res_label = QLabel("Resolução:")
        res_label.setStyleSheet("color: #8A8A93; font-weight: 500;")
        grid.addWidget(res_label, 0, 0)

        self.res_combo = QComboBox()
        self.res_combo.setCursor(Qt.PointingHandCursor)
        self.res_combo.currentIndexChanged.connect(self._on_resolution_changed)
        grid.addWidget(self.res_combo, 0, 1)

        # 2. FPS
        fps_label = QLabel("Taxa de Fotogramas:")
        fps_label.setStyleSheet("color: #8A8A93; font-weight: 500;")
        grid.addWidget(fps_label, 0, 2)

        self.fps_combo = QComboBox()
        self.fps_combo.setCursor(Qt.PointingHandCursor)
        self.fps_combo.currentIndexChanged.connect(self._on_fps_changed)
        grid.addWidget(self.fps_combo, 0, 3)

        # 3. Format (Fixed MP4 with H.264/AAC badge)
        fmt_label = QLabel("Formato:")
        fmt_label.setStyleSheet("color: #8A8A93; font-weight: 500;")
        grid.addWidget(fmt_label, 1, 0)

        self.fmt_display = QLabel("MP4 (H.264 / AAC)")
        self.fmt_display.setStyleSheet(
            "background-color: #0D0D0F; border: 1px solid #242428; border-radius: 8px; "
            "padding: 8px 12px; color: #46A880; font-weight: 600;"
        )
        grid.addWidget(self.fmt_display, 1, 1)

        # 4. Custom Filename
        name_label = QLabel("Nome do ficheiro:")
        name_label.setStyleSheet("color: #8A8A93; font-weight: 500;")
        grid.addWidget(name_label, 1, 2)

        name_layout = QHBoxLayout()
        name_layout.setSpacing(4)
        self.filename_input = QLineEdit()
        self.filename_input.setPlaceholderText("meu-video (opcional)")
        self.filename_input.textChanged.connect(self._on_filename_changed)
        name_layout.addWidget(self.filename_input, stretch=1)

        ext_label = QLabel(".mp4")
        ext_label.setStyleSheet("color: #8A8A93; font-weight: 600; padding: 4px;")
        name_layout.addWidget(ext_label)

        grid.addLayout(name_layout, 1, 3)

        main_layout.addLayout(grid)

        # Notice/Warning banner for resolution/FPS notes
        self.notice_label = QLabel("")
        self.notice_label.setStyleSheet("color: #D6AE62; font-size: 12px; padding-top: 2px;")
        self.notice_label.setWordWrap(True)
        self.notice_label.hide()
        main_layout.addWidget(self.notice_label)

    def populate_options(self, info: VideoInfo):
        """Configure resolution and FPS dropdowns based on video analysis."""
        self.current_video_info = info
        self.res_combo.blockSignals(True)
        self.fps_combo.blockSignals(True)
        self.res_combo.clear()
        self.fps_combo.clear()

        # Sanitize and prefill filename
        suggested_name = sanitize_filename(info.title)
        self.filename_input.setText(suggested_name)

        # Populate Resolutions
        max_h = info.max_height or (info.original_height or 1080)
        default_index = 0

        for idx, res in enumerate(RESOLUTIONS):
            h = res["height"]
            label = res["label"]
            is_native = h <= max_h

            if is_native:
                tag = " (Nativo)" if (info.original_height and h == info.original_height) else " (Disponível)"
                display_text = f"{label}{tag}"
            else:
                display_text = f"{label} (Indisponível na origem)"

            self.res_combo.addItem(display_text, userData={"height": h, "available": is_native})

            # Check if this should be default (prefer 1080p if available, else max available)
            if is_native and (h == 1080 or (h < 1080 and default_index == 0)):
                default_index = idx

        self.res_combo.setCurrentIndex(default_index)

        # Populate FPS options
        has_native_60 = info.has_60fps or (info.original_fps and info.original_fps >= 50)

        for fps_item in FPS_OPTIONS:
            val = fps_item["value"]
            label = fps_item["label"]

            if val == 60:
                if has_native_60:
                    text = "60 FPS (Nativo na origem)"
                else:
                    text = "60 FPS (Conversão via FFmpeg)"
            else:
                text = "30 FPS (Padrão)"

            self.fps_combo.addItem(text, userData={"fps": val, "is_native": has_native_60 if val == 60 else True})

        if has_native_60:
            self.fps_combo.setCurrentIndex(0)  # 60 FPS
        else:
            self.fps_combo.setCurrentIndex(1)  # 30 FPS

        self.res_combo.blockSignals(False)
        self.fps_combo.blockSignals(False)

        self._check_warnings()
        self.show()

    def _on_resolution_changed(self):
        self._check_warnings()
        self.settings_changed.emit()

    def _on_fps_changed(self):
        self._check_warnings()
        self.settings_changed.emit()

    def _on_filename_changed(self, text: str):
        # Strip invalid characters as user types
        cleaned = sanitize_filename(text)
        if cleaned != text:
            cursor_pos = self.filename_input.cursorPosition()
            self.filename_input.blockSignals(True)
            self.filename_input.setText(cleaned)
            self.filename_input.setCursorPosition(min(cursor_pos, len(cleaned)))
            self.filename_input.blockSignals(False)
        self.settings_changed.emit()

    def _check_warnings(self):
        """Update advisory note if user chooses unavailable or transcode options."""
        res_data = self.res_combo.currentData()
        fps_data = self.fps_combo.currentData()

        warnings = []
        if res_data and not res_data.get("available", True):
            warnings.append(
                "Atenção: A resolução selecionada é superior à disponibilizada pela origem. "
                "Será descarregada a melhor resolução nativa disponível."
            )

        if fps_data and not fps_data.get("is_native", True):
            warnings.append(
                "Nota: 60 FPS não está disponível na origem; será aplicado processamento FFmpeg."
            )

        if warnings:
            self.notice_label.setText(" • " + "\n • ".join(warnings))
            self.notice_label.show()
        else:
            self.notice_label.hide()

    def get_selected_height(self) -> int:
        data = self.res_combo.currentData()
        return data.get("height", 1080) if data else 1080

    def get_selected_fps(self) -> int:
        data = self.fps_combo.currentData()
        return data.get("fps", 30) if data else 30

    def get_custom_filename(self) -> str:
        return self.filename_input.text().strip()
