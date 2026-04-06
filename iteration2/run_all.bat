@echo off
title Nexsys Build Script
color 0A

set PYTHON="C:/Users/raqee/Downloads/New folder/python.exe"
set ROOT=%~dp0

echo ================================================
echo  NEXSYS - Build and Run Script
echo ================================================
echo.

:: ── Step 1: Install dependencies ────────────────
echo [1/4] Installing dependencies...
%PYTHON% -m pip install -r "%ROOT%requirements.txt" --quiet
if %errorlevel% neq 0 (
    echo ERROR: pip install failed.
    pause
    exit /b 1
)
echo Done.
echo.

:: ── Step 2: Run tests ────────────────────────────
echo [2/4] Running test suite...
echo ------------------------------------------------
%PYTHON% -m unittest discover -s tests -t "%ROOT%" -v
if %errorlevel% neq 0 (
    echo.
    echo WARNING: Some tests failed. See above for details.
    echo.
) else (
    echo.
    echo All tests passed.
    echo.
)

:: ── Step 3: Run market server in background ──────
echo [3/4] Starting market price server in background...
start "Nexsys Market Server" cmd /k "cd /d "%ROOT%" && %PYTHON% -m backend.market_server"
echo Market server running in separate window.
echo.

:: ── Step 4: Start the web app ───────────────────
echo [4/4] Starting Nexsys web app...
start "Nexsys App" cmd /k "cd /d "%ROOT%" && %PYTHON% -m frontend.web_app"
echo.

:: ── Step 5: Wait 3 seconds then open browser ────
echo Waiting for server to start...
timeout /t 3 /nobreak >nul
start "" "http://127.0.0.1:8000/login"

echo.
echo ================================================
echo  Nexsys is running!
echo  Browser should open automatically.
echo  If not, go to: http://127.0.0.1:8000/login
echo  Close the Nexsys App window to stop the server.
echo ================================================
echo.
pause