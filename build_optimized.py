"""
Optimized build script to create minimal executable from Analytics_Formatter.py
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

def download_upx():
    """Download UPX for compression if not available"""
    if not os.path.exists("upx.exe"):
        print("UPX not found. Downloading UPX for compression...")
        try:
            # Download UPX from GitHub releases
            import urllib.request
            url = "https://github.com/upx/upx/releases/download/v4.2.1/upx-4.2.1-win64.exe"
            urllib.request.urlretrieve(url, "upx.exe")
            print("✅ UPX downloaded successfully")
        except Exception as e:
            print(f"⚠️  Could not download UPX: {e}")
            print("Continuing without UPX compression...")

def build_optimized_executable():
    """Build the executable using PyInstaller with maximum optimization"""
    print("Building optimized executable...")
    
    # PyInstaller command with maximum optimization
    cmd = [
        "pyinstaller",
        "--onefile",  # Single executable
        "--console",  # Show console
        "--name=Analytics_Formatter",  # Name
        "--strip",  # Strip debug symbols
        "--optimize=2",  # Maximum optimization
        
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
        "--exclude-module=pydoc",
        "--exclude-module=email",
        "--exclude-module=html",
        "--exclude-module=http",
        "--exclude-module=urllib",
        "--exclude-module=xml",
        "--exclude-module=xmlrpc",
        "--exclude-module=pickle",
        "--exclude-module=multiprocessing",
        "--exclude-module=concurrent",
        "--exclude-module=asyncio",
        "--exclude-module=sqlite3",
        "--exclude-module=ssl",
        "--exclude-module=cryptography",
        "--exclude-module=hashlib",
        "--exclude-module=hmac",
        "--exclude-module=secrets",
        "--exclude-module=base64",
        "--exclude-module=binascii",
        "--exclude-module=quopri",
        "--exclude-module=uu",
        "--exclude-module=encodings",
        "--exclude-module=codecs",
        "--exclude-module=locale",
        "--exclude-module=gettext",
        "--exclude-module=calendar",
        "--exclude-module=zoneinfo",
        
        # Only essential hidden imports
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
        
        # UPX compression
        "--upx-dir=.",
        "--upx-exclude=vcruntime140.dll",
        
        "Analytics_Formatter.py"
    ]
    
    # Remove UPX if not available
    if not os.path.exists("upx.exe"):
        cmd = [arg for arg in cmd if not arg.startswith("--upx")]
        print("⚠️  UPX not found. Building without compression.")
    
    try:
        subprocess.check_call(cmd)
        print("\n✅ Optimized executable created successfully!")
        
        # Get file size
        exe_path = "dist/Analytics_Formatter.exe"
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print(f"📊 Executable size: {size_mb:.1f} MB")
            print(f"📍 Location: {exe_path}")
        
        print("\nYou can now run the executable directly without Python installation.")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error building executable: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("📊 Analytics Log Formatter - Optimized Build")
    print("=" * 50)
    
    # Install PyInstaller if needed
    install_pyinstaller()
    
    # Download UPX for compression
    download_upx()
    
    # Build the optimized executable
    if build_optimized_executable():
        print("\n🎉 Optimized build completed successfully!")
        print("\nNext steps:")
        print("1. Find your executable at: dist/Analytics_Formatter.exe")
        print("2. Copy the executable to any Windows machine")
        print("3. Run it directly - no Python installation required!")
    else:
        print("\n❌ Build failed. Please check the error messages above.") 