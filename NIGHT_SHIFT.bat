@echo off
setlocal
cd /d "%~dp0"
if exist "Seal.exe" (
    "Seal.exe" --night-shift
) else (
    call START_GAME.bat --night-shift
)
