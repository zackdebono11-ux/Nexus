
@echo off
echo.
echo Checking Julia...

set "JULIA_EXE="

for /f "delims=" %%J in ('where julia 2^>nul') do (
    if not defined JULIA_EXE set "JULIA_EXE=%%J"
)

if not defined JULIA_EXE (
    echo Julia was not found. Installing...

    winget install --id Julialang.Julia -e --source winget --accept-package-agreements --accept-source-agreements

    if errorlevel 1 (
        echo ERROR: Julia installation failed.
        exit /b 1
    )

    for /f "delims=" %%J in ('where julia 2^>nul') do (
        if not defined JULIA_EXE set "JULIA_EXE=%%J"
    )
)

if not defined JULIA_EXE (
    for /d %%D in ("%LOCALAPPDATA%\Programs\Julia-*") do (
        if exist "%%D\bin\julia.exe" set "JULIA_EXE=%%D\bin\julia.exe"
    )
)

if not defined JULIA_EXE (
    echo ERROR: Julia was installed but could not be located.
    echo Restart your terminal and run this installer again.
    exit /b 1
)

echo Julia found:
"%JULIA_EXE%" --version

echo.
echo Installing Symbolics.jl...
"%JULIA_EXE%" "%~dp0Install-Symbolics.jl"

if errorlevel 1 (
    echo ERROR: Symbolics installation failed.
    exit /b 1
)

echo Julia and Symbolics are ready!
exit /b 0
