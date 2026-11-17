"""
Platform selector pill bar with auto-detection and manual selection.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)

from app.config.settings import get_resource_path


class PlatformSelector(QWidget):
    """Pill bar to display and choose target video platforms."""

    platform_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_platform = "all"
        self._buttons: dict[str, QPushButton] = {}
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Label
        caption = QLabel("Plataforma:")
        caption.setStyleSheet("color: #8A8A93; font-size: 13px; font-weight: 500;")
        layout.addWidget(caption)

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        platforms = [
            ("all", "Automático", None),
            ("youtube", "YouTube", "resources/icons/youtube.svg"),
            ("tiktok", "TikTok", "resources/icons/tiktok.svg"),
            ("instagram", "Instagram", "resources/icons/instagram.svg"),
        ]

        for code, label, icon_rel in platforms:
            btn = QPushButton(f" {label}")
            btn.setObjectName("platformPill")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)

            if icon_rel:
                icon_path = get_resource_path(icon_rel)
                if icon_path.exists():
                    btn.setIcon(QIcon(str(icon_path)))

            if code == "all":
                btn.setChecked(True)

            btn.clicked.connect(lambda checked=False, c=code: self._on_button_clicked(c))
            self.button_group.addButton(btn)
            self._buttons[code] = btn
            layout.addWidget(btn)

        layout.addStretch()

    def _on_button_clicked(self, code: str):
        self.current_platform = code
        self._update_styles()
        self.platform_changed.emit(code)

    def set_platform(self, code: str):
        """Programmatically select platform (e.g. from URL detection)."""
        if code in self._buttons:
            self._buttons[code].setChecked(True)
            self.current_platform = code
            self._update_styles()
        else:
            self._buttons["all"].setChecked(True)
            self.current_platform = "all"
            self._update_styles()

    def _update_styles(self):
        for code, btn in self._buttons.items():
            btn.setProperty("checked", btn.isChecked())
            btn.style().unpolish(btn)
            btn.style().polish(btn)
