@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Python is required. & pause & exit /b 1)
where node >nul 2>nul || (echo Node.js is required. & pause & exit /b 1)
echo Local synthetic backend: http://127.0.0.1:8765
python -m backend.api --port 8765
pause
