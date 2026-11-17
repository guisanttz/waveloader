"""
Platform detection and URL normalization service.
"""

from __future__ import annotations

from typing import Optional, Tuple
from app.utils.validators import detect_platform, is_valid_url


class PlatformDetector:
    """Detects and validates video platform sources."""

    SUPPORTED_PLATFORMS = ("youtube", "tiktok", "instagram")

    @classmethod
    def identify(cls, url: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Validate URL and detect platform.
        Returns: (platform_name, error_message)
        """
        if not url or not url.strip():
            return None, "Por favor insere o link de um vídeo."

        url = url.strip()
        if not is_valid_url(url):
            return None, "O formato do link é inválido. Verifica o endereço e tenta novamente."

        platform = detect_platform(url)
        if not platform:
            return None, (
                "Plataforma não suportada. Apenas links do YouTube, "
                "TikTok e Instagram são aceites."
            )

        return platform, None
