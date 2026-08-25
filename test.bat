@echo off
echo ===============================================
echo Running Bot Tests
echo ===============================================
echo.
echo Make sure bot.py is running in another terminal!
echo.
pause

REM Activate virtual environment
call venv\Scripts\activate.bat

python test_bot.py

pause
