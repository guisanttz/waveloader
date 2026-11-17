"""
FFmpeg processing service for remuxing, merging, and optional FPS conversion.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from app.utils.logger import get_logger
from app.utils.path_utils import get_ffmpeg_path

logger = get_logger("ffmpeg_service")


class FFmpegService:
    """Handles external FFmpeg media operations securely."""

    def __init__(self, ffmpeg_bin: Optional[str] = None):
        self.ffmpeg_path = ffmpeg_bin or get_ffmpeg_path()
        self._current_process: Optional[subprocess.Popen] = None
        self._cancelled = False

    def is_available(self) -> bool:
        """Check if FFmpeg binary is located and executable."""
        if not self.ffmpeg_path:
            return False
        try:
            res = subprocess.run(
                [self.ffmpeg_path, "-version"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
                timeout=5,
            )
            return res.returncode == 0
        except Exception as e:
            logger.warning("FFmpeg test execution failed: %s", e)
            return False

    def cancel(self) -> None:
        """Terminate active FFmpeg process if running."""
        self._cancelled = True
        if self._current_process and self._current_process.poll() is None:
            logger.info("Terminating running FFmpeg process...")
            try:
                self._current_process.terminate()
                self._current_process.wait(timeout=3)
            except Exception:
                try:
                    self._current_process.kill()
                except Exception:
                    pass

    def convert_or_remux(
        self,
        input_file: Path,
        output_file: Path,
        target_fps: Optional[int] = None,
        progress_callback: Optional[Callable[[str], None]] = None,
    ) -> Tuple[bool, Optional[str]]:
        """
        Convert or remux input file to standard MP4 (H.264 + AAC).
        If target_fps is specified and differs from original, interpolate/adjust with fps filter.
        """
        if not self.ffmpeg_path:
            return False, "FFmpeg não está instalado ou acessível."

        self._cancelled = False

        cmd: List[str] = [
            self.ffmpeg_path,
            "-y",  # Overwrite temp output
            "-i", str(input_file),
        ]

        if target_fps and target_fps == 60:
            # Re-encode video to 60 FPS
            cmd.extend([
                "-vf", "fps=fps=60",
                "-c:v", "libx264",
                "-preset", "fast",
                "-crf", "22",
                "-c:a", "aac",
                "-b:a", "192k",
            ])
        else:
            # Fast remux / copy streams when already compatible
            cmd.extend([
                "-c:v", "copy",
                "-c:a", "aac",
            ])

        cmd.extend([
            "-movflags", "+faststart",
            str(output_file),
        ])

        if progress_callback:
            progress_callback("A converter para MP4...")

        logger.info("Executing FFmpeg command: %s", " ".join(cmd[:4]))

        try:
            self._current_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
            )
            _, stderr = self._current_process.communicate()

            if self._cancelled:
                if output_file.exists():
                    output_file.unlink(missing_ok=True)
                return False, "Operação cancelada pelo utilizador."

            if self._current_process.returncode != 0:
                err_msg = stderr.decode("utf-8", errors="ignore")
                logger.error("FFmpeg conversion error: %s", err_msg[-500:])

                # Fallback: full re-encode if fast remux failed
                return self._fallback_full_reencode(input_file, output_file)

            return True, None

        except Exception as e:
            logger.error("FFmpeg exception: %s", e)
            return False, f"Falha no processamento FFmpeg: {e}"
        finally:
            self._current_process = None

    def _fallback_full_reencode(self, input_file: Path, output_file: Path) -> Tuple[bool, Optional[str]]:
        """Fallback complete transcode using H.264 and AAC."""
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", str(input_file),
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23",
            "-c:a", "aac",
            "-b:a", "192k",
            "-movflags", "+faststart",
            str(output_file),
        ]
        try:
            proc = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
                timeout=300,
            )
            if proc.returncode == 0:
                return True, None
            return False, "Erro ao recodificar vídeo com FFmpeg."
        except Exception as e:
            return False, f"Erro no fallback do FFmpeg: {e}"
