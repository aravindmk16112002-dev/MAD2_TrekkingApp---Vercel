@echo off
echo Starting TMA Backend...
cd backend
call .venv\Scripts\activate.bat
uv run python run.py
