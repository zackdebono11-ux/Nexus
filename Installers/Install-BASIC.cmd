
@echo off
setlocal
title NEXUS FreeBASIC Installer

echo.
echo ==========================================
echo       NEXUS FREEBASIC INSTALLER
echo ==========================================
echo.

echo Checking for FreeBASIC...

powershell -NoProfile -ExecutionPolicy Bypass -Command "& {
    $ErrorActionPreference = 'Stop'

    $compiler = Get-Command fbc64.exe -ErrorAction SilentlyContinue

    if (-not $compiler) {
        $compiler = Get-Command fbc.exe -ErrorAction SilentlyContinue
    }

    $candidates = @(
        'C:\FreeBASIC-1.10.1-winlibs-gcc-9.3.0\FreeBASIC-1.10.1-winlibs-gcc-9.3.0\fbc64.exe',
        (Join-Path $env:USERPROFILE 'OneDrive\Documents\FreeBASIC-1.10.1-winlibs-gcc-9.3.0\FreeBASIC-1.10.1-winlibs-gcc-9.3.0\fbc64.exe')
    )

    if (-not $compiler) {
        foreach ($candidate in $candidates) {
            if (Test-Path $candidate) {
                $compiler = Get-Item $candidate
                break
            }
        }
    }

    if ($compiler) {
        Write-Host 'FreeBASIC is already installed.'
        & $compiler.Source -version
        if ($LASTEXITCODE -ne 0) { exit 1 }
        exit 0
    }

    Write-Host 'FreeBASIC not found. Installing version 1.10.1...'

    $installDir = Join-Path $env:LOCALAPPDATA 'NEXUS\FreeBASIC'
    $zip = Join-Path $env:TEMP 'NEXUS-FreeBASIC-1.10.1.zip'

    New-Item -ItemType Directory -Force -Path $installDir | Out-Null

    $url = 'https://sourceforge.net/projects/fbc/files/FreeBASIC-1.10.1/Binaries-Windows/FreeBASIC-1.10.1-win64.zip/download'

    Invoke-WebRequest -Uri $url -OutFile $zip
    Expand-Archive -LiteralPath $zip -DestinationPath $installDir -Force

    $compiler = Get-ChildItem -Path $installDir -Filter fbc.exe -Recurse |
        Select-Object -First 1

    if (-not $compiler) {
        throw 'Could not find fbc.exe after extraction.'
    }

    $compilerDir = $compiler.DirectoryName
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')

    if (($userPath -split ';') -notcontains $compilerDir) {
        $newPath = if ($userPath) { "$userPath;$compilerDir" } else { $compilerDir }
        [Environment]::SetEnvironmentVariable('Path', $newPath, 'User')
    }

    Write-Host ''
    Write-Host 'FreeBASIC installed successfully!'
    Write-Host "Compiler: $($compiler.FullName)"

    & $compiler.FullName -version

    if ($LASTEXITCODE -ne 0) { exit 1 }

    Remove-Item $zip -Force -ErrorAction SilentlyContinue
}"

if errorlevel 1 (
    echo.
    echo ERROR: FreeBASIC installation failed.
    exit /b 1
)

echo.
echo FreeBASIC is ready for NEXUS!
exit /b 0
