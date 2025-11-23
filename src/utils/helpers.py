"""Helper Utility Functions"""

import uuid
import hashlib
from datetime import datetime, date
from typing import Optional, List, Dict, Any

from .constants import Status, MIN_PROGRESS, MAX_PROGRESS


def generate_id() -> str:
    """Generate unique project ID"""
    return f"project_{int(datetime.now().timestamp())}_{uuid.uuid4().hex[:8]}"


def format_date(date_str: Optional[str]) -> str:
    """Format date string to readable format"""
    if not date_str:
        return ''
    
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%b %d, %Y')
    except (ValueError, AttributeError):
        return date_str


def is_overdue(deadline: Optional[str]) -> bool:
    """Check if deadline is overdue"""
    if not deadline:
        return False
    
    try:
        deadline_date = datetime.fromisoformat(deadline.replace('Z', '+00:00')).date()
        return deadline_date < date.today()
    except (ValueError, AttributeError):
        return False


def days_until_deadline(deadline: Optional[str]) -> Optional[int]:
    """Calculate days until deadline"""
    if not deadline:
        return None
    
    try:
        deadline_date = datetime.fromisoformat(deadline.replace('Z', '+00:00')).date()
        delta = deadline_date - date.today()
        return delta.days
    except (ValueError, AttributeError):
        return None


def get_status_from_progress(progress: int) -> Status:
    """Get project status from progress value"""
    if progress == MIN_PROGRESS:
        return Status.UPCOMING
    elif progress == MAX_PROGRESS:
        return Status.COMPLETED
    else:
        return Status.ACTIVE


def sort_projects(projects: List[Dict[str, Any]], sort_order: str) -> List[Dict[str, Any]]:
    """Sort projects based on sort order"""
    sorted_projects = projects.copy()
    
    if sort_order == 'name':
        sorted_projects.sort(key=lambda p: p.get('name', '').lower())
    elif sort_order == 'progress':
        sorted_projects.sort(key=lambda p: p.get('progress', 0), reverse=True)
    elif sort_order == 'deadline':
        def deadline_key(p):
            dl = p.get('deadline')
            if not dl:
                return datetime.max
            try:
                return datetime.fromisoformat(dl.replace('Z', '+00:00'))
            except:
                return datetime.max
        sorted_projects.sort(key=deadline_key)
    elif sort_order == 'created':
        def created_key(p):
            cd = p.get('createdDate')
            if not cd:
                return datetime.min
            try:
                return datetime.fromisoformat(cd.replace('Z', '+00:00'))
            except:
                return datetime.min
        sorted_projects.sort(key=created_key, reverse=True)
    else:  # manual
        sorted_projects.sort(key=lambda p: p.get('sortOrder', 0))
    
    return sorted_projects


def clamp(value: int, min_val: int, max_val: int) -> int:
    """Clamp value between min and max"""
    return max(min_val, min(max_val, value))


def hash_string(text: str) -> str:
    """Generate SHA256 hash of string"""
    return hashlib.sha256(text.encode()).hexdigest()


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to max length with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + '...'
