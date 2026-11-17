"""
Tests for SQLite Database and SettingsRepository.
"""

from app.database.database import Database
from app.database.settings_repository import SettingsRepository


def test_database_settings(tmp_path):
    db_file = tmp_path / "test.db"
    db = Database(db_file)

    db.set_setting("theme", "dark")
    assert db.get_setting("theme") == "dark"
    assert db.get_setting("non_existent", "default_val") == "default_val"


def test_database_history(tmp_path):
    db_file = tmp_path / "test_hist.db"
    db = Database(db_file)

    db.add_history(
        title="Teste Vídeo 1",
        url="https://youtube.com/watch?v=123",
        platform="youtube",
        resolution="1080p",
        fps=60,
        file_path="/videos/test1.mp4",
        file_size=1048576,
    )

    history = db.get_history()
    assert len(history) == 1
    assert history[0]["title"] == "Teste Vídeo 1"
    assert history[0]["platform"] == "youtube"
    assert history[0]["resolution"] == "1080p"

    db.clear_history()
    assert len(db.get_history()) == 0


def test_settings_repository(tmp_path):
    db_file = tmp_path / "test_repo.db"
    repo = SettingsRepository(Database(db_file))

    repo.set_preferred_resolution("4K")
    assert repo.get_preferred_resolution() == "4K"

    repo.set_preferred_fps(60)
    assert repo.get_preferred_fps() == 60

    repo.set_auto_open_folder(True)
    assert repo.get_auto_open_folder() is True
