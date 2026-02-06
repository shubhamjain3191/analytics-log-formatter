"""
Build script to create executable from Analytics_Formatter.py
"""
import subprocess
import sys
import os

def install_pyinstaller():
    """Install PyInstaller if not already installed"""
    try:
        import PyInstaller
        print("PyInstaller is already installed.")
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("PyInstaller installed successfully.")

def build_executable():
    """Build the executable using PyInstaller"""
    print("Building executable...")
    
    # PyInstaller command with optimization options
    cmd = [
        "pyinstaller",
        "--onefile",  # Create a single executable file
        "--console",  # Show console window
        "--name=Analytics_Formatter",  # Name of the executable
        "--icon=icon.ico",  # Icon file (optional, remove if no icon)
        "--add-data=requirements.txt;.",  # Include requirements file
        
        # Safe module exclusions (only exclude truly unnecessary modules)
        "--exclude-module=matplotlib",
        "--exclude-module=scipy",
        "--exclude-module=IPython",
        "--exclude-module=jupyter",
        "--exclude-module=notebook",
        "--exclude-module=qt5",
        "--exclude-module=PyQt5",
        "--exclude-module=PySide2",
        "--exclude-module=tkinter",
        "--exclude-module=wx",
        "--exclude-module=test",
        "--exclude-module=unittest",
        "--exclude-module=doctest",
        "--exclude-module=pdb",
        # Removed pydoc - needed by pyarrow (used by pandas)
        # Removed urllib, email, html, http, xml, pickle, multiprocessing, concurrent, sqlite3
        # These are needed by PyInstaller or pandas
        "--exclude-module=xmlrpc",
        "--exclude-module=asyncio",
        "--exclude-module=ssl",
        "--exclude-module=cryptography",
        # Removed quopri and uu - needed by email package
        # Removed gettext - needed by argparse
        
        # Only include necessary hidden imports
        "--hidden-import=pandas",
        "--hidden-import=openpyxl",
        "--hidden-import=json",
        "--hidden-import=re",
        "--hidden-import=datetime",
        "--hidden-import=os",
        "--hidden-import=glob",
        "--hidden-import=subprocess",
        "--hidden-import=platform",
        "--hidden-import=time",
        
        # Strip debug symbols and optimize
        "--strip",
        "--optimize=2",
        
        # Use UPX compression if available
        "--upx-dir=upx",
        "--upx-exclude=vcruntime140.dll",
        
        "Analytics_Formatter.py"
    ]
    
    # Remove icon option if icon file doesn't exist
    if not os.path.exists("icon.ico"):
        cmd = [arg for arg in cmd if not arg.startswith("--icon")]
    
    # Remove UPX if not available
    if not os.path.exists("upx") and not os.path.exists("upx.exe"):
        cmd = [arg for arg in cmd if not arg.startswith("--upx")]
    
    try:
        subprocess.check_call(cmd)
        print("\nExecutable created successfully!")
        print("Location: dist/Analytics_Formatter.exe")
        print("\nYou can now run the executable directly without Python installation.")
    except subprocess.CalledProcessError as e:
        print(f"Error building executable: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("Analytics Log Formatter - Executable Builder")
    print("=" * 50)
    
    # Install PyInstaller if needed
    install_pyinstaller()
    
    # Build the executable
    if build_executable():
        print("\nBuild completed successfully!")
        print("\nNext steps:")
        print("1. Find your executable at: dist/Analytics_Formatter.exe")
        print("2. Copy the executable to any Windows machine")
        print("3. Run it directly - no Python installation required!")
    else:
        print("\nBuild failed. Please check the error messages above.") 