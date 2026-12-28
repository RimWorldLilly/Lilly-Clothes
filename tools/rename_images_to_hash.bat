@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 -X utf8 "%~dp0rename_images_to_hash.py" %*
) else (
    python -X utf8 "%~dp0rename_images_to_hash.py" %*
)
pause
