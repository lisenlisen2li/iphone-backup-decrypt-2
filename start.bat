@echo off
setlocal

:: man I don't really like writing bat script but here I am windows users.

set VENV_NAME=.venv

echo [?] Checking environment...

:: check if the python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [X] Error: Python not found. Please install Python 3.
    pause
    exit /b 1
)

:: check and venv creation
if not exist %VENV_NAME% (
    echo [P] Creating virtual environment (%VENV_NAME%)...
    python -m venv %VENV_NAME%
)

:: activate venv and check things
echo [I] Activating virtual environment and checking dependencies...
call %VENV_NAME%\Scripts\activate

if exist requirements.txt (
    python -m pip install --upgrade pip
    pip install -r requirements.txt
) else (
    echo [!] Warning: requirements.txt not found, skipping installation.
)

echo [R] Environment ready!
echo ------------------------------------------------

:: run script and pass the arguments
python decrypt.py %*

:: deactivate after using.
call deactivate
pause