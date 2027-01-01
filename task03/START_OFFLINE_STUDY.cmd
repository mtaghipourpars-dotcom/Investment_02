@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Python 3.11+ and a browser must already be installed. & pause & exit /b 1)
echo Fictional study only. No account or real financial information.
echo Open http://127.0.0.1:8765/experience?study=1 in your browser.
python -X utf8 offline_lab.py %*
pause
