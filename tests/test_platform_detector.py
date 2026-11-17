"""
Tests for PlatformDetector service.
"""

from app.services.platform_detector import PlatformDetector


def test_platform_detector_youtube():
    plat, err = PlatformDetector.identify("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert plat == "youtube"
    assert err is None


def test_platform_detector_tiktok():
    plat, err = PlatformDetector.identify("https://www.tiktok.com/@test/video/12345")
    assert plat == "tiktok"
    assert err is None


def test_platform_detector_instagram():
    plat, err = PlatformDetector.identify("https://www.instagram.com/reel/Cx123456/")
    assert plat == "instagram"
    assert err is None


def test_platform_detector_invalid_link():
    plat, err = PlatformDetector.identify("not-a-valid-link")
    assert plat is None
    assert "formato do link é inválido" in err


def test_platform_detector_unsupported():
    plat, err = PlatformDetector.identify("https://www.dailymotion.com/video/x12345")
    assert plat is None
    assert "Plataforma não suportada" in err
