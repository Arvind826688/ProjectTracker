"""Data Manager - Handles all data persistence"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from PyQt6.QtCore import QTimer, QObject, pyqtSignal

from utils.constants import (
    DATA_DIR, BACKUP_DIR, PROJECTS_FILE, SETTINGS_FILE,
    SAVE_DEBOUNCE_DELAY, MAX_PROGRESS
)
from utils.helpers import generate_id, get_status_from_progress


class DataManager(QObject):
    """Manages project data persistence and operations"""
    
    data_changed = pyqtSignal()  # Emitted when data changes
    
    def __init__(self):
        super().__init__()
        self.projects: List[Dict[str, Any]] = []
        self.data_dir = Path(DATA_DIR)
        self.backup_dir = Path(BACKUP_DIR)
        self.projects_file = self.data_dir / PROJECTS_FILE
        
        # Create directories
        self.data_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)
        
        # Setup auto-save timer
        self.save_timer = QTimer()
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self._save_immediate)
        
        # Load projects
        self.load_projects()
    
    def load_projects(self) -> List[Dict[str, Any]]:
        """Load projects from file"""
        try:
            if self.projects_file.exists():
                with open(self.projects_file, 'r', encoding='utf-8') as f:
                    self.projects = json.load(f)
            else:
                self.projects = []
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading projects: {e}")
            self.projects = []
        
        return self.projects
    
    def save_projects(self):
        """Save projects with debounce"""
        self.save_timer.start(SAVE_DEBOUNCE_DELAY)
    
    def _save_immediate(self):
        """Save projects immediately"""
        try:
            with open(self.projects_file, 'w', encoding='utf-8') as f:
                json.dump(self.projects, f, indent=2, ensure_ascii=False)
            print("Projects saved successfully")
        except IOError as e:
            print(f"Error saving projects: {e}")
    
    def add_project(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add new project"""
        new_project = {
            'id': generate_id(),
            'name': project_data.get('name', 'Untitled'),
            'description': project_data.get('description', ''),
            'progress': 0,
            'deadline': project_data.get('deadline'),
            'category': project_data.get('category', ''),
            'createdDate': datetime.now().isoformat(),
            'completedDate': None,
            'sortOrder': len(self.projects)
        }
        
        self.projects.append(new_project)
        self.save_projects()
        self.data_changed.emit()
        return new_project
    
    def update_project(self, project_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update existing project"""
        project = self.get_project(project_id)
        if not project:
            return None
        
        old_progress = project.get('progress', 0)
        project.update(updates)
        
        # Update completion date
        new_progress = project.get('progress', 0)
        if old_progress < MAX_PROGRESS and new_progress == MAX_PROGRESS:
            project['completedDate'] = datetime.now().isoformat()
        elif old_progress == MAX_PROGRESS and new_progress < MAX_PROGRESS:
            project['completedDate'] = None
        
        self.save_projects()
        self.data_changed.emit()
        return project
    
    def delete_project(self, project_id: str) -> bool:
        """Delete project"""
        self.projects = [p for p in self.projects if p['id'] != project_id]
        self.save_projects()
        self.data_changed.emit()
        return True
    
    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get project by ID"""
        for project in self.projects:
            if project['id'] == project_id:
                return project
        return None
    
    def get_projects_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get projects filtered by status"""
        return [
            p for p in self.projects
            if get_status_from_progress(p.get('progress', 0)).value == status
        ]
    
    def get_active_count(self) -> int:
        """Get count of active projects"""
        return len(self.get_projects_by_status('active'))
    
    def export_to_csv(self) -> str:
        """Export projects to CSV format"""
        headers = ['ID', 'Name', 'Progress', 'Description', 'Category', 'Deadline', 'Created', 'Completed']
        rows = []
        
        for p in self.projects:
            row = [
                p.get('id', ''),
                p.get('name', ''),
                str(p.get('progress', 0)),
                p.get('description', ''),
                p.get('category', ''),
                p.get('deadline', ''),
                p.get('createdDate', ''),
                p.get('completedDate', '')
            ]
            rows.append(','.join(f'"{cell}"' for cell in row))
        
        return '\n'.join([','.join(headers)] + rows)
    
    def backup_data(self) -> str:
        """Create backup of current data"""
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        backup_file = self.backup_dir / f'backup_{timestamp}.json'
        
        try:
            backup_data = {
                'timestamp': datetime.now().isoformat(),
                'projects': self.projects
            }
            
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            return str(backup_file)
        except IOError as e:
            print(f"Backup failed: {e}")
            return ''
