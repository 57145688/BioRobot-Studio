@echo off
setlocal
cd /d "%~dp0"
if not exist "..\BioSoft-Core\.venv-qt\Scripts\pythonw.exe" (
  echo Optional Qt environment missing. Run BioSoft-Core Setup_Qt_Workbench.ps1 first.
  pause
  exit /b 1
)
start "" "..\BioSoft-Core\.venv-qt\Scripts\pythonw.exe" "%~dp0studio.py" --qt
