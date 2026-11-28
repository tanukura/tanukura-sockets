@echo off
setlocal
cd /d "%~dp0"
echo Starting Tanukura Bento Suite v0.0.1...
python main.py %*
if errorlevel 1 (
    echo.
    echo Launch failed. Check that PyQt5 is installed: pip install PyQt5
    pause
)
endlocal
