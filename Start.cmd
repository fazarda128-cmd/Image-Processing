@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto check
py -3.12 -m venv .venv
if errorlevel 1 python -m venv .venv
if errorlevel 1 goto fail
:check
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import cv2,numpy,PIL,matplotlib" >nul 2>&1
if not errorlevel 1 goto run
echo First setup requires internet. Please wait.
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
:run
"%PY%" -m unittest -q
if errorlevel 1 goto fail
echo Keep this window open. Press Ctrl+C to stop.
"%PY%" lab.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Check Python 3.12, internet for first setup and the error above.
echo You can still open Presentation.html for offline slides.
pause
exit /b 1
