@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
    echo Run setup.cmd first or use your existing activated Python environment.
    exit /b 1
)
venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
