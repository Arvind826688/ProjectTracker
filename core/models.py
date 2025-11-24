#!/usr/bin/env python3
"""
Core Data Models - Production Ready
Implements all project metadata, validation, and relationships
"""

import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field, asdict
from enum import Enum
import json


class ProjectStatus(Enum):
    """Project status enumeration"""
    UPCOMING = "upcoming"
    ACTIVE = "active"
    COMPLETED = "completed"
    PAUSED = "paused"
    ARCHIVED = "archived"


class RecurringPattern(Enum):
    """Recurring project patterns"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    NONE = None


@dataclass
class Tag:
    """Project tag for categorization"""
    name: str
    color: str = "#808080"
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Tag':
        return cls(**data)


@dataclass
class SubTask:
    """Sub-task within a project"""
    name: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    completed: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
    description: str = ""
    priority: int = 0  # 0=normal, 1=high, 2=critical
    
    def toggle_completion(self):
        """Toggle completion status"""
        self.completed = not self.completed
        if self.completed:
            self.completed_at = datetime.now().isoformat()
        else:
            self.completed_at = None
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'SubTask':
        return cls(**data)


@dataclass
class TimeEntry:
    """Time tracking entry"""
    duration_minutes: int
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    start_time: str = field(default_factory=lambda: datetime.now().isoformat())
    note: str = ""
    category: str = "Work"  # Work, Break, Meeting, etc.
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'TimeEntry':
        return cls(**data)


@dataclass
class ProgressHistoryEntry:
    """Progress change history"""
    timestamp: str
    old_value: int
    new_value: int
    note: str = ""
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ProgressHistoryEntry':
        return cls(**data)


@dataclass
class Note:
    """Timestamped project note"""
    content: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    author: str = "User"
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Note':
        return cls(**data)


class Project:
    """Enhanced project data model with full features"""
    
    # Class-level validation constants
    MAX_NAME_LENGTH = 200
    MAX_DESCRIPTION_LENGTH = 5000
    MAX_ACTIVE_PROJECTS = 5
    
    def __init__(self, name: str, project_id: Optional[str] = None):
        # Validation
        if not name or not name.strip():
            raise ValueError("Project name cannot be empty")
        if len(name) > self.MAX_NAME_LENGTH:
            raise ValueError(f"Project name too long (max {self.MAX_NAME_LENGTH})")
        
        # Core identification
        self.id = project_id or str(uuid.uuid4())
        self.name = name.strip()
        
        # Progress tracking
        self.progress = 0
        self.progress_history: List[ProgressHistoryEntry] = []
        
        # Metadata
        self.description = ""
        self.category = "General"
        self.tags: List[Tag] = []
        
        # Timestamps
        self.created_at = datetime.now().isoformat()
        self.completed_at: Optional[str] = None
        self.updated_at = datetime.now().isoformat()
        self.deadline: Optional[str] = None
        
        # Status
        self.paused = False
        self.archived = False
        self.order_index = 0
        
        # Sub-components
        self.sub_tasks: List[SubTask] = []
        self.time_entries: List[TimeEntry] = []
        self.notes: List[Note] = []
        self.dependencies: List[str] = []  # Project IDs
        
        # Recurring
        self.recurring_pattern: Optional[str] = None
        self.recurring_interval = 1
        
        # Template
        self.is_template = False
        self.template_category = ""
    
    def validate_name(self, name: str) -> bool:
        """Validate project name"""
        return bool(name and name.strip() and len(name) <= self.MAX_NAME_LENGTH)
    
    def update_progress(self, new_progress: int, note: str = ""):
        """Update progress with history tracking and validation"""
        # Clamp progress
        new_progress = max(0, min(100, new_progress))
        
        old_progress = self.progress
        if old_progress == new_progress:
            return
        
        # Create history entry
        entry = ProgressHistoryEntry(
            timestamp=datetime.now().isoformat(),
            old_value=old_progress,
            new_value=new_progress,
            note=note
        )
        self.progress_history.append(entry)
        
        # Update progress
        self.progress = new_progress
        self.updated_at = datetime.now().isoformat()
        
        # Mark completed
        if new_progress == 100 and old_progress < 100:
            self.completed_at = datetime.now().isoformat()
        elif new_progress < 100 and old_progress == 100:
            self.completed_at = None
    
    def calculate_progress_from_subtasks(self) -> int:
        """Auto-calculate progress from sub-tasks"""
        if not self.sub_tasks:
            return self.progress
        
        completed_count = sum(1 for task in self.sub_tasks if task.completed)
        calculated_progress = int((completed_count / len(self.sub_tasks)) * 100)
        self.update_progress(calculated_progress, "Auto-calculated from sub-tasks")
        return calculated_progress
    
    def get_total_time_minutes(self) -> int:
        """Get total tracked time in minutes"""
        return sum(entry.duration_minutes for entry in self.time_entries)
    
    def get_total_time_hours(self) -> float:
        """Get total tracked time in hours"""
        return self.get_total_time_minutes() / 60.0
    
    def add_subtask(self, name: str, priority: int = 0) -> SubTask:
        """Add a sub-task"""
        if not name or not name.strip():
            raise ValueError("Sub-task name cannot be empty")
        
        task = SubTask(name=name.strip(), priority=priority)
        self.sub_tasks.append(task)
        self.updated_at = datetime.now().isoformat()
        return task
    
    def remove_subtask(self, task_id: str) -> bool:
        """Remove a sub-task"""
        original_len = len(self.sub_tasks)
        self.sub_tasks = [t for t in self.sub_tasks if t.id != task_id]
        if len(self.sub_tasks) < original_len:
            self.updated_at = datetime.now().isoformat()
            return True
        return False
    
    def add_time_entry(self, duration_minutes: int, note: str = "", category: str = "Work") -> TimeEntry:
        """Add a time tracking entry"""
        if duration_minutes <= 0:
            raise ValueError("Duration must be positive")
        
        entry = TimeEntry(duration_minutes=duration_minutes, note=note, category=category)
        self.time_entries.append(entry)
        self.updated_at = datetime.now().isoformat()
        return entry
    
    def add_note(self, content: str, author: str = "User") -> Note:
        """Add a note"""
        if not content or not content.strip():
            raise ValueError("Note content cannot be empty")
        
        note = Note(content=content.strip(), author=author)
        self.notes.append(note)
        self.updated_at = datetime.now().isoformat()
        return note
    
    def add_tag(self, name: str, color: str = "#808080") -> Tag:
        """Add a tag"""
        if not name or not name.strip():
            raise ValueError("Tag name cannot be empty")
        
        # Check for duplicate
        if any(tag.name.lower() == name.lower() for tag in self.tags):
            raise ValueError(f"Tag '{name}' already exists")
        
        tag = Tag(name=name.strip(), color=color)
        self.tags.append(tag)
        self.updated_at = datetime.now().isoformat()
        return tag
    
    def remove_tag(self, tag_id: str) -> bool:
        """Remove a tag"""
        original_len = len(self.tags)
        self.tags = [t for t in self.tags if t.id != tag_id]
        if len(self.tags) < original_len:
            self.updated_at = datetime.now().isoformat()
            return True
        return False
    
    def get_status(self) -> ProjectStatus:
        """Get current project status"""
        if self.archived:
            return ProjectStatus.ARCHIVED
        if self.paused:
            return ProjectStatus.PAUSED
        if self.progress == 100:
            return ProjectStatus.COMPLETED
        if self.progress > 0:
            return ProjectStatus.ACTIVE
        return ProjectStatus.UPCOMING
    
    def is_overdue(self) -> bool:
        """Check if project is overdue"""
        if not self.deadline or self.progress == 100:
            return False
        
        deadline_date = datetime.fromisoformat(self.deadline)
        return datetime.now() > deadline_date
    
    def days_until_deadline(self) -> Optional[int]:
        """Get days until deadline (negative if overdue)"""
        if not self.deadline:
            return None
        
        deadline_date = datetime.fromisoformat(self.deadline)
        delta = deadline_date - datetime.now()
        return delta.days
    
    def predict_completion_date(self) -> Optional[str]:
        """Predict completion date based on progress velocity"""
        if self.progress >= 100 or len(self.progress_history) < 2:
            return None
        
        # Use recent history (last 10 entries)
        recent_history = self.progress_history[-10:]
        if len(recent_history) < 2:
            return None
        
        first_entry = recent_history[0]
        last_entry = recent_history[-1]
        
        time_diff = datetime.fromisoformat(last_entry.timestamp) - datetime.fromisoformat(first_entry.timestamp)
        days_elapsed = max(time_diff.total_seconds() / 86400, 0.01)
        
        progress_gained = last_entry.new_value - first_entry.old_value
        if progress_gained <= 0:
            return None
        
        progress_rate = progress_gained / days_elapsed
        remaining_progress = 100 - self.progress
        days_to_complete = remaining_progress / progress_rate
        
        from datetime import timedelta
        completion_date = datetime.now() + timedelta(days=days_to_complete)
        return completion_date.isoformat()
    
    def clone(self, new_name: Optional[str] = None) -> 'Project':
        """Clone project for templates or duplication"""
        clone = Project.from_dict(self.to_dict())
        clone.id = str(uuid.uuid4())
        clone.name = new_name or f"{self.name} (Copy)"
        clone.progress = 0
        clone.created_at = datetime.now().isoformat()
        clone.updated_at = datetime.now().isoformat()
        clone.completed_at = None
        clone.progress_history = []
        clone.time_entries = []
        clone.is_template = False
        
        # Reset sub-tasks
        for task in clone.sub_tasks:
            task.completed = False
            task.completed_at = None
        
        return clone
    
    def to_dict(self) -> dict:
        """Serialize to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'progress': self.progress,
            'description': self.description,
            'category': self.category,
            'tags': [tag.to_dict() for tag in self.tags],
            'created_at': self.created_at,
            'completed_at': self.completed_at,
            'updated_at': self.updated_at,
            'deadline': self.deadline,
            'paused': self.paused,
            'archived': self.archived,
            'order_index': self.order_index,
            'progress_history': [entry.to_dict() for entry in self.progress_history],
            'sub_tasks': [task.to_dict() for task in self.sub_tasks],
            'time_entries': [entry.to_dict() for entry in self.time_entries],
            'notes': [note.to_dict() for note in self.notes],
            'dependencies': self.dependencies,
            'recurring_pattern': self.recurring_pattern,
            'recurring_interval': self.recurring_interval,
            'is_template': self.is_template,
            'template_category': self.template_category
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Project':
        """Deserialize from dictionary"""
        proj = cls(data['name'], data['id'])
        proj.progress = data.get('progress', 0)
        proj.description = data.get('description', '')
        proj.category = data.get('category', 'General')
        proj.tags = [Tag.from_dict(tag) for tag in data.get('tags', [])]
        proj.created_at = data.get('created_at', datetime.now().isoformat())
        proj.completed_at = data.get('completed_at')
        proj.updated_at = data.get('updated_at', datetime.now().isoformat())
        proj.deadline = data.get('deadline')
        proj.paused = data.get('paused', False)
        proj.archived = data.get('archived', False)
        proj.order_index = data.get('order_index', 0)
        proj.progress_history = [ProgressHistoryEntry.from_dict(e) for e in data.get('progress_history', [])]
        proj.sub_tasks = [SubTask.from_dict(task) for task in data.get('sub_tasks', [])]
        proj.time_entries = [TimeEntry.from_dict(entry) for entry in data.get('time_entries', [])]
        proj.notes = [Note.from_dict(note) for note in data.get('notes', [])]
        proj.dependencies = data.get('dependencies', [])
        proj.recurring_pattern = data.get('recurring_pattern')
        proj.recurring_interval = data.get('recurring_interval', 1)
        proj.is_template = data.get('is_template', False)
        proj.template_category = data.get('template_category', '')
        
        return proj
    
    def __repr__(self) -> str:
        return f"Project(id={self.id}, name={self.name}, progress={self.progress}%)"
