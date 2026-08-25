@echo off
echo ===============================================
echo Vera Message Engine - Startup Script
echo ===============================================
echo.

REM Check if .env exists
if not exist .env (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and configure your API keys.
    echo.
    pause
    exit /b 1
)

REM Load environment variables
for /f "delims== tokens=1,2" %%a in (.env) do (
    if not "%%a"=="" if not "%%b"=="" (
        set %%a=%%b
    )
)

echo Checking dependencies...
python -c "import fastapi" 2>nul
if %errorlevel% neq 0 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

echo.
echo Generating dataset if needed...
if not exist expanded (
    echo Expanding dataset from seeds...
    python dataset\generate_dataset.py --seed-dir dataset --out expanded
    echo Dataset generated in ./expanded/
    echo.
)

echo.
echo Starting Vera Message Engine...
echo Provider: %LLM_PROVIDER%
echo Port: %BOT_PORT%
echo.
echo Press Ctrl+C to stop the server
echo ===============================================
echo.

python bot.py

pause
