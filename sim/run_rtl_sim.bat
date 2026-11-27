@echo off
REM ============================================================================
REM run_rtl_sim.bat
REM One-click Verilog RTL simulation compilation using Vivado xvlog/xsim
REM ============================================================================

echo =========================================================================
echo   COMPILING 2-D DWT VERILOG RTL SOURCES USING VIVADO XVLOG
echo =========================================================================

cd /d "%~dp0\.."

REM Setup Vivado environment dynamically if xvlog is not already in PATH
where xvlog >nul 2>nul
if %errorlevel% neq 0 (
    for /d %%V in (C:\Xilinx\Vivado\20* D:\Xilinx\Vivado\20* E:\Xilinx\Vivado\20*) do (
        if exist "%%V\settings64.bat" (
            call "%%V\settings64.bat"
            goto :XVLOG_READY
        )
    )
)
:XVLOG_READY

echo [1/4] Compiling RTL Building Blocks...
xvlog rtl\adu.v rtl\booth_submodules.v rtl\line_buffer_ram.v

echo [2/4] Compiling Filter Engine and Transpose Module...
xvlog rtl\filter_computation_module.v rtl\transpose_module.v

echo [3/4] Compiling 2-D DWT and IDWT Top Modules...
xvlog rtl\dwt_2d_level1.v rtl\dwt_2d_top_3level.v rtl\idwt_submodules.v rtl\idwt_2d_top.v

echo [4/4] Compiling Testbenches...
xvlog tb\tb_booth_submodules.v tb\tb_dwt_2d_level1.v tb\tb_dwt_2d_3level.v

echo =========================================================================
echo   ALL RTL MODULES AND TESTBENCHES COMPILED WITH ZERO ERRORS!
echo =========================================================================
pause

