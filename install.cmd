
@echo off
setlocal
title NEXUS Smart Installer

echo.
echo ==========================================
echo          NEXUS SMART INSTALLER
echo ==========================================
echo.

echo Checking dependencies...
echo.

echo [1/5] Installing Python...
call "%~dp0installers\Install-Python.cmd"
if errorlevel 1 goto error

echo.
echo [2/5] Installing GnuCOBOL...
call "%~dp0installers\Install-COBOL.cmd"
if errorlevel 1 goto error
echo.
echo [3/5] Installing FreeBASIC...
call "%~dp0installers\Install-BASIC.cmd"
if errorlevel 1 goto error
echo.
echo [4/5] Installing Julia and packages...
call "%~dp0installers\Install-Julia.cmd"
if errorlevel 1 goto error

echo.
echo [5/5] Installing R and packages...
call "%~dp0installers\Install-R.cmd"
if errorlevel 1 goto error

echo.
echo Starting dependency verification...
call "%~dp0installers\Verify-Dependencies.cmd"
if errorlevel 1 goto error

echo.
echo ==========================================
echo       NEXUS SETUP COMPLETED!
echo ==========================================
echo.
pause
exit /b 0

:error
echo.
echo INSTALLATION FAILED.
echo Please check the error messages above.
pause
exit /b 1
