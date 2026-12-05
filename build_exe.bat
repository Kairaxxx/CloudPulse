@echo off
REM ---------------------------------------------------------------------------
REM  CloudPulse - build a standalone Windows .exe (PyInstaller onefile/windowed)
REM
REM  Output: dist\CloudPulse.exe
REM ---------------------------------------------------------------------------
setlocal
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [CloudPulse] venv not found - run run.bat once first, or:
    echo              python -m venv venv ^&^& venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

echo [CloudPulse] Cleaning previous build output...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [CloudPulse] Building CloudPulse.exe (onefile + windowed)...
"venv\Scripts\python.exe" -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onefile ^
    --windowed ^
    --name CloudPulse ^
    --collect-all PyQt6 ^
    --hidden-import core.tweaks.regcommon ^
    --hidden-import core.tweaks.network ^
    --hidden-import core.tweaks.priority ^
    --hidden-import core.tweaks.memory ^
    --hidden-import core.tweaks.privacy ^
    --hidden-import core.tweaks.updates ^
    --hidden-import core.tweaks.cleanup ^
    --hidden-import core.power_plans ^
    --hidden-import core.startup ^
    --hidden-import core.shutdown_timer ^
    --hidden-import core.dnsbench ^
    main.py

if errorlevel 1 (
    echo.
    echo [CloudPulse] BUILD FAILED - see errors above.
    pause
    exit /b 1
)

echo.
echo [CloudPulse] Build complete: dist\CloudPulse.exe
echo [CloudPulse] Copy dist\CloudPulse.exe next to config.json to run it
echo              as a standalone app, or just share the single file.
echo.
pause
endlocal
