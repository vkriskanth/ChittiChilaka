"""Small wrappers around the ffmpeg that lives inside the virtual environment."""
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np


@lru_cache(maxsize=1)
def ffmpeg_path() -> str:
    from static_ffmpeg import run

    ffmpeg, _ffprobe = run.get_or_fetch_platform_executables_else_raise()
    return ffmpeg


def _run(args: list[str], data: bytes | None = None) -> bytes:
    result = subprocess.run(
        [ffmpeg_path(), "-v", "error", *args], input=data, capture_output=True
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode(errors="replace").strip())
    return result.stdout


def decode(path: Path, rate: int = 44100) -> np.ndarray:
    """Audio file -> float32 array shaped (2, samples)."""
    raw = _run(["-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(rate), "-"])
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).T.copy()


def encode_mp3(audio: np.ndarray, path: Path, rate: int = 44100) -> None:
    """float32 array shaped (2, samples) -> MP3 file."""
    interleaved = np.ascontiguousarray(audio.T, dtype=np.float32).tobytes()
    _run(
        ["-y", "-f", "f32le", "-ac", "2", "-ar", str(rate), "-i", "-",
         "-b:a", "192k", str(path)],
        data=interleaved,
    )


def clip(path: Path, start: float, length: float) -> bytes:
    """MP3 bytes of one short part of a song, with a soft fade in and out."""
    fade_out = max(length - 1.0, 0)
    return _run(
        ["-ss", f"{start:.2f}", "-t", f"{length:.2f}", "-i", str(path),
         "-af", f"afade=t=in:d=0.3,afade=t=out:st={fade_out:.2f}:d=1",
         "-map_metadata", "-1", "-f", "mp3", "-"]
    )
