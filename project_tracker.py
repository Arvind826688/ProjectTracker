#!/usr/bin/env python3
"""
Project Tracker - A Modern Desktop Application
Single-file implementation with comprehensive project management features
"""

import sys
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any

try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
        QLabel, QPushButton, QLineEdit, QProgressBar, QScrollArea, 
        QFrame, QDialog, QTextEdit, QMessageBox, QMenu, QSystemTrayIcon,
        QComboBox, QCheckBox, QSpinBox, QFileDialog, QDateEdit, QGridLayout,
        QSplitter, QTabWidget, QGroupBox, QStyle
    )
    from PySide6.QtCore import (
        Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize,
        QSettings, Signal, QDate
    )
    from PySide6.QtGui import (
        QIcon, QAction, QPalette, QColor, QFont, QPainter, QLinearGradient
    )
except ImportError:
    print("ERROR: PySide6 not installed. Install with: pip install PySide6")
    sys.exit(1)


# ============================================================================
# DATA MODELS
# ============================================================================

class Project:
    """Project data model with all metadata"""

    def __init__(self, name: str, project_id: str = None):
        self.id = project_id or self._generate_id()
        self.name = name
        self.progress = 0
        self.description = ""
        self.category = "General"
        self.tags = []
        self.created_at = datetime.now().isoformat()
        self.completed_at = None
        self.updated_at = datetime.now().isoformat()
        self.deadline = None
        self.paused = False
        self.order_index = 0
        self.progress_history = []

    def _generate_id(self) -> str:
        """Generate unique project ID"""
        return f"proj_{datetime.now().timestamp()}_{hash(datetime.now())}"

    def update_progress(self, new_progress: int):
        """Update progress with history tracking"""
        old_progress = self.progress
        self.progress = max(0, min(100, new_progress))
        self.updated_at = datetime.now().isoformat()

        # Track history
        self.progress_history.append({
            'timestamp': datetime.now().isoformat(),
            'old_value': old_progress,
            'new_value': self.progress
        })

        # Mark completed
        if self.progress == 100 and old_progress < 100:
            self.completed_at = datetime.now().isoformat()
        elif self.progress < 100:
            self.completed_at = None

    def to_dict(self) -> dict:
        """Serialize to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'progress': self.progress,
            'description': self.description,
            'category': self.category,
            'tags': self.tags,
            'created_at': self.created_at,
            'completed_at': self.completed_at,
            'updated_at': self.updated_at,
            'deadline': self.deadline,
            'paused': self.paused,
            'order_index': self.order_index,
            'progress_history': self.progress_history
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Project':
        """Deserialize from dictionary"""
        proj = cls(data['name'], data['id'])
        proj.progress = data.get('progress', 0)
        proj.description = data.get('description', '')
        proj.category = data.get('category', 'General')
        proj.tags = data.get('tags', [])
        proj.created_at = data.get('created_at', datetime.now().isoformat())
        proj.completed_at = data.get('completed_at')
        proj.updated_at = data.get('updated_at', datetime.now().isoformat())
        proj.deadline = data.get('deadline')
        proj.paused = data.get('paused', False)
        proj.order_index = data.get('order_index', 0)
        proj.progress_history = data.get('progress_history', [])
        return proj


# ============================================================================
# DATA STORAGE
# ============================================================================

class DataStore:
    """Handles persistence with auto-save and backup"""

    def __init__(self, filename: str = "projects_data.json"):
        self.filepath = Path.home() / ".project_tracker" / filename
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self._save_timer = None

    def load_projects(self) -> List[Project]:
        """Load projects from disk"""
        if not self.filepath.exists():
            return []

        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [Project.from_dict(p) for p in data.get('projects', [])]
        except Exception as e:
            print(f"Error loading data: {e}")
            return []

    def save_projects(self, projects: List[Project]):
        """Save projects to disk with debouncing"""
        data = {
            'projects': [p.to_dict() for p in projects],
            'last_saved': datetime.now().isoformat()
        }

        try:
            # Write to temp file first
            temp_path = self.filepath.with_suffix('.tmp')
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            # Atomic rename
            temp_path.replace(self.filepath)
        except Exception as e:
            print(f"Error saving data: {e}")

    def backup_data(self) -> str:
        """Create backup file"""
        if not self.filepath.exists():
            return ""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.filepath.parent / f"backup_{timestamp}.json"

        try:
            import shutil
            shutil.copy2(self.filepath, backup_path)
            return str(backup_path)
        except Exception as e:
            print(f"Backup error: {e}")
            return ""

    def export_data(self, export_path: str):
        """Export data to specified path"""
        if self.filepath.exists():
            import shutil
            shutil.copy2(self.filepath, export_path)

    def import_data(self, import_path: str):
        """Import data from specified path"""
        import shutil
        shutil.copy2(import_path, self.filepath)


# ============================================================================
# SETTINGS MANAGER
# ============================================================================

class SettingsManager:
    """Application settings persistence"""

    def __init__(self):
        self.settings = QSettings("ProjectTracker", "ProjectTrackerApp")

    def get(self, key: str, default=None):
        """Get setting value"""
        return self.settings.value(key, default)

    def set(self, key: str, value):
        """Set setting value"""
        self.settings.setValue(key, value)

    # Convenience methods
    def get_theme(self) -> str:
        return self.get('theme', 'dark')

    def set_theme(self, theme: str):
        self.set('theme', theme)

    def get_progress_step(self) -> int:
        return int(self.get('progress_step', 5))

    def set_progress_step(self, step: int):
        self.set('progress_step', step)

    def get_sort_method(self) -> str:
        return self.get('sort_method', 'updated')

    def set_sort_method(self, method: str):
        self.set('sort_method', method)


# ============================================================================
# PROJECT CARD WIDGET
# ============================================================================

class ProjectCard(QFrame):
    """Individual project card with glassmorphic design"""

    deleted = Signal(str)
    progress_changed = Signal(str, int)

    def __init__(self, project: Project, progress_step: int = 5):
        super().__init__()
        self.project = project
        self.progress_step = progress_step
        self._init_ui()

    def _init_ui(self):
        """Initialize card UI"""
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        self.setObjectName("projectCard")

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        # Header with name and controls
        header = QHBoxLayout()

        self.name_label = QLineEdit(self.project.name)
        self.name_label.setObjectName("projectName")
        self.name_label.setReadOnly(True)
        self.name_label.textChanged.connect(self._on_name_changed)
        header.addWidget(self.name_label)

        # Edit button
        edit_btn = QPushButton("✏️")
        edit_btn.setMaximumWidth(30)
        edit_btn.clicked.connect(self._toggle_edit)
        header.addWidget(edit_btn)

        # Delete button
        delete_btn = QPushButton("🗑️")
        delete_btn.setMaximumWidth(30)
        delete_btn.clicked.connect(self._on_delete)
        header.addWidget(delete_btn)

        layout.addLayout(header)

        # Category and deadline info
        info_layout = QHBoxLayout()
        self.category_label = QLabel(f"📁 {self.project.category}")
        self.category_label.setObjectName("categoryLabel")
        info_layout.addWidget(self.category_label)

        info_layout.addStretch()

        if self.project.deadline:
            deadline_date = datetime.fromisoformat(self.project.deadline).date()
            days_left = (deadline_date - datetime.now().date()).days
            deadline_text = f"⏰ {days_left}d" if days_left >= 0 else "⚠️ Overdue"
            self.deadline_label = QLabel(deadline_text)
            self.deadline_label.setObjectName("deadlineLabel")
            info_layout.addWidget(self.deadline_label)

        layout.addLayout(info_layout)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(self.project.progress)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        layout.addWidget(self.progress_bar)

        # Progress controls
        controls = QHBoxLayout()

        minus_btn = QPushButton(f"-{self.progress_step}")
        minus_btn.clicked.connect(self._decrease_progress)
        controls.addWidget(minus_btn)

        plus_btn = QPushButton(f"+{self.progress_step}")
        plus_btn.clicked.connect(self._increase_progress)
        controls.addWidget(plus_btn)

        self.progress_input = QSpinBox()
        self.progress_input.setRange(0, 100)
        self.progress_input.setValue(self.project.progress)
        self.progress_input.valueChanged.connect(self._on_progress_manual)
        controls.addWidget(self.progress_input)

        layout.addLayout(controls)

    def _toggle_edit(self):
        """Toggle name editing"""
        is_readonly = self.name_label.isReadOnly()
        self.name_label.setReadOnly(not is_readonly)
        if not is_readonly:
            self.name_label.setFocus()

    def _on_name_changed(self):
        """Handle name change"""
        new_name = self.name_label.text().strip()
        if new_name and new_name != self.project.name:
            self.project.name = new_name
            self.project.updated_at = datetime.now().isoformat()

    def _increase_progress(self):
        """Increase progress by step"""
        new_value = min(100, self.project.progress + self.progress_step)
        self._set_progress(new_value)

    def _decrease_progress(self):
        """Decrease progress by step"""
        new_value = max(0, self.project.progress - self.progress_step)
        self._set_progress(new_value)

    def _on_progress_manual(self, value):
        """Handle manual progress input"""
        self._set_progress(value)

    def _set_progress(self, value: int):
        """Set progress value"""
        old_value = self.project.progress
        self.project.update_progress(value)
        self.progress_bar.setValue(value)
        self.progress_input.setValue(value)
        self.progress_changed.emit(self.project.id, value)

        # Celebrate completion
        if old_value < 100 and value == 100:
            self._celebrate()

    def _celebrate(self):
        """Celebration animation on completion"""
        self.setStyleSheet(self.styleSheet() + "background-color: #2E7D32;")
        QTimer.singleShot(500, lambda: self.setStyleSheet(""))

    def _on_delete(self):
        """Handle delete with confirmation"""
        reply = QMessageBox.question(
            self, 'Confirm Delete',
            f'Delete project "{self.project.name}"?',
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.deleted.emit(self.project.id)

    def update_progress_step(self, step: int):
        """Update progress step size"""
        self.progress_step = step


# ============================================================================
# ADD PROJECT DIALOG
# ============================================================================

class AddProjectDialog(QDialog):
    """Dialog for adding new projects"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Project")
        self.setModal(True)
        self._init_ui()

    def _init_ui(self):
        """Initialize dialog UI"""
        layout = QVBoxLayout(self)

        # Name
        layout.addWidget(QLabel("Project Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter project name...")
        layout.addWidget(self.name_input)

        # Description
        layout.addWidget(QLabel("Description (optional):"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addWidget(self.desc_input)

        # Category
        layout.addWidget(QLabel("Category:"))
        self.category_input = QComboBox()
        self.category_input.addItems([
            "General", "Work", "Personal", "Study", "Health", "Creative"
        ])
        self.category_input.setEditable(True)
        layout.addWidget(self.category_input)

        # Deadline
        deadline_layout = QHBoxLayout()
        self.deadline_check = QCheckBox("Set Deadline:")
        deadline_layout.addWidget(self.deadline_check)

        self.deadline_input = QDateEdit()
        self.deadline_input.setDate(QDate.currentDate().addDays(7))
        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setEnabled(False)
        deadline_layout.addWidget(self.deadline_input)

        self.deadline_check.toggled.connect(self.deadline_input.setEnabled)
        layout.addLayout(deadline_layout)

        # Buttons
        button_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        add_btn = QPushButton("Add Project")
        add_btn.clicked.connect(self.accept)
        add_btn.setDefault(True)
        button_layout.addWidget(add_btn)

        layout.addLayout(button_layout)

    def get_project_data(self) -> Optional[Dict[str, Any]]:
        """Get project data from dialog"""
        name = self.name_input.text().strip()
        if not name:
            return None

        data = {
            'name': name,
            'description': self.desc_input.toPlainText().strip(),
            'category': self.category_input.currentText(),
        }

        if self.deadline_check.isChecked():
            deadline_date = self.deadline_input.date().toPython()
            data['deadline'] = datetime.combine(
                deadline_date, datetime.min.time()
            ).isoformat()

        return data


# ============================================================================
# SETTINGS DIALOG
# ============================================================================

class SettingsDialog(QDialog):
    """Settings configuration dialog"""

    def __init__(self, settings_manager: SettingsManager, parent=None):
        super().__init__(parent)
        self.settings = settings_manager
        self.setWindowTitle("Settings")
        self.setModal(True)
        self._init_ui()

    def _init_ui(self):
        """Initialize settings UI"""
        layout = QVBoxLayout(self)

        # Theme
        theme_group = QGroupBox("Theme")
        theme_layout = QVBoxLayout()
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light", "Auto"])
        current_theme = self.settings.get_theme()
        self.theme_combo.setCurrentText(current_theme.capitalize())
        theme_layout.addWidget(self.theme_combo)
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)

        # Progress Step
        step_group = QGroupBox("Progress Step")
        step_layout = QHBoxLayout()
        step_layout.addWidget(QLabel("Default increment:"))
        self.step_spin = QSpinBox()
        self.step_spin.setRange(1, 25)
        self.step_spin.setValue(self.settings.get_progress_step())
        step_layout.addWidget(self.step_spin)
        step_group.setLayout(step_layout)
        layout.addWidget(step_group)

        # Sort Method
        sort_group = QGroupBox("Default Sort")
        sort_layout = QVBoxLayout()
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Recently Updated", "Alphabetical", "Progress", "Deadline"
        ])
        current_sort = self.settings.get_sort_method()
        sort_map = {
            'updated': 'Recently Updated',
            'alphabetical': 'Alphabetical',
            'progress': 'Progress',
            'deadline': 'Deadline'
        }
        self.sort_combo.setCurrentText(sort_map.get(current_sort, 'Recently Updated'))
        sort_layout.addWidget(self.sort_combo)
        sort_group.setLayout(sort_layout)
        layout.addWidget(sort_group)

        # Buttons
        button_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        save_btn.setDefault(True)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

    def save_settings(self):
        """Save settings"""
        theme = self.theme_combo.currentText().lower()
        self.settings.set_theme(theme)

        step = self.step_spin.value()
        self.settings.set_progress_step(step)

        sort_text = self.sort_combo.currentText()
        sort_map = {
            'Recently Updated': 'updated',
            'Alphabetical': 'alphabetical',
            'Progress': 'progress',
            'Deadline': 'deadline'
        }
        self.settings.set_sort_method(sort_map.get(sort_text, 'updated'))


# ============================================================================
# MAIN APPLICATION WINDOW
# ============================================================================

class ProjectTrackerApp(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.settings_manager = SettingsManager()
        self.data_store = DataStore()
        self.projects: List[Project] = []
        self.project_cards: Dict[str, ProjectCard] = {}

        self._init_ui()
        self._init_system_tray()
        self._load_data()
        self._apply_theme()

        # Auto-save timer
        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self._auto_save)
        self.save_timer.start(30000)  # Save every 30 seconds

    def _init_ui(self):
        """Initialize main UI"""
        self.setWindowTitle("Project Tracker")
        self.setMinimumSize(1200, 800)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        # Header
        header = self._create_header()
        main_layout.addLayout(header)

        # Search and filters
        filters = self._create_filters()
        main_layout.addLayout(filters)

        # Project sections (3-column layout)
        sections_layout = QHBoxLayout()

        # Upcoming (0% progress)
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

        # Active (1-99% progress)
        active_group = QGroupBox("🚀 Active (0/5)")
        active_layout = QVBoxLayout()
        self.active_scroll = QScrollArea()
        self.active_scroll.setWidgetResizable(True)
        self.active_container = QWidget()
        self.active_layout = QVBoxLayout(self.active_container)
        self.active_layout.addStretch()
        self.active_scroll.setWidget(self.active_container)
        active_layout.addWidget(self.active_scroll)
        active_group.setLayout(active_layout)
        sections_layout.addWidget(active_group)
        self.active_group_title = active_group

        # Completed (100% progress)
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

    def _create_header(self) -> QHBoxLayout:
        """Create header with title and controls"""
        header = QHBoxLayout()

        title = QLabel("🎯 Project Tracker")
        title.setObjectName("appTitle")
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        header.addWidget(title)

        header.addStretch()

        # Add project button
        add_btn = QPushButton("➕ Add Project")
        add_btn.setObjectName("addButton")
        add_btn.clicked.connect(self._add_project)
        header.addWidget(add_btn)

        # Settings button
        settings_btn = QPushButton("⚙️")
        settings_btn.setMaximumWidth(40)
        settings_btn.clicked.connect(self._show_settings)
        header.addWidget(settings_btn)

        # Theme toggle
        theme_btn = QPushButton("🌓")
        theme_btn.setMaximumWidth(40)
        theme_btn.clicked.connect(self._toggle_theme)
        header.addWidget(theme_btn)

        return header

    def _create_filters(self) -> QHBoxLayout:
        """Create search and sort filters"""
        filters = QHBoxLayout()

        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search projects...")
        self.search_input.textChanged.connect(self._filter_projects)
        filters.addWidget(self.search_input)

        # Sort
        filters.addWidget(QLabel("Sort:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Recently Updated", "Alphabetical", "Progress", "Deadline"
        ])
        self.sort_combo.currentTextChanged.connect(self._sort_projects)
        filters.addWidget(self.sort_combo)

        # Export/Import
        export_btn = QPushButton("💾 Export")
        export_btn.clicked.connect(self._export_data)
        filters.addWidget(export_btn)

        import_btn = QPushButton("📥 Import")
        import_btn.clicked.connect(self._import_data)
        filters.addWidget(import_btn)

        return filters

    def _init_system_tray(self):
        """Initialize system tray icon"""
        self.tray_icon = QSystemTrayIcon(self)
        # FIXED: Use correct PySide6 StandardPixmap access
        self.tray_icon.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))

        # Tray menu
        tray_menu = QMenu()

        show_action = QAction("Show Window", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)

        tray_menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self._quit_app)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def _add_project(self):
        """Show add project dialog"""
        # Check active project limit
        active_count = sum(1 for p in self.projects if 0 < p.progress < 100)
        if active_count >= 5:
            QMessageBox.warning(
                self, "Limit Reached",
                "Maximum 5 active projects allowed. Complete or delete existing projects first."
            )
            return

        dialog = AddProjectDialog(self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_project_data()
            if data:
                # Check for duplicate names
                if any(p.name.lower() == data['name'].lower() for p in self.projects):
                    QMessageBox.warning(
                        self, "Duplicate Name",
                        "A project with this name already exists."
                    )
                    return

                project = Project(data['name'])
                project.description = data.get('description', '')
                project.category = data.get('category', 'General')
                project.deadline = data.get('deadline')

                self.projects.append(project)
                self._refresh_ui()
                self._auto_save()

                self._show_notification("Project Added", f"'{project.name}' created successfully!")

    def _delete_project(self, project_id: str):
        """Delete project by ID"""
        self.projects = [p for p in self.projects if p.id != project_id]
        if project_id in self.project_cards:
            del self.project_cards[project_id]
        self._refresh_ui()
        self._auto_save()

    def _on_progress_changed(self, project_id: str, new_progress: int):
        """Handle progress change"""
        self._refresh_ui()
        self._auto_save()

        # Check for completion
        project = next((p for p in self.projects if p.id == project_id), None)
        if project and project.progress == 100:
            self._show_notification("🎉 Project Completed!", f"'{project.name}' is now complete!")

    def _refresh_ui(self):
        """Refresh all project cards"""
        # Clear existing cards
        for card in self.project_cards.values():
            card.setParent(None)
        self.project_cards.clear()

        # Sort projects
        self._sort_projects()

        # Categorize and display
        upcoming = [p for p in self.projects if p.progress == 0]
        active = [p for p in self.projects if 0 < p.progress < 100]
        completed = [p for p in self.projects if p.progress == 100]

        # Update active count
        self.active_group_title.setTitle(f"🚀 Active ({len(active)}/5)")

        # Add cards to sections
        for project in upcoming:
            self._add_card_to_section(project, self.upcoming_layout)

        for project in active:
            self._add_card_to_section(project, self.active_layout)

        for project in completed:
            self._add_card_to_section(project, self.completed_layout)

    def _add_card_to_section(self, project: Project, layout: QVBoxLayout):
        """Add project card to section"""
        progress_step = self.settings_manager.get_progress_step()
        card = ProjectCard(project, progress_step)
        card.deleted.connect(self._delete_project)
        card.progress_changed.connect(self._on_progress_changed)

        self.project_cards[project.id] = card
        layout.insertWidget(layout.count() - 1, card)

    def _filter_projects(self):
        """Filter projects by search term"""
        search_term = self.search_input.text().lower()

        for card in self.project_cards.values():
            visible = (
                search_term in card.project.name.lower() or
                search_term in card.project.category.lower()
            )
            card.setVisible(visible)

    def _sort_projects(self):
        """Sort projects based on selected method"""
        sort_method = self.sort_combo.currentText()

        if sort_method == "Alphabetical":
            self.projects.sort(key=lambda p: p.name.lower())
        elif sort_method == "Progress":
            self.projects.sort(key=lambda p: p.progress, reverse=True)
        elif sort_method == "Deadline":
            self.projects.sort(key=lambda p: p.deadline or "9999-12-31")
        else:  # Recently Updated
            self.projects.sort(key=lambda p: p.updated_at, reverse=True)

    def _show_settings(self):
        """Show settings dialog"""
        dialog = SettingsDialog(self.settings_manager, self)
        if dialog.exec() == QDialog.Accepted:
            dialog.save_settings()
            self._apply_theme()

            # Update progress steps on cards
            step = self.settings_manager.get_progress_step()
            for card in self.project_cards.values():
                card.update_progress_step(step)

    def _toggle_theme(self):
        """Toggle between dark and light theme"""
        current = self.settings_manager.get_theme()
        new_theme = 'light' if current == 'dark' else 'dark'
        self.settings_manager.set_theme(new_theme)
        self._apply_theme()

    def _apply_theme(self):
        """Apply theme stylesheet"""
        theme = self.settings_manager.get_theme()

        if theme == 'dark':
            stylesheet = """
                QMainWindow, QDialog {
                    background-color: #1E1E1E;
                    color: #E0E0E0;
                }
                QGroupBox {
                    border: 2px solid #3D3D3D;
                    border-radius: 8px;
                    margin-top: 10px;
                    font-weight: bold;
                    padding: 10px;
                    background-color: #252525;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 10px;
                    padding: 0 5px;
                }
                #projectCard {
                    background-color: #2D2D2D;
                    border: 1px solid #404040;
                    border-radius: 10px;
                    padding: 12px;
                    margin: 5px;
                }
                #projectName {
                    font-size: 14px;
                    font-weight: bold;
                    border: none;
                    background: transparent;
                    color: #FFFFFF;
                }
                #appTitle {
                    color: #4CAF50;
                }
                #addButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 6px;
                    font-weight: bold;
                }
                #addButton:hover {
                    background-color: #45a049;
                }
                QPushButton {
                    background-color: #3D3D3D;
                    color: #E0E0E0;
                    border: 1px solid #505050;
                    padding: 6px 12px;
                    border-radius: 4px;
                }
                QPushButton:hover {
                    background-color: #4D4D4D;
                }
                QProgressBar {
                    border: 2px solid #404040;
                    border-radius: 5px;
                    text-align: center;
                    background-color: #2D2D2D;
                }
                QProgressBar::chunk {
                    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #4CAF50, stop:1 #66BB6A);
                    border-radius: 3px;
                }
                QLineEdit, QTextEdit, QComboBox, QSpinBox {
                    background-color: #2D2D2D;
                    border: 1px solid #404040;
                    border-radius: 4px;
                    padding: 6px;
                    color: #E0E0E0;
                }
                QScrollArea {
                    border: none;
                    background-color: transparent;
                }
                #categoryLabel, #deadlineLabel {
                    font-size: 11px;
                    color: #B0B0B0;
                }
            """
        else:
            stylesheet = """
                QMainWindow, QDialog {
                    background-color: #F5F5F5;
                    color: #212121;
                }
                QGroupBox {
                    border: 2px solid #E0E0E0;
                    border-radius: 8px;
                    margin-top: 10px;
                    font-weight: bold;
                    padding: 10px;
                    background-color: #FFFFFF;
                }
                #projectCard {
                    background-color: #FFFFFF;
                    border: 1px solid #E0E0E0;
                    border-radius: 10px;
                    padding: 12px;
                    margin: 5px;
                }
                #projectName {
                    font-size: 14px;
                    font-weight: bold;
                    border: none;
                    background: transparent;
                }
                #appTitle {
                    color: #4CAF50;
                }
                #addButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 6px;
                    font-weight: bold;
                }
                QPushButton {
                    background-color: #E0E0E0;
                    border: 1px solid #BDBDBD;
                    padding: 6px 12px;
                    border-radius: 4px;
                }
                QProgressBar {
                    border: 2px solid #E0E0E0;
                    border-radius: 5px;
                    text-align: center;
                    background-color: #FAFAFA;
                }
                QProgressBar::chunk {
                    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #4CAF50, stop:1 #66BB6A);
                }
            """

        self.setStyleSheet(stylesheet)

    def _export_data(self):
        """Export project data"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export Data", "", "JSON Files (*.json)"
        )
        if filepath:
            self.data_store.export_data(filepath)
            self._show_notification("Export Complete", f"Data exported to {filepath}")

    def _import_data(self):
        """Import project data"""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Import Data", "", "JSON Files (*.json)"
        )
        if filepath:
            reply = QMessageBox.question(
                self, 'Confirm Import',
                'This will replace all current data. Continue?',
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.data_store.import_data(filepath)
                self._load_data()
                self._show_notification("Import Complete", "Data imported successfully")

    def _load_data(self):
        """Load projects from storage"""
        self.projects = self.data_store.load_projects()
        self._refresh_ui()

    def _auto_save(self):
        """Auto-save projects"""
        self.data_store.save_projects(self.projects)

    def _show_notification(self, title: str, message: str):
        """Show system tray notification"""
        if self.tray_icon.supportsMessages():
            self.tray_icon.showMessage(title, message, QSystemTrayIcon.Information, 3000)

    def _quit_app(self):
        """Quit application"""
        self._auto_save()
        QApplication.quit()

    def closeEvent(self, event):
        """Handle window close - minimize to tray"""
        event.ignore()
        self.hide()
        self._show_notification("Project Tracker", "App minimized to system tray")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Project Tracker")
    app.setOrganizationName("ProjectTracker")

    # Prevent quit on last window close (for system tray)
    app.setQuitOnLastWindowClosed(False)

    window = ProjectTrackerApp()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
