@echo off
cd /d %~dp0..
python tools\review_tool.py --fix-coords-apply
pause
