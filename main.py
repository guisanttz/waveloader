"""
waveloader - Modern Desktop Video Downloader for Windows
Application entrypoint.
"""

from __future__ import annotations

import sys
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from app.config.settings import APP_NAME, APP_VERSION, get_resource_path
from app.ui.main_window import MainWindow
from app.utils.logger import setup_logger

logger = setup_logger("waveloader")


def load_stylesheet() -> str:
    """Load QSS stylesheet from resources."""
    qss_path = get_resource_path("resources/styles/dark_theme.qss")
    if qss_path.exists():
        try:
            with open(qss_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.warning("Failed to load stylesheet: %s", e)
    return ""


def main():
    """Main application routine."""
    logger.info("Starting %s v%s...", APP_NAME, APP_VERSION)

    # Enable High DPI pixmaps
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("waveloader")

    # Set Application Window Icon
    icon_path = get_resource_path("resources/icons/app.ico")
    if not icon_path.exists():
        icon_path = get_resource_path("resources/icons/app.png")
    if icon_path.exists():
        app_icon = QIcon(str(icon_path))
        app.setWindowIcon(app_icon)

    # Apply Dark Theme QSS
    stylesheet = load_stylesheet()
    if stylesheet:
        app.setStyleSheet(stylesheet)

    # Launch MainWindow
    window = MainWindow()
    window.show()

    logger.info("Application window displayed.")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
