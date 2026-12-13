@echo off
setlocal
title Figure Studio
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-figure-studio.ps1"
if errorlevel 1 (
    pause
    exit /b 1
)
