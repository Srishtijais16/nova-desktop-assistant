@echo off
setlocal enabledelayedexpansion

echo ==================================
echo Jarvis Assistant - Setup Script
echo ==================================
echo.

:: Check if conda is installed
where conda >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] conda is not installed
    echo Please install Miniconda or Anaconda first
    echo Download from: https://docs.conda.io/en/latest/miniconda.html
    pause
    exit /b 1
)

echo [OK] Conda found
echo.

:: Initialize conda for cmd
call conda init cmd.exe >nul 2>&1

:: Check if jarvis environment exists
conda env list | findstr /B "jarvis " >nul 2>&1
if %ERRORLEVEL% equ 0 (
    echo [OK] Environment 'jarvis' already exists
) else (
    echo Creating conda environment 'jarvis' with Python 3.10...
    conda create -n jarvis python=3.10 -y
    if %ERRORLEVEL% neq 0 (
        echo [ERROR] Failed to create conda environment
        pause
        exit /b 1
    )
    echo [OK] Environment 'jarvis' created
)

:: Activate environment
echo Activating conda environment 'jarvis'...
call conda activate jarvis
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to activate conda environment 'jarvis'
    echo Try running: conda init cmd.exe
    echo Then restart your terminal and run this script again
    pause
    exit /b 1
)

echo [OK] Environment activated
echo.

:: Install Python dependencies
echo Installing core Python dependencies...
cd /d "%~dp0..\backend"
pip install -r requirements.txt
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to install core dependencies
    pause
    exit /b 1
)
echo [OK] Core dependencies installed

:: Ask about voice features
echo.
echo Do you want to install voice features (Speech-to-Text, Text-to-Speech)?
echo This requires system audio libraries (portaudio).
set /p install_voice="Install voice features? (y/N): "

if /i "%install_voice%"=="y" (
    echo.
    echo Installing voice dependencies...
    pip install -r requirements-voice.txt
    if %ERRORLEVEL% equ 0 (
        echo [OK] Voice dependencies installed
    ) else (
        echo [WARN] Voice dependencies failed to install
        echo You may need to install PortAudio manually:
        echo   - Download from: http://www.portaudio.com/download.html
        echo   - Or use: pip install pipwin ^& pipwin install pyaudio
        echo.
        echo You can install voice features later by running:
        echo   pip install -r backend\requirements-voice.txt
    )
) else (
    echo [WARN] Skipping voice features (you can install later)
)

:: Create .env file if it doesn't exist
cd /d "%~dp0.."
if not exist ".env" (
    echo.
    echo Creating .env file from template...
    copy ".env.example" ".env" >nul
    :: Replace placeholder /home/user with actual Windows user profile path
    powershell -Command "(Get-Content '.env') -replace '/home/user', ($env:USERPROFILE -replace '\\', '/') | Set-Content '.env'"
    echo [OK] .env file created
    echo.
    echo [IMPORTANT] Please edit .env and add your Groq API key!
    echo    Get your key from: https://console.groq.com/keys
    echo    Edit file: %CD%\.env
)

:: Install frontend dependencies
echo.
echo Installing frontend dependencies...
cd /d "%~dp0..\frontend"
npm install
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Failed to install frontend dependencies
    echo Make sure Node.js 16+ is installed: https://nodejs.org/
    pause
    exit /b 1
)
echo [OK] Frontend dependencies installed

cd /d "%~dp0.."

:: Create data directories
echo.
echo Creating data directories...
if not exist "data" mkdir data
if not exist "logs" mkdir logs
if not exist "models\voice_models" mkdir models\voice_models
if not exist "config" mkdir config
echo [OK] Directories created

:: Summary
echo.
echo ==================================
echo [OK] Setup Complete!
echo ==================================
echo.
echo Next steps:
echo  1. Edit .env and add your Groq API key
echo  2. Run the assistant with: scripts\run.bat
echo  3. (Optional) Configure Gmail API credentials
echo.
if /i not "%install_voice%"=="y" (
    echo Note: Voice features were not installed.
    echo To add them later, run:
    echo   conda activate jarvis
    echo   pip install -r backend\requirements-voice.txt
    echo.
)
echo For more information, see README.md
echo.

pause
