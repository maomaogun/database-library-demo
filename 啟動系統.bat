@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "app\python\python.exe" (
  echo [!] app\python\python.exe not found.
  echo     Please extract the WHOLE folder first, then run this file again.
  pause
  exit /b 1
)
"app\python\python.exe" "app\launcher.py" start
if errorlevel 1 pause
