@echo off
chcp 65001 >nul
cd /d "%~dp0"
where pyw >nul 2>nul
if %errorlevel%==0 (
    start "" pyw -3 -X utf8 "%~dp0image_hash_ui.py" %*
) else (
    where py >nul 2>nul
    if %errorlevel%==0 (
        start "" py -3 -X utf8 "%~dp0image_hash_ui.py" %*
    ) else (
        start "" pythonw -X utf8 "%~dp0image_hash_ui.py" %*
    )
)
