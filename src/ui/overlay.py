"""Overlay Window"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt

from core.settings_manager import SettingsManager


class OverlayWindow(QWidget):
    """Transparent overlay window showing active projects"""
    
    def __init__(self, settings_manager: SettingsManager):
        super().__init__()
        self.settings_manager = settings_manager
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        # Window flags for overlay
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Size and position
        self.setFixedSize(300, 250)
        self.position_window()
        
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Header
        header_layout = QVBoxLayout()
        title = QLabel("Active Projects")
        title.setObjectName("overlayTitle")
        header_layout.addWidget(title)
        
        self.count_label = QLabel("0/5")
        self.count_label.setObjectName("overlayCount")
        header_layout.addWidget(self.count_label)
        
        layout.addLayout(header_layout)
        
        # Projects container
        self.projects_label = QLabel("No active projects")
        self.projects_label.setObjectName("overlayProjects")
        self.projects_label.setWordWrap(True)
        layout.addWidget(self.projects_label)
        layout.addStretch()
    
    def position_window(self):
        """Position window based on settings"""
        from PyQt6.QtWidgets import QApplication
        
        screen = QApplication.primaryScreen().geometry()
        position = self.settings_manager.get_setting('overlayPosition', 'top-right')
        
        margin = 20
        if position == 'top-right':
            x = screen.width() - self.width() - margin
            y = margin
        elif position == 'top-left':
            x = margin
            y = margin
        elif position == 'bottom-right':
            x = screen.width() - self.width() - margin
            y = screen.height() - self.height() - margin
        else:  # bottom-left
            x = margin
            y = screen.height() - self.height() - margin
        
        self.move(x, y)
    
    def update_projects(self, projects: list):
        """Update displayed projects"""
        self.count_label.setText(f"{len(projects)}/5")
        
        if not projects:
            self.projects_label.setText("No active projects")
            return
        
        text_lines = []
        for project in projects:
            name = project.get('name', 'Untitled')
            progress = project.get('progress', 0)
            text_lines.append(f"{name}: {progress}%")
        
        self.projects_label.setText("\n".join(text_lines))
