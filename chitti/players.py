"""The two browser-side players (files in components/)."""
import base64
from pathlib import Path

import streamlit as st

from .lyrics import parse_lrc, romanize

FILES = Path(__file__).resolve().parent.parent / "components"


def _read(name: str) -> str:
    return (FILES / name).read_text(encoding="utf-8")


def _audio_url(path: Path) -> str:
    return "data:audio/mpeg;base64," + base64.b64encode(path.read_bytes()).decode()


TAP_HTML = """
<div class="tap">
  <audio controls></audio>
  <div class="now"></div><div class="next"></div>
  <div class="bar">
    <button class="start">▶ Start</button>
    <button class="tap-button">Tap (space)</button>
    <button class="undo">↶ Undo</button>
    <button class="save">Save timing</button>
  </div>
</div>
"""

KARAOKE_HTML = """
<div class="karaoke">
  <div class="stage">
    <div class="line"></div><div class="line current"></div>
    <div class="line"></div><div class="line"></div>
  </div>
  <audio controls></audio>
  <div class="bar">
    <label class="english"><input type="checkbox"> English letters</label>
    <button class="earlier">Lyrics earlier</button>
    <span class="delay"></span>
    <button class="later">Lyrics later</button>
    <button class="keep">Save timing</button>
    <button class="full">⛶ Full screen</button>
  </div>
</div>
"""


def tap_timer(audio: Path, lines: list[str], key: str) -> list[float] | None:
    """Returns one start time per line once the host presses Save."""
    component = st.components.v2.component(
        "chitti_tap", html=TAP_HTML, css=_read("player.css"), js=_read("tap.js"))
    result = component(
        key=key, on_done_change=lambda: None,
        data={"key": f"{key}|{hash(tuple(lines))}", "audio": _audio_url(audio), "lines": lines})
    return result.done


def karaoke(audio: Path, lrc: str, key: str) -> float | None:
    """Plays a song with lyrics. Returns a timing offset if the host saves one."""
    component = st.components.v2.component(
        "chitti_karaoke", html=KARAOKE_HTML, css=_read("player.css"), js=_read("karaoke.js"))
    lines = [{"t": t, "text": words, "plain": romanize(words)} for t, words in parse_lrc(lrc)]
    result = component(
        key=key, on_offset_change=lambda: None,
        data={"key": f"{key}|{audio.name}|{hash(lrc)}", "audio": _audio_url(audio),
              "lines": lines})
    return result.offset
