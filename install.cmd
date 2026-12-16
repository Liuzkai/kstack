@echo off
setlocal
set "PYTHONUTF8=1"
where py.exe >nul 2>&1
if not errorlevel 1 (
    py -3 -B "%~dp0install.py" %*
) else (
    python -B "%~dp0install.py" %*
)
set "rc=%errorlevel%"
if "%rc%"=="9009" echo Install Python 3.9 or later from https://www.python.org/downloads/
if "%~1"=="" pause
exit /b %rc%
