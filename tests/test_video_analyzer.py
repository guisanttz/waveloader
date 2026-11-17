"""
Tests for VideoAnalyzer parsing logic.
"""

from app.services.video_analyzer import VideoAnalyzer


def test_video_analyzer_parse_info():
    mock_info = {
        "id": "abc123xyz",
        "title": "Super Cool Demo",
        "uploader": "TechCreator",
        "duration": 185,
        "thumbnail": "https://example.com/thumb.jpg",
        "width": 1920,
        "height": 1080,
        "fps": 60,
        "formats": [
            {"format_id": "18", "height": 360, "fps": 30, "vcodec": "avc1"},
            {"format_id": "22", "height": 720, "fps": 30, "vcodec": "avc1"},
            {"format_id": "137", "height": 1080, "fps": 60, "vcodec": "avc1"},
        ],
    }

    parsed = VideoAnalyzer._parse_info(
        url="https://youtube.com/watch?v=abc123xyz",
        platform="youtube",
        info=mock_info,
    )

    assert parsed.title == "Super Cool Demo"
    assert parsed.author == "TechCreator"
    assert parsed.duration == 185
    assert parsed.duration_formatted == "03:05"
    assert parsed.original_resolution == "1080p (Full HD)"
    assert parsed.has_60fps is True
    assert 60 in parsed.available_fps
    assert parsed.max_height == 1080
    assert "1080p" in parsed.available_resolutions
    assert "720p" in parsed.available_resolutions
    assert "360p" in parsed.available_resolutions
