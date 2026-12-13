@echo off
cd /d "%~dp0"
if not exist temp mkdir temp
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
if exist .venv\Scripts\python.exe (
  .venv\Scripts\python.exe -B -X utf8 app.py
) else (
  python -B -X utf8 app.py
)
if errorlevel 1 pause
