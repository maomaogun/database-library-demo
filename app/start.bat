@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Campus Resource System - do not close this window
echo ==================================================
echo   Campus Resource System (FastAPI + MS Access)
echo ==================================================
set "PYEXE=%~dp0python\python.exe"
if not exist "%PYEXE%" (
  echo [!] python folder is missing. Copy the WHOLE folder, not just this file.
  goto demo
)
"%PYEXE%" check_env.py
if errorlevel 2 goto demo
if errorlevel 1 goto fail
echo.
echo Server running at http://127.0.0.1:8000
echo Close this window to stop the server.
"%PYEXE%" run.py
pause
exit /b 0
:demo
echo.
echo This computer cannot open the Access database.
echo Opening the offline demo version instead...
start "" "%~dp0demo_offline.html"
pause
exit /b 0
:fail
echo.
echo Failed. Please check the messages above.
pause
exit /b 1
