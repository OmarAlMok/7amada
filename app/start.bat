@echo off
REM start.bat: Windows batch file to launch 7amada AI
REM This file activates the virtual environment and runs the application

echo ======================================================================
echo.
echo   7amada AI - Starting Application...
echo.
echo ======================================================================
echo.

REM Change to the app directory
cd /d "%~dp0"

REM Activate virtual environment and run start.py
call .venv\Scripts\activate.bat

REM Run the Python script
python start.py

pause
