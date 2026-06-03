@echo off
REM Meta Scanner - Quick Start Script for Windows

setlocal enabledelayedexpansion

echo.
echo ============================================
echo    Meta Scanner - Quick Start Setup
echo ============================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher from https://www.python.org/downloads/
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python !PYTHON_VERSION! found
echo.

REM Check Node
echo Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo Node.js is not installed or not in PATH.
    echo Please install Node.js from https://nodejs.org/
    exit /b 1
)
for /f %%i in ('node --version') do set NODE_VERSION=%%i
echo [OK] Node.js !NODE_VERSION! found
echo.

REM Backend setup
echo Setting up Backend...
cd backend

if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -q -r requirements.txt
echo [OK] Backend dependencies installed
echo.

cd ..

REM Frontend setup
echo Setting up Frontend...
cd frontend

if not exist "node_modules" (
    echo Installing Node dependencies...
    call npm install
)
echo [OK] Frontend dependencies installed
echo.

cd ..

REM Create .env if it doesn't exist
if not exist "backend\.env" (
    echo Creating .env file...
    copy backend\.env.example backend\.env
    echo [OK] .env file created
    echo.
)

echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo.

echo To start the application:
echo.
echo Terminal 1 [Backend]:
echo   cd backend
echo   venv\Scripts\activate.bat
echo   python app.py
echo.
echo Terminal 2 [Frontend]:
echo   cd frontend
echo   npm start
echo.
echo Then open: http://localhost:3000
echo.

pause
