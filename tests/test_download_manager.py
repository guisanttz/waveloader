"""
Tests for DownloadManager functionality.
"""

from pathlib import Path
from app.models.download_options import DownloadOptions
from app.models.download_status import DownloadState
from app.services.download_manager import DownloadManager


def test_download_manager_cancellation():
    manager = DownloadManager()
    assert manager._cancelled is False
    manager.cancel()
    assert manager._cancelled is True


def test_download_manager_missing_filepath():
    manager = DownloadManager()
    opts = DownloadOptions(
        url="https://youtube.com/watch?v=dummy",
        final_filepath=None,
    )
    events = []
    success, err, final = manager.download(opts, progress_callback=lambda p: events.append(p))
    assert success is False
    assert "Caminho de destino não configurado" in err
