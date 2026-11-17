"""
Data models for video information and format capabilities.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional


@dataclass
class VideoFormatOption:
    """Represents a specific resolution and FPS choice."""
    label: str               # e.g., "1080p (Full HD)", "4K (2160p)"
    resolution_height: int   # e.g. 2160, 1440, 1080, 720, 480, 360
    fps: int                 # 60, 30
    is_available: bool = True
    is_native: bool = True
    note: str = ""           # e.g., "Nativo", "Original", "Processamento necessário"


@dataclass
class VideoInfo:
    """Comprehensive video metadata model extracted from source."""
    url: str
    platform: str
    video_id: str = ""
    title: str = "Sem título"
    author: str = ""
    duration: Optional[int] = None           # seconds
    thumbnail_url: Optional[str] = None
    original_width: Optional[int] = None
    original_height: Optional[int] = None
    original_resolution: str = "Desconhecida"
    original_fps: Optional[int] = None
    available_resolutions: List[str] = field(default_factory=list)
    available_fps: List[int] = field(default_factory=list)
    has_60fps: bool = False
    max_height: int = 0
    raw_formats: List[dict[str, Any]] = field(default_factory=list)

    @property
    def duration_formatted(self) -> str:
        """Format duration into MM:SS or HH:MM:SS."""
        if not self.duration or self.duration <= 0:
            return "--:--"
        hours = self.duration // 3600
        minutes = (self.duration % 3600) // 60
        seconds = self.duration % 60
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"

    @property
    def platform_display(self) -> str:
        names = {
            "youtube": "YouTube",
            "tiktok": "TikTok",
            "instagram": "Instagram",
        }
        return names.get(self.platform.lower(), self.platform.title())
