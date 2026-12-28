@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
    py -3.12 -m venv venv
    if errorlevel 1 exit /b 1
)
venv\Scripts\python.exe -c "import sys; assert sys.version_info[:2] == (3, 12), 'Use Python 3.12 for this project'"
if errorlevel 1 exit /b 1
venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 exit /b 1
venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 exit /b 1
venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
venv\Scripts\python.exe -m pip check
