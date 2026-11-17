"""
Download options configuration model.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class DownloadOptions:
    """User chosen options for video download."""
    url: str
    target_height: int = 1080       # 2160 (4K), 1440 (2K), 1080, 720, etc.
    target_fps: int = 60            # 60 or 30
    output_format: str = "mp4"      # always mp4
    destination_folder: Path = Path.home()
    custom_filename: str = ""       # If blank, sanitized video title is used
    final_filepath: Optional[Path] = None
    convert_fps_if_needed: bool = True
