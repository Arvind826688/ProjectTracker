"""Main Application Window"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QLineEdit, QScrollArea, QSystemTrayIcon, QMenu
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QIcon, QAction, QKeySequence, QShortcut
from pathlib import Path

from core.data_manager import DataManager
from core.project_manager import ProjectManager
from core.settings_manager import SettingsManager
from utils.constants import Status, MAX_ACTIVE_PROJECTS
from .project_card import ProjectCard
from .dialogs.project_dialog import ProjectDialog
from .dialogs.settings_dialog import SettingsDialog
from .overlay import OverlayWindow
from .notification import NotificationManager
from .celebration import CelebrationWidget


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self, data_manager: DataManager, settings_manager: SettingsManager):
        super().__init__()
        
        self.data_manager = data_manager
        self.settings_manager = settings_manager
        self.project_manager = ProjectManager(data_manager)
        self.notification_manager = NotificationManager(self)
        
        # Windows
        self.overlay_window = None
        self.celebration_widget = None
        
        # Setup UI
        self.setup_ui()
        self.setup_tray()
        self.setup_shortcuts()
        self.setup_connections()
        
        # Load projects
        self.refresh_projects()
    
    def setup_ui(self):
        """Setup user interface"""
        self.setWindowTitle("Disciplin - Progress Tracker")
        self.setMinimumSize(1000, 700)
        self.resize(1400, 900)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Main content area with scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        content_widget = QWidget()
        self.content_layout = QVBoxLayout(content_widget)
        self.content_layout.setSpacing(32)
        self.content_layout.setContentsMargins(32, 32, 32, 32)
        
        # Project sections
        self.upcoming_section = self.create_section("Upcoming", "upcoming")
        self.active_section = self.create_section("Active", "active")
        self.completed_section = self.create_section("Completed", "completed")
        
        self.content_layout.addWidget(self.upcoming_section)
        self.content_layout.addWidget(self.active_section)
        self.content_layout.addWidget(self.completed_section)
        self.content_layout.addStretch()
        
        scroll.setWidget(content_widget)
        main_layout.addWidget(scroll)
        
        # Celebration overlay
        self.celebration_widget = CelebrationWidget(self)
        self.celebration_widget.hide()
    
    def create_header(self) -> QWidget:
        """Create header widget"""
        header = QWidget()
        header.setObjectName("header")
        header.setFixedHeight(80)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(24, 0, 24, 0)
        
        # Left: Title and counter
        left_layout = QHBoxLayout()
        
        title = QLabel("Disciplin")
        title.setObjectName("appTitle")
        left_layout.addWidget(title)
        
        # Active counter
        counter_widget = QWidget()
        counter_widget.setObjectName("activeCounter")
        counter_layout = QHBoxLayout(counter_widget)
        counter_layout.setContentsMargins(12, 6, 12, 6)
        
        counter_layout.addWidget(QLabel("Active:"))
        self.active_count_label = QLabel("0")
        self.active_count_label.setObjectName("counterValue")
        counter_layout.addWidget(self.active_count_label)
        counter_layout.addWidget(QLabel(f"/ {MAX_ACTIVE_PROJECTS}"))
        
        left_layout.addWidget(counter_widget)
        left_layout.addStretch()
        
        layout.addLayout(left_layout, stretch=1)
        
        # Center: Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search projects...")
        self.search_input.setFixedWidth(400)
        layout.addWidget(self.search_input, stretch=0)
        
        # Right: Buttons
        right_layout = QHBoxLayout()
        right_layout.setSpacing(8)
        
        # Overlay button
        overlay_btn = QPushButton("\u25A1")  # Square icon
        overlay_btn.setToolTip("Toggle Overlay (Ctrl+Shift+O)")
        overlay_btn.clicked.connect(self.toggle_overlay)
        right_layout.addWidget(overlay_btn)
        
        # Theme toggle
        self.theme_btn = QPushButton("\u263C")  # Sun icon
        self.theme_btn.setToolTip("Toggle Theme")
        self.theme_btn.clicked.connect(self.toggle_theme)
        right_layout.addWidget(self.theme_btn)
        
        # Settings
        settings_btn = QPushButton("\u2699")  # Gear icon
        settings_btn.setToolTip("Settings")
        settings_btn.clicked.connect(self.show_settings)
        right_layout.addWidget(settings_btn)
        
        # New project button
        new_btn = QPushButton("+ New Project")
        new_btn.setObjectName("primaryButton")
        new_btn.clicked.connect(self.show_new_project_dialog)
        right_layout.addWidget(new_btn)
        
        layout.addLayout(right_layout, stretch=0)
        
        return header
    
    def create_section(self, title: str, status: str) -> QWidget:
        """Create project section"""
        section = QWidget()
        section.setObjectName("projectSection")
        layout = QVBoxLayout(section)
        layout.setSpacing(16)
        
        # Section header
        header_layout = QHBoxLayout()
        section_title = QLabel(title)
        section_title.setObjectName("sectionTitle")
        header_layout.addWidget(section_title)
        
        count_label = QLabel("0")
        count_label.setObjectName("sectionCount")
        header_layout.addWidget(count_label)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Container for project cards
        container = QWidget()
        container.setObjectName("projectGrid")
        grid_layout = QVBoxLayout(container)
        grid_layout.setSpacing(16)
        
        layout.addWidget(container)
        
        # Store references
        setattr(self, f"{status}_count_label", count_label)
        setattr(self, f"{status}_container", container)
        setattr(self, f"{status}_layout", grid_layout)
        
        return section
    
    def setup_tray(self):
        """Setup system tray icon"""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Create menu
        menu = QMenu()
        
        show_action = QAction("Open Disciplin", self)
        show_action.triggered.connect(self.show_window)
        menu.addAction(show_action)
        
        overlay_action = QAction("Toggle Overlay", self)
        overlay_action.triggered.connect(self.toggle_overlay)
        menu.addAction(overlay_action)
        
        menu.addSeparator()
        
        backup_action = QAction("Backup Data", self)
        backup_action.triggered.connect(self.backup_data)
        menu.addAction(backup_action)
        
        menu.addSeparator()
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.quit_app)
        menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(menu)
        self.tray_icon.activated.connect(self.tray_activated)
        self.tray_icon.show()
    
    def setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        # Toggle window
        QShortcut(QKeySequence("Ctrl+Shift+D"), self, self.toggle_window)
        
        # Toggle overlay
        QShortcut(QKeySequence("Ctrl+Shift+O"), self, self.toggle_overlay)
        
        # New project
        QShortcut(QKeySequence("Ctrl+N"), self, self.show_new_project_dialog)
        
        # Backup
        QShortcut(QKeySequence("Ctrl+B"), self, self.backup_data)
    
    def setup_connections(self):
        """Setup signal connections"""
        self.data_manager.data_changed.connect(self.refresh_projects)
        self.project_manager.project_completed.connect(self.on_project_completed)
        self.project_manager.active_limit_reached.connect(self.on_active_limit_reached)
        self.search_input.textChanged.connect(self.on_search)
    
    def refresh_projects(self):
        """Refresh all project displays"""
        sort_order = self.settings_manager.get_setting('sortOrder', 'manual')
        
        # Get projects by status
        upcoming = self.project_manager.get_projects_by_status(Status.UPCOMING, sort_order)
        active = self.project_manager.get_projects_by_status(Status.ACTIVE, sort_order)
        completed = self.project_manager.get_projects_by_status(Status.COMPLETED, sort_order)
        
        # Update sections
        self.update_section('upcoming', upcoming)
        self.update_section('active', active)
        self.update_section('completed', completed)
        
        # Update counts
        stats = self.project_manager.get_statistics()
        self.active_count_label.setText(str(stats['active']))
        
        # Update overlay if open
        if self.overlay_window and self.overlay_window.isVisible():
            self.overlay_window.update_projects(active)
    
    def update_section(self, status: str, projects: list):
        """Update a project section"""
        layout = getattr(self, f"{status}_layout")
        count_label = getattr(self, f"{status}_count_label")
        
        # Clear existing cards
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add new cards
        for project in projects:
            card = ProjectCard(project, self.project_manager, self.settings_manager)
            card.edit_requested.connect(self.show_edit_project_dialog)
            card.delete_requested.connect(self.delete_project)
            layout.addWidget(card)
        
        # Update count
        count_label.setText(str(len(projects)))
    
    def show_new_project_dialog(self):
        """Show dialog to create new project"""
        dialog = ProjectDialog(self)
        if dialog.exec():
            project_data = dialog.get_data()
            self.project_manager.create_project(project_data)
            self.notification_manager.show("Project created successfully", "success")
    
    def show_edit_project_dialog(self, project_id: str):
        """Show dialog to edit project"""
        project = self.data_manager.get_project(project_id)
        if not project:
            return
        
        dialog = ProjectDialog(self, project)
        if dialog.exec():
            updates = dialog.get_data()
            self.project_manager.update_project(project_id, updates)
            self.notification_manager.show("Project updated successfully", "success")
    
    def delete_project(self, project_id: str):
        """Delete project with confirmation"""
        from PyQt6.QtWidgets import QMessageBox
        
        project = self.data_manager.get_project(project_id)
        if not project:
            return
        
        reply = QMessageBox.question(
            self,
            "Delete Project?",
            f"Are you sure you want to delete '{project['name']}'?\n\nThis action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.project_manager.delete_project(project_id)
            self.notification_manager.show("Project deleted", "success")
    
    def show_settings(self):
        """Show settings dialog"""
        dialog = SettingsDialog(self.settings_manager, self)
        if dialog.exec():
            # Settings are saved by the dialog
            self.notification_manager.show("Settings saved", "success")
    
    def toggle_overlay(self):
        """Toggle overlay window"""
        if not self.overlay_window:
            self.overlay_window = OverlayWindow(self.settings_manager)
        
        if self.overlay_window.isVisible():
            self.overlay_window.hide()
        else:
            active_projects = self.project_manager.get_projects_by_status(Status.ACTIVE)
            self.overlay_window.update_projects(active_projects)
            self.overlay_window.show()
    
    def toggle_theme(self):
        """Toggle application theme"""
        new_theme = self.settings_manager.toggle_theme()
        self.apply_theme(new_theme)
        self.notification_manager.show(f"Theme: {new_theme}", "info")
    
    def apply_theme(self, theme: str):
        """Apply theme stylesheet"""
        style_path = Path(__file__).parent.parent / 'resources' / 'styles' / f'{theme}.qss'
        if style_path.exists():
            with open(style_path, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
    
    def backup_data(self):
        """Backup application data"""
        backup_file = self.data_manager.backup_data()
        if backup_file:
            self.notification_manager.show(f"Backup created", "success")
        else:
            self.notification_manager.show("Backup failed", "error")
    
    def on_search(self, text: str):
        """Handle search input"""
        if text.strip():
            projects = self.project_manager.search_projects(text)
            # Group by status
            upcoming = [p for p in projects if p.get('progress', 0) == 0]
            active = [p for p in projects if 0 < p.get('progress', 0) < 100]
            completed = [p for p in projects if p.get('progress', 0) == 100]
            
            self.update_section('upcoming', upcoming)
            self.update_section('active', active)
            self.update_section('completed', completed)
        else:
            self.refresh_projects()
    
    def on_project_completed(self, project: dict):
        """Handle project completion"""
        self.celebration_widget.celebrate()
        self.notification_manager.show(
            f"🎉 Project '{project['name']}' completed!",
            "success"
        )
    
    def on_active_limit_reached(self):
        """Handle active project limit reached"""
        self.notification_manager.show(
            f"Maximum of {MAX_ACTIVE_PROJECTS} active projects reached!",
            "warning"
        )
    
    def show_window(self):
        """Show and activate window"""
        self.show()
        self.activateWindow()
        self.raise_()
    
    def toggle_window(self):
        """Toggle window visibility"""
        if self.isVisible():
            self.hide()
        else:
            self.show_window()
    
    def tray_activated(self, reason):
        """Handle tray icon activation"""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.toggle_window()
    
    def quit_app(self):
        """Quit application"""
        from PyQt6.QtWidgets import QApplication
        QApplication.quit()
    
    def closeEvent(self, event):
        """Handle window close event"""
        event.ignore()
        self.hide()
        self.notification_manager.show("Disciplin is running in the system tray", "info")
