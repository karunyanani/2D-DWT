@echo off
REM ============================================================================
REM run_tests.bat - 1-Click Python Behavioral RTL Test Suite
REM ============================================================================
title 2-D DWT RTL Behavioral Tests
cd /d "%~dp0"

echo =========================================================================
echo   RUNNING FULL 7-STAGE RTL BEHAVIORAL VERIFICATION TEST SUITE
echo =========================================================================

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found in your system PATH.
    pause
    exit /b 1
)

python test_rtl_behavioral.py

echo.
pause
