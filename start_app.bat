@echo off
echo Starting NCO Job Matcher...

:: Activate virtual environment
call venv\Scripts\activate.bat

:: Start Backend in a new window
echo Starting Backend...
start "NCO Backend" cmd /k "python run_backend.py"

:: Wait for backend to initialize
timeout /t 5 /nobreak

:: Start Frontend in a new window
echo Starting Frontend...
start "NCO Frontend" cmd /k "python run_frontend.py"

echo Done!
