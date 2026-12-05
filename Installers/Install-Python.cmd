
@echo off
echo.
echo Checking Python...

py -3 --version >nul 2>&1
if not errorlevel 1 (
    echo Python is already installed!
    py -3 --version
    exit /b 0
)

python --version >nul 2>&1
if not errorlevel 1 (
    echo Python is already installed!
    python --version
    exit /b 0
)

echo Python was not found. Installing...

where winget >nul 2>&1
if errorlevel 1 (
    echo ERROR: Windows Package Manager is unavailable.
    exit /b 1
)

winget install --id Python.Python.3.13 -e --source winget --accept-package-agreements --accept-source-agreements

if errorlevel 1 (
    echo ERROR: Python installation failed.
    exit /b 1
)

echo Python installation command completed.
echo You may need to restart your terminal for PATH changes.
exit /b 0
