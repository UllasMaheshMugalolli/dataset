@echo off
REM Quick Start Script for MIMIC Pneumonia Dataset Merger
REM This script helps you set up and run the merger

echo ========================================
echo MIMIC Pneumonia Dataset Merger - Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo [1/3] Python found!
echo.

REM Install requirements
echo [2/3] Installing required packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install requirements
    pause
    exit /b 1
)
echo.

echo [3/3] Setup complete!
echo.
echo ========================================
echo IMPORTANT: Configure your dataset paths
echo ========================================
echo.
echo Before running the script, you MUST update the paths in:
echo   merge_mimic_pneumonia.py (lines 17-19)
echo.
echo Update these variables:
echo   MIMIC_IV_PATH   = Path to your MIMIC-IV dataset
echo   MIMIC_CXR_PATH  = Path to your MIMIC-CXR dataset
echo   OUTPUT_PATH     = Where to save results
echo.
echo ========================================
echo.
set /p run="Have you updated the paths? (y/n): "
if /i "%run%"=="y" (
    echo.
    echo Running the merger script...
    echo.
    python merge_mimic_pneumonia.py
    echo.
    echo ========================================
    echo Process complete! Check the output folder.
    echo ========================================
) else (
    echo.
    echo Please update the paths in merge_mimic_pneumonia.py first.
    echo Then run: python merge_mimic_pneumonia.py
)
echo.
pause
