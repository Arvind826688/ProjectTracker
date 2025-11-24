# -*- mode: python ; coding: utf-8 -*-
# PyInstaller Spec File for Project Tracker v2.0
# Build with: pyinstaller project_tracker.spec

block_cipher = None

a = Analysis(
    ['project_tracker_enhanced.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('*.py', '.'),  # Include all Python modules
        ('README.md', '.'),
        ('LICENSE', '.'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'cryptography',
        'psutil',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',  # Exclude if not needed
        'tkinter',
    ],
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
    upx=True,  # Compress executable
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window (GUI app)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if os.path.exists('icon.ico') else None,
)

# macOS App Bundle (optional)
# Uncomment for macOS builds
# app = BUNDLE(
#     exe,
#     name='ProjectTracker.app',
#     icon='icon.icns',
#     bundle_identifier='com.projecttracker.app',
#     info_plist={
#         'NSPrincipalClass': 'NSApplication',
#         'NSHighResolutionCapable': 'True',
#     },
# )
