@echo off
setlocal
cd /d "%~dp0"
if exist "venv\Scripts\python.exe" (
  "venv\Scripts\python.exe" telugu\bot.py --preview
) else (
  py telugu\bot.py --preview
)
if errorlevel 1 exit /b 1
start "" "%~dp0telugu_output\Telugu-Preview.html"
