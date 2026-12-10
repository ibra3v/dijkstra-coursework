@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
chcp 65001 >nul

if exist "%~dp0runtime\python.exe" (
    "%~dp0runtime\python.exe" main.py --steps
    goto finish
)

py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul
if not errorlevel 1 (
    py -3 main.py --steps
    goto finish
)

where python.exe >nul 2>nul
if not errorlevel 1 (
    for /f "delims=" %%P in ('where python.exe 2^>nul') do (
        if /i not "%%P"=="%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe" (
            "%%P" -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul
            if not errorlevel 1 (
                "%%P" main.py --steps
                goto finish
            )
        )
    )
)

echo Python 3.10 or later is required. Install it from https://www.python.org/downloads/.
:finish
echo.
pause
