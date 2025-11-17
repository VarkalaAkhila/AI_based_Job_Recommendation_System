@echo off
setlocal
cd /d "%~dp0"
echo Starting AI Job Recommendation server on http://127.0.0.1:8000 ...
.\backend\venv\Scripts\python.exe backend\app.py

