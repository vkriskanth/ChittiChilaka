# 🦜 ChittiChilaka

Two party games on one laptop: **Guess the Song** and **Karaoke**.

## Set up (once)

Needs Python 3.12 and an internet connection. An NVIDIA GPU makes preparing songs
much faster.

Double-click `setup.bat` (in PowerShell: `.\setup.bat`). Everything is installed
into `.venv` inside this folder.

## Start

Double-click `run.bat` (in PowerShell: `.\run.bat`). The app opens in your browser.
Press Ctrl+C in the black window to stop it.

## Before the event

1. **Song Library:** paste YouTube links (one per line), pick the language, press
   *Prepare songs*.
2. Choose each song, fix its title and movie (these are the answers shown in the
   game), and listen to the instrumental. Drop songs where the voice is still loud.
3. For karaoke, open the **Lyrics** tab:
   - Search online, or paste the lyrics (one line of the song per line) and *Save text*.
   - If the lines have no times, open the tap timer, press Start and hit the space
     bar as each line begins.

Do this well before the day. The first song also downloads the separation model.

## Guess the Song

Enter team names, turns per team and clip length. Each turn:

1. Play the clip (instrumental only). *Try a different part* picks another spot.
2. Click the team that got it: 10 points on their own turn, 5 for a steal.
3. The answer appears and the original plays. Press *Next song*.

You need at least one song per team. A browser refresh keeps the scores.

## Karaoke

Pick a song and press play. *Full screen* is best on a TV. If the words run early
or late, use *Lyrics earlier/later*, then *Save timing* (saving restarts the song).

## If something goes wrong

| Problem | Try |
|---|---|
| "403 Forbidden" or download errors | Add the link again. If it keeps failing, update the downloader: `.venv\Scripts\python -m pip install -U "yt-dlp[default]"` |
| Preparing is very slow | The status line should say `cuda`, not `cpu` |
| Online lyrics are wrong or missing | Paste them and use the tap timer |

## A note on songs

YouTube's terms don't allow downloading without permission, and most songs are
copyrighted. Songs are kept in `data/`, which git ignores.

## For developers

Tests: `.venv\Scripts\python -m pytest`. See `docs/PLAN.md` and `CHANGELOG.md`.
