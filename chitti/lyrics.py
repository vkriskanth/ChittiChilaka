"""Step 9: timed lyrics. LRC parsing, LRCLIB search and English-letter display."""
import re

import requests

LRCLIB = "https://lrclib.net/api/search"
STAMP = re.compile(r"\[(\d+):(\d+(?:\.\d+)?)\]")


def parse_lrc(text: str) -> list[tuple[float, str]]:
    """'[01:02.50] line' -> [(62.5, 'line')], sorted by time."""
    lines = []
    for raw in text.splitlines():
        stamps = STAMP.findall(raw)
        words = STAMP.sub("", raw).strip()
        for minutes, seconds in stamps:
            lines.append((int(minutes) * 60 + float(seconds), words))
    return sorted(lines, key=lambda line: line[0])


def to_lrc(lines: list[tuple[float, str]]) -> str:
    out = []
    for time, words in lines:
        hundredths = round(max(time, 0) * 100)
        minutes, rest = divmod(hundredths, 6000)
        out.append(f"[{minutes:02d}:{rest / 100:05.2f}] {words}")
    return "\n".join(out)


def shift(text: str, seconds: float) -> str:
    """Move every line later (positive) or earlier (negative)."""
    return to_lrc([(t + seconds, words) for t, words in parse_lrc(text)])


def search(query: str) -> list[dict]:
    """Timed lyrics from LRCLIB. Only the search words are sent."""
    response = requests.get(
        LRCLIB, params={"q": query}, timeout=15,
        headers={"User-Agent": "karaoke-party-app/1.0"},
    )
    response.raise_for_status()
    return [
        {"title": r.get("trackName", ""), "artist": r.get("artistName", ""),
         "album": r.get("albumName", ""), "duration": r.get("duration") or 0,
         "lyrics": r["syncedLyrics"]}
        for r in response.json() if r.get("syncedLyrics")
    ]


# IAST letters -> the spellings people actually type in chat.
PLAIN = {"ā": "aa", "ī": "ee", "ū": "oo", "ē": "e", "ō": "o", "ṭ": "t", "ḍ": "d",
         "ṇ": "n", "ś": "sh", "ṣ": "sh", "ṛ": "ru", "ṝ": "ru", "ḷ": "l", "ḻ": "l",
         "ṅ": "n", "ñ": "n", "ḥ": "h", "ṟ": "r"}


def romanize(line: str) -> str:
    """Telugu or Devanagari text in English letters. Other text is unchanged."""
    from indic_transliteration import sanscript

    def convert(match: re.Match) -> str:
        word = match.group(0)
        script = sanscript.TELUGU if "\u0c00" <= word[0] <= "\u0c7f" else sanscript.DEVANAGARI
        out = sanscript.transliterate(word, script, sanscript.IAST)
        # Hindi drops the final 'a' of a word (काम is "kaam", not "kaama").
        if script == sanscript.DEVANAGARI and len(word) > 1 and "\u0915" <= word[-1] <= "\u0939":
            out = out.removesuffix("a")
        out = out.replace("c", "ch")
        # The dot (anusvara) sounds like n before most consonants, else m.
        out = re.sub(r"ṃ(?=[kgcjtdṭḍn])", "n", out).replace("ṃ", "m").replace("m̐", "n").replace("~", "n")
        return "".join(PLAIN.get(ch, ch) for ch in out)

    return re.sub(r"[\u0900-\u0963\u0966-\u097f\u0c00-\u0c7f\u200c\u200d]+", convert, line)
