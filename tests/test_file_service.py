"""
Tests for FileService operations.
"""

from pathlib import Path
from app.services.file_service import FileService


def test_prepare_destination(tmp_path):
    final_path, err = FileService.prepare_destination(
        dest_folder=tmp_path,
        raw_filename="meu_video_teste",
        video_title="Título Padrão",
        extension=".mp4",
    )
    assert err is None
    assert final_path is not None
    assert final_path.name == "meu_video_teste.mp4"
    assert final_path.parent == tmp_path


def test_prepare_destination_fallback_to_title(tmp_path):
    final_path, err = FileService.prepare_destination(
        dest_folder=tmp_path,
        raw_filename="",
        video_title="Video Extra",
        extension=".mp4",
    )
    assert err is None
    assert final_path.name == "Video Extra.mp4"


def test_temp_dir_lifecycle():
    temp_dir = FileService.get_temp_dir()
    assert temp_dir.exists()

    dummy = temp_dir / "test_scratch.tmp"
    dummy.write_text("sample")
    assert dummy.exists()

    FileService.clean_temp_dir()
    assert not dummy.exists()
