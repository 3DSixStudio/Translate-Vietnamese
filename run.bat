@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul && (start "" pythonw translate_vietnamese_app.py %*) || (python translate_vietnamese_app.py %*)
