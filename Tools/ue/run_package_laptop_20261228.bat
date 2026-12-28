@echo off
REM run_package_laptop_20261228.bat — wrapper for the evening package leg (laptop node).
REM Hardcoded paths so the invocation is ONE token (no cmd /c quoting hazards through MSYS).
REM Verdict line WRAP_EXIT=<errorlevel> is the honest exit; the bat's own steps log to
REM %TEMP%\TheCommander_Pkg\_build.log / _package.log / _smoke.log.
cd /d "C:\Users\Gillsystems Laptop\source\repos\OCNGill\The_Commander_Boomer_Shooter" || (echo WRAP_EXIT=CDFAIL & exit /b 1)
call Tools\ue\package_and_smoke_win64.bat "D:\Unreal_Engine\UE_5.8" "%TEMP%\TheCommander_Pkg"
echo WRAP_EXIT=%ERRORLEVEL%
