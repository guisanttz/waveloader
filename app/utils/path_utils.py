"""
Path utilities, filename sanitization, disk space check, and FFmpeg detection.
"""

from __future__ import annotations

import os
import re
import shutil
import sys
from pathlib import Path
from typing import Tuple


RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
    "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
}

INVALID_CHARS_REGEX = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def sanitize_filename(name: str, max_length: int = 180) -> str:
    """
    Sanitize a filename to make it safe for Windows filesystem.
    Removes invalid characters, controls, trims whitespace/dots,
    and prevents reserved Windows device names.
    """
    if not name or not name.strip():
        name = "video"

    # Replace invalid chars with an underscore or remove
    cleaned = INVALID_CHARS_REGEX.sub("", name).strip()

    # Remove trailing periods and spaces
    cleaned = cleaned.rstrip(". ")

    if not cleaned:
        cleaned = "video"

    # Check for reserved Windows filenames
    base_stem = Path(cleaned).stem.upper()
    if base_stem in RESERVED_NAMES:
        cleaned = f"_{cleaned}"

    # Truncate if too long (keeping room for extension)
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip(". ")

    return cleaned


def get_unique_filepath(directory: Path | str, base_name: str, extension: str = ".mp4") -> Path:
    """
    Ensure the filepath is unique by appending ' (1)', ' (2)', etc., if it already exists.
    """
    directory = Path(directory)
    if not extension.startswith("."):
        extension = f".{extension}"

    sanitized_base = sanitize_filename(base_name)
    target = directory / f"{sanitized_base}{extension}"

    counter = 1
    while target.exists():
        target = directory / f"{sanitized_base} ({counter}){extension}"
        counter += 1

    return target


def get_default_download_directory() -> Path:
    """
    Return a sensible default directory for downloads (Videos or Downloads folder).
    """
    user_home = Path.home()
    videos_dir = user_home / "Videos"
    downloads_dir = user_home / "Downloads"

    if videos_dir.exists() and os.access(videos_dir, os.W_OK):
        return videos_dir
    if downloads_dir.exists() and os.access(downloads_dir, os.W_OK):
        return downloads_dir
    return user_home


def check_disk_space(path: Path | str, required_bytes: int = 100 * 1024 * 1024) -> Tuple[bool, int]:
    """
    Check if the target directory has enough disk space.
    Returns (has_enough, free_bytes).
    """
    target = Path(path)
    # Check parent if path doesn't exist yet
    while not target.exists() and target.parent != target:
        target = target.parent

    try:
        usage = shutil.disk_usage(str(target))
        return (usage.free >= required_bytes, usage.free)
    except Exception:
        # Default to True if can't determine
        return (True, 0)


def check_dir_writable(path: Path | str) -> bool:
    """Check if a directory is writable."""
    try:
        p = Path(path)
        p.mkdir(parents=True, exist_ok=True)
        test_file = p / f".waveloader_perm_test_{os.getpid()}"
        test_file.touch(exist_ok=True)
        test_file.unlink(missing_ok=True)
        return True
    except Exception:
        return False


def get_ffmpeg_path() -> str | None:
    """
    Find FFmpeg binary path.
    1. Check bundled PyInstaller _MEIPASS / executable folder
    2. Check environment / PATH
    3. Check common winget / system locations
    """
    # 1. Bundled with PyInstaller
    if getattr(sys, "frozen", False):
        base_dir = Path(getattr(sys, "_MEIPASS", sys.executable)).parent
        bundled_ffmpeg = base_dir / "bin" / "ffmpeg.exe"
        if bundled_ffmpeg.exists():
            return str(bundled_ffmpeg)
        bundled_root = base_dir / "ffmpeg.exe"
        if bundled_root.exists():
            return str(bundled_root)

    # 2. Check shutil.which
    which_ffmpeg = shutil.which("ffmpeg")
    if which_ffmpeg:
        return which_ffmpeg

    # 3. Check common Windows winget / chocolatey / local paths
    local_app_data = os.getenv("LOCALAPPDATA", "")
    if local_app_data:
        winget_pattern = Path(local_app_data) / "Microsoft" / "WinGet" / "Packages"
        if winget_pattern.exists():
            for p in winget_pattern.glob("**/ffmpeg.exe"):
                return str(p)

    return None
