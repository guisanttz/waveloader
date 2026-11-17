"""
Status and progress data models for operations.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class DownloadState(str, Enum):
    IDLE = "idle"
    VALIDATING = "validating"
    ANALYZING = "analyzing"
    PREPARING = "preparing"
    DOWNLOADING = "downloading"
    MERGING = "merging"
    CONVERTING = "converting"
    VERIFYING = "verifying"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ERROR = "error"

    @property
    def display_text(self) -> str:
        messages = {
            DownloadState.IDLE: "Pronto",
            DownloadState.VALIDATING: "A validar link...",
            DownloadState.ANALYZING: "A analisar vídeo...",
            DownloadState.PREPARING: "A preparar download...",
            DownloadState.DOWNLOADING: "A descarregar...",
            DownloadState.MERGING: "A combinar áudio e vídeo...",
            DownloadState.CONVERTING: "A converter...",
            DownloadState.VERIFYING: "A verificar ficheiro...",
            DownloadState.COMPLETED: "Vídeo descarregado com sucesso!",
            DownloadState.CANCELLED: "Download cancelado pelo utilizador.",
            DownloadState.ERROR: "Ocorreu um erro no download.",
        }
        return messages.get(self, "A processar...")


@dataclass
class DownloadProgressData:
    state: DownloadState = DownloadState.IDLE
    percent: float = 0.0
    speed_bytes_sec: float = 0.0
    downloaded_bytes: int = 0
    total_bytes: int = 0
    eta_seconds: Optional[int] = None
    message: str = ""
    file_path: Optional[str] = None
    error_message: Optional[str] = None

    @property
    def speed_display(self) -> str:
        if self.speed_bytes_sec <= 0:
            return ""
        mb = self.speed_bytes_sec / (1024 * 1024)
        if mb >= 1.0:
            return f"{mb:.1f} MB/s"
        kb = self.speed_bytes_sec / 1024
        return f"{kb:.0f} KB/s"

    @property
    def size_display(self) -> str:
        if self.total_bytes <= 0:
            if self.downloaded_bytes > 0:
                mb = self.downloaded_bytes / (1024 * 1024)
                return f"{mb:.1f} MB"
            return ""
        dl_mb = self.downloaded_bytes / (1024 * 1024)
        tot_mb = self.total_bytes / (1024 * 1024)
        return f"{dl_mb:.1f} MB / {tot_mb:.1f} MB"

    @property
    def eta_display(self) -> str:
        if self.eta_seconds is None or self.eta_seconds < 0:
            return ""
        minutes = self.eta_seconds // 60
        seconds = self.eta_seconds % 60
        return f"Restante: {minutes:02d}:{seconds:02d}"
