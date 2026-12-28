@echo off
cd /d "%~dp0"
set "PYTHONPATH=%CD%\deps"
set "TEMP=%CD%\tmp"
set "TMP=%TEMP%"
if not exist tmp mkdir tmp
python -B -X utf8 app.py
if errorlevel 1 pause
