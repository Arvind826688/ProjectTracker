@echo off
REM Project Tracker - Automated Build Script (Windows)
REM This script builds a standalone executable using PyInstaller

setlocal enabledelayedexpansion

echo ===========================================================
echo   Project Tracker - Automated Build Script
echo ===========================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    exit /b 1
)

echo [OK] Python found

REM Check if pip is installed
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] pip is not installed
    exit /b 1
)

echo [OK] pip found

REM Install dependencies
echo.
echo [INFO] Installing dependencies...
pip install -q --upgrade pip
if exist requirements-prod.txt (
    pip install -q -r requirements-prod.txt
) else if exist requirements.txt (
    pip install -q -r requirements.txt
) else (
    echo [WARNING] No requirements file found, installing minimal dependencies
    pip install -q PySide6
)
pip install -q pyinstaller

if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies
    exit /b 1
)

echo [OK] Dependencies installed

REM Clean previous builds
echo.
echo [INFO] Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [OK] Cleaned

REM Build executable using spec file
echo.
echo [INFO] Building executable...
echo This may take a few minutes...
echo.

REM Check if spec file exists, if not create default build
if exist project_tracker.spec (
    echo [INFO] Using project_tracker.spec
    pyinstaller --clean --noconfirm project_tracker.spec
) else (
    echo [INFO] No spec file found, using default build configuration
    pyinstaller --clean --noconfirm ^
        --onefile ^
        --windowed ^
        --name="ProjectTracker" ^
        --hidden-import="PySide6.QtCore" ^
        --hidden-import="PySide6.QtWidgets" ^
        --hidden-import="PySide6.QtGui" ^
        --hidden-import="PySide6.QtNetwork" ^
        project_tracker_enhanced.py
)

if %errorlevel% neq 0 (
    echo.
    echo ===========================================================
    echo   BUILD FAILED
    echo ===========================================================
    echo.
    echo Check the error messages above for details.
    echo.
    echo Common fixes:
    echo   1. Pull latest project_tracker.spec from GitHub
    echo   2. Ensure all dependencies are installed
    echo   3. Check if project_tracker_enhanced.py exists
    echo.
    exit /b 1
)

REM Check if build succeeded
if exist "dist\ProjectTracker.exe" (
    echo.
    echo ===========================================================
    echo   BUILD SUCCESSFUL!
    echo ===========================================================
    echo.
    
    echo Executable location: dist\ProjectTracker.exe
    
    REM Get file size
    for %%A in ("dist\ProjectTracker.exe") do (
        set size=%%~zA
        set /a sizeMB=!size! / 1048576
        echo File size: !sizeMB! MB
    )
    
    echo.
    echo To run: dist\ProjectTracker.exe
    echo.
    echo [INFO] Optional next steps:
    echo   1. Test the executable: dist\ProjectTracker.exe
    echo   2. Create installer with Inno Setup (see BUILD_GUIDE.md)
    echo   3. Add custom icon: Create assets/icon.ico and rebuild
    echo   4. Distribute via GitHub Releases
    echo.
) else (
    echo.
    echo ===========================================================
    echo   BUILD FAILED
    echo ===========================================================
    echo.
    echo The executable was not created. Check errors above.
    echo.
    echo Troubleshooting:
    echo   1. Ensure project_tracker_enhanced.py exists
    echo   2. Check PyInstaller version: pip install --upgrade pyinstaller
    echo   3. Try manual build: pyinstaller project_tracker.spec
    echo.
    exit /b 1
)

REM Cleanup temporary files
echo [INFO] Cleaning up temporary files...
if exist build rmdir /s /q build

echo [OK] Done!
echo.

pause
