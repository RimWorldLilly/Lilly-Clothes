@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0"
echo Lilly-Clothes east alignment check
echo.
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%~dp0check_east_alignment.py" %*
) else (
  where python >nul 2>nul
  if %errorlevel%==0 (
    python "%~dp0check_east_alignment.py" %*
  ) else (
    echo Python not found. Install Python 3 from https://www.python.org/
    pause
    exit /b 1
  )
)
if %errorlevel% neq 0 (
  echo.
  echo Check failed.
  pause
  exit /b %errorlevel%
)
echo.
echo Opening report...
start "" "%~dp0east_alignment_report.md"
pause
