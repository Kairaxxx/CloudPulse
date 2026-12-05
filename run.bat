@echo off
REM ---------------------------------------------------------------------------
REM  CloudPulse - launch script
REM  Double-click this file to start the app.
REM ---------------------------------------------------------------------------
setlocal
cd /d "%~dp0"

if not exist "venv\Scripts\pythonw.exe" (
    echo [CloudPulse] Local virtual environment not found.
    echo [CloudPulse] Creating it now - this happens only once...
    python -m venv venv || (
        echo [CloudPulse] Could not create venv. Is Python installed?
        pause
        exit /b 1
    )
    "venv\Scripts\python.exe" -m pip install --upgrade pip
    "venv\Scripts\python.exe" -m pip install -r requirements.txt || (
        echo [CloudPulse] Dependency install failed.
        pause
        exit /b 1
    )
)

start "" "venv\Scripts\pythonw.exe" "main.py" %*
endlocal
