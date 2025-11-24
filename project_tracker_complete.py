#!/usr/bin/env python3
"""
Project Tracker - Complete Production-Ready Application
Integrates all features: HUD overlay, system tray, analytics, profiles, and more

Features:
- Core project management (create, delete, update, progress tracking)
- Three-column layout (Upcoming, Active, Completed)
- HUD overlay mode with transparency
- System tray with auto-start support
- Multi-profile support
- Progress history and analytics
- Search and filtering
- Theme switching (dark/light)
- Export/Import data
- Settings management
- Celebration animations
- Deadline tracking
- Background mode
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
        QFrame, QDialog, QTextEdit, QMessageBox, QMenu,
        QComboBox, QCheckBox, QSpinBox, QFileDialog, QDateEdit,
        QSplitter, QTabWidget, QGroupBox
    )
    from PySide6.QtCore import (
        Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize,
        QSettings, Signal, QDate
    )
    from PySide6.QtGui import QFont, QAction
except ImportError:
    print("ERROR: PySide6 not installed. Install with: pip install PySide6")
    sys.exit(1)

# Import feature modules
try:
    from hud_overlay import HUDOverlayManager
    from system_tray_manager import SystemTrayManager, BackgroundModeManager
    from progress_analytics import ProgressHistoryStore, ProgressAnalyzer, ProgressHistoryWidget
    from profile_manager import ProfileStore, ProfileManagerWidget
except ImportError as e:
    print(f"Warning: Feature module import failed: {e}")
    print("Some features may be unavailable.")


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
        return f"proj_{datetime.now().timestamp()}_{hash(datetime.now())}"

    def update_progress(self, new_progress: int):
        old_progress = self.progress
        self.progress = max(0, min(100, new_progress))
        self.updated_at = datetime.now().isoformat()

        self.progress_history.append({
            'timestamp': datetime.now().isoformat(),
            'old_value': old_progress,
            'new_value': self.progress
        })

        if self.progress == 100 and old_progress < 100:
            self.completed_at = datetime.now().isoformat()
        elif self.progress < 100:
            self.completed_at = None

    def to_dict(self) -> dict:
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


class DataStore:
    """Handles persistence with auto-save and backup"""

    def __init__(self, profile_path: Optional[Path] = None):
        if profile_path:
            self.filepath = profile_path / "projects_data.json"
        else:
            self.filepath = Path.home() / ".project_tracker" / "projects_data.json"
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

    def load_projects(self) -> List[Project]:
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
        data = {
            'projects': [p.to_dict() for p in projects],
            'last_saved': datetime.now().isoformat()
        }

        try:
            temp_path = self.filepath.with_suffix('.tmp')
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            temp_path.replace(self.filepath)
        except Exception as e:
            print(f"Error saving data: {e}")

    def backup_data(self) -> str:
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
        if self.filepath.exists():
            import shutil
            shutil.copy2(self.filepath, export_path)

    def import_data(self, import_path: str):
        import shutil
        shutil.copy2(import_path, self.filepath)


class SettingsManager:
    """Application settings persistence"""

    def __init__(self):
        self.settings = QSettings("ProjectTracker", "ProjectTrackerApp")

    def get(self, key: str, default=None):
        return self.settings.value(key, default)

    def set(self, key: str, value):
        self.settings.setValue(key, value)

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

        edit_btn = QPushButton("✏️")
        edit_btn.setMaximumWidth(30)
        edit_btn.clicked.connect(self._toggle_edit)
        header.addWidget(edit_btn)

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
        is_readonly = self.name_label.isReadOnly()
        self.name_label.setReadOnly(not is_readonly)
        if not is_readonly:
            self.name_label.setFocus()

    def _on_name_changed(self):
        new_name = self.name_label.text().strip()
        if new_name and new_name != self.project.name:
            self.project.name = new_name
            self.project.updated_at = datetime.now().isoformat()

    def _increase_progress(self):
        new_value = min(100, self.project.progress + self.progress_step)
        self._set_progress(new_value)

    def _decrease_progress(self):
        new_value = max(0, self.project.progress - self.progress_step)
        self._set_progress(new_value)

    def _on_progress_manual(self, value):
        self._set_progress(value)

    def _set_progress(self, value: int):
        old_value = self.project.progress
        self.project.update_progress(value)
        self.progress_bar.setValue(value)
        self.progress_input.setValue(value)
        self.progress_changed.emit(self.project.id, value)

        if old_value < 100 and value == 100:
            self._celebrate()

    def _celebrate(self):
        self.setStyleSheet(self.styleSheet() + "background-color: #2E7D32;")
        QTimer.singleShot(500, lambda: self.setStyleSheet(""))

    def _on_delete(self):
        reply = QMessageBox.question(
            self, 'Confirm Delete',
            f'Delete project "{self.project.name}"?',
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.deleted.emit(self.project.id)

    def update_progress_step(self, step: int):
        self.progress_step = step


class AddProjectDialog(QDialog):
    """Dialog for adding new projects"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Project")
        self.setModal(True)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Project Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter project name...")
        layout.addWidget(self.name_input)

        layout.addWidget(QLabel("Description (optional):"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        layout.addWidget(self.desc_input)

        layout.addWidget(QLabel("Category:"))
        self.category_input = QComboBox()
        self.category_input.addItems([
            "General", "Work", "Personal", "Study", "Health", "Creative"
        ])
        self.category_input.setEditable(True)
        layout.addWidget(self.category_input)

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


class ProjectTrackerComplete(QMainWindow):
    """Complete integrated application"""

    def __init__(self):
        super().__init__()
        
        # Initialize core components
        self.settings_manager = SettingsManager()
        
        # Profile support
        try:
            self.profile_store = ProfileStore()
            current_profile = self.profile_store.get_current_profile()
            profile_path = self.profile_store.get_profile_path(current_profile) if current_profile else None
            self.data_store = DataStore(profile_path)
        except:
            self.profile_store = None
            self.data_store = DataStore()
        
        self.projects: List[Project] = []
        self.project_cards: Dict[str, ProjectCard] = {}

        # Progress analytics
        try:
            self.progress_history = ProgressHistoryStore()
            self.progress_analyzer = ProgressAnalyzer(self.progress_history)
        except:
            self.progress_history = None
            self.progress_analyzer = None

        # HUD overlay
        try:
            self.hud_manager = HUDOverlayManager(self._get_projects_for_hud)
        except:
            self.hud_manager = None

        # Background mode
        try:
            self.background_mode = BackgroundModeManager()
        except:
            self.background_mode = None

        self._init_ui()
        self._init_system_tray()
        self._load_data()
        self._apply_theme()

        # Auto-save timer
        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self._auto_save)
        self.save_timer.start(30000)

    def _get_projects_for_hud(self) -> List[Project]:
        """Callback for HUD overlay"""
        return self.projects

    def _init_ui(self):
        self.setWindowTitle("Project Tracker - Complete Edition")
        self.setMinimumSize(1400, 900)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Header
        header = self._create_header()
        main_layout.addLayout(header)

        # Filters
        filters = self._create_filters()
        main_layout.addLayout(filters)

        # Three-column layout
        sections_layout = QHBoxLayout()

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
        header = QHBoxLayout()

        title = QLabel("🎯 Project Tracker Complete")
        title.setObjectName("appTitle")
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        header.addWidget(title)

        header.addStretch()

        # HUD toggle
        if self.hud_manager:
            hud_btn = QPushButton("📺 HUD")
            hud_btn.setCheckable(True)
            hud_btn.clicked.connect(self._toggle_hud)
            header.addWidget(hud_btn)
            self.hud_btn = hud_btn

        # Analytics
        if self.progress_analyzer:
            analytics_btn = QPushButton("📊 Analytics")
            analytics_btn.clicked.connect(self._show_analytics)
            header.addWidget(analytics_btn)

        # Profiles
        if self.profile_store:
            profile_btn = QPushButton("👤 Profiles")
            profile_btn.clicked.connect(self._show_profiles)
            header.addWidget(profile_btn)

        add_btn = QPushButton("➕ Add Project")
        add_btn.setObjectName("addButton")
        add_btn.clicked.connect(self._add_project)
        header.addWidget(add_btn)

        theme_btn = QPushButton("🌓")
        theme_btn.setMaximumWidth(40)
        theme_btn.clicked.connect(self._toggle_theme)
        header.addWidget(theme_btn)

        return header

    def _create_filters(self) -> QHBoxLayout:
        filters = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search projects...")
        self.search_input.textChanged.connect(self._filter_projects)
        filters.addWidget(self.search_input)

        filters.addWidget(QLabel("Sort:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Recently Updated", "Alphabetical", "Progress", "Deadline"
        ])
        self.sort_combo.currentTextChanged.connect(self._sort_projects)
        filters.addWidget(self.sort_combo)

        export_btn = QPushButton("💾 Export")
        export_btn.clicked.connect(self._export_data)
        filters.addWidget(export_btn)

        import_btn = QPushButton("📅 Import")
        import_btn.clicked.connect(self._import_data)
        filters.addWidget(import_btn)

        return filters

    def _init_system_tray(self):
        """Initialize comprehensive system tray"""
        try:
            self.tray = SystemTrayManager("ProjectTracker", self)
            self.tray.show_window.connect(self.show)
            self.tray.hide_window.connect(self.hide)
            self.tray.toggle_hud.connect(self._toggle_hud)
            self.tray.export_requested.connect(self._export_data)
            self.tray.import_requested.connect(self._import_data)
            self.tray.quit_requested.connect(self._quit_app)
        except Exception as e:
            print(f"System tray init failed: {e}")
            self.tray = None

    def _toggle_hud(self):
        """Toggle HUD overlay"""
        if self.hud_manager:
            self.hud_manager.toggle()
            if hasattr(self, 'hud_btn'):
                self.hud_btn.setChecked(self.hud_manager.is_visible())
            if self.tray:
                self.tray.update_hud_status(self.hud_manager.is_visible())

    def _show_analytics(self):
        """Show analytics window"""
        if self.progress_analyzer:
            try:
                widget = ProgressHistoryWidget(self.progress_analyzer)
                widget.refresh_data()
                widget.setWindowTitle("Progress Analytics")
                widget.resize(700, 600)
                widget.show()
                # Keep reference to prevent garbage collection
                self._analytics_window = widget
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to show analytics: {e}")

    def _show_profiles(self):
        """Show profile manager"""
        if self.profile_store:
            try:
                widget = ProfileManagerWidget(self.profile_store)
                widget.profile_switched.connect(self._on_profile_switched)
                widget.setWindowTitle("Profile Manager")
                widget.resize(500, 400)
                widget.show()
                self._profile_window = widget
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to show profiles: {e}")

    def _on_profile_switched(self, profile):
        """Handle profile switch"""
        # Application needs restart - just notify user
        pass

    def _add_project(self):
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

                if self.tray:
                    self.tray.show_notification("Project Added", f"'{project.name}' created successfully!")

    def _delete_project(self, project_id: str):
        self.projects = [p for p in self.projects if p.id != project_id]
        if project_id in self.project_cards:
            del self.project_cards[project_id]
        self._refresh_ui()
        self._auto_save()

    def _on_progress_changed(self, project_id: str, new_progress: int):
        # Update analytics
        if self.progress_history:
            project = next((p for p in self.projects if p.id == project_id), None)
            if project and project.progress_history:
                last_entry = project.progress_history[-1]
                self.progress_history.add_entry(
                    project_id,
                    last_entry['old_value'],
                    last_entry['new_value']
                )

        self._refresh_ui()
        self._auto_save()

        project = next((p for p in self.projects if p.id == project_id), None)
        if project and project.progress == 100:
            if self.tray:
                self.tray.show_notification("🎉 Project Completed!", f"'{project.name}' is now complete!")

    def _refresh_ui(self):
        for card in self.project_cards.values():
            card.setParent(None)
        self.project_cards.clear()

        self._sort_projects()

        upcoming = [p for p in self.projects if p.progress == 0]
        active = [p for p in self.projects if 0 < p.progress < 100]
        completed = [p for p in self.projects if p.progress == 100]

        self.active_group_title.setTitle(f"🚀 Active ({len(active)}/5)")

        for project in upcoming:
            self._add_card_to_section(project, self.upcoming_layout)

        for project in active:
            self._add_card_to_section(project, self.active_layout)

        for project in completed:
            self._add_card_to_section(project, self.completed_layout)

        # Update HUD if active
        if self.hud_manager:
            self.hud_manager.refresh()

    def _add_card_to_section(self, project: Project, layout: QVBoxLayout):
        progress_step = self.settings_manager.get_progress_step()
        card = ProjectCard(project, progress_step)
        card.deleted.connect(self._delete_project)
        card.progress_changed.connect(self._on_progress_changed)

        self.project_cards[project.id] = card
        layout.insertWidget(layout.count() - 1, card)

    def _filter_projects(self):
        search_term = self.search_input.text().lower()
        for card in self.project_cards.values():
            visible = (
                search_term in card.project.name.lower() or
                search_term in card.project.category.lower()
            )
            card.setVisible(visible)

    def _sort_projects(self):
        sort_method = self.sort_combo.currentText()
        if sort_method == "Alphabetical":
            self.projects.sort(key=lambda p: p.name.lower())
        elif sort_method == "Progress":
            self.projects.sort(key=lambda p: p.progress, reverse=True)
        elif sort_method == "Deadline":
            self.projects.sort(key=lambda p: p.deadline or "9999-12-31")
        else:
            self.projects.sort(key=lambda p: p.updated_at, reverse=True)

    def _toggle_theme(self):
        current = self.settings_manager.get_theme()
        new_theme = 'light' if current == 'dark' else 'dark'
        self.settings_manager.set_theme(new_theme)
        self._apply_theme()

    def _apply_theme(self):
        theme = self.settings_manager.get_theme()
        if theme == 'dark':
            self.setStyleSheet("""
                QMainWindow, QDialog { background-color: #1E1E1E; color: #E0E0E0; }
                QGroupBox { border: 2px solid #3D3D3D; border-radius: 8px; margin-top: 10px; 
                           font-weight: bold; padding: 10px; background-color: #252525; }
                #projectCard { background-color: #2D2D2D; border: 1px solid #404040; 
                              border-radius: 10px; padding: 12px; margin: 5px; }
                #projectName { font-size: 14px; font-weight: bold; border: none; 
                              background: transparent; color: #FFFFFF; }
                #appTitle { color: #4CAF50; }
                #addButton { background-color: #4CAF50; color: white; border: none; 
                            padding: 8px 16px; border-radius: 6px; font-weight: bold; }
                QPushButton { background-color: #3D3D3D; color: #E0E0E0; border: 1px solid #505050; 
                             padding: 6px 12px; border-radius: 4px; }
                QProgressBar { border: 2px solid #404040; border-radius: 5px; text-align: center; 
                              background-color: #2D2D2D; }
                QProgressBar::chunk { background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                     stop:0 #4CAF50, stop:1 #66BB6A); border-radius: 3px; }
                QLineEdit, QTextEdit, QComboBox, QSpinBox { background-color: #2D2D2D; 
                                                           border: 1px solid #404040; border-radius: 4px; 
                                                           padding: 6px; color: #E0E0E0; }
            """)
        else:
            self.setStyleSheet("""
                QMainWindow, QDialog { background-color: #F5F5F5; color: #212121; }
                QGroupBox { border: 2px solid #E0E0E0; border-radius: 8px; margin-top: 10px; 
                           font-weight: bold; padding: 10px; background-color: #FFFFFF; }
                #projectCard { background-color: #FFFFFF; border: 1px solid #E0E0E0; 
                              border-radius: 10px; padding: 12px; margin: 5px; }
                #addButton { background-color: #4CAF50; color: white; border: none; 
                            padding: 8px 16px; border-radius: 6px; font-weight: bold; }
            """)

    def _export_data(self):
        filepath, _ = QFileDialog.getSaveFileName(self, "Export Data", "", "JSON Files (*.json)")
        if filepath:
            self.data_store.export_data(filepath)
            if self.tray:
                self.tray.show_notification("Export Complete", f"Data exported to {filepath}")

    def _import_data(self):
        filepath, _ = QFileDialog.getOpenFileName(self, "Import Data", "", "JSON Files (*.json)")
        if filepath:
            reply = QMessageBox.question(
                self, 'Confirm Import',
                'This will replace all current data. Continue?',
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.data_store.import_data(filepath)
                self._load_data()
                if self.tray:
                    self.tray.show_notification("Import Complete", "Data imported successfully")

    def _load_data(self):
        self.projects = self.data_store.load_projects()
        self._refresh_ui()

    def _auto_save(self):
        self.data_store.save_projects(self.projects)

    def _quit_app(self):
        self._auto_save()
        if self.hud_manager:
            self.hud_manager.hide()
        QApplication.quit()

    def closeEvent(self, event):
        if self.background_mode and self.background_mode.is_enabled():
            event.ignore()
            self.hide()
            if self.tray:
                self.tray.show_notification("Project Tracker", "App minimized to system tray")
        else:
            self._quit_app()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Project Tracker Complete")
    app.setOrganizationName("ProjectTracker")
    app.setQuitOnLastWindowClosed(False)

    window = ProjectTrackerComplete()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
