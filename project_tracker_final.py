#!/usr/bin/env python3
"""
Project Tracker - Final Integrated Version
All features integrated: HUD, Focus Mode, Heatmap, Glassmorphism, Profile Manager, Auto-Start, Enhanced Tray

Version: 3.0 - Complete Integration
Author: Project Tracker Team
License: MIT
"""

import sys
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any
import uuid

try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
        QLabel, QPushButton, QLineEdit, QProgressBar, QScrollArea, 
        QFrame, QDialog, QTextEdit, QMessageBox, QMenu, QSystemTrayIcon,
        QComboBox, QCheckBox, QSpinBox, QFileDialog, QDateEdit, QGridLayout,
        QSplitter, QTabWidget, QGroupBox, QStyle, QListWidget, QListWidgetItem,
        QTableWidget, QTableWidgetItem, QHeaderView, QStyledItemDelegate
    )
    from PySide6.QtCore import (
        Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize,
        QSettings, Signal, QDate, QTime, QMimeData, QByteArray
    )
    from PySide6.QtGui import (
        QIcon, QAction, QPalette, QColor, QFont, QPainter, QLinearGradient,
        QKeySequence, QShortcut, QDrag
    )
except ImportError:
    print("ERROR: PySide6 not installed. Install with: pip install PySide6")
    sys.exit(1)

# Import integrated modules
try:
    from hud_overlay import HUDOverlayManager
    from focus_mode import show_focus_mode
    from heatmap_calendar import HeatmapCalendarWidget
    from glassmorphism_effects import apply_glassmorphism
    from profile_manager import ProfileManager
    from system_tray_manager import EnhancedSystemTray
except ImportError as e:
    print(f"Warning: Some modules not found: {e}")
    print("Continuing with available features...")
    HUDOverlayManager = None
    show_focus_mode = None
    HeatmapCalendarWidget = None
    apply_glassmorphism = None
    ProfileManager = None
    EnhancedSystemTray = None

# Import existing modules from project_tracker_enhanced
from project_tracker_enhanced import (
    Project, SubTask, TimeEntry, DataStore, SettingsManager,
    CommandPalette, StatisticsDialog, PomodoroTimer, ProjectCard,
    ProjectDetailDialog, TemplateManagerDialog
)


class AutoStartManager:
    """
    Cross-platform auto-start manager
    Handles Windows Registry, macOS LaunchAgent, and Linux XDG autostart
    """
    
    def __init__(self, app_name: str = "ProjectTracker", app_path: str = None):
        self.app_name = app_name
        self.app_path = app_path or sys.executable
        self.platform = sys.platform
    
    def is_enabled(self) -> bool:
        """Check if auto-start is enabled"""
        if self.platform == "win32":
            return self._check_windows()
        elif self.platform == "darwin":
            return self._check_macos()
        else:  # Linux/Unix
            return self._check_linux()
    
    def enable(self) -> bool:
        """Enable auto-start"""
        try:
            if self.platform == "win32":
                return self._enable_windows()
            elif self.platform == "darwin":
                return self._enable_macos()
            else:
                return self._enable_linux()
        except Exception as e:
            print(f"Error enabling auto-start: {e}")
            return False
    
    def disable(self) -> bool:
        """Disable auto-start"""
        try:
            if self.platform == "win32":
                return self._disable_windows()
            elif self.platform == "darwin":
                return self._disable_macos()
            else:
                return self._disable_linux()
        except Exception as e:
            print(f"Error disabling auto-start: {e}")
            return False
    
    # Windows implementation
    def _check_windows(self) -> bool:
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_READ
            )
            try:
                winreg.QueryValueEx(key, self.app_name)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return False
        except:
            return False
    
    def _enable_windows(self) -> bool:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE
        )
        winreg.SetValueEx(key, self.app_name, 0, winreg.REG_SZ, self.app_path)
        winreg.CloseKey(key)
        return True
    
    def _disable_windows(self) -> bool:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_SET_VALUE
        )
        try:
            winreg.DeleteValue(key, self.app_name)
        except FileNotFoundError:
            pass
        winreg.CloseKey(key)
        return True
    
    # macOS implementation
    def _check_macos(self) -> bool:
        plist_path = Path.home() / "Library" / "LaunchAgents" / f"com.{self.app_name}.plist"
        return plist_path.exists()
    
    def _enable_macos(self) -> bool:
        plist_content = f'''<?xml version="1.0" encoding="UTF-8"?>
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
'''
        plist_path = Path.home() / "Library" / "LaunchAgents" / f"com.{self.app_name}.plist"
        plist_path.parent.mkdir(parents=True, exist_ok=True)
        plist_path.write_text(plist_content)
        return True
    
    def _disable_macos(self) -> bool:
        plist_path = Path.home() / "Library" / "LaunchAgents" / f"com.{self.app_name}.plist"
        if plist_path.exists():
            plist_path.unlink()
        return True
    
    # Linux implementation
    def _check_linux(self) -> bool:
        autostart_path = Path.home() / ".config" / "autostart" / f"{self.app_name}.desktop"
        return autostart_path.exists()
    
    def _enable_linux(self) -> bool:
        desktop_content = f"""[Desktop Entry]
Type=Application
Name={self.app_name}
Exec={self.app_path}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
"""
        autostart_path = Path.home() / ".config" / "autostart" / f"{self.app_name}.desktop"
        autostart_path.parent.mkdir(parents=True, exist_ok=True)
        autostart_path.write_text(desktop_content)
        return True
    
    def _disable_linux(self) -> bool:
        autostart_path = Path.home() / ".config" / "autostart" / f"{self.app_name}.desktop"
        if autostart_path.exists():
            autostart_path.unlink()
        return True


class ProjectTrackerFinal(QMainWindow):
    """
    Final integrated application with all features
    """

    def __init__(self):
        super().__init__()
        self.settings_manager = SettingsManager()
        self.data_store = DataStore()
        self.projects: List[Project] = []
        self.project_cards: Dict[str, ProjectCard] = {}
        
        # Initialize new managers
        self.auto_start_manager = AutoStartManager()
        self.hud_manager = HUDOverlayManager(self._get_projects) if HUDOverlayManager else None
        self.profile_manager = ProfileManager() if ProfileManager else None
        
        self._init_ui()
        self._init_enhanced_system_tray()
        self._init_keyboard_shortcuts()
        self._load_data()
        self._apply_theme()

        # Auto-save timer
        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self._auto_save)
        self.save_timer.start(30000)  # 30 seconds
        
        # Check for recurring projects
        self._check_recurring_projects()
        
        # Apply glassmorphism if available
        if apply_glassmorphism:
            apply_glassmorphism(self)

    def _get_projects(self) -> List[Project]:
        """Callback for HUD manager"""
        return [p for p in self.projects if not p.archived]

    def _init_ui(self):
        """Initialize main UI with all features"""
        self.setWindowTitle("🎯 Project Tracker - Complete Edition")
        self.setMinimumSize(1400, 900)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        # Header with all new buttons
        header = self._create_enhanced_header()
        main_layout.addLayout(header)

        # Search and filters
        filters = self._create_filters()
        main_layout.addLayout(filters)

        # Project sections
        sections_layout = QHBoxLayout()

        # Upcoming
        upcoming_group = QGroupBox("📋 Upcoming")
        upcoming_layout = QVBoxLayout()
        self.upcoming_scroll = QScrollArea()
        self.upcoming_scroll.setWidgetResizable(True)
        self.upcoming_container = QWidget()
        self.upcoming_layout = QVBoxLayout(self.upcoming_container)
        self.upcoming_layout.addStretch()
        self.upcoming_scroll.setWidget(self.upcoming_container)
        upcoming_layout.addWidget(self.upcoming_scroll)
        upcoming_group.setLayout(upcoming_layout)
        sections_layout.addWidget(upcoming_group)

        # Active
        self.active_group = QGroupBox("🚀 Active (0/5)")
        active_layout = QVBoxLayout()
        self.active_scroll = QScrollArea()
        self.active_scroll.setWidgetResizable(True)
        self.active_container = QWidget()
        self.active_layout = QVBoxLayout(self.active_container)
        self.active_layout.addStretch()
        self.active_scroll.setWidget(self.active_container)
        active_layout.addWidget(self.active_scroll)
        self.active_group.setLayout(active_layout)
        sections_layout.addWidget(self.active_group)

        # Completed
        completed_group = QGroupBox("✅ Completed")
        completed_layout = QVBoxLayout()
        self.completed_scroll = QScrollArea()
        self.completed_scroll.setWidgetResizable(True)
        self.completed_container = QWidget()
        self.completed_layout = QVBoxLayout(self.completed_container)
        self.completed_layout.addStretch()
        self.completed_scroll.setWidget(self.completed_container)
        completed_layout.addWidget(self.completed_scroll)
        completed_group.setLayout(completed_layout)
        sections_layout.addWidget(completed_group)

        main_layout.addLayout(sections_layout)
        
        # Status bar
        self.statusBar().showMessage("Ready - All features integrated")

    def _create_enhanced_header(self) -> QHBoxLayout:
        """Create header with all feature buttons"""
        header = QHBoxLayout()

        title = QLabel("🎯 Project Tracker Complete")
        title.setObjectName("appTitle")
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        header.addWidget(title)

        header.addStretch()
        
        # HUD Toggle
        if self.hud_manager:
            hud_btn = QPushButton("🖥️ HUD")
            hud_btn.setCheckable(True)
            hud_btn.clicked.connect(self._toggle_hud)
            hud_btn.setToolTip("Toggle HUD Overlay")
            header.addWidget(hud_btn)
            self.hud_button = hud_btn
        
        # Focus Mode
        if show_focus_mode:
            focus_btn = QPushButton("🎯 Focus")
            focus_btn.clicked.connect(self._show_focus_mode)
            focus_btn.setToolTip("Enter focus mode for selected project")
            header.addWidget(focus_btn)
        
        # Heatmap Calendar
        if HeatmapCalendarWidget:
            heatmap_btn = QPushButton("📅 Calendar")
            heatmap_btn.clicked.connect(self._show_heatmap)
            heatmap_btn.setToolTip("View activity heatmap")
            header.addWidget(heatmap_btn)
        
        # Profile Manager
        if self.profile_manager:
            profile_btn = QPushButton("👤 Profile")
            profile_btn.clicked.connect(self._show_profile_manager)
            profile_btn.setToolTip("Manage profiles")
            header.addWidget(profile_btn)

        # Templates button
        templates_btn = QPushButton("📋 Templates")
        templates_btn.clicked.connect(self._show_templates)
        templates_btn.setToolTip("Manage project templates")
        header.addWidget(templates_btn)

        # Statistics button
        stats_btn = QPushButton("📊 Statistics")
        stats_btn.clicked.connect(self._show_statistics)
        stats_btn.setToolTip("View project statistics")
        header.addWidget(stats_btn)

        # Add project button
        add_btn = QPushButton("➕ Add Project")
        add_btn.setObjectName("addButton")
        add_btn.clicked.connect(self._add_project)
        add_btn.setToolTip("Add new project (Ctrl+N)")
        header.addWidget(add_btn)

        # Settings button
        settings_btn = QPushButton("⚙️")
        settings_btn.setMaximumWidth(40)
        settings_btn.clicked.connect(self._show_settings)
        settings_btn.setToolTip("Settings")
        header.addWidget(settings_btn)

        # Theme toggle
        theme_btn = QPushButton("🌓")
        theme_btn.setMaximumWidth(40)
        theme_btn.clicked.connect(self._toggle_theme)
        theme_btn.setToolTip("Toggle theme")
        header.addWidget(theme_btn)

        return header

    def _create_filters(self) -> QHBoxLayout:
        """Create filter bar (from original)"""
        filters = QHBoxLayout()

        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search projects... (Ctrl+F)")
        self.search_input.textChanged.connect(self._filter_projects)
        filters.addWidget(self.search_input)

        # Category filter
        filters.addWidget(QLabel("Category:"))
        self.category_filter = QComboBox()
        self.category_filter.addItem("All")
        self.category_filter.currentTextChanged.connect(self._filter_projects)
        filters.addWidget(self.category_filter)

        # Sort
        filters.addWidget(QLabel("Sort:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Recently Updated", "Alphabetical", "Progress", "Deadline", "Created"
        ])
        self.sort_combo.currentTextChanged.connect(self._sort_projects)
        filters.addWidget(self.sort_combo)

        # Show archived
        self.show_archived_check = QCheckBox("Show Archived")
        self.show_archived_check.stateChanged.connect(self._filter_projects)
        filters.addWidget(self.show_archived_check)

        # Export/Import
        export_btn = QPushButton("💾 Export")
        export_btn.clicked.connect(self._export_data)
        filters.addWidget(export_btn)

        import_btn = QPushButton("📥 Import")
        import_btn.clicked.connect(self._import_data)
        filters.addWidget(import_btn)

        return filters

    def _init_enhanced_system_tray(self):
        """Initialize enhanced system tray with all features"""
        if EnhancedSystemTray:
            self.tray = EnhancedSystemTray(self)
            self.tray.show()
        else:
            # Fallback to basic tray
            self.tray_icon = QSystemTrayIcon(self)
            self.tray_icon.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))

            tray_menu = QMenu()

            show_action = QAction("Show Window", self)
            show_action.triggered.connect(self.show)
            tray_menu.addAction(show_action)
            
            # HUD toggle in tray
            if self.hud_manager:
                hud_action = QAction("Toggle HUD", self)
                hud_action.triggered.connect(self._toggle_hud)
                tray_menu.addAction(hud_action)
            
            tray_menu.addSeparator()
            
            # Export/Import from tray
            export_action = QAction("Export Data", self)
            export_action.triggered.connect(self._export_data)
            tray_menu.addAction(export_action)
            
            import_action = QAction("Import Data", self)
            import_action.triggered.connect(self._import_data)
            tray_menu.addAction(import_action)
            
            tray_menu.addSeparator()

            quit_action = QAction("Quit", self)
            quit_action.triggered.connect(self._quit_app)
            tray_menu.addAction(quit_action)

            self.tray_icon.setContextMenu(tray_menu)
            self.tray_icon.show()
    
    def _init_keyboard_shortcuts(self):
        """Initialize keyboard shortcuts including new features"""
        # Existing shortcuts
        QShortcut(QKeySequence("Ctrl+N"), self).activated.connect(self._add_project)
        QShortcut(QKeySequence("Ctrl+F"), self).activated.connect(lambda: self.search_input.setFocus())
        QShortcut(QKeySequence("Ctrl+K"), self).activated.connect(self._show_command_palette)
        QShortcut(QKeySequence("Ctrl+S"), self).activated.connect(self._auto_save)
        QShortcut(QKeySequence("Ctrl+Shift+S"), self).activated.connect(self._show_statistics)
        QShortcut(QKeySequence("Ctrl+T"), self).activated.connect(self._show_templates)
        QShortcut(QKeySequence("F5"), self).activated.connect(self._refresh_ui)
        
        # New shortcuts
        if self.hud_manager:
            QShortcut(QKeySequence("Ctrl+H"), self).activated.connect(self._toggle_hud)
        if show_focus_mode:
            QShortcut(QKeySequence("Ctrl+Shift+F"), self).activated.connect(self._show_focus_mode)
        if HeatmapCalendarWidget:
            QShortcut(QKeySequence("Ctrl+M"), self).activated.connect(self._show_heatmap)

    # New feature methods
    def _toggle_hud(self):
        """Toggle HUD overlay"""
        if self.hud_manager:
            enabled = self.hud_manager.toggle()
            if hasattr(self, 'hud_button'):
                self.hud_button.setChecked(enabled)
            self._show_notification("HUD Overlay", "Enabled" if enabled else "Disabled")
    
    def _show_focus_mode(self):
        """Show focus mode for selected/active project"""
        if not show_focus_mode:
            QMessageBox.information(self, "Focus Mode", "Focus mode module not available")
            return
        
        # Get active projects
        active_projects = [p for p in self.projects if 0 < p.progress < 100 and not p.archived]
        
        if not active_projects:
            QMessageBox.information(self, "No Active Projects", "No active projects to focus on")
            return
        
        # If only one, use it; otherwise show selection
        if len(active_projects) == 1:
            project = active_projects[0]
        else:
            # Show selection dialog
            items = [f"{p.name} ({p.progress}%)" for p in active_projects]
            from PySide6.QtWidgets import QInputDialog
            item, ok = QInputDialog.getItem(self, "Select Project", "Choose a project to focus on:", items, 0, False)
            if not ok:
                return
            idx = items.index(item)
            project = active_projects[idx]
        
        # Show focus mode
        show_focus_mode(project, self)
        self._refresh_ui()
        self._auto_save()
    
    def _show_heatmap(self):
        """Show heatmap calendar"""
        if not HeatmapCalendarWidget:
            QMessageBox.information(self, "Heatmap", "Heatmap module not available")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("📅 Activity Heatmap")
        dialog.setMinimumSize(900, 600)
        
        layout = QVBoxLayout(dialog)
        heatmap = HeatmapCalendarWidget(self.projects)
        layout.addWidget(heatmap)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)
        
        dialog.exec()
    
    def _show_profile_manager(self):
        """Show profile manager"""
        if not self.profile_manager:
            QMessageBox.information(self, "Profiles", "Profile manager not available")
            return
        
        # Show profile selection/management dialog
        profiles = self.profile_manager.list_profiles()
        current = self.profile_manager.get_current_profile()
        
        from PySide6.QtWidgets import QInputDialog
        items = profiles + ["+ Create New Profile"]
        item, ok = QInputDialog.getItem(self, "Profile Manager", "Select profile:", items, profiles.index(current) if current in profiles else 0, False)
        
        if ok:
            if item == "+ Create New Profile":
                name, ok = QInputDialog.getText(self, "New Profile", "Profile name:")
                if ok and name:
                    self.profile_manager.create_profile(name)
                    self.profile_manager.switch_profile(name)
                    self._load_data()
                    self._refresh_ui()
            elif item != current:
                self.profile_manager.switch_profile(item)
                self._load_data()
                self._refresh_ui()

    def _show_command_palette(self):
        """Show enhanced command palette"""
        commands = [
            {'icon': '➕', 'name': 'Create New Project', 'description': 'Add a new project', 'action': 'add_project', 'keywords': ['new', 'create', 'add']},
            {'icon': '📊', 'name': 'View Statistics', 'description': 'Open statistics dashboard', 'action': 'statistics', 'keywords': ['stats', 'analytics', 'dashboard']},
            {'icon': '📋', 'name': 'Manage Templates', 'description': 'View and use project templates', 'action': 'templates', 'keywords': ['template', 'preset']},
            {'icon': '💾', 'name': 'Export Data', 'description': 'Export projects to file', 'action': 'export', 'keywords': ['save', 'backup', 'export']},
            {'icon': '📥', 'name': 'Import Data', 'description': 'Import projects from file', 'action': 'import', 'keywords': ['load', 'restore', 'import']},
            {'icon': '⚙️', 'name': 'Settings', 'description': 'Open settings dialog', 'action': 'settings', 'keywords': ['preferences', 'config']},
            {'icon': '🗑️', 'name': 'Clear Completed', 'description': 'Archive all completed projects', 'action': 'clear_completed', 'keywords': ['archive', 'clean', 'clear']},
            {'icon': '🔄', 'name': 'Refresh View', 'description': 'Refresh the project view', 'action': 'refresh', 'keywords': ['reload', 'update']},
        ]
        
        # Add new feature commands
        if self.hud_manager:
            commands.append({'icon': '🖥️', 'name': 'Toggle HUD', 'description': 'Show/hide HUD overlay', 'action': 'toggle_hud', 'keywords': ['hud', 'overlay']})
        if show_focus_mode:
            commands.append({'icon': '🎯', 'name': 'Focus Mode', 'description': 'Enter focus mode', 'action': 'focus_mode', 'keywords': ['focus', 'concentrate']})
        if HeatmapCalendarWidget:
            commands.append({'icon': '📅', 'name': 'Activity Heatmap', 'description': 'View activity calendar', 'action': 'heatmap', 'keywords': ['calendar', 'activity', 'heatmap']})
        if self.profile_manager:
            commands.append({'icon': '👤', 'name': 'Profile Manager', 'description': 'Manage profiles', 'action': 'profile_manager', 'keywords': ['profile', 'user', 'account']})
        
        # Add project-specific commands
        for project in self.projects[:10]:
            if not project.archived:
                commands.append({
                    'icon': '📝',
                    'name': f"Edit: {project.name}",
                    'description': f"Edit {project.name}",
                    'action': 'edit_project',
                    'params': {'project_id': project.id},
                    'keywords': ['edit', project.name.lower()]
                })
        
        palette = CommandPalette(self)
        palette.set_commands(commands)
        palette.command_selected.connect(self._execute_command)
        palette.exec()
    
    def _execute_command(self, action: str, params: dict):
        """Execute command from palette"""
        if action == 'add_project':
            self._add_project()
        elif action == 'statistics':
            self._show_statistics()
        elif action == 'templates':
            self._show_templates()
        elif action == 'export':
            self._export_data()
        elif action == 'import':
            self._import_data()
        elif action == 'settings':
            self._show_settings()
        elif action == 'clear_completed':
            self._clear_completed()
        elif action == 'refresh':
            self._refresh_ui()
        elif action == 'toggle_hud':
            self._toggle_hud()
        elif action == 'focus_mode':
            self._show_focus_mode()
        elif action == 'heatmap':
            self._show_heatmap()
        elif action == 'profile_manager':
            self._show_profile_manager()
        elif action == 'edit_project':
            project_id = params.get('project_id')
            if project_id:
                self._edit_project(project_id)

    def _show_settings(self):
        """Show enhanced settings dialog with auto-start option"""
        dialog = QDialog(self)
        dialog.setWindowTitle("⚙️ Settings")
        dialog.setMinimumWidth(500)
        
        layout = QVBoxLayout(dialog)
        
        # Existing settings
        settings_group = QGroupBox("General Settings")
        settings_layout = QVBoxLayout()
        
        # Progress step
        step_layout = QHBoxLayout()
        step_layout.addWidget(QLabel("Progress Step:"))
        step_spin = QSpinBox()
        step_spin.setRange(1, 25)
        step_spin.setValue(self.settings_manager.get_progress_step())
        step_layout.addWidget(step_spin)
        settings_layout.addLayout(step_layout)
        
        # Pomodoro duration
        pomodoro_layout = QHBoxLayout()
        pomodoro_layout.addWidget(QLabel("Pomodoro Duration:"))
        pomodoro_spin = QSpinBox()
        pomodoro_spin.setRange(5, 60)
        pomodoro_spin.setValue(self.settings_manager.get_pomodoro_duration())
        pomodoro_spin.setSuffix(" minutes")
        pomodoro_layout.addWidget(pomodoro_spin)
        settings_layout.addLayout(pomodoro_layout)
        
        # Notifications
        notif_check = QCheckBox("Enable Notifications")
        notif_check.setChecked(self.settings_manager.get_notifications_enabled())
        settings_layout.addWidget(notif_check)
        
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)
        
        # Auto-start settings
        autostart_group = QGroupBox("Startup Settings")
        autostart_layout = QVBoxLayout()
        
        autostart_check = QCheckBox("Start on system boot")
        autostart_check.setChecked(self.auto_start_manager.is_enabled())
        autostart_layout.addWidget(autostart_check)
        
        autostart_info = QLabel("ℹ️ Application will start automatically when you log in")
        autostart_info.setStyleSheet("color: gray; font-size: 11px;")
        autostart_layout.addWidget(autostart_info)
        
        autostart_group.setLayout(autostart_layout)
        layout.addWidget(autostart_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save")
        def save_settings():
            self.settings_manager.set_progress_step(step_spin.value())
            self.settings_manager.set_pomodoro_duration(pomodoro_spin.value())
            self.settings_manager.set_notifications_enabled(notif_check.isChecked())
            
            # Handle auto-start
            if autostart_check.isChecked():
                self.auto_start_manager.enable()
            else:
                self.auto_start_manager.disable()
            
            dialog.accept()
            self._show_notification("Settings", "Settings saved successfully")
        
        save_btn.clicked.connect(save_settings)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
        
        dialog.exec()

    # Implement remaining methods from original (copy from project_tracker_enhanced.py)
    def _add_project(self):
        dialog = ProjectDetailDialog(parent=self)
        if dialog.exec() == QDialog.Accepted:
            project = dialog.get_project()
            if any(p.name.lower() == project.name.lower() for p in self.projects):
                QMessageBox.warning(self, "Duplicate Name", "A project with this name already exists.")
                return
            if 0 < project.progress < 100:
                active_count = sum(1 for p in self.projects if 0 < p.progress < 100)
                if active_count >= 5:
                    QMessageBox.warning(self, "Limit Reached", "Maximum 5 active projects allowed.")
                    return
            self.projects.append(project)
            self._update_category_filter()
            self._refresh_ui()
            self._auto_save()
            self._show_notification("Project Added", f"'{project.name}' created successfully!")
            if self.hud_manager:
                self.hud_manager.refresh()

    def _edit_project(self, project_id: str):
        project = next((p for p in self.projects if p.id == project_id), None)
        if project:
            dialog = ProjectDetailDialog(project, self)
            if dialog.exec() == QDialog.Accepted:
                updated_project = dialog.get_project()
                index = self.projects.index(project)
                self.projects[index] = updated_project
                self._refresh_ui()
                self._auto_save()
                if self.hud_manager:
                    self.hud_manager.refresh()

    def _delete_project(self, project_id: str):
        self.projects = [p for p in self.projects if p.id != project_id]
        if project_id in self.project_cards:
            del self.project_cards[project_id]
        self._refresh_ui()
        self._auto_save()
        if self.hud_manager:
            self.hud_manager.refresh()

    def _on_progress_changed(self, project_id: str, new_progress: int):
        self._refresh_ui()
        self._auto_save()
        if self.hud_manager:
            self.hud_manager.refresh()
        project = next((p for p in self.projects if p.id == project_id), None)
        if project and project.progress == 100:
            self._show_notification("🎉 Project Completed!", f"'{project.name}' is now complete!")

    def _refresh_ui(self):
        for card in self.project_cards.values():
            card.setParent(None)
        self.project_cards.clear()
        self._sort_projects()
        show_archived = self.show_archived_check.isChecked()
        upcoming = [p for p in self.projects if p.progress == 0 and (not p.archived or show_archived)]
        active = [p for p in self.projects if 0 < p.progress < 100 and (not p.archived or show_archived)]
        completed = [p for p in self.projects if p.progress == 100 and (not p.archived or show_archived)]
        self.active_group.setTitle(f"🚀 Active ({len(active)}/5)")
        for project in upcoming:
            self._add_card_to_section(project, self.upcoming_layout)
        for project in active:
            self._add_card_to_section(project, self.active_layout)
        for project in completed:
            self._add_card_to_section(project, self.completed_layout)
        total = len([p for p in self.projects if not p.archived])
        self.statusBar().showMessage(f"Total: {total} | Active: {len(active)} | Completed: {len(completed)}")

    def _add_card_to_section(self, project: Project, layout: QVBoxLayout):
        progress_step = self.settings_manager.get_progress_step()
        card = ProjectCard(project, progress_step)
        card.deleted.connect(self._delete_project)
        card.progress_changed.connect(self._on_progress_changed)
        card.edit_requested.connect(self._edit_project)
        self.project_cards[project.id] = card
        layout.insertWidget(layout.count() - 1, card)

    def _filter_projects(self):
        search_term = self.search_input.text().lower()
        category = self.category_filter.currentText()
        for card in self.project_cards.values():
            visible = True
            if search_term:
                visible = (search_term in card.project.name.lower() or
                          search_term in card.project.category.lower() or
                          any(search_term in tag.lower() for tag in card.project.tags))
            if category != "All" and visible:
                visible = card.project.category == category
            card.setVisible(visible)

    def _sort_projects(self):
        sort_method = self.sort_combo.currentText()
        if sort_method == "Alphabetical":
            self.projects.sort(key=lambda p: p.name.lower())
        elif sort_method == "Progress":
            self.projects.sort(key=lambda p: p.progress, reverse=True)
        elif sort_method == "Deadline":
            self.projects.sort(key=lambda p: p.deadline or "9999-12-31")
        elif sort_method == "Created":
            self.projects.sort(key=lambda p: p.created_at, reverse=True)
        else:
            self.projects.sort(key=lambda p: p.updated_at, reverse=True)
    
    def _update_category_filter(self):
        current = self.category_filter.currentText()
        self.category_filter.clear()
        self.category_filter.addItem("All")
        categories = set(p.category for p in self.projects)
        for category in sorted(categories):
            self.category_filter.addItem(category)
        index = self.category_filter.findText(current)
        if index >= 0:
            self.category_filter.setCurrentIndex(index)
    
    def _check_recurring_projects(self):
        for project in self.projects[:]:
            if project.recurring_pattern and project.progress == 100:
                last_completed = datetime.fromisoformat(project.completed_at)
                now = datetime.now()
                should_recur = False
                if project.recurring_pattern == 'daily':
                    should_recur = (now - last_completed).days >= project.recurring_interval
                elif project.recurring_pattern == 'weekly':
                    should_recur = (now - last_completed).days >= project.recurring_interval * 7
                elif project.recurring_pattern == 'monthly':
                    should_recur = (now - last_completed).days >= project.recurring_interval * 30
                if should_recur:
                    new_project = Project.from_dict(project.to_dict())
                    new_project.id = str(uuid.uuid4())
                    new_project.progress = 0
                    new_project.created_at = datetime.now().isoformat()
                    new_project.completed_at = None
                    new_project.progress_history = []
                    new_project.time_entries = []
                    for task in new_project.sub_tasks:
                        task.completed = False
                    self.projects.append(new_project)
                    self._show_notification("Recurring Project", f"Created new instance of '{new_project.name}'")

    def _show_templates(self):
        dialog = TemplateManagerDialog(self.projects, self)
        dialog.template_selected.connect(self._create_from_template)
        dialog.exec()
    
    def _create_from_template(self, project: Project):
        self.projects.append(project)
        self._refresh_ui()
        self._auto_save()
        self._show_notification("Project Created", f"Created '{project.name}' from template")
    
    def _show_statistics(self):
        dialog = StatisticsDialog(self.projects, self)
        dialog.exec()
    
    def _clear_completed(self):
        reply = QMessageBox.question(self, 'Archive Completed', 'Archive all completed projects?', QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            for project in self.projects:
                if project.progress == 100:
                    project.archived = True
            self._refresh_ui()
            self._auto_save()
            self._show_notification("Archived", "Completed projects archived")

    def _toggle_theme(self):
        current = self.settings_manager.get_theme()
        new_theme = 'light' if current == 'dark' else 'dark'
        self.settings_manager.set_theme(new_theme)
        self._apply_theme()

    def _apply_theme(self):
        theme = self.settings_manager.get_theme()
        if theme == 'dark':
            stylesheet = """
                QMainWindow, QDialog { background-color: #1E1E1E; color: #E0E0E0; }
                QGroupBox { border: 2px solid #3D3D3D; border-radius: 8px; margin-top: 10px; font-weight: bold; padding: 10px; background-color: #252525; }
                #projectCard { background-color: #2D2D2D; border: 1px solid #404040; border-radius: 10px; padding: 12px; margin: 5px; }
                #projectName { font-size: 14px; font-weight: bold; border: none; background: transparent; color: #FFFFFF; }
                #appTitle { color: #4CAF50; }
                #addButton { background-color: #4CAF50; color: white; border: none; padding: 8px 16px; border-radius: 6px; font-weight: bold; }
                QPushButton { background-color: #3D3D3D; color: #E0E0E0; border: 1px solid #505050; padding: 6px 12px; border-radius: 4px; }
                QPushButton:hover { background-color: #4D4D4D; }
                QProgressBar { border: 2px solid #404040; border-radius: 5px; text-align: center; background-color: #2D2D2D; }
                QProgressBar::chunk { background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4CAF50, stop:1 #66BB6A); border-radius: 3px; }
                QLineEdit, QTextEdit, QComboBox, QSpinBox { background-color: #2D2D2D; border: 1px solid #404040; border-radius: 4px; padding: 6px; color: #E0E0E0; }
                QListWidget, QTableWidget { background-color: #2D2D2D; border: 1px solid #404040; color: #E0E0E0; }
                #statCard { background-color: #2D2D2D; border: 1px solid #404040; border-radius: 8px; padding: 15px; }
            """
        else:
            stylesheet = """
                QMainWindow, QDialog { background-color: #F5F5F5; color: #212121; }
                QGroupBox { border: 2px solid #E0E0E0; border-radius: 8px; margin-top: 10px; font-weight: bold; padding: 10px; background-color: #FFFFFF; }
                #projectCard { background-color: #FFFFFF; border: 1px solid #E0E0E0; border-radius: 10px; padding: 12px; margin: 5px; }
                #appTitle { color: #4CAF50; }
                #addButton { background-color: #4CAF50; color: white; border: none; padding: 8px 16px; border-radius: 6px; font-weight: bold; }
            """
        self.setStyleSheet(stylesheet)

    def _export_data(self):
        filepath, selected_filter = QFileDialog.getSaveFileName(self, "Export Data", "", "JSON Files (*.json);;CSV Files (*.csv)")
        if filepath:
            if selected_filter == "CSV Files (*.csv)" or filepath.endswith('.csv'):
                self.data_store.export_csv(self.projects, filepath)
            else:
                data = {'projects': [p.to_dict() for p in self.projects], 'last_saved': datetime.now().isoformat(), 'version': '3.0'}
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            self._show_notification("Export Complete", f"Data exported to {filepath}")

    def _import_data(self):
        filepath, _ = QFileDialog.getOpenFileName(self, "Import Data", "", "JSON Files (*.json)")
        if filepath:
            reply = QMessageBox.question(self, 'Confirm Import', 'This will replace all current data. Continue?', QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.projects = [Project.from_dict(p) for p in data.get('projects', [])]
                self._load_data()
                self._show_notification("Import Complete", "Data imported successfully")

    def _load_data(self):
        if self.profile_manager:
            profile = self.profile_manager.get_current_profile()
            self.data_store = DataStore(f"projects_{profile}.json")
        self.projects = self.data_store.load_projects()
        self._update_category_filter()
        self._refresh_ui()

    def _auto_save(self):
        self.data_store.save_projects(self.projects)
        self.statusBar().showMessage("Auto-saved", 2000)

    def _show_notification(self, title: str, message: str):
        if self.settings_manager.get_notifications_enabled():
            if hasattr(self, 'tray_icon') and self.tray_icon.supportsMessages():
                self.tray_icon.showMessage(title, message, QSystemTrayIcon.Information, 3000)

    def _quit_app(self):
        self._auto_save()
        if self.hud_manager:
            self.hud_manager.hide()
        QApplication.quit()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self._show_notification("Project Tracker", "App minimized to system tray")


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Project Tracker Complete")
    app.setOrganizationName("ProjectTracker")
    app.setQuitOnLastWindowClosed(False)

    window = ProjectTrackerFinal()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
