"""
Central logging configuration for waveloader.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

_LOGGER_INITIALIZED = False


def get_log_dir() -> Path:
    """Return the application logging directory."""
    app_data = os.getenv("APPDATA")
    if app_data:
        log_dir = Path(app_data) / "waveloader" / "logs"
    else:
        log_dir = Path.home() / ".waveloader" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir


def setup_logger(name: str = "waveloader", level: int = logging.INFO) -> logging.Logger:
    """Set up and return the application logger."""
    global _LOGGER_INITIALIZED
    logger = logging.getLogger(name)

    if not _LOGGER_INITIALIZED:
        logger.setLevel(level)

        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # File handler
        try:
            log_file = get_log_dir() / "waveloader.log"
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception:
            # Fallback if logging to file fails
            pass

        _LOGGER_INITIALIZED = True

    return logger


def get_logger(module_name: str | None = None) -> logging.Logger:
    """Get a child logger for a specific module."""
    base_logger = setup_logger()
    if module_name:
        return base_logger.getChild(module_name)
    return base_logger
