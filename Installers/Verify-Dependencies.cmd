
@echo off
setlocal
title NEXUS Dependency Verification

echo.
echo ==========================================
echo       NEXUS DEPENDENCY VERIFICATION
echo ==========================================
echo.

set "FAILURES=0"
set "TEST_DIR=%TEMP%\NEXUS_Verification"

if not exist "%TEST_DIR%" mkdir "%TEST_DIR%"

call :test_python
call :test_cobol
call :test_julia
call :test_r

echo.
echo ==========================================
echo             VERIFICATION REPORT
echo ==========================================

if "%FAILURES%"=="0" (
    echo ALL DEPENDENCIES PASSED!
    echo NEXUS is ready.
) else (
    echo %FAILURES% DEPENDENCY TESTS FAILED.
    echo Please check the errors above.
)

echo ==========================================
echo.
pause

if not "%FAILURES%"=="0" exit /b 1
exit /b 0


:test_python
echo.
echo [1/4] Testing Python...

py -3 -c "print('NEXUS_PYTHON_OK')" 2>nul | findstr "NEXUS_PYTHON_OK" >nul

if errorlevel 1 (
    python -c "print('NEXUS_PYTHON_OK')" 2>nul | findstr "NEXUS_PYTHON_OK" >nul
)

if errorlevel 1 (
    echo [FAILED] Python test failed.
    set /a FAILURES+=1
) else (
    echo [PASSED] Python works!
)

exit /b 0


:test_cobol
echo.
echo [2/4] Testing COBOL...

set "COBOL_EXE="

for /f "delims=" %%C in ('where cobc 2^>nul') do (
    if not defined COBOL_EXE set "COBOL_EXE=%%C"
)

if not defined COBOL_EXE (
    if exist "C:\msys64\ucrt64\bin\cobc.exe" (
        set "COBOL_EXE=C:\msys64\ucrt64\bin\cobc.exe"
    )
)

if not defined COBOL_EXE (
    echo [FAILED] COBOL compiler not found.
    set /a FAILURES+=1
    exit /b 0
)

set "PATH=C:\msys64\ucrt64\bin;%PATH%"
set "COB_CONFIG_DIR=C:\msys64\ucrt64\share\gnucobol\config"
set "COB_COPY_DIR=C:\msys64\ucrt64\share\gnucobol\copy"

(
echo IDENTIFICATION DIVISION.
echo PROGRAM-ID. NEXUSTEST.
echo PROCEDURE DIVISION.
echo     DISPLAY "NEXUS_COBOL_OK".
echo     STOP RUN.
) > "%TEST_DIR%\test.cob"

"%COBOL_EXE%" -x -free "%TEST_DIR%\test.cob" -o "%TEST_DIR%\test.exe"

if errorlevel 1 (
    echo [FAILED] COBOL compilation failed.
    set /a FAILURES+=1
    exit /b 0
)

"%TEST_DIR%\test.exe" 2>nul | findstr "NEXUS_COBOL_OK" >nul

if errorlevel 1 (
    echo [FAILED] COBOL execution failed.
    set /a FAILURES+=1
) else (
    echo [PASSED] COBOL compiles and runs!
)

exit /b 0



:test_julia
echo.
echo [3/4] Testing Julia and packages...

set "JULIA_EXE="

for /f "delims=" %%J in ('where julia 2^>nul') do (
    if not defined JULIA_EXE set "JULIA_EXE=%%J"
)

if not defined JULIA_EXE (
    for /d %%D in ("%LOCALAPPDATA%\Programs\Julia-*") do (
        if exist "%%D\bin\julia.exe" (
            set "JULIA_EXE=%%D\bin\julia.exe"
        )
    )
)

if not defined JULIA_EXE (
    echo [FAILED] Julia executable not found.
    set /a FAILURES+=1
    exit /b 0
)

"%JULIA_EXE%" --startup-file=no "%~dp0Verify-Julia.jl" > "%TEST_DIR%\julia.log" 2>&1

type "%TEST_DIR%\julia.log"

if errorlevel 1 (
    echo [FAILED] Julia test failed.
    set /a FAILURES+=1
    exit /b 0
)

findstr /c:"NEXUS_JULIA_OK" "%TEST_DIR%\julia.log" >nul

if errorlevel 1 (
    echo [FAILED] Julia verification marker missing.
    set /a FAILURES+=1
) else (
    echo [PASSED] Julia and all three packages work!
)

exit /b 0


:test_r
echo.
echo [4/4] Testing R and jsonlite...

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

if not defined RSCRIPT_EXE (
    echo [FAILED] Rscript executable not found.
    set /a FAILURES+=1
    exit /b 0
)

"%RSCRIPT_EXE%" --vanilla "%~dp0Verify-R.R" > "%TEST_DIR%\r.log" 2>&1

type "%TEST_DIR%\r.log"

if errorlevel 1 (
    echo [FAILED] R test failed.
    set /a FAILURES+=1
    exit /b 0
)

findstr /c:"NEXUS_R_OK" "%TEST_DIR%\r.log" >nul

if errorlevel 1 (
    echo [FAILED] R verification marker missing.
    set /a FAILURES+=1
) else (
    echo [PASSED] R and jsonlite work!
)

exit /b 0
