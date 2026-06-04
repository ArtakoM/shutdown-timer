@echo off
setlocal EnableDelayedExpansion
title Shutdown Timer — Setup ^& Build
color 0A

echo.
echo  ============================================================
echo    Shutdown Timer — Setup ^& Build
echo  ============================================================
echo.

:: ── Step 1: Check for Python ────────────────────────────────────────────────
echo  [1/4] Checking for Python...
python --version >nul 2>&1
if not errorlevel 1 goto :python_ok

:: Python not found — ask user
echo.
echo  [!] Python is not installed on this PC.
echo.
echo  Python is required to build ShutdownTimer.exe.
echo  This script can install it automatically via Windows Package Manager.
echo.
set /p INSTALL_PYTHON= Install Python now? [Y/N]: 

if /i "!INSTALL_PYTHON!"=="Y" goto :install_python
if /i "!INSTALL_PYTHON!"=="YES" goto :install_python

echo.
echo  Skipping Python installation.
echo  Please install Python manually from https://python.org
echo  then run this script again.
echo.
pause
exit /b 0

:: ── Install Python via winget ────────────────────────────────────────────────
:install_python
echo.
echo  [*] Installing Python via Windows Package Manager (winget)...
echo      This may take a minute. A UAC prompt may appear — please accept it.
echo.

winget install --id Python.Python.3.12 --source winget --accept-source-agreements --accept-package-agreements
if errorlevel 1 (
    echo.
    echo  [!] winget install failed. Trying direct download instead...
    goto :install_python_curl
)

echo.
echo  [+] Python installed successfully via winget.
goto :refresh_path

:: ── Fallback: download official installer via curl ──────────────────────────
:install_python_curl
echo.
echo  [*] Downloading Python 3.12 installer from python.org...
set PYTHON_URL=https://www.python.org/ftp/python/3.12.9/python-3.12.9-amd64.exe
set PYTHON_INSTALLER=%TEMP%\python_installer.exe

curl -L -o "!PYTHON_INSTALLER!" "!PYTHON_URL!" --progress-bar
if errorlevel 1 (
    echo.
    echo  [ERROR] Download failed. Check your internet connection.
    echo          You can install Python manually from https://python.org
    pause
    exit /b 1
)

echo.
echo  [*] Running Python installer...
echo      Please follow the installer steps.
echo      IMPORTANT: Check "Add Python to PATH" on the first screen!
echo.
"!PYTHON_INSTALLER!" /passive InstallAllUsers=0 PrependPath=1 Include_pip=1
if errorlevel 1 (
    echo.
    echo  [!] Silent install failed. Opening installer manually...
    start "" "!PYTHON_INSTALLER!"
    echo.
    echo  After the installer finishes, close it and press any key to continue.
    pause
)

:: ── Refresh PATH so python is visible in this session ───────────────────────
:refresh_path
echo.
echo  [*] Refreshing environment PATH...

:: Pull the updated user PATH from registry
for /f "tokens=2*" %%A in (
    'reg query "HKCU\Environment" /v PATH 2^>nul'
) do set "USER_PATH=%%B"

:: Pull the updated system PATH from registry
for /f "tokens=2*" %%A in (
    'reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v PATH 2^>nul'
) do set "SYS_PATH=%%B"

set "PATH=!SYS_PATH!;!USER_PATH!"

:: Verify Python is now available
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo  [!] Python still not found after install.
    echo      Please close this window, reopen it, and run build.bat again.
    echo      (Windows sometimes needs a fresh terminal to pick up PATH changes.)
    pause
    exit /b 1
)

:: ── Python confirmed ─────────────────────────────────────────────────────────
:python_ok
echo  [+] Python found:
python --version
echo.

:: ── Step 2: Ensure pip ───────────────────────────────────────────────────────
echo  [2/4] Checking pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo  [*] pip not found, installing...
    python -m ensurepip --upgrade
)
echo  [+] pip ready.
echo.

:: ── Step 3: Install PyInstaller ──────────────────────────────────────────────
echo  [3/4] Installing PyInstaller...
pip install pyinstaller --quiet --upgrade
if errorlevel 1 (
    echo  [ERROR] Failed to install PyInstaller.
    pause
    exit /b 1
)
echo  [+] PyInstaller ready.
echo.

:: ── Step 4: Build the EXE ────────────────────────────────────────────────────
echo  [4/4] Building ShutdownTimer.exe...
echo.

if not exist shutdown_timer.py (
    echo  [ERROR] shutdown_timer.py not found in this folder.
    echo          Make sure build.bat and shutdown_timer.py are in the same directory.
    pause
    exit /b 1
)

pyinstaller --onefile --windowed --name "ShutdownTimer" shutdown_timer.py
if errorlevel 1 (
    echo.
    echo  [ERROR] Build failed. See output above for details.
    pause
    exit /b 1
)

echo.
echo  ============================================================
echo    SUCCESS!
echo.
echo    ShutdownTimer.exe is ready in the  dist\  folder.
echo    Move it anywhere — it needs no installer to run.
echo  ============================================================
echo.
pause
