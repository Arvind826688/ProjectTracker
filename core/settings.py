#!/usr/bin/env python3
"""
Settings Manager - Production Ready
Persistent configuration management for all app settings
"""

import sys
from typing import Optional, Dict, Any
from pathlib import Path

try:
    from PySide6.QtCore import QSettings, QPoint
except ImportError:
    print("WARNING: PySide6 not available for settings")
    QSettings = None
    QPoint = None


class SettingsManager:
    """Enhanced settings manager with validation and defaults"""
    
    # Default values
    DEFAULTS = {
        # Appearance
        'theme': 'dark',  # dark, light, auto
        'theme_auto_switch': False,
        'glassmorphism_enabled': False,
        'animations_enabled': True,
        'celebration_animation': True,
        
        # Progress
        'progress_step': 5,
        'progress_auto_calculate': False,
        'show_progress_prediction': True,
        
        # Sorting and filtering
        'sort_method': 'updated',  # updated, alphabetical, progress, deadline, created
        'default_category': 'General',
        'show_archived': False,
        'compact_view': False,
        
        # HUD Overlay
        'hud_enabled': False,
        'hud_opacity': 0.85,
        'hud_position_x': 100,
        'hud_position_y': 100,
        'hud_always_on_top': True,
        'hud_click_through': True,
        
        # System
        'auto_start': False,
        'minimize_to_tray': True,
        'close_to_tray': True,
        'start_minimized': False,
        
        # Notifications
        'notifications_enabled': True,
        'notification_sound': True,
        'notify_on_completion': True,
        'notify_on_deadline': True,
        'deadline_warning_days': 3,
        
        # Pomodoro
        'pomodoro_duration': 25,  # minutes
        'pomodoro_break_duration': 5,
        'pomodoro_long_break': 15,
        'pomodoro_auto_start_break': False,
        
        # Data
        'auto_save_interval': 30,  # seconds
        'backup_enabled': True,
        'max_backups': 10,
        'export_format': 'json',  # json, csv
        
        # Keyboard shortcuts
        'shortcut_new_project': 'Ctrl+N',
        'shortcut_search': 'Ctrl+F',
        'shortcut_palette': 'Ctrl+K',
        'shortcut_save': 'Ctrl+S',
        'shortcut_stats': 'Ctrl+Shift+S',
        
        # Window
        'window_width': 1400,
        'window_height': 900,
        'window_pos_x': -1,  # -1 means center
        'window_pos_y': -1,
        'window_maximized': False,
        
        # Advanced
        'debug_mode': False,
        'language': 'en',
        'date_format': 'YYYY-MM-DD',
        'time_format': '24h',
    }
    
    def __init__(self, organization: str = "ProjectTracker", application: str = "ProjectTrackerApp"):
        """Initialize settings manager"""
        if QSettings is not None:
            self.settings = QSettings(organization, application)
        else:
            # Fallback to dict-based settings
            self.settings = {}
            self._use_fallback = True
            print("Using fallback settings (no QSettings available)")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value with type conversion"""
        # Use provided default or class default
        if default is None:
            default = self.DEFAULTS.get(key)
        
        if hasattr(self, '_use_fallback'):
            return self.settings.get(key, default)
        
        value = self.settings.value(key, default)
        
        # Type conversion based on default type
        if default is not None:
            if isinstance(default, bool):
                # QSettings stores bools as strings
                if isinstance(value, str):
                    return value.lower() in ('true', '1', 'yes')
                return bool(value)
            elif isinstance(default, int):
                try:
                    return int(value)
                except (ValueError, TypeError):
                    return default
            elif isinstance(default, float):
                try:
                    return float(value)
                except (ValueError, TypeError):
                    return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set a setting value"""
        if hasattr(self, '_use_fallback'):
            self.settings[key] = value
        else:
            self.settings.setValue(key, value)
    
    def reset(self, key: str):
        """Reset a setting to default"""
        if key in self.DEFAULTS:
            self.set(key, self.DEFAULTS[key])
    
    def reset_all(self):
        """Reset all settings to defaults"""
        for key, value in self.DEFAULTS.items():
            self.set(key, value)
    
    # === Appearance Settings ===
    
    def get_theme(self) -> str:
        return self.get('theme', 'dark')
    
    def set_theme(self, theme: str):
        if theme in ['dark', 'light', 'auto']:
            self.set('theme', theme)
    
    def get_animations_enabled(self) -> bool:
        return self.get('animations_enabled', True)
    
    def set_animations_enabled(self, enabled: bool):
        self.set('animations_enabled', enabled)
    
    def get_glassmorphism_enabled(self) -> bool:
        return self.get('glassmorphism_enabled', False)
    
    def set_glassmorphism_enabled(self, enabled: bool):
        self.set('glassmorphism_enabled', enabled)
    
    # === Progress Settings ===
    
    def get_progress_step(self) -> int:
        step = self.get('progress_step', 5)
        # Validate step
        if step not in [1, 5, 10]:
            step = 5
        return step
    
    def set_progress_step(self, step: int):
        if step in [1, 5, 10]:
            self.set('progress_step', step)
    
    def get_progress_auto_calculate(self) -> bool:
        return self.get('progress_auto_calculate', False)
    
    def set_progress_auto_calculate(self, enabled: bool):
        self.set('progress_auto_calculate', enabled)
    
    # === Sorting Settings ===
    
    def get_sort_method(self) -> str:
        return self.get('sort_method', 'updated')
    
    def set_sort_method(self, method: str):
        valid_methods = ['updated', 'alphabetical', 'progress', 'deadline', 'created', 'custom']
        if method in valid_methods:
            self.set('sort_method', method)
    
    def get_show_archived(self) -> bool:
        return self.get('show_archived', False)
    
    def set_show_archived(self, show: bool):
        self.set('show_archived', show)
    
    # === HUD Overlay Settings ===
    
    def get_hud_enabled(self) -> bool:
        return self.get('hud_enabled', False)
    
    def set_hud_enabled(self, enabled: bool):
        self.set('hud_enabled', enabled)
    
    def get_hud_opacity(self) -> float:
        opacity = self.get('hud_opacity', 0.85)
        return max(0.1, min(1.0, opacity))
    
    def set_hud_opacity(self, opacity: float):
        self.set('hud_opacity', max(0.1, min(1.0, opacity)))
    
    def get_hud_position(self) -> tuple:
        x = self.get('hud_position_x', 100)
        y = self.get('hud_position_y', 100)
        return (x, y)
    
    def set_hud_position(self, x: int, y: int):
        self.set('hud_position_x', x)
        self.set('hud_position_y', y)
    
    def get_hud_always_on_top(self) -> bool:
        return self.get('hud_always_on_top', True)
    
    def set_hud_always_on_top(self, enabled: bool):
        self.set('hud_always_on_top', enabled)
    
    # === System Settings ===
    
    def get_auto_start(self) -> bool:
        return self.get('auto_start', False)
    
    def set_auto_start(self, enabled: bool):
        self.set('auto_start', enabled)
        # Platform-specific auto-start implementation
        if sys.platform == 'win32':
            self._set_windows_autostart(enabled)
        elif sys.platform == 'darwin':
            self._set_macos_autostart(enabled)
        elif sys.platform.startswith('linux'):
            self._set_linux_autostart(enabled)
    
    def _set_windows_autostart(self, enabled: bool):
        """Set Windows autostart via registry"""
        try:
            import winreg
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
            
            if enabled:
                app_path = sys.executable
                winreg.SetValueEx(key, "ProjectTracker", 0, winreg.REG_SZ, app_path)
            else:
                try:
                    winreg.DeleteValue(key, "ProjectTracker")
                except FileNotFoundError:
                    pass
            
            winreg.CloseKey(key)
        except Exception as e:
            print(f"Error setting Windows autostart: {e}")
    
    def _set_macos_autostart(self, enabled: bool):
        """Set macOS autostart via LaunchAgent"""
        # TODO: Implement macOS LaunchAgent
        pass
    
    def _set_linux_autostart(self, enabled: bool):
        """Set Linux autostart via .desktop file"""
        autostart_dir = Path.home() / ".config" / "autostart"
        autostart_dir.mkdir(parents=True, exist_ok=True)
        desktop_file = autostart_dir / "project-tracker.desktop"
        
        if enabled:
            content = f"""[Desktop Entry]
Type=Application
Name=Project Tracker
Exec={sys.executable}
Icon=project-tracker
Comment=Project Management Tool
X-GNOME-Autostart-enabled=true
"""
            desktop_file.write_text(content)
        else:
            if desktop_file.exists():
                desktop_file.unlink()
    
    def get_minimize_to_tray(self) -> bool:
        return self.get('minimize_to_tray', True)
    
    def set_minimize_to_tray(self, enabled: bool):
        self.set('minimize_to_tray', enabled)
    
    def get_close_to_tray(self) -> bool:
        return self.get('close_to_tray', True)
    
    def set_close_to_tray(self, enabled: bool):
        self.set('close_to_tray', enabled)
    
    # === Notification Settings ===
    
    def get_notifications_enabled(self) -> bool:
        return self.get('notifications_enabled', True)
    
    def set_notifications_enabled(self, enabled: bool):
        self.set('notifications_enabled', enabled)
    
    def get_notification_sound(self) -> bool:
        return self.get('notification_sound', True)
    
    def set_notification_sound(self, enabled: bool):
        self.set('notification_sound', enabled)
    
    def get_notify_on_completion(self) -> bool:
        return self.get('notify_on_completion', True)
    
    def set_notify_on_completion(self, enabled: bool):
        self.set('notify_on_completion', enabled)
    
    def get_deadline_warning_days(self) -> int:
        return self.get('deadline_warning_days', 3)
    
    def set_deadline_warning_days(self, days: int):
        self.set('deadline_warning_days', max(1, min(30, days)))
    
    # === Pomodoro Settings ===
    
    def get_pomodoro_duration(self) -> int:
        return self.get('pomodoro_duration', 25)
    
    def set_pomodoro_duration(self, minutes: int):
        self.set('pomodoro_duration', max(1, min(60, minutes)))
    
    def get_pomodoro_break_duration(self) -> int:
        return self.get('pomodoro_break_duration', 5)
    
    def set_pomodoro_break_duration(self, minutes: int):
        self.set('pomodoro_break_duration', max(1, min(30, minutes)))
    
    # === Data Settings ===
    
    def get_auto_save_interval(self) -> int:
        return self.get('auto_save_interval', 30)
    
    def set_auto_save_interval(self, seconds: int):
        self.set('auto_save_interval', max(10, min(300, seconds)))
    
    def get_backup_enabled(self) -> bool:
        return self.get('backup_enabled', True)
    
    def set_backup_enabled(self, enabled: bool):
        self.set('backup_enabled', enabled)
    
    def get_max_backups(self) -> int:
        return self.get('max_backups', 10)
    
    def set_max_backups(self, count: int):
        self.set('max_backups', max(1, min(50, count)))
    
    # === Window Settings ===
    
    def get_window_size(self) -> tuple:
        width = self.get('window_width', 1400)
        height = self.get('window_height', 900)
        return (width, height)
    
    def set_window_size(self, width: int, height: int):
        self.set('window_width', width)
        self.set('window_height', height)
    
    def get_window_position(self) -> Optional[tuple]:
        x = self.get('window_pos_x', -1)
        y = self.get('window_pos_y', -1)
        if x == -1 or y == -1:
            return None
        return (x, y)
    
    def set_window_position(self, x: int, y: int):
        self.set('window_pos_x', x)
        self.set('window_pos_y', y)
    
    def get_window_maximized(self) -> bool:
        return self.get('window_maximized', False)
    
    def set_window_maximized(self, maximized: bool):
        self.set('window_maximized', maximized)
    
    # === Utility Methods ===
    
    def export_settings(self) -> Dict[str, Any]:
        """Export all current settings"""
        exported = {}
        for key in self.DEFAULTS.keys():
            exported[key] = self.get(key)
        return exported
    
    def import_settings(self, settings: Dict[str, Any]):
        """Import settings from dictionary"""
        for key, value in settings.items():
            if key in self.DEFAULTS:
                self.set(key, value)
    
    def sync(self):
        """Sync settings to disk"""
        if hasattr(self.settings, 'sync'):
            self.settings.sync()
