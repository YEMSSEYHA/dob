@echo off
setlocal

py -3 "%~dp0merry_christmas.py"
if not errorlevel 1 goto :eof

python "%~dp0merry_christmas.py"
if not errorlevel 1 goto :eof

python3 "%~dp0merry_christmas.py"
if not errorlevel 1 goto :eof

echo Python was not found. Install Python 3, then run this file again.
echo.
pause
