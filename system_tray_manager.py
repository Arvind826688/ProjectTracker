#!/usr/bin/env python3
"""
System Tray Manager - Complete system tray integration with startup control
Production-ready with cross-platform auto-start support
"""

import sys
import os
import platform
from pathlib import Path
from typing import Optional, Callable

try:
    from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication, QMessageBox
    from PySide6.QtGui import QIcon, QAction
    from PySide6.QtCore import QSettings, QObject, Signal, QFileInfo
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)


class AutoStartManager:
    """
    Cross-platform auto-start management
    
    Supports:
    - Windows: Registry startup
    - Linux: .desktop file in autostart
    - macOS: LaunchAgent plist
    """

    def __init__(self, app_name: str, app_path: str):
        self.app_name = app_name
        self.app_path = app_path
        self.system = platform.system()

    def is_enabled(self) -> bool:
        """Check if auto-start is enabled"""
        if self.system == "Windows":
            return self._check_windows_startup()
        elif self.system == "Linux":
            return self._check_linux_startup()
        elif self.system == "Darwin":
            return self._check_macos_startup()
        return False

    def enable(self) -> bool:
        """Enable auto-start"""
        try:
            if self.system == "Windows":
                return self._enable_windows_startup()
            elif self.system == "Linux":
                return self._enable_linux_startup()
            elif self.system == "Darwin":
                return self._enable_macos_startup()
            return False
        except Exception as e:
            print(f"Error enabling auto-start: {e}")
            return False

    def disable(self) -> bool:
        """Disable auto-start"""
        try:
            if self.system == "Windows":
                return self._disable_windows_startup()
            elif self.system == "Linux":
                return self._disable_linux_startup()
            elif self.system == "Darwin":
                return self._disable_macos_startup()
            return False
        except Exception as e:
            print(f"Error disabling auto-start: {e}")
            return False

    # Windows implementation
    def _check_windows_startup(self) -> bool:
        """Check Windows registry for startup entry"""
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_READ
            )
            try:
                winreg.QueryValueEx(key, self.app_name)
                return True
            except FileNotFoundError:
                return False
            finally:
                winreg.CloseKey(key)
        except Exception:
            return False

    def _enable_windows_startup(self) -> bool:
        """Add to Windows startup via registry"""
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            winreg.SetValueEx(key, self.app_name, 0, winreg.REG_SZ, self.app_path)
            winreg.CloseKey(key)
            return True
        except Exception as e:
            print(f"Windows startup error: {e}")
            return False

    def _disable_windows_startup(self) -> bool:
        """Remove from Windows startup"""
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            try:
                winreg.DeleteValue(key, self.app_name)
                return True
            except FileNotFoundError:
                return True
            finally:
                winreg.CloseKey(key)
        except Exception as e:
            print(f"Windows startup removal error: {e}")
            return False

    # Linux implementation
    def _get_linux_autostart_path(self) -> Path:
        """Get Linux autostart directory path"""
        xdg_config = os.environ.get('XDG_CONFIG_HOME')
        if xdg_config:
            config_dir = Path(xdg_config)
        else:
            config_dir = Path.home() / '.config'
        return config_dir / 'autostart' / f'{self.app_name}.desktop'

    def _check_linux_startup(self) -> bool:
        """Check if Linux .desktop file exists"""
        return self._get_linux_autostart_path().exists()

    def _enable_linux_startup(self) -> bool:
        """Create .desktop file in autostart"""
        desktop_path = self._get_linux_autostart_path()
        desktop_path.parent.mkdir(parents=True, exist_ok=True)

        desktop_content = f"""[Desktop Entry]
Type=Application
Name={self.app_name}
Exec={self.app_path}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
"""
        try:
            with open(desktop_path, 'w') as f:
                f.write(desktop_content)
            os.chmod(desktop_path, 0o755)
            return True
        except Exception as e:
            print(f"Linux startup error: {e}")
            return False

    def _disable_linux_startup(self) -> bool:
        """Remove .desktop file from autostart"""
        try:
            desktop_path = self._get_linux_autostart_path()
            if desktop_path.exists():
                desktop_path.unlink()
            return True
        except Exception as e:
            print(f"Linux startup removal error: {e}")
            return False

    # macOS implementation
    def _get_macos_plist_path(self) -> Path:
        """Get macOS LaunchAgents plist path"""
        return Path.home() / 'Library' / 'LaunchAgents' / f'com.{self.app_name}.plist'

    def _check_macos_startup(self) -> bool:
        """Check if macOS plist file exists"""
        return self._get_macos_plist_path().exists()

    def _enable_macos_startup(self) -> bool:
        """Create plist file in LaunchAgents"""
        plist_path = self._get_macos_plist_path()
        plist_path.parent.mkdir(parents=True, exist_ok=True)

        plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.{self.app_name}</string>
    <key>ProgramArguments</key>
    <array>
        <string>{self.app_path}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <false/>
</dict>
</plist>
"""
        try:
            with open(plist_path, 'w') as f:
                f.write(plist_content)
            return True
        except Exception as e:
            print(f"macOS startup error: {e}")
            return False

    def _disable_macos_startup(self) -> bool:
        """Remove plist file from LaunchAgents"""
        try:
            plist_path = self._get_macos_plist_path()
            if plist_path.exists():
                plist_path.unlink()
            return True
        except Exception as e:
            print(f"macOS startup removal error: {e}")
            return False


class SystemTrayManager(QObject):
    """
    Comprehensive system tray management
    
    Features:
    - System tray icon with menu
    - Show/hide main window
    - Toggle HUD overlay
    - Auto-start management
    - Background mode
    - Export/Import data
    - Quit application
    """

    show_window = Signal()
    hide_window = Signal()
    toggle_hud = Signal()
    export_requested = Signal()
    import_requested = Signal()
    quit_requested = Signal()

    def __init__(self, app_name: str = "ProjectTracker", parent=None):
        super().__init__(parent)
        self.app_name = app_name
        self.settings = QSettings("ProjectTracker", "SystemTray")
        
        # Auto-start manager
        app_path = self._get_app_path()
        self.autostart = AutoStartManager(app_name, app_path)
        
        # System tray icon
        self.tray_icon: Optional[QSystemTrayIcon] = None
        self._init_tray()

    def _get_app_path(self) -> str:
        """Get application executable path"""
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            return sys.executable
        else:
            # Running as script
            return sys.executable + ' ' + os.path.abspath(sys.argv[0])

    def _init_tray(self):
        """Initialize system tray icon and menu"""
        self.tray_icon = QSystemTrayIcon(self.parent())
        
        # Set icon (use default icon, can be customized)
        from PySide6.QtWidgets import QStyle
        icon = self.parent().style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.tray_icon.setIcon(icon)
        
        # Create menu
        self._create_menu()
        
        # Show tray icon
        self.tray_icon.show()
        
        # Connect activation signal
        self.tray_icon.activated.connect(self._on_tray_activated)

    def _create_menu(self):
        """Create comprehensive tray menu"""
        menu = QMenu()

        # Show/Hide window
        self.show_action = QAction("Show Window", self)
        self.show_action.triggered.connect(self.show_window.emit)
        menu.addAction(self.show_action)

        menu.addSeparator()

        # HUD Overlay toggle
        self.hud_action = QAction("□ Toggle HUD Overlay", self)
        self.hud_action.setCheckable(True)
        self.hud_action.triggered.connect(self.toggle_hud.emit)
        menu.addAction(self.hud_action)

        menu.addSeparator()

        # Auto-start toggle
        self.autostart_action = QAction("✓ Start on Boot" if self.autostart.is_enabled() else "Start on Boot", self)
        self.autostart_action.setCheckable(True)
        self.autostart_action.setChecked(self.autostart.is_enabled())
        self.autostart_action.triggered.connect(self._toggle_autostart)
        menu.addAction(self.autostart_action)

        menu.addSeparator()

        # Data management
        export_action = QAction("💾 Export Data", self)
        export_action.triggered.connect(self.export_requested.emit)
        menu.addAction(export_action)

        import_action = QAction("📂 Import Data", self)
        import_action.triggered.connect(self.import_requested.emit)
        menu.addAction(import_action)

        menu.addSeparator()

        # Quit
        quit_action = QAction("❌ Quit", self)
        quit_action.triggered.connect(self.quit_requested.emit)
        menu.addAction(quit_action)

        self.tray_icon.setContextMenu(menu)

    def _on_tray_activated(self, reason):
        """Handle tray icon activation"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_window.emit()

    def _toggle_autostart(self, checked: bool):
        """Toggle auto-start on boot"""
        if checked:
            success = self.autostart.enable()
            if success:
                self._show_message("Auto-Start Enabled", "Application will start on boot")
            else:
                self.autostart_action.setChecked(False)
                self._show_message("Error", "Failed to enable auto-start", QSystemTrayIcon.Critical)
        else:
            success = self.autostart.disable()
            if success:
                self._show_message("Auto-Start Disabled", "Application will not start on boot")
            else:
                self.autostart_action.setChecked(True)
                self._show_message("Error", "Failed to disable auto-start", QSystemTrayIcon.Critical)

    def update_hud_status(self, enabled: bool):
        """Update HUD overlay menu item status"""
        if self.hud_action:
            self.hud_action.setChecked(enabled)
            prefix = "■" if enabled else "□"
            self.hud_action.setText(f"{prefix} Toggle HUD Overlay")

    def _show_message(self, title: str, message: str, icon=QSystemTrayIcon.Information):
        """Show tray notification message"""
        if self.tray_icon and self.tray_icon.supportsMessages():
            self.tray_icon.showMessage(title, message, icon, 3000)

    def show_notification(self, title: str, message: str):
        """Public method to show notifications"""
        self._show_message(title, message)

    def is_autostart_enabled(self) -> bool:
        """Check if auto-start is enabled"""
        return self.autostart.is_enabled()

    def cleanup(self):
        """Cleanup system tray"""
        if self.tray_icon:
            self.tray_icon.hide()


class BackgroundModeManager:
    """
    Manages background mode - keeps app running when window closed
    
    Features:
    - Configurable background mode
    - Window close behavior control
    - Persistent settings
    """

    def __init__(self):
        self.settings = QSettings("ProjectTracker", "BackgroundMode")
        self._enabled = self._load_setting()

    def is_enabled(self) -> bool:
        """Check if background mode is enabled"""
        return self._enabled

    def enable(self):
        """Enable background mode"""
        self._enabled = True
        self._save_setting()

    def disable(self):
        """Disable background mode"""
        self._enabled = False
        self._save_setting()

    def toggle(self) -> bool:
        """Toggle background mode"""
        self._enabled = not self._enabled
        self._save_setting()
        return self._enabled

    def _load_setting(self) -> bool:
        """Load background mode setting"""
        return self.settings.value("enabled", True, type=bool)

    def _save_setting(self):
        """Save background mode setting"""
        self.settings.setValue("enabled", self._enabled)


def create_system_tray_manager(app_name: str = "ProjectTracker", parent=None) -> SystemTrayManager:
    """
    Factory function to create system tray manager
    
    Args:
        app_name: Application name for auto-start
        parent: Parent QObject
    
    Returns:
        SystemTrayManager instance
    """
    return SystemTrayManager(app_name, parent)


# Example usage
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    from PySide6.QtWidgets import QMainWindow, QPushButton, QVBoxLayout, QWidget

    class TestWindow(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("System Tray Test")
            self.setGeometry(100, 100, 400, 300)

            # Create tray manager
            self.tray = create_system_tray_manager("TestApp", self)
            self.tray.show_window.connect(self.show)
            self.tray.hide_window.connect(self.hide)
            self.tray.quit_requested.connect(app.quit)

            # Simple UI
            central = QWidget()
            self.setCentralWidget(central)
            layout = QVBoxLayout(central)

            hide_btn = QPushButton("Hide to Tray")
            hide_btn.clicked.connect(self.hide)
            layout.addWidget(hide_btn)

            status_btn = QPushButton("Check Auto-Start Status")
            status_btn.clicked.connect(self._check_status)
            layout.addWidget(status_btn)

        def _check_status(self):
            status = "Enabled" if self.tray.is_autostart_enabled() else "Disabled"
            self.tray.show_notification("Auto-Start Status", f"Auto-start is {status}")

        def closeEvent(self, event):
            event.ignore()
            self.hide()
            self.tray.show_notification("App Minimized", "Application minimized to system tray")

    window = TestWindow()
    window.show()

    sys.exit(app.exec())
