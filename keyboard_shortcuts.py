#!/usr/bin/env python3
"""
Keyboard Shortcuts Module for Project Tracker
Implements comprehensive keyboard navigation and shortcuts
"""

from PySide6.QtWidgets import QShortcut, QDialog, QVBoxLayout, QLabel, QTextBrowser
from PySide6.QtGui import QKeySequence
from PySide6.QtCore import Qt, Signal


class KeyboardShortcutManager:
    """Manages all keyboard shortcuts for the application"""

    def __init__(self, main_window):
        self.main_window = main_window
        self.shortcuts = {}
        self._register_shortcuts()

    def _register_shortcuts(self):
        """Register all keyboard shortcuts"""
        shortcuts_config = [
            # Project Management
            ('Ctrl+N', 'new_project', 'Create new project'),
            ('Ctrl+F', 'focus_search', 'Focus search bar'),
            ('Delete', 'delete_selected', 'Delete selected project'),
            ('F2', 'rename_selected', 'Rename selected project'),
            
            # Navigation
            ('Ctrl+1', 'switch_upcoming', 'Switch to Upcoming tab'),
            ('Ctrl+2', 'switch_active', 'Switch to Active tab'),
            ('Ctrl+3', 'switch_completed', 'Switch to Completed tab'),
            ('Ctrl+Tab', 'next_tab', 'Next tab'),
            ('Ctrl+Shift+Tab', 'prev_tab', 'Previous tab'),
            
            # Progress Control
            ('Space', 'quick_progress', 'Quick progress +5%'),
            ('Shift+Space', 'quick_progress_minus', 'Quick progress -5%'),
            ('Ctrl+Up', 'progress_up_10', 'Increase progress by 10%'),
            ('Ctrl+Down', 'progress_down_10', 'Decrease progress by 10%'),
            
            # View & Display
            ('Ctrl+K', 'command_palette', 'Open command palette'),
            ('Ctrl+/', 'show_shortcuts', 'Show keyboard shortcuts'),
            ('Ctrl+T', 'toggle_theme', 'Toggle theme'),
            ('Ctrl+,', 'open_settings', 'Open settings'),
            
            # Data Operations
            ('Ctrl+S', 'manual_save', 'Manual save'),
            ('Ctrl+E', 'export_data', 'Export data'),
            ('Ctrl+I', 'import_data', 'Import data'),
            ('Ctrl+B', 'create_backup', 'Create backup'),
            
            # Statistics & Reports
            ('Ctrl+D', 'show_dashboard', 'Show statistics dashboard'),
            ('Ctrl+R', 'generate_report', 'Generate report'),
            
            # Quick Actions
            ('Ctrl+P', 'quick_pause', 'Pause/Resume selected project'),
            ('Ctrl+M', 'mark_milestone', 'Mark milestone'),
            ('Ctrl+L', 'add_label', 'Add label/tag'),
            
            # Application
            ('F11', 'toggle_fullscreen', 'Toggle fullscreen'),
            ('Ctrl+Q', 'quit_app', 'Quit application'),
            ('Esc', 'cancel_dialog', 'Cancel/Close dialog'),
        ]

        for key, action, description in shortcuts_config:
            self._register_shortcut(key, action, description)

    def _register_shortcut(self, key_sequence: str, action_name: str, description: str):
        """Register a single keyboard shortcut"""
        shortcut = QShortcut(QKeySequence(key_sequence), self.main_window)
        
        # Connect to appropriate handler
        handler = getattr(self.main_window, f'_handle_{action_name}', None)
        if handler:
            shortcut.activated.connect(handler)
        
        self.shortcuts[action_name] = {
            'key': key_sequence,
            'description': description,
            'shortcut': shortcut
        }

    def get_shortcut_info(self, action_name: str) -> dict:
        """Get information about a specific shortcut"""
        return self.shortcuts.get(action_name, {})

    def get_all_shortcuts(self) -> dict:
        """Get all registered shortcuts"""
        return self.shortcuts

    def enable_shortcut(self, action_name: str):
        """Enable a specific shortcut"""
        if action_name in self.shortcuts:
            self.shortcuts[action_name]['shortcut'].setEnabled(True)

    def disable_shortcut(self, action_name: str):
        """Disable a specific shortcut"""
        if action_name in self.shortcuts:
            self.shortcuts[action_name]['shortcut'].setEnabled(False)


class KeyboardShortcutsDialog(QDialog):
    """Dialog displaying all available keyboard shortcuts"""

    def __init__(self, shortcut_manager: KeyboardShortcutManager, parent=None):
        super().__init__(parent)
        self.shortcut_manager = shortcut_manager
        self.setWindowTitle("Keyboard Shortcuts")
        self.setModal(True)
        self.setMinimumSize(600, 500)
        self._init_ui()

    def _init_ui(self):
        """Initialize dialog UI"""
        layout = QVBoxLayout(self)

        title = QLabel("⌨️ Keyboard Shortcuts")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        # Shortcuts display
        shortcuts_text = self._generate_shortcuts_html()
        text_browser = QTextBrowser()
        text_browser.setHtml(shortcuts_text)
        text_browser.setOpenExternalLinks(False)
        layout.addWidget(text_browser)

    def _generate_shortcuts_html(self) -> str:
        """Generate HTML for shortcuts display"""
        html = "<html><body style='font-family: Arial, sans-serif;'>"
        
        # Group shortcuts by category
        categories = {
            'Project Management': ['new_project', 'delete_selected', 'rename_selected', 'quick_pause'],
            'Navigation': ['focus_search', 'switch_upcoming', 'switch_active', 'switch_completed', 'next_tab', 'prev_tab'],
            'Progress Control': ['quick_progress', 'quick_progress_minus', 'progress_up_10', 'progress_down_10'],
            'View & Display': ['command_palette', 'show_shortcuts', 'toggle_theme', 'open_settings', 'toggle_fullscreen'],
            'Data Operations': ['manual_save', 'export_data', 'import_data', 'create_backup'],
            'Statistics': ['show_dashboard', 'generate_report'],
            'Application': ['quit_app', 'cancel_dialog']
        }

        all_shortcuts = self.shortcut_manager.get_all_shortcuts()

        for category, actions in categories.items():
            html += f"<h3 style='color: #4CAF50; margin-top: 15px;'>{category}</h3>"
            html += "<table style='width: 100%; border-collapse: collapse;'>"
            
            for action in actions:
                if action in all_shortcuts:
                    info = all_shortcuts[action]
                    key = info['key']
                    desc = info['description']
                    html += f"""
                    <tr style='border-bottom: 1px solid #ddd;'>
                        <td style='padding: 8px; width: 30%;'>
                            <code style='background: #f0f0f0; padding: 4px 8px; border-radius: 4px; font-weight: bold;'>{key}</code>
                        </td>
                        <td style='padding: 8px;'>{desc}</td>
                    </tr>
                    """
            
            html += "</table>"

        html += "</body></html>"
        return html
