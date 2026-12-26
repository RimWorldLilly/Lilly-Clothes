@echo off
set PYTHONUTF8=1
py -3 "%~dp0make_about_previews.py" --write
pause
