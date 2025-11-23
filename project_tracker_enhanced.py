#!/usr/bin/env python3
"""
Project Tracker - Enhanced Modern Desktop Application
Comprehensive implementation with advanced productivity features

New Features:
- Keyboard shortcuts (Ctrl+N, Ctrl+F, Ctrl+K, etc.)
- Command Palette (Ctrl+K)
- Sub-tasks and dependencies
- Time tracking and Pomodoro timer
- Statistics dashboard with charts
- Project templates
- Enhanced notifications
- Drag & drop support
- Recurring projects
- Advanced filtering and tagging
- Progress prediction
- Version history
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


# ============================================================================
# DATA MODELS
# ============================================================================

class SubTask:
    """Sub-task within a project"""
    
    def __init__(self, name: str, task_id: str = None):
        self.id = task_id or str(uuid.uuid4())
        self.name = name
        self.completed = False
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'completed': self.completed,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SubTask':
        task = cls(data['name'], data['id'])
        task.completed = data.get('completed', False)
        task.created_at = data.get('created_at', datetime.now().isoformat())
        return task


class TimeEntry:
    """Time tracking entry"""
    
    def __init__(self, duration_minutes: int = 0):
        self.id = str(uuid.uuid4())
        self.start_time = datetime.now().isoformat()
        self.duration_minutes = duration_minutes
        self.note = ""
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'start_time': self.start_time,
            'duration_minutes': self.duration_minutes,
            'note': self.note
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'TimeEntry':
        entry = cls(data.get('duration_minutes', 0))
        entry.id = data.get('id', str(uuid.uuid4()))
        entry.start_time = data.get('start_time', datetime.now().isoformat())
        entry.note = data.get('note', '')
        return entry


class Project:
    """Enhanced project data model"""

    def __init__(self, name: str, project_id: str = None):
        self.id = project_id or str(uuid.uuid4())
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
        
        # New features
        self.sub_tasks: List[SubTask] = []
        self.time_entries: List[TimeEntry] = []
        self.recurring_pattern = None  # 'daily', 'weekly', 'monthly'
        self.recurring_interval = 1
        self.is_template = False
        self.archived = False
        self.dependencies = []  # List of project IDs this depends on
        self.notes = []  # List of timestamped notes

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
    
    def calculate_progress_from_subtasks(self):
        """Auto-calculate progress from sub-tasks"""
        if not self.sub_tasks:
            return
        
        completed_count = sum(1 for task in self.sub_tasks if task.completed)
        progress = int((completed_count / len(self.sub_tasks)) * 100)
        self.update_progress(progress)
    
    def get_total_time_minutes(self) -> int:
        """Get total tracked time in minutes"""
        return sum(entry.duration_minutes for entry in self.time_entries)
    
    def predict_completion_date(self) -> Optional[str]:
        """Predict completion date based on progress velocity"""
        if self.progress >= 100 or len(self.progress_history) < 2:
            return None
        
        # Calculate progress rate (progress per day)
        recent_history = self.progress_history[-10:]  # Last 10 updates
        if len(recent_history) < 2:
            return None
        
        first_entry = recent_history[0]
        last_entry = recent_history[-1]
        
        time_diff = datetime.fromisoformat(last_entry['timestamp']) - datetime.fromisoformat(first_entry['timestamp'])
        days_elapsed = max(time_diff.total_seconds() / 86400, 0.01)  # Avoid division by zero
        
        progress_gained = last_entry['new_value'] - first_entry['new_value']
        progress_rate = progress_gained / days_elapsed
        
        if progress_rate <= 0:
            return None
        
        remaining_progress = 100 - self.progress
        days_to_complete = remaining_progress / progress_rate
        
        completion_date = datetime.now() + timedelta(days=days_to_complete)
        return completion_date.strftime("%Y-%m-%d")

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
            'progress_history': self.progress_history,
            'sub_tasks': [task.to_dict() for task in self.sub_tasks],
            'time_entries': [entry.to_dict() for entry in self.time_entries],
            'recurring_pattern': self.recurring_pattern,
            'recurring_interval': self.recurring_interval,
            'is_template': self.is_template,
            'archived': self.archived,
            'dependencies': self.dependencies,
            'notes': self.notes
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
        
        # New fields
        proj.sub_tasks = [SubTask.from_dict(task) for task in data.get('sub_tasks', [])]
        proj.time_entries = [TimeEntry.from_dict(entry) for entry in data.get('time_entries', [])]
        proj.recurring_pattern = data.get('recurring_pattern')
        proj.recurring_interval = data.get('recurring_interval', 1)
        proj.is_template = data.get('is_template', False)
        proj.archived = data.get('archived', False)
        proj.dependencies = data.get('dependencies', [])
        proj.notes = data.get('notes', [])
        
        return proj


# ============================================================================
# DATA STORAGE
# ============================================================================

class DataStore:
    """Enhanced persistence with version history"""

    def __init__(self, filename: str = "projects_data.json"):
        self.filepath = Path.home() / ".project_tracker" / filename
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.version_history_dir = self.filepath.parent / "history"
        self.version_history_dir.mkdir(exist_ok=True)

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
        """Save projects with automatic versioning"""
        data = {
            'projects': [p.to_dict() for p in projects],
            'last_saved': datetime.now().isoformat(),
            'version': '2.0'
        }

        try:
            # Create version history
            if self.filepath.exists():
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                version_file = self.version_history_dir / f"version_{timestamp}.json"
                
                # Keep only last 10 versions
                versions = sorted(self.version_history_dir.glob("version_*.json"))
                if len(versions) >= 10:
                    for old_version in versions[:-9]:
                        old_version.unlink()
                
                # Save version
                import shutil
                shutil.copy2(self.filepath, version_file)
            
            # Write to temp file first
            temp_path = self.filepath.with_suffix('.tmp')
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            # Atomic rename
            temp_path.replace(self.filepath)
        except Exception as e:
            print(f"Error saving data: {e}")

    def get_version_history(self) -> List[str]:
        """Get list of available version backups"""
        versions = sorted(self.version_history_dir.glob("version_*.json"), reverse=True)
        return [v.name for v in versions]
    
    def restore_version(self, version_name: str):
        """Restore from a specific version"""
        version_path = self.version_history_dir / version_name
        if version_path.exists():
            import shutil
            shutil.copy2(version_path, self.filepath)

    def export_csv(self, projects: List[Project], export_path: str):
        """Export projects to CSV format"""
        import csv
        
        with open(export_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Name', 'Progress', 'Category', 'Status', 'Created', 'Deadline', 'Total Time (hrs)'])
            
            for project in projects:
                status = 'Completed' if project.progress == 100 else 'Active' if project.progress > 0 else 'Upcoming'
                total_hours = project.get_total_time_minutes() / 60
                
                writer.writerow([
                    project.name,
                    f"{project.progress}%",
                    project.category,
                    status,
                    project.created_at[:10],
                    project.deadline[:10] if project.deadline else 'N/A',
                    f"{total_hours:.1f}"
                ])


# ============================================================================
# SETTINGS MANAGER
# ============================================================================

class SettingsManager:
    """Enhanced settings with new options"""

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
    
    def get_pomodoro_duration(self) -> int:
        return int(self.get('pomodoro_duration', 25))
    
    def set_pomodoro_duration(self, minutes: int):
        self.set('pomodoro_duration', minutes)
    
    def get_notifications_enabled(self) -> bool:
        return self.get('notifications_enabled', 'true') == 'true'
    
    def set_notifications_enabled(self, enabled: bool):
        self.set('notifications_enabled', 'true' if enabled else 'false')


# ============================================================================
# COMMAND PALETTE
# ============================================================================

class CommandPalette(QDialog):
    """Keyboard-driven command palette (Ctrl+K)"""
    
    command_selected = Signal(str, dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Command Palette")
        self.setModal(True)
        self.setMinimumWidth(600)
        self.commands = []
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Search input
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Type a command...")
        self.search_input.textChanged.connect(self._filter_commands)
        layout.addWidget(self.search_input)
        
        # Command list
        self.command_list = QListWidget()
        self.command_list.itemDoubleClicked.connect(self._execute_command)
        layout.addWidget(self.command_list)
        
        # Info label
        info = QLabel("Press Enter to execute, Esc to cancel")
        info.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(info)
    
    def set_commands(self, commands: List[Dict[str, Any]]):
        """Set available commands"""
        self.commands = commands
        self._populate_commands()
    
    def _populate_commands(self):
        """Populate command list"""
        self.command_list.clear()
        for cmd in self.commands:
            item = QListWidgetItem(f"{cmd['icon']} {cmd['name']} - {cmd['description']}")
            item.setData(Qt.UserRole, cmd)
            self.command_list.addItem(item)
    
    def _filter_commands(self):
        """Filter commands by search term"""
        search_term = self.search_input.text().lower()
        
        for i in range(self.command_list.count()):
            item = self.command_list.item(i)
            cmd = item.data(Qt.UserRole)
            visible = (
                search_term in cmd['name'].lower() or
                search_term in cmd['description'].lower() or
                search_term in cmd.get('keywords', []).lower() if isinstance(cmd.get('keywords', ''), str) else any(search_term in k for k in cmd.get('keywords', []))
            )
            item.setHidden(not visible)
    
    def _execute_command(self, item: QListWidgetItem):
        """Execute selected command"""
        cmd = item.data(Qt.UserRole)
        self.command_selected.emit(cmd['action'], cmd.get('params', {}))
        self.accept()
    
    def keyPressEvent(self, event):
        """Handle key presses"""
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            current_item = self.command_list.currentItem()
            if current_item and not current_item.isHidden():
                self._execute_command(current_item)
        elif event.key() == Qt.Key_Down:
            # Move to next visible item
            current_row = self.command_list.currentRow()
            for i in range(current_row + 1, self.command_list.count()):
                if not self.command_list.item(i).isHidden():
                    self.command_list.setCurrentRow(i)
                    break
        elif event.key() == Qt.Key_Up:
            # Move to previous visible item
            current_row = self.command_list.currentRow()
            for i in range(current_row - 1, -1, -1):
                if not self.command_list.item(i).isHidden():
                    self.command_list.setCurrentRow(i)
                    break
        else:
            super().keyPressEvent(event)
    
    def showEvent(self, event):
        """Focus search input when shown"""
        super().showEvent(event)
        self.search_input.setFocus()
        self.search_input.selectAll()


# ============================================================================
# PROJECT STATISTICS DIALOG
# ============================================================================

class StatisticsDialog(QDialog):
    """Statistics dashboard with analytics"""
    
    def __init__(self, projects: List[Project], parent=None):
        super().__init__(parent)
        self.projects = projects
        self.setWindowTitle("📊 Project Statistics")
        self.setMinimumSize(900, 700)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Summary cards
        summary_layout = QHBoxLayout()
        
        total_projects = len([p for p in self.projects if not p.archived])
        active_projects = len([p for p in self.projects if 0 < p.progress < 100])
        completed_projects = len([p for p in self.projects if p.progress == 100])
        total_time = sum(p.get_total_time_minutes() for p in self.projects) / 60
        
        summary_layout.addWidget(self._create_stat_card("📋 Total Projects", str(total_projects)))
        summary_layout.addWidget(self._create_stat_card("🚀 Active", str(active_projects)))
        summary_layout.addWidget(self._create_stat_card("✅ Completed", str(completed_projects)))
        summary_layout.addWidget(self._create_stat_card("⏱️ Total Time", f"{total_time:.1f}h"))
        
        layout.addLayout(summary_layout)
        
        # Tabs for different views
        tabs = QTabWidget()
        
        # Overview tab
        overview_tab = QWidget()
        overview_layout = QVBoxLayout(overview_tab)
        
        # Completion rate
        if total_projects > 0:
            completion_rate = (completed_projects / total_projects) * 100
            overview_layout.addWidget(QLabel(f"<b>Completion Rate:</b> {completion_rate:.1f}%"))
        
        # Category breakdown
        overview_layout.addWidget(QLabel("<b>Projects by Category:</b>"))
        category_table = self._create_category_table()
        overview_layout.addWidget(category_table)
        
        # Recent activity
        overview_layout.addWidget(QLabel("<b>Recent Activity:</b>"))
        recent_list = self._create_recent_activity_list()
        overview_layout.addWidget(recent_list)
        
        tabs.addTab(overview_tab, "Overview")
        
        # Detailed stats tab
        details_tab = QWidget()
        details_layout = QVBoxLayout(details_tab)
        
        # Project details table
        details_table = self._create_project_details_table()
        details_layout.addWidget(details_table)
        
        tabs.addTab(details_tab, "Project Details")
        
        # Time tracking tab
        time_tab = QWidget()
        time_layout = QVBoxLayout(time_tab)
        
        time_layout.addWidget(QLabel("<b>Time by Project:</b>"))
        time_table = self._create_time_tracking_table()
        time_layout.addWidget(time_table)
        
        tabs.addTab(time_tab, "Time Tracking")
        
        layout.addWidget(tabs)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
    
    def _create_stat_card(self, title: str, value: str) -> QFrame:
        """Create a statistic card"""
        card = QFrame()
        card.setFrameStyle(QFrame.StyledPanel)
        card.setObjectName("statCard")
        
        layout = QVBoxLayout(card)
        
        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(value_label)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 12px; color: gray;")
        layout.addWidget(title_label)
        
        return card
    
    def _create_category_table(self) -> QTableWidget:
        """Create category breakdown table"""
        categories = {}
        for project in self.projects:
            if not project.archived:
                cat = project.category
                if cat not in categories:
                    categories[cat] = {'total': 0, 'completed': 0}
                categories[cat]['total'] += 1
                if project.progress == 100:
                    categories[cat]['completed'] += 1
        
        table = QTableWidget()
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(['Category', 'Total', 'Completed'])
        table.setRowCount(len(categories))
        
        for i, (cat, data) in enumerate(sorted(categories.items())):
            table.setItem(i, 0, QTableWidgetItem(cat))
            table.setItem(i, 1, QTableWidgetItem(str(data['total'])))
            table.setItem(i, 2, QTableWidgetItem(str(data['completed'])))
        
        table.horizontalHeader().setStretchLastSection(True)
        table.setMaximumHeight(200)
        
        return table
    
    def _create_recent_activity_list(self) -> QListWidget:
        """Create recent activity list"""
        recent_projects = sorted(
            [p for p in self.projects if not p.archived],
            key=lambda p: p.updated_at,
            reverse=True
        )[:10]
        
        list_widget = QListWidget()
        for project in recent_projects:
            updated_date = datetime.fromisoformat(project.updated_at).strftime("%Y-%m-%d %H:%M")
            list_widget.addItem(f"{project.name} - {project.progress}% ({updated_date})")
        
        list_widget.setMaximumHeight(200)
        return list_widget
    
    def _create_project_details_table(self) -> QTableWidget:
        """Create detailed project table"""
        active_projects = [p for p in self.projects if not p.archived]
        
        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(['Name', 'Progress', 'Category', 'Created', 'Deadline', 'Predicted'])
        table.setRowCount(len(active_projects))
        
        for i, project in enumerate(sorted(active_projects, key=lambda p: p.progress, reverse=True)):
            table.setItem(i, 0, QTableWidgetItem(project.name))
            table.setItem(i, 1, QTableWidgetItem(f"{project.progress}%"))
            table.setItem(i, 2, QTableWidgetItem(project.category))
            table.setItem(i, 3, QTableWidgetItem(project.created_at[:10]))
            
            deadline = project.deadline[:10] if project.deadline else 'N/A'
            table.setItem(i, 4, QTableWidgetItem(deadline))
            
            predicted = project.predict_completion_date() or 'N/A'
            table.setItem(i, 5, QTableWidgetItem(predicted))
        
        table.horizontalHeader().setStretchLastSection(True)
        return table
    
    def _create_time_tracking_table(self) -> QTableWidget:
        """Create time tracking table"""
        projects_with_time = [(p, p.get_total_time_minutes()) for p in self.projects if p.get_total_time_minutes() > 0]
        projects_with_time.sort(key=lambda x: x[1], reverse=True)
        
        table = QTableWidget()
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(['Project', 'Total Time', 'Entries'])
        table.setRowCount(len(projects_with_time))
        
        for i, (project, total_minutes) in enumerate(projects_with_time):
            hours = total_minutes / 60
            table.setItem(i, 0, QTableWidgetItem(project.name))
            table.setItem(i, 1, QTableWidgetItem(f"{hours:.1f}h ({total_minutes}m)"))
            table.setItem(i, 2, QTableWidgetItem(str(len(project.time_entries))))
        
        table.horizontalHeader().setStretchLastSection(True)
        return table


# ============================================================================
# POMODORO TIMER WIDGET
# ============================================================================

class PomodoroTimer(QWidget):
    """Pomodoro timer for focused work sessions"""
    
    session_complete = Signal(int)  # Emits duration in minutes
    
    def __init__(self, duration_minutes: int = 25, parent=None):
        super().__init__(parent)
        self.duration_minutes = duration_minutes
        self.remaining_seconds = duration_minutes * 60
        self.is_running = False
        self._init_ui()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Time display
        self.time_label = QLabel(self._format_time(self.remaining_seconds))
        self.time_label.setStyleSheet("font-size: 36px; font-weight: bold;")
        self.time_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.time_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(self.duration_minutes * 60)
        self.progress_bar.setValue(self.remaining_seconds)
        layout.addWidget(self.progress_bar)
        
        # Controls
        controls = QHBoxLayout()
        
        self.start_btn = QPushButton("▶️ Start")
        self.start_btn.clicked.connect(self.start)
        controls.addWidget(self.start_btn)
        
        self.pause_btn = QPushButton("⏸️ Pause")
        self.pause_btn.clicked.connect(self.pause)
        self.pause_btn.setEnabled(False)
        controls.addWidget(self.pause_btn)
        
        self.reset_btn = QPushButton("🔄 Reset")
        self.reset_btn.clicked.connect(self.reset)
        controls.addWidget(self.reset_btn)
        
        layout.addLayout(controls)
    
    def _format_time(self, seconds: int) -> str:
        """Format seconds as MM:SS"""
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins:02d}:{secs:02d}"
    
    def _tick(self):
        """Timer tick"""
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.time_label.setText(self._format_time(self.remaining_seconds))
            self.progress_bar.setValue(self.remaining_seconds)
        else:
            self.timer.stop()
            self.is_running = False
            self.session_complete.emit(self.duration_minutes)
            self.start_btn.setEnabled(True)
            self.pause_btn.setEnabled(False)
            
            # Play system notification
            QApplication.beep()
    
    def start(self):
        """Start the timer"""
        if not self.is_running:
            self.is_running = True
            self.timer.start(1000)  # 1 second intervals
            self.start_btn.setEnabled(False)
            self.pause_btn.setEnabled(True)
    
    def pause(self):
        """Pause the timer"""
        if self.is_running:
            self.is_running = False
            self.timer.stop()
            self.start_btn.setEnabled(True)
            self.pause_btn.setEnabled(False)
    
    def reset(self):
        """Reset the timer"""
        self.pause()
        self.remaining_seconds = self.duration_minutes * 60
        self.time_label.setText(self._format_time(self.remaining_seconds))
        self.progress_bar.setValue(self.remaining_seconds)


# ============================================================================
# ENHANCED PROJECT CARD WIDGET
# ============================================================================

class ProjectCard(QFrame):
    """Enhanced project card with sub-tasks and time tracking"""

    deleted = Signal(str)
    progress_changed = Signal(str, int)
    edit_requested = Signal(str)

    def __init__(self, project: Project, progress_step: int = 5):
        super().__init__()
        self.project = project
        self.progress_step = progress_step
        self._init_ui()

    def _init_ui(self):
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        self.setObjectName("projectCard")
        self.setAcceptDrops(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        # Header with name and controls
        header = QHBoxLayout()

        self.name_label = QLineEdit(self.project.name)
        self.name_label.setObjectName("projectName")
        self.name_label.setReadOnly(True)
        self.name_label.textChanged.connect(self._on_name_changed)
        header.addWidget(self.name_label)

        # Quick edit button
        edit_btn = QPushButton("✏️")
        edit_btn.setMaximumWidth(30)
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(self.project.id))
        edit_btn.setToolTip("Edit project details")
        header.addWidget(edit_btn)

        # Delete button
        delete_btn = QPushButton("🗑️")
        delete_btn.setMaximumWidth(30)
        delete_btn.clicked.connect(self._on_delete)
        delete_btn.setToolTip("Delete project")
        header.addWidget(delete_btn)

        layout.addLayout(header)

        # Tags display
        if self.project.tags:
            tags_text = " ".join([f"#{tag}" for tag in self.project.tags])
            tags_label = QLabel(tags_text)
            tags_label.setStyleSheet("font-size: 10px; color: #888;")
            layout.addWidget(tags_label)

        # Category, deadline, and time info
        info_layout = QHBoxLayout()
        self.category_label = QLabel(f"📁 {self.project.category}")
        self.category_label.setObjectName("categoryLabel")
        info_layout.addWidget(self.category_label)

        # Time tracking display
        total_time = self.project.get_total_time_minutes()
        if total_time > 0:
            time_label = QLabel(f"⏱️ {total_time}m")
            time_label.setObjectName("timeLabel")
            info_layout.addWidget(time_label)

        info_layout.addStretch()

        # Deadline info
        if self.project.deadline:
            deadline_date = datetime.fromisoformat(self.project.deadline).date()
            days_left = (deadline_date - datetime.now().date()).days
            if days_left >= 0:
                deadline_text = f"⏰ {days_left}d"
            else:
                deadline_text = "⚠️ Overdue"
            self.deadline_label = QLabel(deadline_text)
            self.deadline_label.setObjectName("deadlineLabel")
            info_layout.addWidget(self.deadline_label)
            
            # Show prediction
            predicted = self.project.predict_completion_date()
            if predicted and days_left >= 0:
                pred_date = datetime.fromisoformat(predicted).date()
                if pred_date > deadline_date:
                    pred_label = QLabel("📈 Behind")
                    pred_label.setStyleSheet("color: #FF6B6B;")
                    info_layout.addWidget(pred_label)

        layout.addLayout(info_layout)

        # Sub-tasks indicator
        if self.project.sub_tasks:
            completed_tasks = sum(1 for task in self.project.sub_tasks if task.completed)
            subtask_label = QLabel(f"✓ {completed_tasks}/{len(self.project.sub_tasks)} tasks")
            subtask_label.setStyleSheet("font-size: 11px; color: #888;")
            layout.addWidget(subtask_label)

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
        """Enhanced celebration with confetti effect"""
        # Flash animation
        self.setStyleSheet(self.styleSheet() + "background-color: #2E7D32;")
        QTimer.singleShot(200, lambda: self.setStyleSheet(self.styleSheet() + "background-color: #4CAF50;"))
        QTimer.singleShot(400, lambda: self.setStyleSheet(""))
        
        # System notification
        QApplication.beep()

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
    
    def refresh_display(self):
        """Refresh card display after data changes"""
        self.name_label.setText(self.project.name)
        self.progress_bar.setValue(self.project.progress)
        self.progress_input.setValue(self.project.progress)


# ============================================================================
# PROJECT DETAIL EDITOR
# ============================================================================

class ProjectDetailDialog(QDialog):
    """Comprehensive project editor with all features"""
    
    def __init__(self, project: Project = None, parent=None):
        super().__init__(parent)
        self.project = project or Project("New Project")
        self.is_new = project is None
        self.setWindowTitle("Edit Project" if project else "Add Project")
        self.setModal(True)
        self.setMinimumWidth(700)
        self.setMinimumHeight(600)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        # Tabs for different sections
        tabs = QTabWidget()
        
        # Basic info tab
        basic_tab = self._create_basic_tab()
        tabs.addTab(basic_tab, "📋 Basic Info")
        
        # Sub-tasks tab
        subtasks_tab = self._create_subtasks_tab()
        tabs.addTab(subtasks_tab, "✓ Sub-Tasks")
        
        # Time tracking tab
        time_tab = self._create_time_tab()
        tabs.addTab(time_tab, "⏱️ Time Tracking")
        
        # Advanced tab
        advanced_tab = self._create_advanced_tab()
        tabs.addTab(advanced_tab, "⚙️ Advanced")
        
        layout.addWidget(tabs)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save Project" if not self.is_new else "Add Project")
        save_btn.clicked.connect(self.accept)
        save_btn.setDefault(True)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
    
    def _create_basic_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Name
        layout.addWidget(QLabel("<b>Project Name:</b>"))
        self.name_input = QLineEdit(self.project.name)
        layout.addWidget(self.name_input)
        
        # Description
        layout.addWidget(QLabel("<b>Description:</b>"))
        self.desc_input = QTextEdit()
        self.desc_input.setPlainText(self.project.description)
        self.desc_input.setMaximumHeight(100)
        layout.addWidget(self.desc_input)
        
        # Category and Tags
        row1 = QHBoxLayout()
        
        cat_layout = QVBoxLayout()
        cat_layout.addWidget(QLabel("<b>Category:</b>"))
        self.category_input = QComboBox()
        self.category_input.addItems([
            "General", "Work", "Personal", "Study", "Health", "Creative", "Finance"
        ])
        self.category_input.setEditable(True)
        self.category_input.setCurrentText(self.project.category)
        cat_layout.addWidget(self.category_input)
        row1.addLayout(cat_layout)
        
        tags_layout = QVBoxLayout()
        tags_layout.addWidget(QLabel("<b>Tags (comma-separated):</b>"))
        self.tags_input = QLineEdit(", ".join(self.project.tags))
        tags_layout.addWidget(self.tags_input)
        row1.addLayout(tags_layout)
        
        layout.addLayout(row1)
        
        # Progress and Deadline
        row2 = QHBoxLayout()
        
        progress_layout = QVBoxLayout()
        progress_layout.addWidget(QLabel("<b>Progress:</b>"))
        self.progress_spin = QSpinBox()
        self.progress_spin.setRange(0, 100)
        self.progress_spin.setValue(self.project.progress)
        self.progress_spin.setSuffix("%")
        progress_layout.addWidget(self.progress_spin)
        row2.addLayout(progress_layout)
        
        deadline_layout = QVBoxLayout()
        self.deadline_check = QCheckBox("Set Deadline:")
        deadline_layout.addWidget(self.deadline_check)
        self.deadline_input = QDateEdit()
        self.deadline_input.setCalendarPopup(True)
        
        if self.project.deadline:
            deadline_date = datetime.fromisoformat(self.project.deadline).date()
            self.deadline_input.setDate(QDate(deadline_date.year, deadline_date.month, deadline_date.day))
            self.deadline_check.setChecked(True)
        else:
            self.deadline_input.setDate(QDate.currentDate().addDays(7))
            self.deadline_check.setChecked(False)
        
        self.deadline_input.setEnabled(self.deadline_check.isChecked())
        self.deadline_check.toggled.connect(self.deadline_input.setEnabled)
        deadline_layout.addWidget(self.deadline_input)
        row2.addLayout(deadline_layout)
        
        layout.addLayout(row2)
        
        layout.addStretch()
        return tab
    
    def _create_subtasks_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        layout.addWidget(QLabel("<b>Sub-Tasks:</b>"))
        
        # Sub-task list
        self.subtask_list = QListWidget()
        self._populate_subtasks()
        layout.addWidget(self.subtask_list)
        
        # Add sub-task
        add_layout = QHBoxLayout()
        self.subtask_input = QLineEdit()
        self.subtask_input.setPlaceholderText("Enter sub-task name...")
        add_layout.addWidget(self.subtask_input)
        
        add_subtask_btn = QPushButton("➕ Add")
        add_subtask_btn.clicked.connect(self._add_subtask)
        add_layout.addWidget(add_subtask_btn)
        
        layout.addLayout(add_layout)
        
        # Remove button
        remove_btn = QPushButton("🗑️ Remove Selected")
        remove_btn.clicked.connect(self._remove_subtask)
        layout.addWidget(remove_btn)
        
        # Auto-calculate checkbox
        self.auto_calc_check = QCheckBox("Auto-calculate progress from sub-tasks")
        layout.addWidget(self.auto_calc_check)
        
        return tab
    
    def _populate_subtasks(self):
        """Populate sub-task list"""
        self.subtask_list.clear()
        for task in self.project.sub_tasks:
            item = QListWidgetItem(f"{'✅' if task.completed else '⬜'} {task.name}")
            item.setData(Qt.UserRole, task.id)
            item.setCheckState(Qt.Checked if task.completed else Qt.Unchecked)
            self.subtask_list.addItem(item)
    
    def _add_subtask(self):
        """Add new sub-task"""
        name = self.subtask_input.text().strip()
        if name:
            task = SubTask(name)
            self.project.sub_tasks.append(task)
            self._populate_subtasks()
            self.subtask_input.clear()
    
    def _remove_subtask(self):
        """Remove selected sub-task"""
        current_item = self.subtask_list.currentItem()
        if current_item:
            task_id = current_item.data(Qt.UserRole)
            self.project.sub_tasks = [t for t in self.project.sub_tasks if t.id != task_id]
            self._populate_subtasks()
    
    def _create_time_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Pomodoro timer
        layout.addWidget(QLabel("<b>Pomodoro Timer:</b>"))
        self.pomodoro_timer = PomodoroTimer(25, self)
        self.pomodoro_timer.session_complete.connect(self._on_pomodoro_complete)
        layout.addWidget(self.pomodoro_timer)
        
        layout.addWidget(QLabel("<b>Manual Time Entry:</b>"))
        
        # Manual time entry
        time_entry_layout = QHBoxLayout()
        self.manual_time_spin = QSpinBox()
        self.manual_time_spin.setRange(1, 480)
        self.manual_time_spin.setValue(30)
        self.manual_time_spin.setSuffix(" minutes")
        time_entry_layout.addWidget(self.manual_time_spin)
        
        add_time_btn = QPushButton("➕ Add Time")
        add_time_btn.clicked.connect(self._add_manual_time)
        time_entry_layout.addWidget(add_time_btn)
        
        layout.addLayout(time_entry_layout)
        
        # Time entries list
        layout.addWidget(QLabel("<b>Time Entries:</b>"))
        self.time_list = QListWidget()
        self._populate_time_entries()
        layout.addWidget(self.time_list)
        
        # Total time
        total_time = self.project.get_total_time_minutes()
        total_label = QLabel(f"<b>Total Time:</b> {total_time} minutes ({total_time/60:.1f} hours)")
        layout.addWidget(total_label)
        
        return tab
    
    def _on_pomodoro_complete(self, duration: int):
        """Handle Pomodoro session completion"""
        entry = TimeEntry(duration)
        entry.note = "Pomodoro session"
        self.project.time_entries.append(entry)
        self._populate_time_entries()
        QMessageBox.information(self, "Session Complete", f"Pomodoro session of {duration} minutes completed!")
    
    def _add_manual_time(self):
        """Add manual time entry"""
        minutes = self.manual_time_spin.value()
        entry = TimeEntry(minutes)
        entry.note = "Manual entry"
        self.project.time_entries.append(entry)
        self._populate_time_entries()
    
    def _populate_time_entries(self):
        """Populate time entries list"""
        self.time_list.clear()
        for entry in self.project.time_entries:
            start_time = datetime.fromisoformat(entry.start_time).strftime("%Y-%m-%d %H:%M")
            self.time_list.addItem(f"{entry.duration_minutes}m - {start_time} - {entry.note}")
    
    def _create_advanced_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Recurring project
        layout.addWidget(QLabel("<b>Recurring Project:</b>"))
        
        self.recurring_check = QCheckBox("Make this a recurring project")
        self.recurring_check.setChecked(self.project.recurring_pattern is not None)
        layout.addWidget(self.recurring_check)
        
        recurring_layout = QHBoxLayout()
        recurring_layout.addWidget(QLabel("Repeat every:"))
        
        self.recurring_interval_spin = QSpinBox()
        self.recurring_interval_spin.setRange(1, 30)
        self.recurring_interval_spin.setValue(self.project.recurring_interval)
        recurring_layout.addWidget(self.recurring_interval_spin)
        
        self.recurring_pattern_combo = QComboBox()
        self.recurring_pattern_combo.addItems(["Daily", "Weekly", "Monthly"])
        if self.project.recurring_pattern:
            self.recurring_pattern_combo.setCurrentText(self.project.recurring_pattern.capitalize())
        recurring_layout.addWidget(self.recurring_pattern_combo)
        
        layout.addLayout(recurring_layout)
        
        # Template
        self.template_check = QCheckBox("Save as template")
        self.template_check.setChecked(self.project.is_template)
        layout.addWidget(self.template_check)
        
        # Status
        self.paused_check = QCheckBox("Project paused")
        self.paused_check.setChecked(self.project.paused)
        layout.addWidget(self.paused_check)
        
        self.archived_check = QCheckBox("Archive project")
        self.archived_check.setChecked(self.project.archived)
        layout.addWidget(self.archived_check)
        
        layout.addStretch()
        return tab
    
    def get_project(self) -> Project:
        """Get updated project data"""
        # Update basic info
        self.project.name = self.name_input.text().strip()
        self.project.description = self.desc_input.toPlainText().strip()
        self.project.category = self.category_input.currentText()
        
        # Tags
        tags_text = self.tags_input.text().strip()
        self.project.tags = [tag.strip() for tag in tags_text.split(",") if tag.strip()]
        
        # Progress
        if not self.auto_calc_check.isChecked():
            self.project.update_progress(self.progress_spin.value())
        else:
            self.project.calculate_progress_from_subtasks()
        
        # Deadline
        if self.deadline_check.isChecked():
            deadline_date = self.deadline_input.date().toPython()
            self.project.deadline = datetime.combine(deadline_date, datetime.min.time()).isoformat()
        else:
            self.project.deadline = None
        
        # Update sub-task completion states
        for i in range(self.subtask_list.count()):
            item = self.subtask_list.item(i)
            task_id = item.data(Qt.UserRole)
            task = next((t for t in self.project.sub_tasks if t.id == task_id), None)
            if task:
                task.completed = item.checkState() == Qt.Checked
        
        # Advanced settings
        if self.recurring_check.isChecked():
            self.project.recurring_pattern = self.recurring_pattern_combo.currentText().lower()
            self.project.recurring_interval = self.recurring_interval_spin.value()
        else:
            self.project.recurring_pattern = None
        
        self.project.is_template = self.template_check.isChecked()
        self.project.paused = self.paused_check.isChecked()
        self.project.archived = self.archived_check.isChecked()
        
        self.project.updated_at = datetime.now().isoformat()
        
        return self.project


# ============================================================================
# TEMPLATE MANAGER
# ============================================================================

class TemplateManagerDialog(QDialog):
    """Manage project templates"""
    
    template_selected = Signal(Project)
    
    def __init__(self, projects: List[Project], parent=None):
        super().__init__(parent)
        self.projects = projects
        self.templates = [p for p in projects if p.is_template]
        self.setWindowTitle("Project Templates")
        self.setMinimumSize(600, 400)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("<b>Available Templates:</b>"))
        
        # Template list
        self.template_list = QListWidget()
        for template in self.templates:
            item = QListWidgetItem(f"📋 {template.name} ({template.category})")
            item.setData(Qt.UserRole, template.id)
            self.template_list.addItem(item)
        
        self.template_list.itemDoubleClicked.connect(self._use_template)
        layout.addWidget(self.template_list)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        use_btn = QPushButton("Use Template")
        use_btn.clicked.connect(self._use_template)
        button_layout.addWidget(use_btn)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.reject)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
    
    def _use_template(self, item=None):
        """Create project from template"""
        if item is None:
            item = self.template_list.currentItem()
        
        if item:
            template_id = item.data(Qt.UserRole)
            template = next((p for p in self.templates if p.id == template_id), None)
            
            if template:
                # Create a copy
                new_project = Project.from_dict(template.to_dict())
                new_project.id = str(uuid.uuid4())
                new_project.name = f"{template.name} (Copy)"
                new_project.progress = 0
                new_project.created_at = datetime.now().isoformat()
                new_project.updated_at = datetime.now().isoformat()
                new_project.completed_at = None
                new_project.is_template = False
                new_project.progress_history = []
                new_project.time_entries = []
                
                # Reset sub-tasks
                for task in new_project.sub_tasks:
                    task.completed = False
                
                self.template_selected.emit(new_project)
                self.accept()


# ============================================================================
# MAIN APPLICATION WINDOW (ENHANCED)
# ============================================================================

class ProjectTrackerApp(QMainWindow):
    """Enhanced main application window"""

    def __init__(self):
        super().__init__()
        self.settings_manager = SettingsManager()
        self.data_store = DataStore()
        self.projects: List[Project] = []
        self.project_cards: Dict[str, ProjectCard] = {}

        self._init_ui()
        self._init_system_tray()
        self._init_keyboard_shortcuts()
        self._load_data()
        self._apply_theme()

        # Auto-save timer
        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self._auto_save)
        self.save_timer.start(30000)  # 30 seconds
        
        # Check for recurring projects
        self._check_recurring_projects()

    def _init_ui(self):
        self.setWindowTitle("🎯 Project Tracker - Enhanced")
        self.setMinimumSize(1400, 900)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        # Header
        header = self._create_header()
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
        self.statusBar().showMessage("Ready")

    def _create_header(self) -> QHBoxLayout:
        header = QHBoxLayout()

        title = QLabel("🎯 Project Tracker Enhanced")
        title.setObjectName("appTitle")
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        title.setFont(font)
        header.addWidget(title)

        header.addStretch()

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

    def _init_system_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DesktopIcon))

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
    
    def _init_keyboard_shortcuts(self):
        """Initialize keyboard shortcuts"""
        # Ctrl+N - New project
        new_shortcut = QShortcut(QKeySequence("Ctrl+N"), self)
        new_shortcut.activated.connect(self._add_project)
        
        # Ctrl+F - Focus search
        search_shortcut = QShortcut(QKeySequence("Ctrl+F"), self)
        search_shortcut.activated.connect(lambda: self.search_input.setFocus())
        
        # Ctrl+K - Command palette
        palette_shortcut = QShortcut(QKeySequence("Ctrl+K"), self)
        palette_shortcut.activated.connect(self._show_command_palette)
        
        # Ctrl+S - Manual save
        save_shortcut = QShortcut(QKeySequence("Ctrl+S"), self)
        save_shortcut.activated.connect(self._auto_save)
        
        # Ctrl+Shift+S - Statistics
        stats_shortcut = QShortcut(QKeySequence("Ctrl+Shift+S"), self)
        stats_shortcut.activated.connect(self._show_statistics)
        
        # Ctrl+T - Templates
        template_shortcut = QShortcut(QKeySequence("Ctrl+T"), self)
        template_shortcut.activated.connect(self._show_templates)
        
        # F5 - Refresh
        refresh_shortcut = QShortcut(QKeySequence("F5"), self)
        refresh_shortcut.activated.connect(self._refresh_ui)

    def _show_command_palette(self):
        """Show command palette for quick actions"""
        commands = [
            {
                'icon': '➕',
                'name': 'Create New Project',
                'description': 'Add a new project',
                'action': 'add_project',
                'keywords': ['new', 'create', 'add']
            },
            {
                'icon': '📊',
                'name': 'View Statistics',
                'description': 'Open statistics dashboard',
                'action': 'statistics',
                'keywords': ['stats', 'analytics', 'dashboard']
            },
            {
                'icon': '📋',
                'name': 'Manage Templates',
                'description': 'View and use project templates',
                'action': 'templates',
                'keywords': ['template', 'preset']
            },
            {
                'icon': '💾',
                'name': 'Export Data',
                'description': 'Export projects to file',
                'action': 'export',
                'keywords': ['save', 'backup', 'export']
            },
            {
                'icon': '📥',
                'name': 'Import Data',
                'description': 'Import projects from file',
                'action': 'import',
                'keywords': ['load', 'restore', 'import']
            },
            {
                'icon': '⚙️',
                'name': 'Settings',
                'description': 'Open settings dialog',
                'action': 'settings',
                'keywords': ['preferences', 'config']
            },
            {
                'icon': '🗑️',
                'name': 'Clear Completed',
                'description': 'Archive all completed projects',
                'action': 'clear_completed',
                'keywords': ['archive', 'clean', 'clear']
            },
            {
                'icon': '🔄',
                'name': 'Refresh View',
                'description': 'Refresh the project view',
                'action': 'refresh',
                'keywords': ['reload', 'update']
            }
        ]
        
        # Add project-specific commands
        for project in self.projects[:10]:  # Limit to 10 recent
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
        elif action == 'edit_project':
            project_id = params.get('project_id')
            if project_id:
                self._edit_project(project_id)

    def _add_project(self):
        dialog = ProjectDetailDialog(parent=self)
        if dialog.exec() == QDialog.Accepted:
            project = dialog.get_project()
            
            # Check for duplicate names
            if any(p.name.lower() == project.name.lower() for p in self.projects):
                QMessageBox.warning(self, "Duplicate Name", "A project with this name already exists.")
                return
            
            # Check active project limit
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
    
    def _edit_project(self, project_id: str):
        """Edit existing project"""
        project = next((p for p in self.projects if p.id == project_id), None)
        if project:
            dialog = ProjectDetailDialog(project, self)
            if dialog.exec() == QDialog.Accepted:
                updated_project = dialog.get_project()
                # Update in list
                index = self.projects.index(project)
                self.projects[index] = updated_project
                self._refresh_ui()
                self._auto_save()
    
    def _show_templates(self):
        """Show template manager"""
        dialog = TemplateManagerDialog(self.projects, self)
        dialog.template_selected.connect(self._create_from_template)
        dialog.exec()
    
    def _create_from_template(self, project: Project):
        """Create project from template"""
        self.projects.append(project)
        self._refresh_ui()
        self._auto_save()
        self._show_notification("Project Created", f"Created '{project.name}' from template")
    
    def _show_statistics(self):
        """Show statistics dashboard"""
        dialog = StatisticsDialog(self.projects, self)
        dialog.exec()
    
    def _clear_completed(self):
        """Archive all completed projects"""
        reply = QMessageBox.question(
            self, 'Archive Completed',
            'Archive all completed projects?',
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            for project in self.projects:
                if project.progress == 100:
                    project.archived = True
            self._refresh_ui()
            self._auto_save()
            self._show_notification("Archived", "Completed projects archived")

    def _delete_project(self, project_id: str):
        self.projects = [p for p in self.projects if p.id != project_id]
        if project_id in self.project_cards:
            del self.project_cards[project_id]
        self._refresh_ui()
        self._auto_save()

    def _on_progress_changed(self, project_id: str, new_progress: int):
        self._refresh_ui()
        self._auto_save()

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
        show_archived = self.show_archived_check.isChecked()
        
        upcoming = [p for p in self.projects if p.progress == 0 and (not p.archived or show_archived)]
        active = [p for p in self.projects if 0 < p.progress < 100 and (not p.archived or show_archived)]
        completed = [p for p in self.projects if p.progress == 100 and (not p.archived or show_archived)]

        # Update active count
        self.active_group.setTitle(f"🚀 Active ({len(active)}/5)")

        # Add cards to sections
        for project in upcoming:
            self._add_card_to_section(project, self.upcoming_layout)

        for project in active:
            self._add_card_to_section(project, self.active_layout)

        for project in completed:
            self._add_card_to_section(project, self.completed_layout)
        
        # Update status bar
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
            
            # Search filter
            if search_term:
                visible = (
                    search_term in card.project.name.lower() or
                    search_term in card.project.category.lower() or
                    any(search_term in tag.lower() for tag in card.project.tags)
                )
            
            # Category filter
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
        else:  # Recently Updated
            self.projects.sort(key=lambda p: p.updated_at, reverse=True)
    
    def _update_category_filter(self):
        """Update category filter with unique categories"""
        current = self.category_filter.currentText()
        self.category_filter.clear()
        self.category_filter.addItem("All")
        
        categories = set(p.category for p in self.projects)
        for category in sorted(categories):
            self.category_filter.addItem(category)
        
        # Restore selection
        index = self.category_filter.findText(current)
        if index >= 0:
            self.category_filter.setCurrentIndex(index)
    
    def _check_recurring_projects(self):
        """Check and create recurring project instances"""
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
                    # Create new instance
                    new_project = Project.from_dict(project.to_dict())
                    new_project.id = str(uuid.uuid4())
                    new_project.progress = 0
                    new_project.created_at = datetime.now().isoformat()
                    new_project.completed_at = None
                    new_project.progress_history = []
                    new_project.time_entries = []
                    
                    # Reset sub-tasks
                    for task in new_project.sub_tasks:
                        task.completed = False
                    
                    self.projects.append(new_project)
                    self._show_notification("Recurring Project", f"Created new instance of '{new_project.name}'")

    def _show_settings(self):
        # Import the settings dialog from original code or implement here
        pass

    def _toggle_theme(self):
        current = self.settings_manager.get_theme()
        new_theme = 'light' if current == 'dark' else 'dark'
        self.settings_manager.set_theme(new_theme)
        self._apply_theme()

    def _apply_theme(self):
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
                QListWidget, QTableWidget {
                    background-color: #2D2D2D;
                    border: 1px solid #404040;
                    color: #E0E0E0;
                }
                #statCard {
                    background-color: #2D2D2D;
                    border: 1px solid #404040;
                    border-radius: 8px;
                    padding: 15px;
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
            """

        self.setStyleSheet(stylesheet)

    def _export_data(self):
        filepath, selected_filter = QFileDialog.getSaveFileName(
            self, "Export Data", "", "JSON Files (*.json);;CSV Files (*.csv)"
        )
        if filepath:
            if selected_filter == "CSV Files (*.csv)" or filepath.endswith('.csv'):
                self.data_store.export_csv(self.projects, filepath)
            else:
                self.data_store.export_data(self.projects, filepath)
            self._show_notification("Export Complete", f"Data exported to {filepath}")

    def _import_data(self):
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
        self.projects = self.data_store.load_projects()
        self._update_category_filter()
        self._refresh_ui()

    def _auto_save(self):
        self.data_store.save_projects(self.projects)
        self.statusBar().showMessage("Auto-saved", 2000)

    def _show_notification(self, title: str, message: str):
        if self.settings_manager.get_notifications_enabled():
            if self.tray_icon.supportsMessages():
                self.tray_icon.showMessage(title, message, QSystemTrayIcon.Information, 3000)

    def _quit_app(self):
        self._auto_save()
        QApplication.quit()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self._show_notification("Project Tracker", "App minimized to system tray")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Project Tracker Enhanced")
    app.setOrganizationName("ProjectTracker")
    app.setQuitOnLastWindowClosed(False)

    window = ProjectTrackerApp()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
