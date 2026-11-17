"""
Application header with logo, title, version badge, and settings/history button.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)

from app.config.settings import APP_NAME, APP_VERSION, get_resource_path


class AppHeader(QWidget):
    """Header widget featuring clean minimalist branding and settings trigger."""

    settings_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 16)
        layout.setSpacing(12)

        # Logo mark & Title group
        logo_label = QLabel()
        logo_path = get_resource_path("resources/icons/logo.svg")
        if logo_path.exists():
            pix = QPixmap(str(logo_path)).scaled(
                32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            logo_label.setPixmap(pix)

        layout.addWidget(logo_label)

        title_label = QLabel(APP_NAME)
        title_label.setStyleSheet(
            "font-size: 18px; font-weight: 700; color: #E5E5E7; letter-spacing: -0.5px;"
        )
        layout.addWidget(title_label)

        # Version Pill Badge
        version_badge = QLabel(f"v{APP_VERSION}")
        version_badge.setObjectName("badge")
        version_badge.setStyleSheet(
            "background-color: #1A1A1D; color: #8A8A93; border: 1px solid #242428; "
            "border-radius: 10px; padding: 2px 8px; font-size: 11px; font-weight: 600;"
        )
        layout.addWidget(version_badge)

        layout.addStretch()

        # Settings / History Button
        self.settings_btn = QPushButton("Histórico & Definições")
        self.settings_btn.setObjectName("secondaryButton")
        self.settings_btn.setCursor(Qt.PointingHandCursor)
        settings_icon_path = get_resource_path("resources/icons/settings.svg")
        if settings_icon_path.exists():
            self.settings_btn.setIcon(QIcon(str(settings_icon_path)))
        self.settings_btn.clicked.connect(self.settings_clicked.emit)
        layout.addWidget(self.settings_btn)
