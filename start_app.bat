@echo off
cd /d "%~dp0"
echo Starting NCO Job Matcher...
start "NCO Backend" cmd /c "venv\Scripts\python.exe run_backend.py || pause"
start "NCO Frontend" cmd /c "venv\Scripts\python.exe run_frontend.py || pause"
