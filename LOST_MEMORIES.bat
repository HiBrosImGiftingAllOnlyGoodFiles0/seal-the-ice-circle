@echo off
setlocal
cd /d "%~dp0"
if exist "Seal.exe" (
    "Seal.exe" --memories
) else (
    call START_GAME.bat --memories
)
