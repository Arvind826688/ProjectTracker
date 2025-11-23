"""Application Constants"""

from enum import Enum


class Status(Enum):
    """Project status enumeration"""
    UPCOMING = 'upcoming'
    ACTIVE = 'active'
    COMPLETED = 'completed'


class Theme(Enum):
    """Theme enumeration"""
    LIGHT = 'light'
    DARK = 'dark'


class SortOrder(Enum):
    """Sort order enumeration"""
    MANUAL = 'manual'
    NAME = 'name'
    PROGRESS = 'progress'
    DEADLINE = 'deadline'
    CREATED = 'created'


# Application constants
MAX_ACTIVE_PROJECTS = 5
DEFAULT_PROGRESS_STEP = 5
MIN_PROGRESS = 0
MAX_PROGRESS = 100

# UI constants
NOTIFICATION_DURATION = 3000  # milliseconds
SAVE_DEBOUNCE_DELAY = 500  # milliseconds

# File paths
DATA_DIR = 'data'
BACKUP_DIR = 'backups'
PROJECTS_FILE = 'projects.json'
SETTINGS_FILE = 'settings.json'

# Colors (Dark theme)
COLORS_DARK = {
    'bg_primary': '#121212',
    'bg_secondary': '#1E1E1E',
    'bg_tertiary': '#2A2A2A',
    'bg_elevated': '#333333',
    'text_primary': '#E8E8E8',
    'text_secondary': '#B0B0B0',
    'text_tertiary': '#808080',
    'accent_primary': '#6366F1',
    'accent_secondary': '#8B5CF6',
    'accent_success': '#10B981',
    'accent_warning': '#F59E0B',
    'accent_danger': '#EF4444',
    'glass_bg': 'rgba(30, 30, 30, 0.7)',
    'glass_border': 'rgba(255, 255, 255, 0.1)',
}

# Colors (Light theme)
COLORS_LIGHT = {
    'bg_primary': '#F5F5F5',
    'bg_secondary': '#FFFFFF',
    'bg_tertiary': '#E8E8E8',
    'bg_elevated': '#FAFAFA',
    'text_primary': '#1A1A1A',
    'text_secondary': '#4A4A4A',
    'text_tertiary': '#767676',
    'accent_primary': '#6366F1',
    'accent_secondary': '#8B5CF6',
    'accent_success': '#10B981',
    'accent_warning': '#F59E0B',
    'accent_danger': '#EF4444',
    'glass_bg': 'rgba(255, 255, 255, 0.7)',
    'glass_border': 'rgba(0, 0, 0, 0.1)',
}
