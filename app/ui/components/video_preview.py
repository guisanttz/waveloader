"""
Video preview card with thumbnail, title, channel, and capability badges.
"""

from __future__ import annotations

from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtGui import QBitmap, QColor, QImage, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from app.models.video_info import VideoInfo


class VideoPreview(QFrame):
    """Card displaying extracted video metadata and thumbnail."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("subCard")
        self.current_info: Optional[VideoInfo] = None
        self._setup_ui()
        self.hide()  # hidden initially until video analyzed

    def _setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        # Thumbnail Label
        self.thumb_label = QLabel()
        self.thumb_label.setFixedSize(160, 96)
        self.thumb_label.setStyleSheet(
            "background-color: #0D0D0F; border: 1px solid #242428; border-radius: 8px;"
        )
        self.thumb_label.setAlignment(Qt.AlignCenter)
        self._set_placeholder_thumbnail()
        main_layout.addWidget(self.thumb_label)

        # Meta Details Layout
        details_layout = QVBoxLayout()
        details_layout.setSpacing(6)

        # Title
        self.title_label = QLabel("Título do vídeo")
        self.title_label.setStyleSheet("font-size: 15px; font-weight: 600; color: #E5E5E7;")
        self.title_label.setWordWrap(True)
        details_layout.addWidget(self.title_label)

        # Author / Channel
        self.author_label = QLabel("Canal / Criador")
        self.author_label.setStyleSheet("font-size: 12px; color: #8A8A93;")
        details_layout.addWidget(self.author_label)

        # Badges row
        badges_layout = QHBoxLayout()
        badges_layout.setSpacing(8)

        self.platform_badge = QLabel("YouTube")
        self.platform_badge.setObjectName("badgeHighlight")
        badges_layout.addWidget(self.platform_badge)

        self.duration_badge = QLabel("00:00")
        self.duration_badge.setObjectName("badge")
        badges_layout.addWidget(self.duration_badge)

        self.resolution_badge = QLabel("1080p")
        self.resolution_badge.setObjectName("badge")
        badges_layout.addWidget(self.resolution_badge)

        self.fps_badge = QLabel("60 FPS")
        self.fps_badge.setObjectName("badge")
        badges_layout.addWidget(self.fps_badge)

        badges_layout.addStretch()
        details_layout.addLayout(badges_layout)

        main_layout.addLayout(details_layout, stretch=1)

    def _set_placeholder_thumbnail(self):
        pix = QPixmap(160, 96)
        pix.fill(QColor("#0D0D0F"))
        painter = QPainter(pix)
        painter.setPen(QColor("#8A8A93"))
        painter.drawText(pix.rect(), Qt.AlignCenter, "Pré-visualização")
        painter.end()
        self.thumb_label.setPixmap(pix)

    def set_video_info(self, info: VideoInfo):
        """Populate widget with analyzed metadata."""
        self.current_info = info
        self.title_label.setText(info.title)
        self.author_label.setText(info.author if info.author else "Desconhecido")
        self.platform_badge.setText(info.platform_display)
        self.duration_badge.setText(f"Duração: {info.duration_formatted}")
        self.resolution_badge.setText(f"Original: {info.original_resolution}")
        fps_text = f"{info.original_fps} FPS" if info.original_fps else "30 FPS"
        self.fps_badge.setText(f"Original: {fps_text}")

        self._set_placeholder_thumbnail()
        self.show()

    def set_thumbnail_bytes(self, image_data: bytes):
        """Render downloaded thumbnail with smooth scaling."""
        img = QImage.fromData(image_data)
        if not img.isNull():
            scaled = img.scaled(
                160, 96,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            # Center crop
            rect = (scaled.width() - 160) // 2, (scaled.height() - 96) // 2
            cropped = scaled.copy(rect[0], rect[1], 160, 96)

            # Rounded corners
            rounded = QPixmap(160, 96)
            rounded.fill(Qt.transparent)
            painter = QPainter(rounded)
            painter.setRenderHint(QPainter.Antialiasing)
            path = QPainterPath()
            path.addRoundedRect(0, 0, 160, 96, 8, 8)
            painter.setClipPath(path)
            painter.drawPixmap(0, 0, QPixmap.fromImage(cropped))
            painter.end()

            self.thumb_label.setPixmap(rounded)
