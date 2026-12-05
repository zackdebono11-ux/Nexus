
@echo off
echo.
echo Checking COBOL...

where cobc >nul 2>&1
if not errorlevel 1 (
    echo COBOL is already installed!
    cobc --version
    exit /b 0
)

set "MSYS_ROOT=C:\msys64"
set "PACMAN=%MSYS_ROOT%\usr\bin\pacman.exe"

if not exist "%PACMAN%" (
    echo MSYS2 was not found. Installing MSYS2...

    winget install --id MSYS2.MSYS2 -e --source winget --accept-package-agreements --accept-source-agreements

    if errorlevel 1 (
        echo ERROR: MSYS2 installation failed.
        exit /b 1
    )
)

if not exist "%PACMAN%" (
    echo ERROR: MSYS2 was installed, but pacman was not found.
    echo Check your MSYS2 installation directory.
    exit /b 1
)

echo Installing GnuCOBOL...

"%PACMAN%" -S --needed --noconfirm mingw-w64-ucrt-x86_64-gnucobol

if errorlevel 1 (
    echo ERROR: COBOL installation failed.
    exit /b 1
)

set "PATH=%MSYS_ROOT%\ucrt64\bin;%PATH%"

if not exist "%MSYS_ROOT%\ucrt64\bin\cobc.exe" (
    echo ERROR: cobc.exe was not found after installation.
    exit /b 1
)

echo COBOL installed successfully!
"%MSYS_ROOT%\ucrt64\bin\cobc.exe" --version

exit /b 0
