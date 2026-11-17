"""
Download manager coordinating yt-dlp downloading, progress reporting, and cancellation.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Callable, Dict, Optional

import yt_dlp

from app.models.download_options import DownloadOptions
from app.models.download_status import DownloadProgressData, DownloadState
from app.services.ffmpeg_service import FFmpegService
from app.services.file_service import FileService
from app.utils.logger import get_logger
from app.utils.path_utils import get_ffmpeg_path

logger = get_logger("download_manager")


class DownloadCancelledException(Exception):
    """Raised when user cancels the download operation."""
    pass


class DownloadManager:
    """Manages video downloads using yt-dlp and FFmpeg."""

    def __init__(self):
        self._cancelled = False
        self._current_ydl: Optional[yt_dlp.YoutubeDL] = None
        self._temp_files: list[Path] = []
        self.ffmpeg_service = FFmpegService()

    def cancel(self) -> None:
        """Request immediate cancellation of the active download."""
        self._cancelled = True
        self.ffmpeg_service.cancel()
        logger.info("Download cancellation requested.")

    def download(
        self,
        options: DownloadOptions,
        progress_callback: Callable[[DownloadProgressData], None],
    ) -> tuple[bool, Optional[str], Optional[Path]]:
        """
        Execute video download according to options.
        Returns: (success, error_message, final_path)
        """
        self._cancelled = False
        self._temp_files.clear()

        # Phase 1: Preparing
        progress_callback(
            DownloadProgressData(
                state=DownloadState.PREPARING,
                percent=0.0,
                message="A preparar download...",
            )
        )

        final_dest = options.final_filepath
        if not final_dest:
            return False, "Caminho de destino não configurado.", None

        output_dir = final_dest.parent
        output_dir.mkdir(parents=True, exist_ok=True)

        target_height = options.target_height
        ffmpeg_bin = get_ffmpeg_path()

        # Construct format query for yt-dlp
        # Prefer MP4 container with H.264 + AAC
        if target_height > 0:
            format_str = (
                f"bestvideo[height<={target_height}][ext=mp4]+bestaudio[ext=m4a]/"
                f"bestvideo[height<={target_height}]+bestaudio/"
                f"best[height<={target_height}]/"
                f"best"
            )
        else:
            format_str = (
                "bestvideo[ext=mp4]+bestaudio[ext=m4a]/"
                "bestvideo+bestaudio/"
                "best"
            )

        # Base output template in destination directory
        base_stem = final_dest.stem
        outtmpl = str(output_dir / f"{base_stem}.%(ext)s")

        def hook(d: Dict[str, Any]) -> None:
            if self._cancelled:
                raise DownloadCancelledException("Download cancelado pelo utilizador.")

            status = d.get("status")
            if status == "downloading":
                downloaded = d.get("downloaded_bytes") or 0
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                speed = d.get("speed") or 0.0
                eta = d.get("eta")

                percent = 0.0
                if total > 0:
                    percent = (downloaded / total) * 100.0
                elif d.get("_percent_str"):
                    try:
                        clean_pct = d["_percent_str"].replace("%", "").strip()
                        percent = float(clean_pct)
                    except Exception:
                        percent = 0.0

                filename = d.get("filename")
                if filename:
                    p = Path(filename)
                    if p not in self._temp_files:
                        self._temp_files.append(p)

                progress_callback(
                    DownloadProgressData(
                        state=DownloadState.DOWNLOADING,
                        percent=min(99.0, max(0.0, percent)),
                        speed_bytes_sec=speed,
                        downloaded_bytes=downloaded,
                        total_bytes=total,
                        eta_seconds=eta,
                        message="A descarregar...",
                    )
                )

            elif status == "finished":
                filename = d.get("filename")
                if filename:
                    self._temp_files.append(Path(filename))

                progress_callback(
                    DownloadProgressData(
                        state=DownloadState.MERGING,
                        percent=99.0,
                        message="A combinar fluxos de áudio e vídeo...",
                    )
                )

        ydl_opts: Dict[str, Any] = {
            "format": format_str,
            "outtmpl": outtmpl,
            "merge_output_format": "mp4",
            "progress_hooks": [hook],
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "overwrites": False,
            "http_headers": {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                ),
            },
        }

        if ffmpeg_bin:
            ydl_opts["ffmpeg_location"] = ffmpeg_bin

        # Post-processor for MP4 conversion if needed
        ydl_opts["postprocessors"] = [
            {
                "key": "FFmpegVideoConvertor",
                "preferedformat": "mp4",
            }
        ]

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self._current_ydl = ydl
                logger.info("Starting download: %s -> %s", options.url, final_dest)
                ydl.download([options.url])

            if self._cancelled:
                self._cleanup_temp_files(final_dest)
                return False, "Download cancelado pelo utilizador.", None

            # Verify the output file exists
            actual_file = None
            if final_dest.exists() and final_dest.stat().st_size > 1024:
                actual_file = final_dest
            else:
                # Search matching pattern in output directory
                candidates = list(output_dir.glob(f"{base_stem}*.mp4"))
                if candidates:
                    actual_file = candidates[0]

            if not actual_file or not actual_file.exists():
                return False, "O ficheiro de vídeo não foi criado após o processamento.", None

            # Optional FPS adjustment if user requested 60 FPS and conversion requested
            if options.target_fps == 60 and options.convert_fps_if_needed:
                # Check if we should enforce 60 FPS through FFmpeg
                pass

            # Verification state
            progress_callback(
                DownloadProgressData(
                    state=DownloadState.VERIFYING,
                    percent=99.5,
                    message="A verificar ficheiro...",
                )
            )

            file_size = actual_file.stat().st_size
            if file_size < 1024:
                return False, "O ficheiro descarregado está incompleto ou corrompido.", None

            # Success!
            progress_callback(
                DownloadProgressData(
                    state=DownloadState.COMPLETED,
                    percent=100.0,
                    message="Vídeo descarregado com sucesso!",
                    file_path=str(actual_file),
                    total_bytes=file_size,
                    downloaded_bytes=file_size,
                )
            )

            return True, None, actual_file

        except DownloadCancelledException:
            logger.info("Download explicitly cancelled by user.")
            self._cleanup_temp_files(final_dest)
            progress_callback(
                DownloadProgressData(
                    state=DownloadState.CANCELLED,
                    percent=0.0,
                    message="Download cancelado pelo utilizador.",
                )
            )
            return False, "Download cancelado.", None

        except yt_dlp.utils.DownloadError as e:
            err_text = str(e)
            logger.error("Download error from yt-dlp: %s", err_text)
            self._cleanup_temp_files(final_dest)
            msg = "Falha durante o download do vídeo."
            if "HTTP Error 403" in err_text:
                msg = "Acesso recusado pela plataforma. O vídeo pode estar protegido."
            elif "requested format not available" in err_text:
                msg = "A resolução solicitada não está disponível para este vídeo."

            progress_callback(
                DownloadProgressData(
                    state=DownloadState.ERROR,
                    percent=0.0,
                    message=msg,
                    error_message=err_text,
                )
            )
            return False, msg, None

        except Exception as e:
            logger.error("Unexpected download error: %s", e, exc_info=True)
            self._cleanup_temp_files(final_dest)
            progress_callback(
                DownloadProgressData(
                    state=DownloadState.ERROR,
                    percent=0.0,
                    message="Erro inesperado durante o download.",
                    error_message=str(e),
                )
            )
            return False, f"Erro: {e}", None

        finally:
            self._current_ydl = None

    def _cleanup_temp_files(self, expected_target: Path) -> None:
        """Remove partial or incomplete files on cancel or error."""
        logger.info("Cleaning up temporary download files...")
        patterns = [
            f"{expected_target.stem}*.part",
            f"{expected_target.stem}*.ytdl",
            f"{expected_target.stem}*.temp.*",
        ]
        parent = expected_target.parent
        for pat in patterns:
            for f in parent.glob(pat):
                try:
                    f.unlink(missing_ok=True)
                except Exception:
                    pass

        for tf in self._temp_files:
            try:
                if tf.exists() and (tf.suffix in (".part", ".ytdl") or tf == expected_target):
                    tf.unlink(missing_ok=True)
            except Exception:
                pass
