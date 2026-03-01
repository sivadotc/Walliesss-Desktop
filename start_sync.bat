batch
@echo off
python --version >nul 2>&1if %errorlevel% neq 0 (
    echo Python not found! Opening download page...
    start https://www.python.org/downloads/
    pause
    exit
)
python sync.py
pause
