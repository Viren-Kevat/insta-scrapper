@echo off
title LeadHunter Full Setup
color 0A

echo.
echo  ========================================
echo    LEADHUNTER - Full Auto Setup
echo  ========================================
echo.

:: ── Check if Python is already installed ──
python --version >nul 2>&1
if errorlevel 1 (
    echo  [INFO] Python not found. Downloading installer...

    :: Download Python installer using PowerShell
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.4/python-3.12.4-amd64.exe' -OutFile 'python_installer.exe'"

    if not exist python_installer.exe (
        echo  [ERROR] Download failed. Check your internet connection.
        pause
        exit
    )

    echo  [INFO] Installing Python silently...
    python_installer.exe /quiet InstallAllUsers=1 PrependPath=1 Include_pip=1

    :: Clean up installer
    del python_installer.exe

    echo  [INFO] Python installed! Refreshing PATH...

    :: Refresh PATH in current session
    for /f "tokens=*" %%i in ('powershell -Command "[System.Environment]::GetEnvironmentVariable(\"PATH\", \"Machine\")"') do set PATH=%%i;%PATH%

    :: Double check
    python --version >nul 2>&1
    if errorlevel 1 (
        echo.
        echo  [WARNING] Python installed but PATH not active yet.
        echo  Please CLOSE this window and double-click the file again.
        echo  Everything will work on the second run!
        pause
        exit
    )

    echo  [OK] Python installed successfully!
) else (
    echo  [OK] Python already installed - skipping.
)

echo.
echo  [1/3] Installing Python packages...
python -m pip install streamlit playwright pandas -q

echo  [2/3] Installing Chromium browser...
python -m playwright install chromium

echo  [3/3] Launching LeadHunter...
echo.
echo  ========================================
echo   App opening at http://localhost:8501
echo   Press Ctrl+C in this window to stop.
echo  ========================================
echo.

streamlit run app.py

pause