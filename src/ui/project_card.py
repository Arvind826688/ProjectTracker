"""Project Card Widget"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QProgressBar
)
from PyQt6.QtCore import Qt, pyqtSignal

from core.project_manager import ProjectManager
from core.settings_manager import SettingsManager
from utils.helpers import format_date, is_overdue


class ProjectCard(QWidget):
    """Widget displaying a single project"""
    
    edit_requested = pyqtSignal(str)  # Emits project_id
    delete_requested = pyqtSignal(str)  # Emits project_id
    
    def __init__(self, project: dict, project_manager: ProjectManager, settings_manager: SettingsManager):
        super().__init__()
        self.project = project
        self.project_manager = project_manager
        self.settings_manager = settings_manager
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setObjectName("projectCard")
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        
        # Header: Name and actions
        header_layout = QHBoxLayout()
        
        # Project info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        name_label = QLabel(self.project.get('name', 'Untitled'))
        name_label.setObjectName("projectName")
        info_layout.addWidget(name_label)
        
        if self.project.get('category'):
            category_label = QLabel(self.project['category'])
            category_label.setObjectName("projectCategory")
            info_layout.addWidget(category_label)
        
        header_layout.addLayout(info_layout, stretch=1)
        
        # Delete button
        delete_btn = QPushButton("×")
        delete_btn.setObjectName("deleteButton")
        delete_btn.setFixedSize(32, 32)
        delete_btn.clicked.connect(lambda: self.delete_requested.emit(self.project['id']))
        header_layout.addWidget(delete_btn, alignment=Qt.AlignmentFlag.AlignTop)
        
        layout.addLayout(header_layout)
        
        # Progress section
        progress_layout = QVBoxLayout()
        progress_layout.setSpacing(8)
        
        # Progress value
        progress_value = QLabel(f"{self.project.get('progress', 0)}%")
        progress_value.setObjectName("progressValue")
        progress_layout.addWidget(progress_value)
        
        # Progress bar
        progress_bar = QProgressBar()
        progress_bar.setObjectName("progressBar")
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(100)
        progress_bar.setValue(self.project.get('progress', 0))
        progress_bar.setTextVisible(False)
        progress_bar.setFixedHeight(8)
        progress_layout.addWidget(progress_bar)
        
        # Progress controls
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(8)
        
        step = self.settings_manager.get_setting('progressStep', 5)
        progress = self.project.get('progress', 0)
        
        decrement_btn = QPushButton(f"− {step}%")
        decrement_btn.setObjectName("progressButton")
        decrement_btn.setEnabled(progress > 0)
        decrement_btn.clicked.connect(lambda: self.update_progress(-step))
        controls_layout.addWidget(decrement_btn)
        
        increment_btn = QPushButton(f"+ {step}%")
        increment_btn.setObjectName("progressButton")
        increment_btn.setEnabled(progress < 100)
        increment_btn.clicked.connect(lambda: self.update_progress(step))
        controls_layout.addWidget(increment_btn)
        
        progress_layout.addLayout(controls_layout)
        layout.addLayout(progress_layout)
        
        # Details
        if self.project.get('description') or self.project.get('deadline'):
            details_layout = QVBoxLayout()
            details_layout.setSpacing(8)
            
            if self.project.get('description'):
                desc_label = QLabel(self.project['description'])
                desc_label.setObjectName("projectDescription")
                desc_label.setWordWrap(True)
                details_layout.addWidget(desc_label)
            
            if self.project.get('deadline'):
                deadline_text = format_date(self.project['deadline'])
                if is_overdue(self.project['deadline']) and progress < 100:
                    deadline_text = f"⚠️ {deadline_text} (Overdue)"
                
                deadline_label = QLabel(deadline_text)
                deadline_label.setObjectName("projectDeadline")
                details_layout.addWidget(deadline_label)
            
            layout.addLayout(details_layout)
    
    def update_progress(self, delta: int):
        """Update project progress"""
        try:
            self.project_manager.update_progress(self.project['id'], delta)
        except ValueError as e:
            # Progress update failed (limit reached, etc.)
            pass
