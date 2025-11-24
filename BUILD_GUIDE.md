# 🔨 Project Tracker - Complete Build Guide

## Overview

This guide provides complete instructions for building Project Tracker into standalone executables for Windows, macOS, and Linux.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Build](#quick-build)
- [Platform-Specific Builds](#platform-specific-builds)
- [Advanced Configuration](#advanced-configuration)
- [Distribution](#distribution)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

### All Platforms

1. **Python 3.8+** installed
2. **Git** installed
3. **Virtual environment** (recommended)

```bash
# Clone repository
git clone https://github.com/venomunicorn/ProjectTracker.git
cd ProjectTracker

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements-prod.txt
pip install pyinstaller
```

### Windows-Specific

- **Visual C++ Redistributable** (included in PyInstaller bundle)
- **Windows 10/11** for modern UI support

### macOS-Specific

- **Xcode Command Line Tools**: `xcode-select --install`
- **Code signing certificate** (optional, for distribution)

### Linux-Specific

- **Build essentials**: `sudo apt-get install build-essential`
- **System libraries**: `sudo apt-get install libxcb-xinerama0`

---

## Quick Build

### Option 1: Automatic Build Script

```bash
# Make build script executable
chmod +x build.sh  # macOS/Linux

# Run build
./build.sh  # macOS/Linux
build.bat   # Windows
```

### Option 2: Manual PyInstaller Command

```bash
pyinstaller --clean --noconfirm project_tracker.spec
```

The executable will be in `dist/ProjectTracker` (or `dist/ProjectTracker.exe` on Windows).

---

## Platform-Specific Builds

### Windows Executable (.exe)

#### Basic Build

```bash
pyinstaller --onefile --windowed \
    --name="ProjectTracker" \
    --icon=assets/icon.ico \
    --add-data="*.py;." \
    --hidden-import="PySide6.QtCore" \
    --hidden-import="PySide6.QtWidgets" \
    --hidden-import="PySide6.QtGui" \
    project_tracker_enhanced.py
```

#### Advanced Build with Spec File

Create `project_tracker.spec`:

```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['project_tracker_enhanced.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('focus_mode.py', '.'),
        ('hud_overlay.py', '.'),
        ('heatmap_calendar.py', '.'),
        ('glassmorphism_effects.py', '.'),
        ('profile_manager.py', '.'),
        ('system_tray_manager.py', '.'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtWidgets',
        'PySide6.QtGui',
        'cryptography',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy', 'pandas'],  # Reduce size
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ProjectTracker',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',
    version_file='version_info.txt'  # Optional
)
```

#### Create Version Info (Optional)

Create `version_info.txt`:

```
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(3, 0, 0, 0),
    prodvers=(3, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          u'040904B0',
          [StringStruct(u'CompanyName', u'VenomunicornDev'),
          StringStruct(u'FileDescription', u'Project Tracker - Enhanced'),
          StringStruct(u'FileVersion', u'3.0.0.0'),
          StringStruct(u'InternalName', u'ProjectTracker'),
          StringStruct(u'LegalCopyright', u'Copyright (c) 2025 VenomunicornDev'),
          StringStruct(u'OriginalFilename', u'ProjectTracker.exe'),
          StringStruct(u'ProductName', u'Project Tracker'),
          StringStruct(u'ProductVersion', u'3.0.0.0')])
      ]
    ),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
```

#### Build Command

```bash
pyinstaller --clean --noconfirm project_tracker.spec
```

#### Create Windows Installer with Inno Setup

Create `installer.iss`:

```iss
[Setup]
AppName=Project Tracker
AppVersion=3.0
AppPublisher=VenomunicornDev
DefaultDirName={autopf}\ProjectTracker
DefaultGroupName=Project Tracker
OutputDir=installers
OutputBaseFilename=ProjectTracker-Setup-v3.0
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest

[Files]
Source: "dist\ProjectTracker.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Project Tracker"; Filename: "{app}\ProjectTracker.exe"
Name: "{group}\Uninstall Project Tracker"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Project Tracker"; Filename: "{app}\ProjectTracker.exe"

[Run]
Filename: "{app}\ProjectTracker.exe"; Description: "Launch Project Tracker"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{userappdata}\ProjectTracker"
```

Build installer:

```bash
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
```

---

### macOS Application Bundle (.app)

#### Basic Build

```bash
pyinstaller --onefile --windowed \
    --name="ProjectTracker" \
    --icon=assets/icon.icns \
    --osx-bundle-identifier=com.venomunicorn.projecttracker \
    --add-data="*.py:." \
    project_tracker_enhanced.py
```

#### Create App Bundle with py2app

Create `setup.py`:

```python
from setuptools import setup

APP = ['project_tracker_enhanced.py']
DATA_FILES = [
    'focus_mode.py',
    'hud_overlay.py',
    'heatmap_calendar.py',
    'glassmorphism_effects.py',
    'profile_manager.py',
    'system_tray_manager.py',
]
OPTIONS = {
    'argv_emulation': False,
    'packages': ['PySide6'],
    'iconfile': 'assets/icon.icns',
    'plist': {
        'CFBundleName': 'Project Tracker',
        'CFBundleDisplayName': 'Project Tracker',
        'CFBundleIdentifier': 'com.venomunicorn.projecttracker',
        'CFBundleVersion': '3.0.0',
        'CFBundleShortVersionString': '3.0',
        'NSHighResolutionCapable': True,
    }
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
```

Build:

```bash
python setup.py py2app
```

#### Code Signing (Optional)

```bash
# Sign the app
codesign --deep --force --verify --verbose \
    --sign "Developer ID Application: Your Name (TEAM_ID)" \
    "dist/ProjectTracker.app"

# Verify signature
codesign --verify --deep --strict --verbose=2 "dist/ProjectTracker.app"
spctl -a -t exec -vv "dist/ProjectTracker.app"
```

#### Create DMG Installer

```bash
# Install create-dmg
brew install create-dmg

# Create DMG
create-dmg \
    --volname "Project Tracker" \
    --volicon "assets/icon.icns" \
    --window-pos 200 120 \
    --window-size 800 400 \
    --icon-size 100 \
    --icon "ProjectTracker.app" 200 190 \
    --hide-extension "ProjectTracker.app" \
    --app-drop-link 600 185 \
    "ProjectTracker-3.0.dmg" \
    "dist/ProjectTracker.app"
```

---

### Linux AppImage

#### Build Executable

```bash
pyinstaller --onefile \
    --name="ProjectTracker" \
    --add-data="*.py:." \
    project_tracker_enhanced.py
```

#### Create AppImage

```bash
# Download appimagetool
wget "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage"
chmod +x appimagetool-x86_64.AppImage

# Create AppDir structure
mkdir -p AppDir/usr/bin
mkdir -p AppDir/usr/share/applications
mkdir -p AppDir/usr/share/icons/hicolor/256x256/apps

# Copy files
cp dist/ProjectTracker AppDir/usr/bin/
cp assets/icon.png AppDir/usr/share/icons/hicolor/256x256/apps/projecttracker.png
cp assets/icon.png AppDir/projecttracker.png

# Create desktop file
cat > AppDir/usr/share/applications/projecttracker.desktop << EOF
[Desktop Entry]
Type=Application
Name=Project Tracker
Exec=ProjectTracker
Icon=projecttracker
Categories=Utility;Office;
Terminal=false
EOF

cp AppDir/usr/share/applications/projecttracker.desktop AppDir/

# Create AppRun
cat > AppDir/AppRun << 'EOF'
#!/bin/bash
HERE="$(dirname "$(readlink -f "${0}")")"
export PATH="${HERE}/usr/bin:${PATH}"
export LD_LIBRARY_PATH="${HERE}/usr/lib:${LD_LIBRARY_PATH}"
exec "${HERE}/usr/bin/ProjectTracker" "$@"
EOF

chmod +x AppDir/AppRun

# Build AppImage
./appimagetool-x86_64.AppImage AppDir ProjectTracker-3.0-x86_64.AppImage
```

---

## Advanced Configuration

### Reduce Executable Size

```python
# In spec file
a = Analysis(
    ...
    excludes=[
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'IPython',
        'jupyter',
        'notebook',
        'tkinter',
    ],
)
```

### Enable UPX Compression

```bash
# Install UPX
# Windows: Download from https://upx.github.io/
# macOS: brew install upx
# Linux: sudo apt-get install upx-ucl

# Build with UPX
pyinstaller --clean --noconfirm --upx-dir=/path/to/upx project_tracker.spec
```

### Multiple Executables

```python
# In spec file
exe1 = EXE(..., name='ProjectTracker')
exe2 = EXE(..., name='ProjectTrackerCLI')

COLLECT(exe1, exe2, ...)
```

---

## Distribution

### GitHub Releases

```bash
# Create release
gh release create v3.0 \
    --title "Project Tracker v3.0" \
    --notes "Production release with all 77 features" \
    dist/ProjectTracker.exe \
    installers/ProjectTracker-Setup-v3.0.exe \
    ProjectTracker-3.0.dmg \
    ProjectTracker-3.0-x86_64.AppImage
```

### Auto-Update System (Optional)

```python
import requests
from packaging import version

class UpdateChecker:
    RELEASES_URL = "https://api.github.com/repos/venomunicorn/ProjectTracker/releases/latest"
    CURRENT_VERSION = "3.0.0"
    
    def check_for_updates(self) -> Optional[dict]:
        try:
            response = requests.get(self.RELEASES_URL, timeout=5)
            if response.status_code == 200:
                data = response.json()
                latest_version = data['tag_name'].lstrip('v')
                
                if version.parse(latest_version) > version.parse(self.CURRENT_VERSION):
                    return {
                        'version': latest_version,
                        'url': data['html_url'],
                        'notes': data['body']
                    }
        except:
            pass
        return None
```

---

## Troubleshooting

### Common Issues

#### "Module not found" errors

```bash
# Add to spec file hiddenimports
hiddenimports=['missing_module']

# Or add to command line
pyinstaller --hidden-import=missing_module ...
```

#### "Failed to execute script"

```bash
# Run with console to see errors
pyinstaller --console ...  # Instead of --windowed

# Check for missing dependencies
pip list
```

#### Large executable size

```bash
# Use --onedir instead of --onefile (faster startup)
pyinstaller --onedir ...

# Exclude unnecessary modules (see spec file)
# Enable UPX compression
```

#### macOS "App is damaged" error

```bash
# Remove quarantine attribute
xattr -cr "ProjectTracker.app"

# Or disable Gatekeeper (not recommended)
sudo spctl --master-disable
```

#### Linux missing libraries

```bash
# Check dependencies
ldd dist/ProjectTracker

# Install missing libraries
sudo apt-get install libxcb-xinerama0 libxcb-cursor0
```

### Debug Mode

```python
# Add to spec file
exe = EXE(
    ...
    debug=True,  # Enable debug output
    console=True,  # Show console window
)
```

---

## Testing the Build

```bash
# Test executable
./dist/ProjectTracker

# Test on clean system (VM recommended)
# - Windows 10/11
# - macOS 11+
# - Ubuntu 20.04+

# Check startup time
time ./dist/ProjectTracker

# Monitor memory usage
top -p $(pgrep ProjectTracker)

# Test all features
# - Create project
# - Add sub-tasks
# - Time tracking
# - Export/import
# - HUD overlay
# - Focus mode
# - etc.
```

---

## Build Automation (CI/CD)

### GitHub Actions

Create `.github/workflows/build.yml`:

```yaml
name: Build Executables

on:
  push:
    tags:
      - 'v*'

jobs:
  build-windows:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: |
          pip install -r requirements-prod.txt
          pip install pyinstaller
          pyinstaller --clean --noconfirm project_tracker.spec
      - uses: actions/upload-artifact@v3
        with:
          name: windows-executable
          path: dist/ProjectTracker.exe

  build-macos:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: |
          pip install -r requirements-prod.txt
          pip install pyinstaller
          pyinstaller --clean --noconfirm project_tracker.spec
      - uses: actions/upload-artifact@v3
        with:
          name: macos-app
          path: dist/ProjectTracker.app

  build-linux:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: |
          pip install -r requirements-prod.txt
          pip install pyinstaller
          pyinstaller --clean --noconfirm project_tracker.spec
      - uses: actions/upload-artifact@v3
        with:
          name: linux-executable
          path: dist/ProjectTracker

  release:
    needs: [build-windows, build-macos, build-linux]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v3
      - uses: softprops/action-gh-release@v1
        with:
          files: |
            windows-executable/ProjectTracker.exe
            macos-app/ProjectTracker.app
            linux-executable/ProjectTracker
```

---

## Summary

This guide covers:

- ✅ Building executables for Windows, macOS, and Linux
- ✅ Creating installers and packages
- ✅ Code signing and security
- ✅ Size optimization
- ✅ Distribution methods
- ✅ Troubleshooting common issues
- ✅ CI/CD automation

For support, see:
- [README.md](README.md) - Feature documentation
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Deployment details
- [GitHub Issues](https://github.com/venomunicorn/ProjectTracker/issues)

---

**Version**: 3.0
**Last Updated**: November 24, 2025
**Status**: ✅ Complete