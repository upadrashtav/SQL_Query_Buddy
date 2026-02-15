@echo off
REM SQL Query Buddy - Windows Launcher Script
REM This script helps you run the application easily

echo ========================================
echo SQL Query Buddy - Launcher
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo Select an option:
echo.
echo [1] Run Application (Start Gradio Interface)
echo [2] Initialize Vector Store (First-time setup)
echo [3] Test All Components
echo [4] Create Database and Tables
echo [5] Generate Sample Data
echo [6] Install Dependencies
echo [7] Exit
echo.

set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" (
    echo.
    echo Starting SQL Query Buddy application...
    echo Application will be available at http://localhost:7860
    echo.
    python app.py
) else if "%choice%"=="2" (
    echo.
    echo Initializing vector store...
    python initialize.py
    echo.
    pause
) else if "%choice%"=="3" (
    echo.
    echo Running component tests...
    python test_components.py
    echo.
    pause
) else if "%choice%"=="4" (
    echo.
    echo Creating database and tables...
    python dbscripts.py
    echo.
    pause
) else if "%choice%"=="5" (
    echo.
    echo Generating sample data...
    python generate_synthetic_data.py
    echo.
    pause
) else if "%choice%"=="6" (
    echo.
    echo Installing dependencies...
    pip install -r requirements.txt
    echo.
    pause
) else if "%choice%"=="7" (
    echo.
    echo Exiting...
    exit /b 0
) else (
    echo.
    echo Invalid choice. Please run the script again.
    pause
)
