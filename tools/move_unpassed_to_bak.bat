@echo off
setlocal
set "PYTHONUTF8=1"
py -3 "%~dp0review_tool.py" --migrate
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo Failed with exit code %RC%.
pause
exit /b %RC%
