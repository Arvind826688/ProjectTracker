#!/usr/bin/env python3
"""
Build script for creating standalone executable
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def clean_build():
    """Clean previous build artifacts"""
    dirs_to_clean = ['build', 'dist']
    for dir_name in dirs_to_clean:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"Cleaning {dir_name}/...")
            shutil.rmtree(dir_path)


def build_executable():
    """Build standalone executable using PyInstaller"""
    print("Building Disciplin executable...")
    
    # PyInstaller command
    cmd = [
        'pyinstaller',
        '--name=Disciplin',
        '--windowed',  # No console window
        '--onefile',   # Single executable
        '--icon=src/resources/icons/icon.ico',
        '--add-data=src/resources:resources',
        '--hidden-import=PyQt6',
        '--hidden-import=PyQt6.QtCore',
        '--hidden-import=PyQt6.QtWidgets',
        '--hidden-import=PyQt6.QtGui',
        'main.py'
    ]
    
    # Adjust command for platform
    if sys.platform == 'darwin':
        cmd[3] = '--icon=src/resources/icons/icon.icns'
    
    try:
        subprocess.run(cmd, check=True)
        print("\n✓ Build successful!")
        print(f"Executable location: {Path('dist').absolute()}")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Build failed: {e}")
        sys.exit(1)


def main():
    """Main build process"""
    print("Disciplin Build Tool\n" + "="*50)
    
    # Check if PyInstaller is installed
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller not found. Installing...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], check=True)
    
    clean_build()
    build_executable()
    
    print("\nBuild process completed!")


if __name__ == '__main__':
    main()
