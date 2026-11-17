"""
Validation utilities for URLs, platforms, filenames, and directories.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlparse

# Platform regex patterns
YOUTUBE_REGEX = re.compile(
    r"^(https?://)?(www\.|m\.)?(youtube\.com/(watch\?v=|shorts/|live/|embed/)|youtu\.be/)([\w\-]{11})",
    re.IGNORECASE,
)

TIKTOK_REGEX = re.compile(
    r"^(https?://)?(www\.|m\.|vm\.|vt\.)?tiktok\.com/(@[\w\.\-]+/(video|photo)/\d+|[\w\-]+|t/[\w\-]+)",
    re.IGNORECASE,
)

INSTAGRAM_REGEX = re.compile(
    r"^(https?://)?(www\.)?instagram\.com/(p|reel|tv)/([^/?#&]+)",
    re.IGNORECASE,
)


def is_valid_url(url: str) -> bool:
    """Validate if the string is a well-formed HTTP/HTTPS URL."""
    if not url or not isinstance(url, str):
        return False
    url = url.strip()
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def detect_platform(url: str) -> str | None:
    """
    Detect which platform the URL belongs to:
    Returns 'youtube', 'tiktok', 'instagram', or None if unsupported.
    """
    if not url or not is_valid_url(url):
        return None

    cleaned = url.strip()

    if YOUTUBE_REGEX.search(cleaned):
        return "youtube"
    if TIKTOK_REGEX.search(cleaned):
        return "tiktok"
    if INSTAGRAM_REGEX.search(cleaned):
        return "instagram"

    # Secondary check on netloc
    try:
        parsed = urlparse(cleaned)
        netloc = parsed.netloc.lower()
        if "youtube.com" in netloc or "youtu.be" in netloc:
            return "youtube"
        if "tiktok.com" in netloc:
            return "tiktok"
        if "instagram.com" in netloc:
            return "instagram"
    except Exception:
        pass

    return None


def validate_custom_filename(filename: str) -> tuple[bool, str]:
    """
    Validate custom filename.
    Returns (is_valid, error_message).
    """
    if not filename:
        return True, ""  # Empty is fine (defaults to video title)

    # Check invalid characters
    invalid_chars = set('<>:"/\\|?*')
    found = [c for c in filename if c in invalid_chars]
    if found:
        return False, f"O nome contém caracteres inválidos: {' '.join(set(found))}"

    if len(filename) > 200:
        return False, "O nome do ficheiro é demasiado longo (máximo 200 caracteres)."

    return True, ""


def validate_destination_folder(folder_path: str | Path) -> tuple[bool, str]:
    """
    Validate that destination folder exists and has write permission.
    Returns (is_valid, error_message).
    """
    if not folder_path:
        return False, "Nenhuma pasta selecionada."

    p = Path(folder_path)
    if not p.exists():
        try:
            p.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            return False, f"Não foi possível criar a pasta selecionada: {e}"

    if not p.is_dir():
        return False, "O caminho especificado não é uma pasta válida."

    # Test write permissions
    try:
        test_file = p / ".waveloader_perm_check"
        test_file.touch(exist_ok=True)
        test_file.unlink(missing_ok=True)
    except Exception:
        return False, "Sem permissões de escrita na pasta selecionada."

    return True, ""
