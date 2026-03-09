@echo off
set SCRIPT_DIR=%~dp0
"%SCRIPT_DIR%test_env\Scripts\python.exe" "%SCRIPT_DIR%src\pdf_forge.py" %*
pause
