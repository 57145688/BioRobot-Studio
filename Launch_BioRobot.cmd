@echo off
setlocal
cd /d "%~dp0"
if not exist "..\BioSoft-Core\.venv\Scripts\pythonw.exe" (
  echo BioSoft-Core local environment missing.
  pause
  exit /b 1
)
start "" "..\BioSoft-Core\.venv\Scripts\pythonw.exe" "%~dp0studio.py"
