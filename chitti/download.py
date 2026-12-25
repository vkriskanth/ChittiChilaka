"""Step 3: YouTube link -> original.mp3 plus title and length."""
import shutil
import sys
import time
from pathlib import Path

from .media import ffmpeg_path

ATTEMPTS = 3


def _deno_path() -> str | None:
    """The `deno` package installs its program next to the venv's Python."""
    local = Path(sys.executable).parent / ("deno.exe" if sys.platform == "win32" else "deno")
    return str(local) if local.exists() else shutil.which("deno")


def _options(**extra) -> dict:
    options = {"noplaylist": True, "quiet": True, "noprogress": True,
               "no_warnings": True, **extra}
    deno = _deno_path()
    if deno:
        options["js_runtimes"] = {"deno": {"path": deno}}
    return options


def video_info(url: str) -> dict:
    """Read the title, id and length without downloading."""
    import yt_dlp

    with yt_dlp.YoutubeDL(_options()) as ydl:
        info = ydl.extract_info(url, download=False)
    if info.get("_type") == "playlist":
        raise ValueError("That is a playlist. Paste links to single videos.")
    return {"id": info["id"], "title": info.get("title", info["id"]),
            "duration": float(info.get("duration") or 0)}


def download_audio(url: str, folder: Path) -> Path:
    """Download the best audio of one video to folder/original.mp3."""
    import yt_dlp

    folder.mkdir(parents=True, exist_ok=True)
    options = _options(
        format="bestaudio/best",
        outtmpl=str(folder / "original.%(ext)s"),
        ffmpeg_location=str(Path(ffmpeg_path()).parent),
        postprocessors=[{"key": "FFmpegExtractAudio", "preferredcodec": "mp3",
                         "preferredquality": "192"}],
        overwrites=True,
    )
    # YouTube sometimes refuses a download once and accepts the next try.
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])
            break
        except yt_dlp.utils.DownloadError:
            if attempt == ATTEMPTS:
                raise
            time.sleep(3 * attempt)
    target = folder / "original.mp3"
    if not target.exists():
        raise RuntimeError("Download finished but original.mp3 was not created.")
    return target
