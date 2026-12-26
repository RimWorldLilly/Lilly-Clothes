@echo off
cd /d "%~dp0.."
py -3 tools\make_workshop_staging.py --apply %*
pause
