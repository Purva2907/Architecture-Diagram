@echo off
setlocal
cd /d "%~dp0"

set "PY="
for /f "delims=" %%p in ('dir /b /s "%APPDATA%\uv\python\python.exe" 2^>nul') do (
  if not defined PY set "PY=%%p"
)
if not defined PY (
  where py >nul 2>nul && set "PY=py"
)
if not defined PY (
  where python >nul 2>nul && set "PY=python"
)

if not defined PY (
  echo Could not find Python. Please install Python 3.10+ or uv.
  pause
  exit /b 1
)

echo Using Python: %PY%
echo Starting ArchLens at http://127.0.0.1:8765 ...
start "" "http://127.0.0.1:8765"
"%PY%" server.py
pause

