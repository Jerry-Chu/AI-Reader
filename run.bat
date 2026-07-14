@echo off
chcp 65001 >nul
title AI Reader

echo ========================================
echo       AI Reader V1.0
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.10+
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [2/3] Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo [3/3] Starting server...
echo.
echo Open http://localhost:8000 in your browser
start "" http://localhost:8000
python start.py
pause
