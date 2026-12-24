@echo off
rem One-click launcher for the word-review site (the desktop shortcut points here).
rem 1) make sure the local server is running  2) open the page in an app window
cd /d "%~dp0"

set "URL=http://127.0.0.1:8765/index.html"
set "EDGE=C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

powershell -NoProfile -Command "try{ Invoke-WebRequest -Uri '%URL%' -UseBasicParsing -TimeoutSec 2 | Out-Null; exit 0 }catch{ exit 1 }" >nul 2>&1
if errorlevel 1 (
  start "word-review server" /min cmd /c python server.py
  ping -n 3 127.0.0.1 >nul
)

if exist "%EDGE%" (
  start "" "%EDGE%" --app=%URL%
) else (
  start "" "%URL%"
)
exit
