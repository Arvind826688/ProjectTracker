@echo off
REM Project Tracker - Test Runner (Windows)
REM Runs comprehensive test suite and generates report

echo ==========================================
echo   Project Tracker v3.0 - Test Suite
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version
echo.

REM Check dependencies
echo Checking dependencies...
python -c "import PySide6" 2>nul
if %errorlevel% equ 0 (
    echo [OK] PySide6 installed
) else (
    echo [X] PySide6 not found. Installing...
    pip install PySide6
)
echo.

REM Run tests
echo Running test suite...
echo ==========================================
echo.

if exist "tests\test_complete_integration.py" (
    python tests\test_complete_integration.py
) else (
    echo [X] Test file not found: tests\test_complete_integration.py
    exit /b 1
)

echo.
echo ==========================================
echo   Test execution complete!
echo ==========================================

pause
