@echo off
setlocal
title Mazin Engineering Standard (MES) v3.6.0 — One-Click Installer
echo ====================================================================
echo  Installing Mazin Engineering Standard (MES) v3.6.0 + Antigravity Plugin
echo ====================================================================
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Installation failed with exit code %ERRORLEVEL%.
    echo Make sure Python 3.10+ is installed and available on PATH.
    pause
    exit /b %ERRORLEVEL%
)
echo.
echo [SUCCESS] MES is installed. Open a new terminal and run: mes doctor
pause
exit /b 0
