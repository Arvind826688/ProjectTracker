"""Project Manager - Business logic for project operations"""

from typing import Dict, Any, List, Optional
from PyQt6.QtCore import QObject, pyqtSignal

from utils.constants import (
    MAX_ACTIVE_PROJECTS, MIN_PROGRESS, MAX_PROGRESS, Status
)
from utils.helpers import sort_projects, clamp
from .data_manager import DataManager


class ProjectUpdateResult:
    """Result of project update operation"""
    def __init__(self, project: Dict[str, Any], completed: bool = False, reactivated: bool = False):
        self.project = project
        self.completed = completed
        self.reactivated = reactivated


class ProjectManager(QObject):
    """Manages project operations and business logic"""
    
    project_completed = pyqtSignal(dict)  # Emitted when project is completed
    active_limit_reached = pyqtSignal()   # Emitted when active limit is reached
    
    def __init__(self, data_manager: DataManager):
        super().__init__()
        self.data_manager = data_manager
    
    def create_project(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create new project"""
        if not project_data.get('name', '').strip():
            raise ValueError('Project name is required')
        
        return self.data_manager.add_project(project_data)
    
    def update_project(self, project_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update existing project"""
        project = self.data_manager.update_project(project_id, updates)
        if not project:
            raise ValueError('Project not found')
        return project
    
    def delete_project(self, project_id: str) -> bool:
        """Delete project"""
        return self.data_manager.delete_project(project_id)
    
    def update_progress(self, project_id: str, delta: int) -> ProjectUpdateResult:
        """Update project progress"""
        project = self.data_manager.get_project(project_id)
        if not project:
            raise ValueError('Project not found')
        
        old_progress = project.get('progress', 0)
        new_progress = clamp(old_progress + delta, MIN_PROGRESS, MAX_PROGRESS)
        
        # Check active limit
        if old_progress == 0 and new_progress > 0:
            if self.data_manager.get_active_count() >= MAX_ACTIVE_PROJECTS:
                self.active_limit_reached.emit()
                raise ValueError('ACTIVE_LIMIT_REACHED')
        
        # Update progress
        updated = self.data_manager.update_project(project_id, {'progress': new_progress})
        
        # Check if completed
        completed = old_progress < MAX_PROGRESS and new_progress == MAX_PROGRESS
        reactivated = old_progress == MAX_PROGRESS and new_progress < MAX_PROGRESS
        
        if completed:
            self.project_completed.emit(updated)
        
        return ProjectUpdateResult(updated, completed, reactivated)
    
    def get_all_projects(self, sort_order: str = 'manual') -> List[Dict[str, Any]]:
        """Get all projects sorted"""
        return sort_projects(self.data_manager.projects, sort_order)
    
    def get_projects_by_status(self, status: Status, sort_order: str = 'manual') -> List[Dict[str, Any]]:
        """Get projects filtered by status"""
        projects = self.data_manager.get_projects_by_status(status.value)
        return sort_projects(projects, sort_order)
    
    def search_projects(self, query: str) -> List[Dict[str, Any]]:
        """Search projects by name, description, or category"""
        if not query.strip():
            return self.get_all_projects()
        
        query_lower = query.lower()
        return [
            p for p in self.data_manager.projects
            if query_lower in p.get('name', '').lower()
            or query_lower in p.get('description', '').lower()
            or query_lower in p.get('category', '').lower()
        ]
    
    def get_statistics(self) -> Dict[str, int]:
        """Get project statistics"""
        from utils.helpers import is_overdue
        
        projects = self.data_manager.projects
        return {
            'total': len(projects),
            'upcoming': len(self.data_manager.get_projects_by_status('upcoming')),
            'active': len(self.data_manager.get_projects_by_status('active')),
            'completed': len(self.data_manager.get_projects_by_status('completed')),
            'overdue': len([
                p for p in projects
                if p.get('deadline') and p.get('progress', 0) < MAX_PROGRESS
                and is_overdue(p['deadline'])
            ])
        }
