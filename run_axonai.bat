@echo off
title AxonAI Dual Server Launcher
echo ========================================================
echo  Starting AxonAI Intelligent Learning Platform
echo ========================================================
echo.

echo [1/2] Launching FastAPI Backend on http://127.0.0.1:8000 ...
start "AxonAI Backend (FastAPI :8000)" cmd /k "cd /d %~dp0backend && venv\Scripts\activate && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

echo [2/2] Launching Vite Frontend on http://localhost:5173 ...
start "AxonAI Frontend (Vite :5173)" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================================
echo  Both servers launched successfully!
echo  Access AxonAI at: http://localhost:5173
echo ========================================================
