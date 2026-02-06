@echo off
echo Building Analytics Log Formatter Executable...
echo ================================================

REM Install PyInstaller if not already installed
pip install pyinstaller

REM Build the executable
pyinstaller --onefile --name=Analytics_Formatter --console Analytics_Formatter.py

echo.
echo Build completed!
echo Executable location: dist\Analytics_Formatter.exe
echo.
pause 