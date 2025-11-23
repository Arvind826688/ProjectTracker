#!/usr/bin/env python3
"""
Project Templates Module for Project Tracker
Provides template creation, management, and quick-start functionality
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QLineEdit, QTextEdit, QComboBox, QGroupBox, QCheckBox,
    QMessageBox, QSpinBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
from pathlib import Path


class ProjectTemplate:
    """Project template data model"""

    def __init__(self, name: str, template_id: str = None):
        self.id = template_id or self._generate_id()
        self.name = name
        self.description = ""
        self.category = "General"
        self.tags = []
        self.initial_progress = 0
        self.estimated_duration_days = 7
        self.default_deadline_offset_days = 7
        self.subtasks = []
        self.created_at = datetime.now().isoformat()
        self.use_count = 0

    def _generate_id(self) -> str:
        """Generate unique template ID"""
        return f"template_{datetime.now().timestamp()}_{hash(datetime.now())}"

    def to_dict(self) -> dict:
        """Serialize to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'tags': self.tags,
            'initial_progress': self.initial_progress,
            'estimated_duration_days': self.estimated_duration_days,
            'default_deadline_offset_days': self.default_deadline_offset_days,
            'subtasks': self.subtasks,
            'created_at': self.created_at,
            'use_count': self.use_count
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ProjectTemplate':
        """Deserialize from dictionary"""
        template = cls(data['name'], data['id'])
        template.description = data.get('description', '')
        template.category = data.get('category', 'General')
        template.tags = data.get('tags', [])
        template.initial_progress = data.get('initial_progress', 0)
        template.estimated_duration_days = data.get('estimated_duration_days', 7)
        template.default_deadline_offset_days = data.get('default_deadline_offset_days', 7)
        template.subtasks = data.get('subtasks', [])
        template.created_at = data.get('created_at', datetime.now().isoformat())
        template.use_count = data.get('use_count', 0)
        return template

    @classmethod
    def from_project(cls, project) -> 'ProjectTemplate':
        """Create template from existing project"""
        template = cls(f"{project.name} Template")
        template.description = project.description
        template.category = project.category
        template.tags = project.tags.copy()
        template.initial_progress = 0
        
        # Calculate duration from project history
        if project.completed_at and project.created_at:
            created = datetime.fromisoformat(project.created_at)
            completed = datetime.fromisoformat(project.completed_at)
            template.estimated_duration_days = (completed - created).days
        
        return template


class TemplateStore:
    """Manages template persistence"""

    def __init__(self):
        self.filepath = Path.home() / ".project_tracker" / "templates.json"
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self._init_default_templates()

    def _init_default_templates(self):
        """Initialize with default templates if none exist"""
        if not self.filepath.exists():
            default_templates = self._create_default_templates()
            self.save_templates(default_templates)

    def _create_default_templates(self) -> List[ProjectTemplate]:
        """Create default template library"""
        templates = []
        
        # Work Sprint Template
        sprint = ProjectTemplate("Work Sprint")
        sprint.description = "2-week development sprint with planned deliverables"
        sprint.category = "Work"
        sprint.tags = ["sprint", "development", "agile"]
        sprint.estimated_duration_days = 14
        sprint.default_deadline_offset_days = 14
        sprint.subtasks = [
            "Sprint planning",
            "Daily standups",
            "Development work",
            "Code review",
            "Testing",
            "Sprint retrospective"
        ]
        templates.append(sprint)
        
        # Study Session Template
        study = ProjectTemplate("Study Session")
        study.description = "Focused study session for learning new topics"
        study.category = "Study"
        study.tags = ["learning", "education"]
        study.estimated_duration_days = 7
        study.default_deadline_offset_days = 7
        study.subtasks = [
            "Review materials",
            "Take notes",
            "Practice exercises",
            "Self-assessment"
        ]
        templates.append(study)
        
        # Content Creation Template
        content = ProjectTemplate("Content Creation")
        content.description = "Create and publish content (blog, video, etc.)"
        content.category = "Creative"
        content.tags = ["content", "creative", "publishing"]
        content.estimated_duration_days = 5
        content.subtasks = [
            "Research topic",
            "Outline content",
            "Create draft",
            "Edit and refine",
            "Publish"
        ]
        templates.append(content)
        
        # Fitness Goal Template
        fitness = ProjectTemplate("Fitness Goal")
        fitness.description = "30-day fitness challenge or workout program"
        fitness.category = "Health"
        fitness.tags = ["fitness", "health", "challenge"]
        fitness.estimated_duration_days = 30
        fitness.default_deadline_offset_days = 30
        fitness.subtasks = [
            "Set baseline measurements",
            "Week 1 workouts",
            "Week 2 workouts",
            "Week 3 workouts",
            "Week 4 workouts",
            "Final assessment"
        ]
        templates.append(fitness)
        
        # Side Project Template
        side_project = ProjectTemplate("Side Project")
        side_project.description = "Personal side project from idea to launch"
        side_project.category = "Personal"
        side_project.tags = ["project", "development", "launch"]
        side_project.estimated_duration_days = 60
        side_project.subtasks = [
            "Ideation and planning",
            "Setup development environment",
            "Build core features",
            "Testing and debugging",
            "Documentation",
            "Launch and promotion"
        ]
        templates.append(side_project)
        
        # Book Reading Template
        reading = ProjectTemplate("Book Reading")
        reading.description = "Read and summarize a book"
        reading.category = "Study"
        reading.tags = ["reading", "learning", "books"]
        reading.estimated_duration_days = 14
        reading.subtasks = [
            "Read Part 1",
            "Read Part 2",
            "Read Part 3",
            "Write summary",
            "Key takeaways"
        ]
        templates.append(reading)
        
        return templates

    def load_templates(self) -> List[ProjectTemplate]:
        """Load templates from disk"""
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [ProjectTemplate.from_dict(t) for t in data.get('templates', [])]
        except Exception as e:
            print(f"Error loading templates: {e}")
            return []

    def save_templates(self, templates: List[ProjectTemplate]):
        """Save templates to disk"""
        data = {
            'templates': [t.to_dict() for t in templates],
            'last_saved': datetime.now().isoformat()
        }
        
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving templates: {e}")

    def export_template(self, template: ProjectTemplate, export_path: str):
        """Export single template to file"""
        data = template.to_dict()
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def import_template(self, import_path: str) -> Optional[ProjectTemplate]:
        """Import template from file"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return ProjectTemplate.from_dict(data)
        except Exception as e:
            print(f"Error importing template: {e}")
            return None


class TemplateManagerDialog(QDialog):
    """Dialog for managing project templates"""

    template_selected = Signal(ProjectTemplate)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.store = TemplateStore()
        self.templates = self.store.load_templates()
        self.setWindowTitle("Project Templates")
        self.setModal(True)
        self.setMinimumSize(800, 600)
        self._init_ui()

    def _init_ui(self):
        """Initialize dialog UI"""
        layout = QHBoxLayout(self)

        # Left: Template list
        left_panel = QVBoxLayout()
        
        list_label = QLabel("📑 Available Templates")
        list_label.setStyleSheet("font-size: 14px; font-weight: bold; margin-bottom: 10px;")
        left_panel.addWidget(list_label)
        
        self.template_list = QListWidget()
        self.template_list.itemClicked.connect(self._on_template_selected)
        self._refresh_template_list()
        left_panel.addWidget(self.template_list)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        new_btn = QPushButton("➕ New Template")
        new_btn.clicked.connect(self._create_new_template)
        btn_layout.addWidget(new_btn)
        
        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.clicked.connect(self._delete_template)
        btn_layout.addWidget(delete_btn)
        
        left_panel.addLayout(btn_layout)
        
        layout.addLayout(left_panel, 1)

        # Right: Template details
        right_panel = QVBoxLayout()
        
        details_label = QLabel("🔍 Template Details")
        details_label.setStyleSheet("font-size: 14px; font-weight: bold; margin-bottom: 10px;")
        right_panel.addWidget(details_label)
        
        # Details container
        self.details_widget = QWidget()
        self.details_layout = QVBoxLayout(self.details_widget)
        
        details_scroll = QScrollArea()
        details_scroll.setWidgetResizable(True)
        details_scroll.setWidget(self.details_widget)
        right_panel.addWidget(details_scroll)
        
        # Use template button
        use_btn = QPushButton("🚀 Use This Template")
        use_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 10px;
                font-size: 13px;
            }
        """)
        use_btn.clicked.connect(self._use_template)
        right_panel.addWidget(use_btn)
        
        layout.addLayout(right_panel, 2)

    def _refresh_template_list(self):
        """Refresh template list display"""
        self.template_list.clear()
        
        # Group by category
        categories = {}
        for template in self.templates:
            if template.category not in categories:
                categories[template.category] = []
            categories[template.category].append(template)
        
        for category, templates in sorted(categories.items()):
            # Add category header
            header_item = QListWidgetItem(f"\n{category}")
            header_font = QFont()
            header_font.setBold(True)
            header_item.setFont(header_font)
            header_item.setFlags(Qt.NoItemFlags)
            self.template_list.addItem(header_item)
            
            # Add templates
            for template in sorted(templates, key=lambda t: t.name):
                item_text = f"  {template.name}"
                if template.use_count > 0:
                    item_text += f" (used {template.use_count}x)"
                item = QListWidgetItem(item_text)
                item.setData(Qt.UserRole, template)
                self.template_list.addItem(item)

    def _on_template_selected(self, item):
        """Handle template selection"""
        template = item.data(Qt.UserRole)
        if template:
            self._show_template_details(template)

    def _show_template_details(self, template: ProjectTemplate):
        """Display template details"""
        # Clear existing details
        while self.details_layout.count():
            child = self.details_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Name
        name_label = QLabel(f"<h2>{template.name}</h2>")
        self.details_layout.addWidget(name_label)
        
        # Description
        if template.description:
            desc_group = QGroupBox("Description")
            desc_layout = QVBoxLayout()
            desc_label = QLabel(template.description)
            desc_label.setWordWrap(True)
            desc_layout.addWidget(desc_label)
            desc_group.setLayout(desc_layout)
            self.details_layout.addWidget(desc_group)
        
        # Metadata
        meta_group = QGroupBox("Metadata")
        meta_layout = QVBoxLayout()
        meta_layout.addWidget(QLabel(f"📁 Category: {template.category}"))
        if template.tags:
            meta_layout.addWidget(QLabel(f"🏷️ Tags: {', '.join(template.tags)}"))
        meta_layout.addWidget(QLabel(f"⏱️ Estimated Duration: {template.estimated_duration_days} days"))
        meta_layout.addWidget(QLabel(f"📅 Default Deadline: +{template.default_deadline_offset_days} days"))
        meta_group.setLayout(meta_layout)
        self.details_layout.addWidget(meta_group)
        
        # Subtasks
        if template.subtasks:
            subtasks_group = QGroupBox("Subtasks")
            subtasks_layout = QVBoxLayout()
            for i, subtask in enumerate(template.subtasks, 1):
                subtasks_layout.addWidget(QLabel(f"{i}. {subtask}"))
            subtasks_group.setLayout(subtasks_layout)
            self.details_layout.addWidget(subtasks_group)
        
        self.details_layout.addStretch()

    def _create_new_template(self):
        """Create a new template"""
        # Simple dialog for now
        name, ok = QLineEdit.getText(self, "New Template", "Template Name:")
        if ok and name:
            template = ProjectTemplate(name)
            self.templates.append(template)
            self.store.save_templates(self.templates)
            self._refresh_template_list()

    def _delete_template(self):
        """Delete selected template"""
        current_item = self.template_list.currentItem()
        if current_item:
            template = current_item.data(Qt.UserRole)
            if template:
                reply = QMessageBox.question(
                    self, 'Confirm Delete',
                    f'Delete template "{template.name}"?',
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply == QMessageBox.Yes:
                    self.templates.remove(template)
                    self.store.save_templates(self.templates)
                    self._refresh_template_list()

    def _use_template(self):
        """Use selected template to create project"""
        current_item = self.template_list.currentItem()
        if current_item:
            template = current_item.data(Qt.UserRole)
            if template:
                template.use_count += 1
                self.store.save_templates(self.templates)
                self.template_selected.emit(template)
                self.accept()
