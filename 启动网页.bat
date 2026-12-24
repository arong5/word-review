@echo off
cd /d "%~dp0"
echo Starting word-review server (with daily records)...
start "" /b python server.py
timeout /t 2 > nul
start "" "http://127.0.0.1:8765/index.html"
echo.
echo Opened: http://127.0.0.1:8765/index.html
echo Daily records are saved to the "records" folder next to this file.
echo Close this window to stop the server.
pause > nul
