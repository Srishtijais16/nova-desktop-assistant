@echo off
setlocal enabledelayedexpansion

echo ==================================
echo Jarvis Assistant - Starting...
echo ==================================
echo.

:: Change to jarvis root directory (parent of scripts/)
cd /d "%~dp0.."

:: Check if .env exists
if not exist ".env" (
    echo [ERROR] .env file not found
    echo Please run scripts\setup_env.bat first
    pause
    exit /b 1
)

:: Check if conda is installed
where conda >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] conda is not installed or not in PATH
    echo Please install Miniconda/Anaconda and run setup_env.bat first
    pause
    exit /b 1
)

:: Check if Node.js is installed
where npm >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] npm not found. Please install Node.js 16+ from https://nodejs.org/
    pause
    exit /b 1
)

:: Verify jarvis conda environment exists
conda env list | findstr /B "jarvis " >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Conda environment 'jarvis' not found
    echo Please run scripts\setup_env.bat first
    pause
    exit /b 1
)

echo [OK] Prerequisites verified
echo.

:: Store the current directory for use in subprocesses
set JARVIS_ROOT=%CD%

:: Start backend in a new window
echo Starting backend server...
start "Jarvis Backend" cmd /k "call conda activate jarvis && set PYTHONPATH=%JARVIS_ROOT% && cd /d "%JARVIS_ROOT%\backend" && python main.py"

:: Wait a moment for backend to initialize
echo Waiting for backend to start...
timeout /t 4 /nobreak >nul

:: Check if backend is reachable
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/health' -TimeoutSec 3 -UseBasicParsing; Write-Host '[OK] Backend running on http://localhost:8000' } catch { Write-Host '[WARN] Backend may still be starting up...' }" 2>nul
if %ERRORLEVEL% neq 0 (
    echo [OK] Backend window opened (check Jarvis Backend window for status)
)

:: Start frontend in a new window
echo.
echo Starting frontend...
start "Jarvis Frontend" cmd /k "cd /d "%JARVIS_ROOT%\frontend" && npm run dev"

:: Wait for frontend to start
timeout /t 3 /nobreak >nul
echo [OK] Frontend window opened (check Jarvis Frontend window for status)

echo.
echo ==================================
echo [OK] Jarvis is starting!
echo ==================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Two windows have been opened:
echo   - "Jarvis Backend"  - Python FastAPI server
echo   - "Jarvis Frontend" - React development server
echo.
echo Opening browser in 3 seconds...
timeout /t 3 /nobreak >nul

start http://localhost:3000

echo.
echo To stop Jarvis:
echo   - Close the "Jarvis Backend" and "Jarvis Frontend" windows
echo   - Or press Ctrl+C in each window
echo.
echo This window can be closed safely.
echo.
pause
