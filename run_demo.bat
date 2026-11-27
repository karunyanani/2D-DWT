@echo off
REM ============================================================================
REM run_demo.bat - 1-Click Interactive Streamlit Web Demo Launcher
REM ============================================================================
title 2-D DWT VLSI Architecture Web Demo
cd /d "%~dp0"

echo =========================================================================
echo   STARTING 2-D DWT VLSI ARCHITECTURE INTERACTIVE WEB DEMO
echo   Based on IEEE TVLSI 2025 Architecture
echo =========================================================================

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found in your system PATH.
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo Checking dependencies...
python -c "import streamlit, cv2, numpy, matplotlib" >nul 2>nul
if %errorlevel% neq 0 (
    echo Installing required packages from requirements.txt...
    python -m pip install -r requirements.txt
)

echo.
echo Launching Streamlit Web App in your default browser...
echo (Press Ctrl+C in this console window to stop the server)
echo.
python -m streamlit run app.py

pause
