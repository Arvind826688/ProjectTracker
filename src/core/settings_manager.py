"""Settings Manager - Handles application settings"""

import json
from pathlib import Path
from typing import Any, Dict
from PyQt6.QtCore import QObject, pyqtSignal

from utils.constants import (
    DATA_DIR, SETTINGS_FILE, Theme, DEFAULT_PROGRESS_STEP, SortOrder
)


class SettingsManager(QObject):
    """Manages application settings"""
    
    settings_changed = pyqtSignal(dict)  # Emitted when settings change
    
    def __init__(self):
        super().__init__()
        self.settings: Dict[str, Any] = self.get_default_settings()
        self.settings_file = Path(DATA_DIR) / SETTINGS_FILE
        
        # Ensure data directory exists
        Path(DATA_DIR).mkdir(exist_ok=True)
    
    def get_default_settings(self) -> Dict[str, Any]:
        """Get default settings"""
        return {
            'theme': Theme.DARK.value,
            'progressStep': DEFAULT_PROGRESS_STEP,
            'overlayOpacity': 0.9,
            'overlayPosition': 'top-right',
            'autoStart': False,
            'enableSounds': True,
            'sortOrder': SortOrder.MANUAL.value
        }
    
    def load_settings(self) -> Dict[str, Any]:
        """Load settings from file"""
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    self.settings.update(loaded)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading settings: {e}")
        
        return self.settings
    
    def save_settings(self, settings: Dict[str, Any] = None):
        """Save settings to file"""
        if settings:
            self.settings.update(settings)
        
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            
            self.settings_changed.emit(self.settings)
        except IOError as e:
            print(f"Error saving settings: {e}")
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get specific setting"""
        return self.settings.get(key, default)
    
    def set_setting(self, key: str, value: Any):
        """Set specific setting"""
        self.settings[key] = value
        self.save_settings()
    
    def toggle_theme(self) -> str:
        """Toggle between light and dark theme"""
        current = self.settings.get('theme', Theme.DARK.value)
        new_theme = Theme.LIGHT.value if current == Theme.DARK.value else Theme.DARK.value
        self.set_setting('theme', new_theme)
        return new_theme
