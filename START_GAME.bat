@echo off
setlocal
cd /d "%~dp0"
title Seal The Ice Circle - Beta 0.9.0 - 2
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
if exist "Seal.exe" (
    "Seal.exe" %*
    exit /b
)
set "RUN=.venv\Scripts\python.exe"
if exist "%RUN%" goto check
set "RUN=python"
python -c "import ursina,panda3d,numpy,PIL; from importlib.metadata import version; assert version('ursina')=='8.3.0'" >nul 2>&1
if not errorlevel 1 goto launch
where py >nul 2>&1
if errorlevel 1 (
    python -m venv .venv
) else (
    py -3 -m venv .venv
)
if errorlevel 1 goto fail
set "RUN=.venv\Scripts\python.exe"
:check
"%RUN%" -c "import ursina,panda3d,numpy,PIL; from importlib.metadata import version; assert version('ursina')=='8.3.0'" >nul 2>&1
if not errorlevel 1 goto launch
"%RUN%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
:launch
"%RUN%" -B main.py %*
if errorlevel 1 goto fail
exit /b 0
:fail
echo Launch failed. Python 3.12 or newer is required.
if "%~1"=="" pause
exit /b 1
