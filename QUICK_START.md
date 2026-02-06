# Quick Start Guide

## Prerequisites

- Python 3.6 or higher
- pip (Python package manager)

## How to Run the Project

### Step 1: Install Dependencies

Install the required packages:

```bash
pip install -r requirements.txt
```

This installs pandas (for data manipulation), openpyxl (for Excel files), and pyinstaller (for building executables).

### Step 2: Run the Script

Run the main script:

```bash
python Analytics_Formatter.py
```

What happens:
1. Finds the latest log file from the configured directory
2. Processes JSON objects from the log file
3. Prompts for workflow filters (or press Enter for all)
4. Exports data to Excel
5. Opens the Excel file automatically
6. Starts real-time monitoring mode

Interactive options:
- Enter specific workflows: `Feature_Tracking, User_Actions` (comma-separated)
- Press Enter: Process all workflows
- Type 'list': See available workflow values first

Real-time monitoring commands:
- R - Refresh Excel file (close & recreate)
- N - Create new Excel file with timestamp
- Q - Quit monitoring
- H - Show help menu

### Sample Input Files

The script looks for log files in this order:
1. `%LOCALAPPDATA%\Temp\app_sandbox\AppAnalyticsLogs` (primary location)
2. Local directory: `input.log`, `sample_input.log`, `sample_input.txt`

## How to Create a Build

You have 4 options to create a standalone executable:

### Option 1: Using build_exe.py (Recommended)

Creates an optimized executable:

```bash
python build_exe.py
```

Features:
- Optimized build with module exclusions
- Compression support (if UPX available)
- Strips debug symbols
- Includes all necessary dependencies

Output: `dist/Analytics_Formatter.exe`

### Option 2: Using build.bat (Windows)

Double-click or run from command prompt:

```bash
build.bat
```

Features:
- Simple one-file executable
- Console window enabled
- Quick build process

Output: `dist/Analytics_Formatter.exe`

### Option 3: Using build_simple.py

Creates a simple executable without optimizations:

```bash
python build_simple.py
```

Features:
- Minimal build options
- Faster build time
- Larger file size (but simpler)

Output: `dist/Analytics_Formatter.exe`

### Option 4: Manual PyInstaller Command

If you prefer to build manually:

```bash
pip install pyinstaller
pyinstaller --onefile --name=Analytics_Formatter --console Analytics_Formatter.py
```

Output: `dist/Analytics_Formatter.exe`

## After Building

Once the build is complete:

1. Find your executable at: `dist/Analytics_Formatter.exe`
2. Copy to any Windows machine (the .exe is standalone)
3. Run directly - no Python installation required

## Build Options Comparison

| Method | Build Time | File Size | Optimization | Best For |
|--------|-----------|-----------|--------------|----------|
| build_exe.py | Medium | Smallest | High | Production/Release |
| build.bat | Fast | Medium | Low | Quick testing |
| build_simple.py | Fast | Large | None | Development |
| Manual command | Fast | Medium | Low | Custom builds |

## Troubleshooting

### Build Issues

**PyInstaller not found:**
```bash
pip install pyinstaller
```

**Module import errors during build:**
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Try using `build_simple.py` for a basic build

**Executable is too large:**
- Use `build_exe.py` for optimized builds
- The optimized build excludes unnecessary modules

### Runtime Issues

**No log files found:**
- Check if log directory exists
- Place a sample log file in the script directory
- Update the log directory path in `Analytics_Formatter.py` (line ~802)

**Excel file locked:**
- Close Excel manually and retry
- Use 'N' command to create a new file instead of 'R'

## Quick Reference

### Running the Project
```bash
pip install -r requirements.txt
python Analytics_Formatter.py
```

### Creating a Build
```bash
# Option 1: Optimized build (recommended)
python build_exe.py

# Option 2: Simple batch file
build.bat

# Option 3: Simple Python script
python build_simple.py
```

### Running the Executable
```bash
dist\Analytics_Formatter.exe
```

## Additional Resources

- See `README.md` for detailed documentation
- Check `requirements.txt` for all dependencies
- Sample log files: `sample_input.log`, `sample_input.txt`

For more help, check the main `README.md` file.
