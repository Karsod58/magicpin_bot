@echo off
echo ===============================================
echo Vera Message Engine - Quick Start
echo ===============================================
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Testing Azure OpenAI connection...
echo.
python test_azure_connection.py

if %errorlevel% equ 0 (
    echo.
    echo ===============================================
    echo Starting Vera bot...
    echo Press Ctrl+C to stop
    echo ===============================================
    echo.
    python bot.py
) else (
    echo.
    echo ===============================================
    echo Azure connection test failed!
    echo Please check your credentials in .env file
    echo ===============================================
    pause
)
