"""
Spacious video URL input bar with paste and analyze actions.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QWidget,
)

from app.utils.validators import detect_platform


class VideoUrlInput(QWidget):
    """Spacious input bar for video URL entry."""

    analyze_requested = Signal(str)
    url_changed = Signal(str)
    platform_detected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # URL Input
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText(
            "Cola aqui o link do YouTube, TikTok ou Instagram (ex: https://...)"
        )
        self.url_input.setClearButtonEnabled(True)
        self.url_input.textChanged.connect(self._on_text_changed)
        self.url_input.returnPressed.connect(self._on_submit)
        layout.addWidget(self.url_input, stretch=1)

        # Paste Button
        self.paste_btn = QPushButton("Colar")
        self.paste_btn.setObjectName("secondaryButton")
        self.paste_btn.setCursor(Qt.PointingHandCursor)
        self.paste_btn.clicked.connect(self._on_paste)
        layout.addWidget(self.paste_btn)

        # Analyze Button
        self.analyze_btn = QPushButton("Analisar vídeo")
        self.analyze_btn.setObjectName("primaryButton")
        self.analyze_btn.setCursor(Qt.PointingHandCursor)
        self.analyze_btn.clicked.connect(self._on_submit)
        layout.addWidget(self.analyze_btn)

    def _on_text_changed(self, text: str):
        cleaned = text.strip()
        self.url_changed.emit(cleaned)
        platform = detect_platform(cleaned)
        if platform:
            self.platform_detected.emit(platform)

    def _on_paste(self):
        clipboard = QApplication.clipboard()
        text = clipboard.text().strip()
        if text:
            self.url_input.setText(text)
            self._on_text_changed(text)

    def _on_submit(self):
        url = self.url_input.text().strip()
        if url:
            self.analyze_requested.emit(url)

    def set_loading(self, loading: bool):
        """Toggle UI state during analysis."""
        self.url_input.setEnabled(not loading)
        self.paste_btn.setEnabled(not loading)
        self.analyze_btn.setEnabled(not loading)
        if loading:
            self.analyze_btn.setText("A analisar...")
        else:
            self.analyze_btn.setText("Analisar vídeo")

    def get_url(self) -> str:
        return self.url_input.text().strip()

    def clear(self):
        self.url_input.clear()
