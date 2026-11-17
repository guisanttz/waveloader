"""
Service to extract video metadata and available formats via yt-dlp.
"""

from __future__ import annotations

import io
from typing import Any, Dict, List, Optional, Set, Tuple
import requests
import yt_dlp

from app.models.video_info import VideoInfo
from app.utils.logger import get_logger

logger = get_logger("video_analyzer")


class VideoAnalyzer:
    """Extracts metadata and format options from video URLs using yt-dlp."""

    @staticmethod
    def _get_ydl_options() -> Dict[str, Any]:
        return {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
            "noplaylist": True,
            "extract_flat": False,
            "socket_timeout": 15,
            # Emulate browser user-agent for TikTok / Instagram
            "http_headers": {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                ),
            },
        }

    @classmethod
    def analyze(cls, url: str, platform: str) -> Tuple[Optional[VideoInfo], Optional[str]]:
        """
        Extract video information without downloading.
        Returns: (VideoInfo, error_message)
        """
        ydl_opts = cls._get_ydl_options()
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                logger.info("Extracting info for URL: %s (platform: %s)", url, platform)
                info_dict = ydl.extract_info(url, download=False)
                if not info_dict:
                    return None, "Não foi possível obter dados do vídeo."

                # Handle playlists if accidentally passed
                if "entries" in info_dict and info_dict["entries"]:
                    info_dict = info_dict["entries"][0]

                video_info = cls._parse_info(url, platform, info_dict)
                return video_info, None

        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e)
            logger.warning("yt-dlp download error: %s", error_msg)
            if "Private video" in error_msg or "Sign in" in error_msg:
                return None, "Este vídeo é privado ou requer início de sessão."
            if "Video unavailable" in error_msg or "This video has been removed" in error_msg:
                return None, "O vídeo está indisponível ou foi removido."
            return None, "Falha ao aceder ao vídeo. Verifica se o link está acessível."
        except Exception as e:
            logger.error("Unexpected error analyzing video: %s", e, exc_info=True)
            return None, f"Erro inesperado durante a análise: {e}"

    @classmethod
    def _parse_info(cls, url: str, platform: str, info: Dict[str, Any]) -> VideoInfo:
        """Parse raw yt-dlp dictionary into clean VideoInfo dataclass."""
        title = info.get("title") or "Vídeo sem título"
        video_id = str(info.get("id") or "")
        author = info.get("uploader") or info.get("channel") or info.get("creator") or ""
        duration = info.get("duration")

        # Thumbnail extraction
        thumbnail_url = info.get("thumbnail")
        if not thumbnail_url and "thumbnails" in info and info["thumbnails"]:
            # Pick highest quality thumbnail
            valid_thumbs = [t.get("url") for t in info["thumbnails"] if t.get("url")]
            if valid_thumbs:
                thumbnail_url = valid_thumbs[-1]

        # Analyze formats
        formats = info.get("formats", [])
        avail_heights: Set[int] = set()
        max_fps = 0
        has_60fps = False

        for f in formats:
            # Check if format has video
            vcodec = f.get("vcodec")
            if vcodec and vcodec != "none":
                h = f.get("height")
                if h and isinstance(h, (int, float)) and h > 0:
                    avail_heights.add(int(h))

                fps = f.get("fps")
                if fps and isinstance(fps, (int, float)):
                    if fps > max_fps:
                        max_fps = int(fps)
                    if fps >= 50:
                        has_60fps = True

        orig_w = info.get("width")
        orig_h = info.get("height")
        orig_fps = info.get("fps")

        if orig_h and isinstance(orig_h, (int, float)) and orig_h > 0:
            avail_heights.add(int(orig_h))

        if orig_fps and isinstance(orig_fps, (int, float)):
            if int(orig_fps) > max_fps:
                max_fps = int(orig_fps)
            if int(orig_fps) >= 50:
                has_60fps = True

        # Build human-readable resolution labels
        res_labels = []
        for h in sorted(avail_heights, reverse=True):
            if h >= 2160:
                res_labels.append("4K (2160p)")
            elif h >= 1440:
                res_labels.append("2K (1440p)")
            elif h >= 1080:
                res_labels.append("1080p")
            elif h >= 720:
                res_labels.append("720p")
            elif h >= 480:
                res_labels.append("480p")
            elif h >= 360:
                res_labels.append("360p")
            else:
                res_labels.append(f"{h}p")

        # Deduplicate while preserving order
        unique_labels = list(dict.fromkeys(res_labels))

        orig_res_str = f"{orig_h}p" if orig_h else (unique_labels[0] if unique_labels else "Padrão")
        if orig_h and orig_h >= 2160:
            orig_res_str = "4K (2160p)"
        elif orig_h and orig_h >= 1440:
            orig_res_str = "2K (1440p)"
        elif orig_h and orig_h >= 1080:
            orig_res_str = "1080p (Full HD)"

        avail_fps = [60, 30] if has_60fps else [30]

        max_height = max(avail_heights) if avail_heights else (int(orig_h) if orig_h else 1080)

        return VideoInfo(
            url=url,
            platform=platform,
            video_id=video_id,
            title=title,
            author=author,
            duration=int(duration) if duration else None,
            thumbnail_url=thumbnail_url,
            original_width=int(orig_w) if orig_w else None,
            original_height=int(orig_h) if orig_h else None,
            original_resolution=orig_res_str,
            original_fps=int(orig_fps) if orig_fps else (max_fps if max_fps > 0 else 30),
            available_resolutions=unique_labels,
            available_fps=avail_fps,
            has_60fps=has_60fps,
            max_height=max_height,
            raw_formats=formats,
        )

    @staticmethod
    def fetch_thumbnail_bytes(thumbnail_url: str) -> Optional[bytes]:
        """Download thumbnail bytes with a short timeout."""
        if not thumbnail_url:
            return None
        try:
            resp = requests.get(
                thumbnail_url,
                timeout=8,
                headers={"User-Agent": "Mozilla/5.0"},
            )
            if resp.status_code == 200:
                return resp.content
        except Exception as e:
            logger.warning("Failed to fetch thumbnail image: %s", e)
        return None
