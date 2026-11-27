@echo off
REM ============================================================================
REM open_vivado.bat - One-Click Vivado Project Creator & GUI Launcher
REM Automatically detects Vivado in PATH or in standard Xilinx installation folders
REM ============================================================================

cd /d "%~dp0"

echo =========================================================================
echo   LAUNCHING VIVADO AND CREATING DWT 2-D VLSI PROJECT
echo =========================================================================

REM 1. Check if 'vivado' is already in system PATH
where vivado >nul 2>nul
if %errorlevel% equ 0 (
    echo [INFO] Found Vivado in system PATH.
    start "" vivado -source create_vivado_project.tcl
    exit /b 0
)

REM 2. Search common Xilinx Vivado installation directories
set VIVADO_BIN=
for /d %%V in (C:\Xilinx\Vivado\20* D:\Xilinx\Vivado\20* E:\Xilinx\Vivado\20*) do (
    if exist "%%V\bin\vivado.bat" (
        set "VIVADO_BIN=%%V\bin\vivado.bat"
        goto :FOUND_VIVADO
    )
)

:FOUND_VIVADO
if defined VIVADO_BIN (
    echo [INFO] Found Vivado executable at: %VIVADO_BIN%
    start "" "%VIVADO_BIN%" -source create_vivado_project.tcl
    exit /b 0
)

echo.
echo [NOTE] Vivado was not detected automatically in system PATH or C:\Xilinx\Vivado\.
echo You can still:
echo   1. Double-click vivado_project\DWT_2D_VLSI_Project.xpr if you have Vivado installed.
echo   2. Run Python Web Demo via run_demo.bat (No Vivado required).
echo   3. Run RTL Behavioral Tests via run_tests.bat (No Vivado required).
echo.
pause
exit /b 1
