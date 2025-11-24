#!/usr/bin/env python3
"""
System Tray Manager - Production Ready
System tray icon with context menu and background operation
"""

import sys
from typing import Optional, Callable

try:
    from PySide6.QtWidgets import QSystemTrayIcon, QMenu
    from PySide6.QtGui import QIcon, QAction
    from PySide6.QtCore import Signal, QObject
except ImportError:
    print("WARNING: PySide6 not available")


class SystemTrayManager(QObject):
    """Enhanced system tray manager"""
    
    # Signals
    show_window = Signal()
    toggle_hud = Signal()
    export_requested = Signal()
    import_requested = Signal()
    settings_requested = Signal()
    quit_requested = Signal()
    
    def __init__(self, app_name: str = "Project Tracker", icon_path: Optional[str] = None):
        super().__init__()
        self.app_name = app_name
        self.tray_icon = None
        self.menu = None
        self._init_tray(icon_path)
    
    def _init_tray(self, icon_path: Optional[str] = None):
        """Initialize system tray icon and menu"""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            print("WARNING: System tray not available on this system")
            return
        
        # Create tray icon
        self.tray_icon = QSystemTrayIcon()
        
        # Set icon
        if icon_path:
            self.tray_icon.setIcon(QIcon(icon_path))
        else:
            # Use default system icon
            from PySide6.QtWidgets import QStyle, QApplication
            style = QApplication.style()
            icon = style.standardIcon(QStyle.StandardPixmap.SP_DesktopIcon)
            self.tray_icon.setIcon(icon)
        
        self.tray_icon.setToolTip(self.app_name)
        
        # Create context menu
        self._create_menu()
        
        # Connect signals
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.messageClicked.connect(self.show_window.emit)
    
    def _create_menu(self):
        """Create tray context menu"""
        self.menu = QMenu()
        
        # Show/Hide window
        show_action = QAction("📊 Show Project Tracker", self.menu)
        show_action.triggered.connect(self.show_window.emit)
        self.menu.addAction(show_action)
        
        self.menu.addSeparator()
        
        # Toggle HUD overlay
        hud_action = QAction("📊 Toggle HUD Overlay", self.menu)
        hud_action.triggered.connect(self.toggle_hud.emit)
        self.menu.addAction(hud_action)
        
        self.menu.addSeparator()
        
        # Export data
        export_action = QAction("💾 Export Data", self.menu)
        export_action.triggered.connect(self.export_requested.emit)
        self.menu.addAction(export_action)
        
        # Import data
        import_action = QAction("📥 Import Data", self.menu)
        import_action.triggered.connect(self.import_requested.emit)
        self.menu.addAction(import_action)
        
        self.menu.addSeparator()
        
        # Settings
        settings_action = QAction("⚙️ Settings", self.menu)
        settings_action.triggered.connect(self.settings_requested.emit)
        self.menu.addAction(settings_action)
        
        self.menu.addSeparator()
        
        # Quit
        quit_action = QAction("❌ Quit", self.menu)
        quit_action.triggered.connect(self.quit_requested.emit)
        self.menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(self.menu)
    
    def _on_tray_activated(self, reason):
        """Handle tray icon activation"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_window.emit()
        elif reason == QSystemTrayIcon.Trigger:
            # Single click - could show quick stats
            pass
    
    def show(self):
        """Show system tray icon"""
        if self.tray_icon:
            self.tray_icon.show()
    
    def hide(self):
        """Hide system tray icon"""
        if self.tray_icon:
            self.tray_icon.hide()
    
    def show_message(self, title: str, message: str, icon=None, duration: int = 3000):
        """Show tray notification"""
        if self.tray_icon and self.tray_icon.supportsMessages():
            if icon is None:
                icon = QSystemTrayIcon.Information
            self.tray_icon.showMessage(title, message, icon, duration)
    
    def update_tooltip(self, tooltip: str):
        """Update tray icon tooltip"""
        if self.tray_icon:
            self.tray_icon.setToolTip(tooltip)
    
    def set_icon(self, icon: QIcon):
        """Set tray icon"""
        if self.tray_icon:
            self.tray_icon.setIcon(icon)
