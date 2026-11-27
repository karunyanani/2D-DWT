@echo off
REM ============================================================================
REM open_vivado.bat
REM One-click Vivado Project Creator & GUI Launcher
REM ============================================================================

cd /d "%~dp0"

echo =========================================================================
echo   LAUNCHING VIVADO 2018.2 AND GENERATING DWT 2-D VLSI PROJECT
echo =========================================================================

set VIVADO_BIN=C:\Xilinx\Vivado\2018.2\bin\vivado.bat

if not exist "%VIVADO_BIN%" (
    echo [ERROR] Vivado not found at: %VIVADO_BIN%
    echo Please verify your Vivado installation directory.
    pause
    exit /b 1
)

REM Launch Vivado in GUI mode and run the project creation script
start "" "%VIVADO_BIN%" -source create_vivado_project.tcl
