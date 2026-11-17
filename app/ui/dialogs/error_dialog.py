"""
Custom modal alert and error dialogs.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from app.config.settings import get_resource_path


class ErrorDialog(QDialog):
    """Custom themed error / notification dialog."""

    def __init__(self, title: str, message: str, is_warning: bool = False, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(420, 180)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)

        icon_lbl = QLabel()
        icon_name = "alert.svg"
        icon_path = get_resource_path(f"resources/icons/{icon_name}")
        if icon_path.exists():
            icon_lbl.setPixmap(QIcon(str(icon_path)).pixmap(32, 32))
        content_layout.addWidget(icon_lbl)

        msg_lbl = QLabel(message)
        msg_lbl.setStyleSheet("font-size: 13px; color: #E5E5E7; line-height: 1.4;")
        msg_lbl.setWordWrap(True)
        content_layout.addWidget(msg_lbl, stretch=1)

        layout.addLayout(content_layout)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        ok_btn = QPushButton("Entendido")
        ok_btn.setObjectName("primaryButton" if not is_warning else "secondaryButton")
        ok_btn.setCursor(Qt.PointingHandCursor)
        ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(ok_btn)

        layout.addLayout(btn_layout)

    @classmethod
    def show_message(cls, title: str, message: str, is_warning: bool = False, parent=None):
        dlg = cls(title, message, is_warning, parent)
        dlg.exec()
