# ChittiChilaka plan

A party app with two modes: **Guess the Song** and **Karaoke**. Songs are mainly
Telugu, with some Hindi and English.

Songs are prepared before the event and played from local files:

YouTube link -> download audio (yt-dlp) -> split vocals and instrumental (Demucs)
-> timed lyrics -> library

## Choices

- UI: Streamlit, with a small HTML/JavaScript player for clips and lyrics.
- Storage: one folder per song with a `song.json`. No database.
- Lyrics: LRCLIB first, otherwise paste and tap to time each line. Lyrics are kept
  as entered, with a switch to show them in English letters.
- Everything installs into `.venv`; the system Python is not touched.

## Steps

1. Skeleton, plan, change log, git ignore rules
2. Virtual environment, packages, setup and run scripts
3. YouTube download
4. Vocal separation
5. Song library storage
6. Song Library screen
7. Game logic with tests
8. Guess the Song screen and player
9. Lyrics fetch and tap to sync
10. Karaoke screen
11. Polish and README
