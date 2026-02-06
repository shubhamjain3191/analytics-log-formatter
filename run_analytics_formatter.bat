@echo off
cd /d "%~dp0"
if exist "dist\Analytics_Formatter.exe" (
    dist\Analytics_Formatter.exe
) else (
    echo Error: Analytics_Formatter.exe not found in dist folder!
    echo Please build the executable first using: python build_exe.py
)
pause
