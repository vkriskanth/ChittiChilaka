# Change log

One entry per step, oldest first. Each step is also one git commit.
The starting point was an empty repository.

## Step 1: Skeleton
- Added: `.gitignore`, `docs/PLAN.md`, `CHANGELOG.md`
- Does: records the plan and keeps `.venv/` and `data/` out of git
- Next: Step 2, environment and packages

## Step 2: Environment and setup scripts
- Added: `requirements.txt`, `setup.bat`, `run.bat`, `app.py` (empty home page)
- Does: installs everything into `.venv`, including ffmpeg and the JavaScript
  runtime yt-dlp needs. Nothing is installed into the system Python.
- Check: ran `setup.bat`; PyTorch 2.11 sees the RTX 5070; home page loads without errors
- Note: from PowerShell run it as `.\setup.bat`
- Next: Step 3, YouTube download

## Step 3: YouTube download
- Added: `chitti/media.py` (ffmpeg helpers), `chitti/download.py`
- Does: turns a video link into `original.mp3`, with title and length
- Check: downloaded a copyright-free NCS track (208 s, 5 MB MP3)
- Problem found: the first try got "403 Forbidden" and the next one worked, so
  downloads now retry up to 3 times
- Next: Step 4, vocal separation

## Step 4: Vocal separation
- Added: `chitti/separate.py`
- Does: splits a song into `vocals.mp3` and `instrumental.mp3` with Demucs
- Why: the game and karaoke both need the music without the singer
- Check: 208 s song split on the GPU in 21 s (including first model download);
  all three files are 208 s long. Listening quality still needs your ears.
- Note: the model is stored in `data/models`
- Next: Step 5, library storage

## Step 5: Song library storage
- Added: `chitti/library.py`, `tests/test_library.py`
- Does: one folder per song with `song.json`; guesses song and movie names from
  the YouTube title; runs download, split and save in one call
- Check: tests for save, load, delete and name guessing pass
- Next: Step 6, Song Library screen

## Step 6: Song Library screen
- Added: `pages/1_Song_Library.py`
- Does: paste links, prepare songs, preview instrumental and original, edit
  title, movie and language, delete
- Check: added the NCS test track through the screen with no errors
- Also: hid the download progress noise in the terminal
- Next: Step 7, game rules

## Step 7: Game rules
- Added: `chitti/game.py`, `tests/test_game.py`
- Does: equal turns per team, no repeated songs, 10 points on your own turn and
  5 for a steal, random clip position, scores saved to `data/game.json`
- Check: 9 game tests pass
- Next: Step 8, Guess the Song screen

## Step 8: Guess the Song screen
- Added: `pages/2_Guess_the_Song.py`
- Does: team setup, instrumental clip, one button per team, answer reveal with
  the original singing, scoreboard, score correction, winner screen. A browser
  refresh keeps the scores.
- Changed from plan: clips are cut with ffmpeg and played with Streamlit's own
  player, so no custom player is needed here
- Check: played a 2-team mock game through the screen; scores were 10 + 5 as expected
- Next: Step 9, lyrics

## Step 9: Lyrics
- Added: `chitti/lyrics.py`, `chitti/players.py`, `components/tap.js`,
  `components/player.css`, `tests/test_lyrics.py`, a Lyrics tab in Song Library
- Does: search LRCLIB, paste and edit, tap the space bar to time each line,
  show Telugu and Hindi in English letters
- Check: search returned 12 results for Samajavaragamana and 19 for Kesariya,
  none for Butta Bomma (paste those); tap timer saved 4 timed lines in Edge
- Fixed: the Hindi nasal mark appeared as "~" in English letters
- Next: Step 10, karaoke screen

## Step 10: Karaoke screen
- Added: `pages/3_Karaoke.py`, `components/karaoke.js`
- Does: highlights the current line over the instrumental, countdown before the
  first line, English-letters switch, full screen, shift and save lyric timing
- Check: in Edge the right line showed at each point and a saved +1.0 s shift
  was written to the song
- Next: Step 11, polish and README

## Step 11: Polish and README
- Added: `README.md`, `.streamlit/config.toml`
- Does: named menu with a home page, no first-run email question, clearer counts
- Check: every page opened in Edge with no errors; 15 tests pass; test song removed
- Not yet checked: a Telugu song from your own links, how the clips and
  instrumentals sound, and a rehearsal on the TV or speakers you will use
