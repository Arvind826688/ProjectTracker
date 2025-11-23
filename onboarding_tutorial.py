#!/usr/bin/env python3
"""
Onboarding Tutorial Module for Project Tracker
Interactive first-run experience for new users

Features:
- Step-by-step walkthrough
- Interactive tooltips and highlights
- Sample project generation
- Feature discovery
- Progress tracking
- Skip option
"""

from typing import Optional, List, Dict, Any, Callable
from datetime import datetime, timedelta
import json
import uuid

try:
    from PySide6.QtWidgets import (
        QWidget, QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
        QLabel, QFrame, QCheckBox, QProgressBar, QGraphicsDropShadowEffect
    )
    from PySide6.QtCore import (
        Qt, Signal, QTimer, QPropertyAnimation, QEasingCurve, QRect, QPoint
    )
    from PySide6.QtGui import QColor, QFont, QPainter, QPen
except ImportError:
    print("ERROR: PySide6 not installed. Install with: pip install PySide6")
    raise


class TooltipWidget(QFrame):
    """
    Animated tooltip for highlighting UI elements
    """
    
    next_clicked = Signal()
    skip_clicked = Signal()
    
    def __init__(self, title: str, message: str, step: int, total_steps: int,
                 parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.title = title
        self.message = message
        self.step = step
        self.total_steps = total_steps
        
        self._init_ui()
        self._apply_styling()
        self._add_shadow()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Step indicator
        step_label = QLabel(f"Step {self.step} of {self.total_steps}")
        step_label.setStyleSheet("color: #4CAF50; font-size: 11px; font-weight: bold;")
        layout.addWidget(step_label)
        
        # Title
        title_label = QLabel(self.title)
        title_label.setStyleSheet("color: #FFFFFF; font-size: 16px; font-weight: bold;")
        title_label.setWordWrap(True)
        layout.addWidget(title_label)
        
        # Message
        message_label = QLabel(self.message)
        message_label.setStyleSheet("color: #E0E0E0; font-size: 13px;")
        message_label.setWordWrap(True)
        message_label.setMaximumWidth(300)
        layout.addWidget(message_label)
        
        # Progress bar
        progress = QProgressBar()
        progress.setMaximum(self.total_steps)
        progress.setValue(self.step)
        progress.setTextVisible(False)
        progress.setFixedHeight(4)
        progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background-color: #404040;
                border-radius: 2px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 2px;
            }
        """)
        layout.addWidget(progress)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        skip_btn = QPushButton("Skip")
        skip_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #888;
                border: none;
                padding: 8px 16px;
            }
            QPushButton:hover {
                color: #FFF;
            }
        """)
        skip_btn.clicked.connect(self.skip_clicked)
        button_layout.addWidget(skip_btn)
        
        button_layout.addStretch()
        
        if self.step < self.total_steps:
            next_btn = QPushButton("Next →")
        else:
            next_btn = QPushButton("Finish")
        
        next_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        next_btn.clicked.connect(self.next_clicked)
        button_layout.addWidget(next_btn)
        
        layout.addLayout(button_layout)
    
    def _apply_styling(self):
        self.setStyleSheet("""
            QFrame {
                background-color: #2D2D2D;
                border: 2px solid #4CAF50;
                border-radius: 10px;
            }
        """)
    
    def _add_shadow(self):
        """Add drop shadow effect"""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)


class HighlightOverlay(QWidget):
    """
    Semi-transparent overlay that highlights specific UI elements
    """
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.highlight_rect: Optional[QRect] = None
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)
    
    def set_highlight_rect(self, rect: QRect):
        """Set the rectangle to highlight"""
        self.highlight_rect = rect
        self.update()
    
    def clear_highlight(self):
        """Clear the highlight"""
        self.highlight_rect = None
        self.update()
    
    def paintEvent(self, event):
        if not self.highlight_rect:
            return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw semi-transparent overlay
        painter.fillRect(self.rect(), QColor(0, 0, 0, 150))
        
        # Cut out highlighted area
        painter.setCompositionMode(QPainter.CompositionMode_Clear)
        painter.fillRect(self.highlight_rect, Qt.transparent)
        
        # Draw highlight border
        painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
        pen = QPen(QColor("#4CAF50"), 3)
        painter.setPen(pen)
        painter.drawRoundedRect(self.highlight_rect, 8, 8)


class OnboardingTutorial(QObject):
    """
    Main onboarding tutorial manager
    """
    
    tutorial_completed = Signal()
    tutorial_skipped = Signal()
    
    def __init__(self, main_window: QWidget):
        super().__init__()
        self.main_window = main_window
        self.current_step = 0
        self.steps: List[Dict[str, Any]] = []
        self.tooltip: Optional[TooltipWidget] = None
        self.overlay: Optional[HighlightOverlay] = None
        
        self._define_steps()
    
    def _define_steps(self):
        """Define tutorial steps"""
        self.steps = [
            {
                'title': 'Welcome to Project Tracker! 🎯',
                'message': 'Let\'s take a quick tour to help you get started. This will only take a minute!',
                'target': None,
                'action': None
            },
            {
                'title': 'Add Your First Project',
                'message': 'Click this button to create a new project. You can add as many as you like!',
                'target': 'add_button',
                'action': None
            },
            {
                'title': 'Search and Filter',
                'message': 'Use the search bar to quickly find projects. You can also filter by category!',
                'target': 'search_input',
                'action': None
            },
            {
                'title': 'Project Organization',
                'message': 'Projects are organized into three sections: Upcoming (0%), Active (1-99%), and Completed (100%)',
                'target': 'active_group',
                'action': None
            },
            {
                'title': 'Command Palette',
                'message': 'Press Ctrl+K anytime to open the command palette for quick actions!',
                'target': None,
                'action': 'show_command_palette_hint'
            },
            {
                'title': 'Track Your Progress',
                'message': 'View detailed statistics and analytics by clicking the Statistics button.',
                'target': 'stats_button',
                'action': None
            },
            {
                'title': 'Use Templates',
                'message': 'Save time by creating project templates for recurring workflows.',
                'target': 'templates_button',
                'action': None
            },
            {
                'title': 'You\'re All Set! 🎉',
                'message': 'You\'re ready to start tracking your projects. We\'ll create a sample project to get you started!',
                'target': None,
                'action': 'create_sample_project'
            }
        ]
    
    def start(self):
        """Start the tutorial"""
        self.current_step = 0
        self._show_current_step()
    
    def _show_current_step(self):
        """Display the current tutorial step"""
        if self.current_step >= len(self.steps):
            self._finish_tutorial()
            return
        
        step = self.steps[self.current_step]
        
        # Create overlay if needed
        if step['target'] and not self.overlay:
            self.overlay = HighlightOverlay(self.main_window)
            self.overlay.setGeometry(self.main_window.rect())
            self.overlay.show()
        
        # Highlight target element
        if step['target']:
            target_widget = self._find_widget_by_name(step['target'])
            if target_widget:
                target_rect = target_widget.geometry()
                self.overlay.set_highlight_rect(target_rect)
        elif self.overlay:
            self.overlay.clear_highlight()
        
        # Create tooltip
        if self.tooltip:
            self.tooltip.deleteLater()
        
        self.tooltip = TooltipWidget(
            step['title'],
            step['message'],
            self.current_step + 1,
            len(self.steps),
            self.main_window
        )
        self.tooltip.next_clicked.connect(self._next_step)
        self.tooltip.skip_clicked.connect(self._skip_tutorial)
        
        # Position tooltip
        self._position_tooltip(step['target'])
        self.tooltip.show()
        
        # Animate tooltip appearance
        self._animate_tooltip_in()
    
    def _find_widget_by_name(self, name: str) -> Optional[QWidget]:
        """Find a widget by its object name"""
        return self.main_window.findChild(QWidget, name)
    
    def _position_tooltip(self, target_name: Optional[str]):
        """Position tooltip relative to target or center of screen"""
        if not self.tooltip:
            return
        
        if target_name:
            target_widget = self._find_widget_by_name(target_name)
            if target_widget:
                target_pos = target_widget.mapToGlobal(QPoint(0, 0))
                tooltip_x = target_pos.x()
                tooltip_y = target_pos.y() + target_widget.height() + 10
                
                # Ensure tooltip stays within window bounds
                if tooltip_y + self.tooltip.height() > self.main_window.height():
                    tooltip_y = target_pos.y() - self.tooltip.height() - 10
                
                self.tooltip.move(tooltip_x, tooltip_y)
                return
        
        # Center tooltip if no target
        center_x = (self.main_window.width() - self.tooltip.width()) // 2
        center_y = (self.main_window.height() - self.tooltip.height()) // 2
        self.tooltip.move(center_x, center_y)
    
    def _animate_tooltip_in(self):
        """Animate tooltip appearance"""
        if not self.tooltip:
            return
        
        # Fade in animation (simplified)
        self.tooltip.setWindowOpacity(0.0)
        
        animation = QPropertyAnimation(self.tooltip, b"windowOpacity")
        animation.setDuration(300)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.start()
    
    def _next_step(self):
        """Move to next step"""
        step = self.steps[self.current_step]
        
        # Execute step action if any
        if step['action']:
            self._execute_action(step['action'])
        
        self.current_step += 1
        self._show_current_step()
    
    def _skip_tutorial(self):
        """Skip the tutorial"""
        self._cleanup()
        self.tutorial_skipped.emit()
    
    def _finish_tutorial(self):
        """Complete the tutorial"""
        self._cleanup()
        self.tutorial_completed.emit()
    
    def _cleanup(self):
        """Clean up tutorial UI elements"""
        if self.tooltip:
            self.tooltip.deleteLater()
            self.tooltip = None
        
        if self.overlay:
            self.overlay.deleteLater()
            self.overlay = None
    
    def _execute_action(self, action: str):
        """Execute a tutorial action"""
        if action == 'create_sample_project':
            self._create_sample_project()
        elif action == 'show_command_palette_hint':
            # Just a hint, no actual action needed
            pass
    
    def _create_sample_project(self) -> Dict[str, Any]:
        """Create a sample project for demonstration"""
        sample_project = {
            'id': str(uuid.uuid4()),
            'name': '📚 Learn Project Tracker',
            'progress': 25,
            'description': '''# Welcome to Project Tracker!

This is a sample project to help you get started.

## What you can do:
- Track progress with the slider
- Add sub-tasks and check them off
- Set deadlines and categories
- Use tags for organization
- Track time with Pomodoro timer

## Next Steps:
- [ ] Create your first real project
- [ ] Explore the statistics dashboard
- [ ] Try the command palette (Ctrl+K)
- [ ] Set up project templates

Have fun organizing your projects! 🎯
''',
            'category': 'Personal',
            'tags': ['tutorial', 'welcome'],
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'completed_at': None,
            'deadline': (datetime.now() + timedelta(days=7)).isoformat(),
            'paused': False,
            'order_index': 0,
            'progress_history': [],
            'sub_tasks': [
                {
                    'id': str(uuid.uuid4()),
                    'name': 'Complete the tutorial',
                    'completed': True,
                    'created_at': datetime.now().isoformat()
                },
                {
                    'id': str(uuid.uuid4()),
                    'name': 'Create your first project',
                    'completed': False,
                    'created_at': datetime.now().isoformat()
                },
                {
                    'id': str(uuid.uuid4()),
                    'name': 'Explore all features',
                    'completed': False,
                    'created_at': datetime.now().isoformat()
                },
                {
                    'id': str(uuid.uuid4()),
                    'name': 'Customize your settings',
                    'completed': False,
                    'created_at': datetime.now().isoformat()
                }
            ],
            'time_entries': [],
            'recurring_pattern': None,
            'recurring_interval': 1,
            'is_template': False,
            'archived': False,
            'dependencies': [],
            'notes': []
        }
        
        return sample_project


class WelcomeDialog(QDialog):
    """
    Welcome dialog shown on first launch
    """
    
    start_tutorial = Signal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setWindowTitle("Welcome to Project Tracker")
        self.setModal(True)
        self.setFixedSize(500, 400)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Logo/Icon
        title = QLabel("🎯")
        title.setStyleSheet("font-size: 64px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Welcome text
        welcome = QLabel("Welcome to Project Tracker!")
        welcome.setStyleSheet("font-size: 24px; font-weight: bold; color: #4CAF50;")
        welcome.setAlignment(Qt.AlignCenter)
        layout.addWidget(welcome)
        
        # Description
        desc = QLabel(
            "Track your projects, manage tasks, and boost your productivity. "
            "Let us show you around with a quick tutorial!"
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("font-size: 14px; color: #E0E0E0;")
        desc.setAlignment(Qt.AlignCenter)
        layout.addWidget(desc)
        
        layout.addStretch()
        
        # Features list
        features = QLabel(
            "✨ Key Features:\n\n"
            "• Organize projects by progress\n"
            "• Track time with Pomodoro timer\n"
            "• Rich text descriptions with Markdown\n"
            "• Command palette for quick actions\n"
            "• Detailed statistics and analytics"
        )
        features.setStyleSheet("font-size: 12px; color: #B0B0B0;")
        layout.addWidget(features)
        
        layout.addStretch()
        
        # Checkbox
        self.dont_show_again = QCheckBox("Don't show this again")
        self.dont_show_again.setStyleSheet("color: #888;")
        layout.addWidget(self.dont_show_again)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        skip_btn = QPushButton("Skip Tutorial")
        skip_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #888;
                border: 1px solid #888;
                padding: 10px 20px;
                border-radius: 6px;
            }
            QPushButton:hover {
                color: #FFF;
                border-color: #FFF;
            }
        """)
        skip_btn.clicked.connect(self.reject)
        button_layout.addWidget(skip_btn)
        
        start_btn = QPushButton("Start Tutorial →")
        start_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        start_btn.clicked.connect(self._start_tutorial)
        start_btn.setDefault(True)
        button_layout.addWidget(start_btn)
        
        layout.addLayout(button_layout)
        
        self._apply_styling()
    
    def _start_tutorial(self):
        self.start_tutorial.emit()
        self.accept()
    
    def should_show_again(self) -> bool:
        return not self.dont_show_again.isChecked()
    
    def _apply_styling(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #1E1E1E;
                border: 2px solid #4CAF50;
                border-radius: 10px;
            }
        """)


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    print("Onboarding Tutorial - Usage Example")
    print("====================================")
    print()
    print("Integration Instructions:")
    print("-" * 50)
    print("1. Check if first run in main application:")
    print("   if settings.get('first_run', 'true') == 'true':")
    print("       show_onboarding()")
    print()
    print("2. In main window __init__:")
    print("   QTimer.singleShot(500, self._check_first_run)")
    print()
    print("3. Implement _check_first_run:")
    print("   def _check_first_run(self):")
    print("       if self.settings.get('first_run', 'true') == 'true':")
    print("           dialog = WelcomeDialog(self)")
    print("           if dialog.exec() == QDialog.Accepted:")
    print("               tutorial = OnboardingTutorial(self)")
    print("               tutorial.tutorial_completed.connect(self._on_tutorial_complete)")
    print("               tutorial.start()")
    print()
    print("4. Mark tutorial as complete:")
    print("   def _on_tutorial_complete(self):")
    print("       self.settings.set('first_run', 'false')")
    print("       sample_project = tutorial._create_sample_project()")
    print("       self.projects.append(Project.from_dict(sample_project))")
