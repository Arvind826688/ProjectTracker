#!/usr/bin/env python3
"""
HUD Overlay - Production Ready
Transparent always-on-top overlay showing active projects
"""

import sys
from typing import List, Optional

try:
    from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar, QFrame
    from PySide6.QtCore import Qt, QPoint, QTimer, Signal
    from PySide6.QtGui import QPainter, QColor
except ImportError:
    print("WARNING: PySide6 not available")


class HUDOverlay(QWidget):
    """Transparent HUD overlay for always-visible project status"""
    
    position_changed = Signal(int, int)
    
    def __init__(self, settings_manager=None):
        super().__init__()
        self.settings = settings_manager
        self.projects = []
        self.dragging = False
        self.drag_position = QPoint()
        self._init_ui()
        self._load_settings()
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._refresh_display)
        self.update_timer.start(5000)  # Update every 5 seconds
    
    def _init_ui(self):
        """Initialize HUD UI"""
        # Window flags for overlay
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint | 
            Qt.Tool
        )
        
        # Transparent background
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Click-through (optional)
        if self.settings and self.settings.get('hud_click_through', True):
            self.setAttribute(Qt.WA_TransparentForMouseEvents)
        
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        
        # Title
        self.title_label = QLabel("🎯 Active Projects")
        self.title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 5px;
                background-color: rgba(0, 0, 0, 180);
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.title_label)
        
        # Container for project displays
        self.project_container = QWidget()
        self.project_layout = QVBoxLayout(self.project_container)
        self.project_layout.setSpacing(4)
        layout.addWidget(self.project_container)
        
        # Resize to content
        self.adjustSize()
        self.setMinimumWidth(250)
        self.setMaximumWidth(400)
    
    def _load_settings(self):
        """Load HUD settings"""
        if not self.settings:
            return
        
        # Position
        x, y = self.settings.get_hud_position()
        self.move(x, y)
        
        # Opacity
        opacity = self.settings.get_hud_opacity()
        self.setWindowOpacity(opacity)
    
    def set_projects(self, projects: List):
        """Update displayed projects"""
        # Filter to active projects only
        self.projects = [p for p in projects if 0 < p.progress < 100][:5]
        self._refresh_display()
    
    def _refresh_display(self):
        """Refresh project display"""
        # Clear existing widgets
        while self.project_layout.count():
            item = self.project_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add active projects
        if not self.projects:
            no_projects = QLabel("No active projects")
            no_projects.setStyleSheet("""
                QLabel {
                    color: rgba(255, 255, 255, 150);
                    font-size: 11px;
                    padding: 5px;
                }
            """)
            self.project_layout.addWidget(no_projects)
        else:
            for project in self.projects:
                card = self._create_project_card(project)
                self.project_layout.addWidget(card)
        
        # Adjust size
        self.adjustSize()
    
    def _create_project_card(self, project) -> QFrame:
        """Create minimal project card for HUD"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: rgba(30, 30, 30, 200);
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 6px;
                padding: 6px;
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)
        
        # Project name
        name_label = QLabel(project.name)
        name_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 12px;
                font-weight: 500;
            }
        """)
        name_label.setWordWrap(True)
        layout.addWidget(name_label)
        
        # Progress bar
        progress_bar = QProgressBar()
        progress_bar.setValue(project.progress)
        progress_bar.setTextVisible(True)
        progress_bar.setFormat("%p%")
        progress_bar.setMaximumHeight(18)
        progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid rgba(255, 255, 255, 100);
                border-radius: 3px;
                text-align: center;
                background-color: rgba(0, 0, 0, 100);
                color: white;
                font-size: 10px;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4CAF50, stop:1 #66BB6A);
                border-radius: 2px;
            }
        """)
        layout.addWidget(progress_bar)
        
        # Category and deadline (compact)
        info_label = QLabel(f"{project.category}")
        if project.deadline:
            from datetime import datetime
            days_left = project.days_until_deadline()
            if days_left is not None:
                info_label.setText(f"{project.category} • {days_left}d")
        
        info_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 150);
                font-size: 10px;
            }
        """)
        layout.addWidget(info_label)
        
        return card
    
    def set_opacity(self, opacity: float):
        """Set overlay opacity"""
        self.setWindowOpacity(max(0.1, min(1.0, opacity)))
        if self.settings:
            self.settings.set_hud_opacity(opacity)
    
    def set_click_through(self, enabled: bool):
        """Enable/disable click-through"""
        if enabled:
            self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        else:
            self.setAttribute(Qt.WA_TransparentForMouseEvents, False)
    
    def mousePressEvent(self, event):
        """Handle mouse press for dragging"""
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for dragging"""
        if self.dragging:
            new_pos = event.globalPosition().toPoint() - self.drag_position
            self.move(new_pos)
            event.accept()
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        if event.button() == Qt.LeftButton:
            self.dragging = False
            # Save position
            if self.settings:
                pos = self.pos()
                self.settings.set_hud_position(pos.x(), pos.y())
                self.position_changed.emit(pos.x(), pos.y())
            event.accept()
    
    def toggle_visibility(self):
        """Toggle HUD visibility"""
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()
            self.activateWindow()
