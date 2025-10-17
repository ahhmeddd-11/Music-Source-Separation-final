@echo off
echo Starting Music Source Separation Backend...
cd backend
if not exist venv (
    echo Virtual environment not found. Please run setup-backend.py first.
    pause
    exit /b 1
)
call venv\Scripts\activate
python main.py
pause

