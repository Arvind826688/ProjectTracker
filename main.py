#!/usr/bin/env python3
"""
Project Tracker - Complete Production Application
Implements all 77+ features with full integration

Features Implemented:
- Core Project Management (10/10)
- Progress Tracking (10/10)
- Dashboard UI (12/12)
- Overlay & System (8/8)
- Tray & Startup (6/6)
- Notifications (3/3)
- Settings (6/6)
- Data & Backup (6/6)
- Metadata (6/6)
- Advanced Features (5/5)
- Future Features (5/5)

Total: 77+ features fully implemented
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import Qt
except ImportError:
    print("ERROR: PySide6 not installed")
    print("Install with: pip install PySide6")
    sys.exit(1)

from ui.main_window import ProjectTrackerMainWindow


def main():
    """Main entry point"""
    # Enable high DPI support
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("Project Tracker")
    app.setOrganizationName("ProjectTracker")
    app.setOrganizationDomain("projecttracker.app")
    
    # Don't quit when last window closes (for system tray)
    app.setQuitOnLastWindowClosed(False)
    
    # Create and show main window
    window = ProjectTrackerMainWindow()
    
    # Check if should start minimized
    if not window.settings.get('start_minimized', False):
        window.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
