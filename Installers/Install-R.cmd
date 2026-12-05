
@echo off
setlocal
title NEXUS R Installer

echo.
echo ==========================================
echo          NEXUS R INSTALLER
echo ==========================================
echo.

set "RSCRIPT_EXE="

call :find_r

if not defined RSCRIPT_EXE (
    echo R was not found. Installing R...
    winget install --id RProject.R -e --source winget --accept-package-agreements --accept-source-agreements

    if errorlevel 1 (
        echo ERROR: R installation failed.
        exit /b 1
    )

    call :find_r
)

if not defined RSCRIPT_EXE (
    echo ERROR: R was installed but Rscript could not be located.
    echo Restart your terminal and run the installer again.
    exit /b 1
)

echo R found:
"%RSCRIPT_EXE%" --version

echo.
echo Installing R packages...

"%RSCRIPT_EXE%" --vanilla "%~dp0Install-R-Packages.R"

if errorlevel 1 (
    echo ERROR: R package installation failed.
    exit /b 1
)

echo.
echo R and its NEXUS packages are ready!
exit /b 0

:find_r
set "RSCRIPT_EXE="

for /f "delims=" %%R in ('where Rscript 2^>nul') do (
    if not defined RSCRIPT_EXE set "RSCRIPT_EXE=%%R"
)

if not defined RSCRIPT_EXE (
    for /d %%D in ("%ProgramFiles%\R\R-*") do (
        if exist "%%D\bin\Rscript.exe" (
            set "RSCRIPT_EXE=%%D\bin\Rscript.exe"
        )
    )
)

exit /b 0
