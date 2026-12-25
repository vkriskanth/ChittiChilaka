"""Step 4: split a song into vocals.mp3 and instrumental.mp3 with Demucs."""
import os
from functools import lru_cache
from pathlib import Path

from .media import decode, encode_mp3

MODEL = "htdemucs"
MODEL_DIR = Path(__file__).resolve().parent.parent / "data" / "models"


@lru_cache(maxsize=1)
def _load_model():
    # Keep the downloaded model inside the project, not in the user profile.
    os.environ.setdefault("HF_HUB_CACHE", str(MODEL_DIR))
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    from demucs.pretrained import get_model

    model = get_model(MODEL)
    model.eval()
    return model


def device_name() -> str:
    import torch

    return "cuda" if torch.cuda.is_available() else "cpu"


def split(source: Path, folder: Path) -> tuple[Path, Path]:
    import torch
    from demucs.apply import apply_model

    model = _load_model()
    audio = torch.from_numpy(decode(source, model.samplerate))

    # Demucs expects roughly normalised input; undo the scaling afterwards.
    reference = audio.mean(0)
    mean, std = reference.mean(), reference.std() + 1e-8
    normalised = (audio - mean) / std

    with torch.no_grad():
        stems = apply_model(model, normalised[None], device=device_name(),
                            split=True, overlap=0.25)[0]
    stems = stems.cpu() * std + mean

    voice_index = model.sources.index("vocals")
    vocals = stems[voice_index]
    instrumental = stems.sum(0) - vocals

    paths = folder / "vocals.mp3", folder / "instrumental.mp3"
    for stem, path in zip((vocals, instrumental), paths):
        peak = float(stem.abs().max())
        if peak > 1:
            stem = stem / peak
        encode_mp3(stem.numpy(), path, model.samplerate)
    return paths
