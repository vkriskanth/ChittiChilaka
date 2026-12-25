"""Step 5: the song library. One folder per song, described by song.json."""
import json
import re
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path

SONGS_DIR = Path(__file__).resolve().parent.parent / "data" / "songs"
LANGUAGES = ["Telugu", "Hindi", "English"]

# Words YouTube titles carry that are not part of the song name.
NOISE = re.compile(
    r"\b(full|video|audio|song|songs|lyrical|lyrics|official|hd|4k|telugu|hindi|with)\b",
    re.IGNORECASE,
)


@dataclass
class Song:
    id: str
    title: str
    movie: str = ""
    language: str = "Telugu"
    url: str = ""
    duration: float = 0.0
    lyrics: str = ""  # LRC text: [mm:ss.xx] line

    @property
    def folder(self) -> Path:
        return SONGS_DIR / self.id

    @property
    def original(self) -> Path:
        return self.folder / "original.mp3"

    @property
    def instrumental(self) -> Path:
        return self.folder / "instrumental.mp3"

    @property
    def ready(self) -> bool:
        return self.original.exists() and self.instrumental.exists()


def guess_names(video_title: str) -> tuple[str, str]:
    """Best guess at (song title, movie) from a YouTube title. The user can edit it."""
    parts = []
    for part in re.split(r"[|\-–—:]", video_title):
        cleaned = NOISE.sub("", re.sub(r"[\(\[].*?[\)\]]", "", part))
        cleaned = " ".join(cleaned.split())
        if cleaned:
            parts.append(cleaned)
    if not parts:
        return video_title.strip(), ""
    return parts[0], parts[1] if len(parts) > 1 else ""


def save(song: Song) -> None:
    song.folder.mkdir(parents=True, exist_ok=True)
    temp = song.folder / "song.json.tmp"
    temp.write_text(json.dumps(asdict(song), ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(song.folder / "song.json")


def load(song_id: str) -> Song:
    text = (SONGS_DIR / song_id / "song.json").read_text(encoding="utf-8")
    return Song(**json.loads(text))


def all_songs() -> list[Song]:
    if not SONGS_DIR.exists():
        return []
    songs = [load(p.parent.name) for p in SONGS_DIR.glob("*/song.json")]
    return sorted(songs, key=lambda s: s.title.lower())


def delete(song_id: str) -> None:
    folder = SONGS_DIR / song_id
    if song_id and folder.parent == SONGS_DIR and folder.exists():
        shutil.rmtree(folder)


def add_from_youtube(url: str, language: str = "Telugu", progress=lambda message: None) -> Song:
    """The whole preparation: download, split, save."""
    from . import download, separate

    progress("Reading video details")
    info = download.video_info(url)
    title, movie = guess_names(info["title"])
    song = Song(id=info["id"], title=title, movie=movie, language=language,
                url=url, duration=info["duration"])
    if (song.folder / "song.json").exists() and load(song.id).ready:
        progress("Already in the library")
        return load(song.id)

    progress("Downloading audio")
    download.download_audio(url, song.folder)
    progress(f"Separating vocals from music on {separate.device_name()}")
    separate.split(song.original, song.folder)
    save(song)
    return song
