@echo off
chcp 65001 >nul
cd /d "%~dp0"
"app\python\python.exe" "app\launcher.py" stop
timeout /t 3 >nul
