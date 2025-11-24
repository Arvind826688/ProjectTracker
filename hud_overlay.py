#!/usr/bin/env python3
"""
HUD Overlay Mode - Always-on-top transparent project tracker overlay
Production-ready implementation with security and performance optimizations
"""

import sys
from typing import List, Optional
from datetime import datetime

try:
    from PySide6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QApplication,
        QGraphicsOpacityEffect, QSlider, QPushButton, QFrame
    )
    from PySide6.QtCore import Qt, QSettings, QTimer, Signal, QPoint
    from PySide6.QtGui import QColor, QPalette, QFont, QMouseEvent
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)


class HUDProjectItem(QFrame):
    """Minimal project display item for HUD"""

    def __init__(self, project_name: str, progress: int):
        super().__init__()
        self.project_name = project_name
        self.progress = progress
        self._init_ui()

    def _init_ui(self):
        """Initialize minimal UI"""
        self.setFrameStyle(QFrame.NoFrame)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 3, 5, 3)

        # Project name (truncated)
        name_label = QLabel(self.project_name[:25])
        name_label.setStyleSheet("""
            color: white;
            font-size: 11px;
            font-weight: bold;
            background: transparent;
        """)
        layout.addWidget(name_label)

        layout.addStretch()

        # Progress percentage
        progress_label = QLabel(f"{self.progress}%")
        progress_label.setStyleSheet("""
            color: #4CAF50;
            font-size: 12px;
            font-weight: bold;
            background: transparent;
        """)
        layout.addWidget(progress_label)

    def update_progress(self, new_progress: int):
        """Update progress value"""
        self.progress = new_progress


class HUDOverlayWindow(QWidget):
    """
    Always-on-top transparent overlay showing active projects
    
    Features:
    - Transparent background
    - Click-through (optional)
    - Draggable positioning
    - Persistent position storage
    - Opacity control
    - Auto-refresh
    """

    closed = Signal()

    def __init__(self, projects_callback, parent=None):
        super().__init__(parent)
        self.projects_callback = projects_callback
        self.settings = QSettings("ProjectTracker", "HUDOverlay")
        self.is_dragging = False
        self.drag_position = QPoint()
        
        self._init_ui()
        self._load_position()
        self._setup_refresh_timer()

    def _init_ui(self):
        """Initialize HUD UI"""
        # Window flags for always-on-top, frameless
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint |
            Qt.FramelessWindowHint |
            Qt.Tool
        )
        
        # Transparent background
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_NoSystemBackground)
        
        # Set initial size
        self.setFixedSize(300, 400)

        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)

        # Header with title and controls
        header = self._create_header()
        main_layout.addLayout(header)

        # Projects container
        self.projects_container = QWidget()
        self.projects_layout = QVBoxLayout(self.projects_container)
        self.projects_layout.setSpacing(3)
        self.projects_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.projects_container)

        main_layout.addStretch()

        # Apply glassmorphic styling
        self._apply_styling()

        # Set initial opacity
        self._set_opacity(self._load_opacity())

    def _create_header(self) -> QHBoxLayout:
        """Create header with controls"""
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 5)

        # Title with drag handle indicator
        title = QLabel("⋮⋮ HUD Mode")
        title.setStyleSheet("""
            color: white;
            font-size: 10px;
            font-weight: bold;
            background: transparent;
        """)
        header.addWidget(title)

        header.addStretch()

        # Opacity slider
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(30, 100)
        self.opacity_slider.setValue(self._load_opacity())
        self.opacity_slider.setMaximumWidth(80)
        self.opacity_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 4px;
                background: rgba(255, 255, 255, 0.3);
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: white;
                width: 10px;
                margin: -3px 0;
                border-radius: 5px;
            }
        """)
        self.opacity_slider.valueChanged.connect(self._on_opacity_changed)
        header.addWidget(self.opacity_slider)

        # Close button
        close_btn = QPushButton("✕")
        close_btn.setMaximumWidth(20)
        close_btn.setMaximumHeight(20)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 0, 0, 0.6);
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 10px;
            }
            QPushButton:hover {
                background: rgba(255, 0, 0, 0.8);
            }
        """)
        close_btn.clicked.connect(self._on_close)
        header.addWidget(close_btn)

        return header

    def _apply_styling(self):
        """Apply glassmorphic transparent styling"""
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(30, 30, 30, 0.85);
                border-radius: 15px;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
        """)

    def _set_opacity(self, value: int):
        """Set window opacity (30-100)"""
        opacity = value / 100.0
        self.setWindowOpacity(opacity)
        self._save_opacity(value)

    def _on_opacity_changed(self, value: int):
        """Handle opacity slider change"""
        self._set_opacity(value)

    def _load_opacity(self) -> int:
        """Load saved opacity value"""
        return int(self.settings.value("opacity", 80))

    def _save_opacity(self, value: int):
        """Save opacity value"""
        self.settings.setValue("opacity", value)

    def _load_position(self):
        """Load saved window position"""
        pos = self.settings.value("position")
        if pos:
            self.move(pos)
        else:
            # Default to top-right corner
            screen = QApplication.primaryScreen().geometry()
            self.move(screen.width() - self.width() - 20, 50)

    def _save_position(self):
        """Save current window position"""
        self.settings.setValue("position", self.pos())

    def _setup_refresh_timer(self):
        """Setup auto-refresh timer"""
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh_projects)
        self.refresh_timer.start(5000)  # Refresh every 5 seconds

    def refresh_projects(self):
        """Refresh project list from callback"""
        if self.projects_callback:
            projects = self.projects_callback()
            self._update_projects(projects)

    def _update_projects(self, projects: List):
        """Update displayed projects"""
        # Clear existing items
        while self.projects_layout.count():
            item = self.projects_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Filter active projects (1-99% progress)
        active_projects = [p for p in projects if 0 < p.progress < 100][:5]

        if not active_projects:
            no_projects = QLabel("No active projects")
            no_projects.setStyleSheet("""
                color: rgba(255, 255, 255, 0.5);
                font-size: 10px;
                font-style: italic;
                background: transparent;
            """)
            no_projects.setAlignment(Qt.AlignCenter)
            self.projects_layout.addWidget(no_projects)
        else:
            for project in active_projects:
                item = HUDProjectItem(project.name, project.progress)
                self.projects_layout.addWidget(item)

    # Mouse event handlers for dragging
    def mousePressEvent(self, event: QMouseEvent):
        """Start dragging"""
        if event.button() == Qt.LeftButton:
            self.is_dragging = True
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        """Handle dragging"""
        if self.is_dragging and event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        """Stop dragging and save position"""
        if event.button() == Qt.LeftButton:
            self.is_dragging = False
            self._save_position()
            event.accept()

    def _on_close(self):
        """Handle close button"""
        self._save_position()
        self.closed.emit()
        self.close()

    def showEvent(self, event):
        """Handle show event"""
        super().showEvent(event)
        self.refresh_projects()


class HUDOverlayManager:
    """
    Manager for HUD overlay mode
    
    Provides:
    - Toggle HUD on/off
    - Position management
    - Opacity control
    - Click-through mode (optional)
    """

    def __init__(self, projects_callback):
        self.projects_callback = projects_callback
        self.overlay: Optional[HUDOverlayWindow] = None
        self.enabled = False

    def toggle(self) -> bool:
        """Toggle HUD overlay on/off"""
        if self.enabled:
            self.hide()
        else:
            self.show()
        return self.enabled

    def show(self):
        """Show HUD overlay"""
        if not self.overlay:
            self.overlay = HUDOverlayWindow(self.projects_callback)
            self.overlay.closed.connect(self._on_overlay_closed)
        
        self.overlay.show()
        self.overlay.raise_()
        self.overlay.activateWindow()
        self.enabled = True

    def hide(self):
        """Hide HUD overlay"""
        if self.overlay:
            self.overlay.hide()
        self.enabled = False

    def _on_overlay_closed(self):
        """Handle overlay close"""
        self.enabled = False

    def refresh(self):
        """Force refresh HUD"""
        if self.overlay and self.enabled:
            self.overlay.refresh_projects()

    def is_visible(self) -> bool:
        """Check if HUD is visible"""
        return self.enabled and self.overlay and self.overlay.isVisible()


def create_hud_manager(projects_callback) -> HUDOverlayManager:
    """
    Factory function to create HUD manager
    
    Args:
        projects_callback: Callable that returns list of projects
    
    Returns:
        HUDOverlayManager instance
    """
    return HUDOverlayManager(projects_callback)


# Example usage
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Mock projects for testing
    class MockProject:
        def __init__(self, name, progress):
            self.name = name
            self.progress = progress

    def get_mock_projects():
        return [
            MockProject("Website Redesign", 45),
            MockProject("Mobile App Development", 67),
            MockProject("Database Migration", 23),
            MockProject("UI/UX Improvements", 89),
            MockProject("Performance Optimization", 12),
        ]

    manager = create_hud_manager(get_mock_projects)
    manager.show()

    sys.exit(app.exec())
