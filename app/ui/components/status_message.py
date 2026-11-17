"""
Status and alert notification banner for user feedback.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)

from app.config.settings import get_resource_path


class StatusMessage(QFrame):
    """Notification banner for error, warning, and success messages."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("subCard")
        self._setup_ui()
        self.hide()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(10)

        # Icon
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(18, 18)
        layout.addWidget(self.icon_label)

        # Message text
        self.message_label = QLabel("")
        self.message_label.setStyleSheet("font-size: 13px; font-weight: 500;")
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label, stretch=1)

        # Close button
        self.close_btn = QPushButton("✕")
        self.close_btn.setFixedSize(20, 20)
        self.close_btn.setStyleSheet(
            "QPushButton { background: transparent; border: none; color: #8A8A93; font-weight: bold; } "
            "QPushButton:hover { color: #E5E5E7; }"
        )
        self.close_btn.setCursor(Qt.PointingHandCursor)
        self.close_btn.clicked.connect(self.hide)
        layout.addWidget(self.close_btn)

    def show_error(self, message: str):
        icon_path = get_resource_path("resources/icons/alert.svg")
        if icon_path.exists():
            self.icon_label.setPixmap(QIcon(str(icon_path)).pixmap(18, 18))
        self.message_label.setText(message)
        self.message_label.setStyleSheet("color: #D9534F; font-size: 13px; font-weight: 500;")
        self.setStyleSheet("QFrame#subCard { border-color: #D9534F; }")
        self.show()

    def show_warning(self, message: str):
        icon_path = get_resource_path("resources/icons/alert.svg")
        if icon_path.exists():
            self.icon_label.setPixmap(QIcon(str(icon_path)).pixmap(18, 18))
        self.message_label.setText(message)
        self.message_label.setStyleSheet("color: #D6AE62; font-size: 13px; font-weight: 500;")
        self.setStyleSheet("QFrame#subCard { border-color: #D6AE62; }")
        self.show()

    def show_success(self, message: str):
        icon_path = get_resource_path("resources/icons/check.svg")
        if icon_path.exists():
            self.icon_label.setPixmap(QIcon(str(icon_path)).pixmap(18, 18))
        self.message_label.setText(message)
        self.message_label.setStyleSheet("color: #46A880; font-size: 13px; font-weight: 500;")
        self.setStyleSheet("QFrame#subCard { border-color: #46A880; }")
        self.show()
