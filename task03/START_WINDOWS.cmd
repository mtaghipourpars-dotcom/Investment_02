@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python web_server.py --port 8765
) else (
  py -3 web_server.py --port 8765
)
pause
