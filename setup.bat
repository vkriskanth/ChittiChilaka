@echo off
rem One-time setup. Everything goes into .venv inside this folder.
cd /d "%~dp0"
if not exist .venv python -m venv .venv || goto :fail
set PY=.venv\Scripts\python.exe
%PY% -m pip install --upgrade pip || goto :fail

rem NVIDIA GPU: CUDA build of PyTorch. Otherwise the CPU build (slower).
where nvidia-smi >nul 2>nul
if %errorlevel%==0 (
  %PY% -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128 || goto :fail
) else (
  %PY% -m pip install torch torchaudio || goto :fail
)
%PY% -m pip install -r requirements.txt || goto :fail
%PY% -c "import static_ffmpeg; static_ffmpeg.add_paths()" || goto :fail
echo.
echo Setup complete. Start the app with run.bat
exit /b 0

:fail
echo.
echo Setup failed. See the error above.
exit /b 1
