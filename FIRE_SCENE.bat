@echo off
setlocal
cd /d "%~dp0"
if exist "Seal.exe" (
    "Seal.exe" --fire-scene
) else (
    call START_GAME.bat --fire-scene
)
