#!/usr/bin/env python3
"""
Build script to package the Hello App as a Windows executable.

This script uses PyInstaller to create a standalone .exe file that can run
on Windows 10/11 without requiring Python to be installed.
"""

import os
import sys
import subprocess

def build_exe():
    """Build the executable using PyInstaller."""
    print("Building Hello App executable...")
    
    # PyInstaller command to create a single executable file
    cmd = [
        "pyinstaller",
        "--onefile",           # Create a single executable file
        "--windowed",          # Hide console window (GUI app)
        "--name=HelloApp",     # Name of the executable
        "--clean",             # Clean PyInstaller cache
        "hello_app.py"
    ]
    
    try:
        # Run PyInstaller
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build successful!")
        print(f"Executable created: dist/HelloApp.exe")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        print(f"Error output: {e.stderr}")
        return False
    except FileNotFoundError:
        print("PyInstaller not found. Please install it first:")
        print("pip install pyinstaller")
        return False

def main():
    """Main function."""
    if not os.path.exists("hello_app.py"):
        print("Error: hello_app.py not found!")
        sys.exit(1)
    
    success = build_exe()
    if success:
        print("\nBuild completed successfully!")
        print("You can find the executable at: dist/HelloApp.exe")
    else:
        print("\nBuild failed. Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    main()