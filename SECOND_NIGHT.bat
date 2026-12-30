@echo off
setlocal
cd /d "%~dp0"
if exist "Seal.exe" (
    "Seal.exe" --second-night
) else (
    call START_GAME.bat --second-night
)
