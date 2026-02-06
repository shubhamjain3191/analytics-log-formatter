"""
Simple build script to create executable from Analytics_Formatter.py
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

def build_simple_executable():
    """Build the executable using PyInstaller with minimal optimization"""
    print("Building simple executable...")
    
    # Basic PyInstaller command with minimal options
    cmd = [
        "pyinstaller",
        "--onefile",  # Single executable
        "--console",  # Show console
        "--name=Analytics_Formatter",  # Name
        "--clean",  # Clean cache
        "Analytics_Formatter.py"
    ]
    
    try:
        subprocess.check_call(cmd)
        print("\n✅ Simple executable created successfully!")
        
        # Get file size
        exe_path = "dist/Analytics_Formatter.exe"
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print(f"📊 Executable size: {size_mb:.1f} MB")
            print(f"📍 Location: {exe_path}")
        
        print("\nYou can now run the executable directly without Python installation.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error building executable: {e}")
        return False

if __name__ == "__main__":
    print("📊 Analytics Log Formatter - Simple Build")
    print("=" * 50)
    
    # Install PyInstaller if needed
    install_pyinstaller()
    
    # Build the simple executable
    if build_simple_executable():
        print("\n🎉 Simple build completed successfully!")
        print("\nNext steps:")
        print("1. Find your executable at: dist/Analytics_Formatter.exe")
        print("2. Copy the executable to any Windows machine")
        print("3. Run it directly - no Python installation required!")
    else:
        print("\n❌ Build failed. Please check the error messages above.") 