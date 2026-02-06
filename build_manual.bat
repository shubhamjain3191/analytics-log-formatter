@echo off
echo Building Analytics Log Formatter - Manual Build
echo ================================================

REM Install PyInstaller if not already installed
pip install pyinstaller

REM Clean previous builds
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del "*.spec"

REM Build the executable with minimal options
pyinstaller --onefile --console --name=Analytics_Formatter --clean Analytics_Formatter.py

echo.
if exist "dist\Analytics_Formatter.exe" (
    echo ✅ Build completed successfully!
    echo 📍 Location: dist\Analytics_Formatter.exe
    
    REM Get file size
    for %%A in ("dist\Analyics_Formatter.exe") do (
        set size=%%~zA
        set /a size_mb=!size!/1024/1024
        echo 📊 Executable size: !size_mb! MB
    )
) else (
    echo ❌ Build failed!
)

echo.
pause 