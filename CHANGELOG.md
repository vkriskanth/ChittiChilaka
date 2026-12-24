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
