#!/usr/bin/env python3
"""
Disciplin - Modern Progress Tracker
Main Application Entry Point
"""

import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QIcon

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from ui.main_window import MainWindow
from core.data_manager import DataManager
from core.settings_manager import SettingsManager


class DisciplinApp:
    def __init__(self):
        # Enable high DPI scaling
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        )
        
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("Disciplin")
        self.app.setOrganizationName("venomunicorn")
        self.app.setApplicationVersion("2.0.0")
        
        # Initialize managers
        self.data_manager = DataManager()
        self.settings_manager = SettingsManager()
        
        # Load settings
        self.settings_manager.load_settings()
        
        # Create main window
        self.main_window = MainWindow(
            self.data_manager,
            self.settings_manager
        )
        
        # Apply theme
        self.apply_theme()
        
        # Show window
        self.main_window.show()
    
    def apply_theme(self):
        """Apply application theme"""
        theme = self.settings_manager.get_setting('theme', 'dark')
        style_path = Path(__file__).parent / 'src' / 'resources' / 'styles' / f'{theme}.qss'
        
        if style_path.exists():
            with open(style_path, 'r', encoding='utf-8') as f:
                self.app.setStyleSheet(f.read())
    
    def run(self):
        """Run the application"""
        return self.app.exec()


def main():
    """Main entry point"""
    app = DisciplinApp()
    sys.exit(app.run())


if __name__ == '__main__':
    main()
