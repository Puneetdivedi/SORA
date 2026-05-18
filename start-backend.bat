@echo off
REM Start Sora Backend Server
REM This script starts the FastAPI backend for Sora AI Assistant

echo Starting Sora Backend...
echo.
echo Backend will run on: http://0.0.0.0:8000
echo API Documentation: http://localhost:8000/docs
echo.

cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause
