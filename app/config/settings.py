"""
Central configuration, palette constants, and resolution mappings.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Application branding
APP_NAME = "waveloader"
APP_TITLE = "waveloader"
APP_SUBTITLE = "Os teus vídeos. À tua maneira."
APP_DESCRIPTION = "Descarrega vídeos, escolhe a qualidade e guarda-os diretamente no teu computador."
APP_VERSION = "1.0.0"

# Color Palette (strict adhere to specification)
COLOR_BG_MAIN = "#080808"         # Preto profundo
COLOR_BG_PANEL = "#0D0D0F"        # Preto acinzentado
COLOR_BG_SURFACE = "#1A1A1D"      # Cinzento escuro
COLOR_BORDER = "#242428"          # Cinzento discreto
COLOR_TEXT_PRIMARY = "#E5E5E7"    # Branco suave
COLOR_TEXT_SECONDARY = "#8A8A93"  # Cinzento
COLOR_ACCENT_BLUE = "#60A5FA"     # Azul
COLOR_ACCENT_GREEN = "#46A880"    # Verde
COLOR_ACCENT_RED = "#D9534F"      # Vermelho
COLOR_ACCENT_PURPLE = "#B695D6"   # Roxo
COLOR_ACCENT_YELLOW = "#D6AE62"   # Amarelo dourado

# Window Dimensions
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 780
WINDOW_MIN_WIDTH = 800
WINDOW_MIN_HEIGHT = 700

# Standard Resolutions
RESOLUTIONS = [
    {"label": "4K (2160p)", "height": 2160, "code": "4K"},
    {"label": "2K (1440p)", "height": 1440, "code": "2K"},
    {"label": "1080p (Full HD)", "height": 1080, "code": "1080p"},
    {"label": "720p (HD)", "height": 720, "code": "720p"},
    {"label": "480p (SD)", "height": 480, "code": "480p"},
    {"label": "360p (Móvel)", "height": 360, "code": "360p"},
]

FPS_OPTIONS = [
    {"label": "60 FPS (Fluido)", "value": 60},
    {"label": "30 FPS (Padrão)", "value": 30},
]


def get_base_dir() -> Path:
    """Return the application base directory (handles PyInstaller bundle)."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", sys.executable)).resolve()
    return Path(__file__).resolve().parent.parent.parent


def get_resource_path(relative_path: str) -> Path:
    """Return absolute path to resource."""
    base = get_base_dir()
    return base / relative_path
