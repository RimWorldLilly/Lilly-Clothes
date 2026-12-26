@echo off
setlocal
set "PYTHONUTF8=1"
py -3 "%~dp0review_tool.py" %*
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo Failed with exit code %RC%. If Pillow is missing: py -3 -m pip install Pillow
if not "%RC%"=="0" pause
exit /b %RC%
