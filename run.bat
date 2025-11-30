@echo off
echo Installing dependencies...
.\venv\Scripts\pip install -r project\backend\requirements.txt
if %errorlevel% neq 0 (
    echo Error installing dependencies. Please check your internet connection.
    pause
    exit /b %errorlevel%
)

echo Starting Virtual Try-On Server...
cd project\backend
..\..\venv\Scripts\python -m uvicorn main:app --host 0.0.0.0 --port 8000
pause
