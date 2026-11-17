"""
Tests for path utilities and filename sanitization.
"""

from pathlib import Path
from app.utils.path_utils import (
    check_dir_writable,
    get_unique_filepath,
    sanitize_filename,
)


def test_sanitize_filename():
    assert sanitize_filename("Normal Video Title") == "Normal Video Title"
    assert sanitize_filename('Bad: <Title> *with* "quotes" / slash \\ and | pipe ?') == "Bad Title with quotes  slash  and  pipe"
    assert sanitize_filename("CON") == "_CON"
    assert sanitize_filename("PRN") == "_PRN"
    assert sanitize_filename("PRN.mp4") == "_PRN.mp4"
    assert sanitize_filename("trailing dots...") == "trailing dots"
    assert sanitize_filename("") == "video"


def test_get_unique_filepath(tmp_path):
    f1 = get_unique_filepath(tmp_path, "my_video", ".mp4")
    assert f1.name == "my_video.mp4"
    f1.touch()

    f2 = get_unique_filepath(tmp_path, "my_video", ".mp4")
    assert f2.name == "my_video (1).mp4"
    f2.touch()

    f3 = get_unique_filepath(tmp_path, "my_video", ".mp4")
    assert f3.name == "my_video (2).mp4"


def test_check_dir_writable(tmp_path):
    assert check_dir_writable(tmp_path) is True
