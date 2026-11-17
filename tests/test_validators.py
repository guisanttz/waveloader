"""
Tests for URL, platform, filename, and directory validators.
"""

from app.utils.validators import (
    detect_platform,
    is_valid_url,
    validate_custom_filename,
    validate_destination_folder,
)


def test_is_valid_url():
    assert is_valid_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ") is True
    assert is_valid_url("http://youtu.be/dQw4w9WgXcQ") is True
    assert is_valid_url("https://www.tiktok.com/@user/video/1234567890123456789") is True
    assert is_valid_url("https://www.instagram.com/reel/C1234567890/") is True

    assert is_valid_url("") is False
    assert is_valid_url("invalid-url") is False
    assert is_valid_url("ftp://example.com/file") is False


def test_detect_platform_youtube():
    assert detect_platform("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "youtube"
    assert detect_platform("https://youtu.be/dQw4w9WgXcQ") == "youtube"
    assert detect_platform("https://m.youtube.com/watch?v=dQw4w9WgXcQ") == "youtube"
    assert detect_platform("https://www.youtube.com/shorts/abcd1234efg") == "youtube"


def test_detect_platform_tiktok():
    assert detect_platform("https://www.tiktok.com/@creator/video/7123456789012345678") == "tiktok"
    assert detect_platform("https://vm.tiktok.com/ZMxxxxxx/") == "tiktok"
    assert detect_platform("https://vt.tiktok.com/ZSxxxxxx/") == "tiktok"


def test_detect_platform_instagram():
    assert detect_platform("https://www.instagram.com/reel/C_xxxxxxx/") == "instagram"
    assert detect_platform("https://www.instagram.com/p/B_xxxxxxx/") == "instagram"
    assert detect_platform("https://www.instagram.com/tv/A_xxxxxxx/") == "instagram"


def test_detect_platform_unsupported():
    assert detect_platform("https://vimeo.com/12345678") is None
    assert detect_platform("https://twitter.com/user/status/123") is None
    assert detect_platform("https://facebook.com/watch/?v=123") is None


def test_validate_custom_filename():
    valid, _ = validate_custom_filename("meu-video_final")
    assert valid is True

    valid, _ = validate_custom_filename("")
    assert valid is True

    valid, msg = validate_custom_filename('video:com"caracteres/invalidos')
    assert valid is False
    assert "caracteres inválidos" in msg


def test_validate_destination_folder(tmp_path):
    valid, _ = validate_destination_folder(tmp_path)
    assert valid is True

    valid, msg = validate_destination_folder(tmp_path / "subfolder_nova")
    assert valid is True

    valid, msg = validate_destination_folder("")
    assert valid is False
