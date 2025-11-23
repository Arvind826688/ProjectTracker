#!/usr/bin/env python3
"""
Enhanced Notifications Module for Project Tracker
Provides smart, context-aware notifications and alerts
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QRect, Signal, QPoint
from PySide6.QtGui import QFont
from datetime import datetime, timedelta
from typing import List, Optional
from enum import Enum
import json


class NotificationType(Enum):
    """Types of notifications"""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    CELEBRATION = "celebration"
    REMINDER = "reminder"


class Notification:
    """Notification data model"""

    def __init__(self, title: str, message: str, 
                 notification_type: NotificationType = NotificationType.INFO,
                 action_text: str = None, action_callback = None):
        self.id = datetime.now().timestamp()
        self.title = title
        self.message = message
        self.type = notification_type
        self.action_text = action_text
        self.action_callback = action_callback
        self.created_at = datetime.now()
        self.read = False


class NotificationWidget(QWidget):
    """Toast-style notification widget"""

    closed = Signal()
    action_clicked = Signal()

    def __init__(self, notification: Notification, parent=None):
        super().__init__(parent)
        self.notification = notification
        self.setWindowFlags(Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._init_ui()
        self._setup_auto_close()

    def _init_ui(self):
        """Initialize notification UI"""
        self.setFixedWidth(400)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        # Container with background
        container = QWidget()
        container_layout = QVBoxLayout(container)
        
        # Style based on type
        colors = {
            NotificationType.INFO: ("#2196F3", "#1976D2"),
            NotificationType.SUCCESS: ("#4CAF50", "#388E3C"),
            NotificationType.WARNING: ("#FF9800", "#F57C00"),
            NotificationType.ERROR: ("#F44336", "#D32F2F"),
            NotificationType.CELEBRATION: ("#9C27B0", "#7B1FA2"),
            NotificationType.REMINDER: ("#00BCD4", "#0097A7"),
        }
        
        bg_color, border_color = colors.get(self.notification.type, colors[NotificationType.INFO])
        
        container.setStyleSheet(f"""
            QWidget {{
                background-color: {bg_color};
                border-left: 5px solid {border_color};
                border-radius: 8px;
            }}
        """)

        # Icon and title
        header = QHBoxLayout()
        
        icons = {
            NotificationType.INFO: "ℹ️",
            NotificationType.SUCCESS: "✅",
            NotificationType.WARNING: "⚠️",
            NotificationType.ERROR: "❌",
            NotificationType.CELEBRATION: "🎉",
            NotificationType.REMINDER: "🔔",
        }
        
        icon = QLabel(icons.get(self.notification.type, "📢"))
        icon.setStyleSheet("font-size: 24px;")
        header.addWidget(icon)
        
        title_label = QLabel(self.notification.title)
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: white;")
        header.addWidget(title_label)
        header.addStretch()
        
        # Close button
        close_btn = QPushButton("✖")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: none;
                border-radius: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.3);
            }
        """)
        close_btn.clicked.connect(self._close)
        header.addWidget(close_btn)
        
        container_layout.addLayout(header)

        # Message
        message_label = QLabel(self.notification.message)
        message_label.setWordWrap(True)
        message_label.setStyleSheet("""
            color: rgba(255, 255, 255, 0.95);
            font-size: 11px;
            margin-top: 5px;
        """)
        container_layout.addWidget(message_label)

        # Action button if provided
        if self.notification.action_text and self.notification.action_callback:
            action_btn = QPushButton(self.notification.action_text)
            action_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.2);
                    color: white;
                    border: 1px solid rgba(255, 255, 255, 0.3);
                    border-radius: 4px;
                    padding: 6px 12px;
                    margin-top: 10px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.3);
                }
            """)
            action_btn.clicked.connect(self._on_action)
            container_layout.addWidget(action_btn)
        
        layout.addWidget(container)

    def _setup_auto_close(self):
        """Setup auto-close timer"""
        # Auto-close after 5 seconds for non-error notifications
        if self.notification.type != NotificationType.ERROR:
            QTimer.singleShot(5000, self._close)

    def _close(self):
        """Close notification with fade animation"""
        self.closed.emit()
        self.hide()
        self.deleteLater()

    def _on_action(self):
        """Handle action button click"""
        if self.notification.action_callback:
            self.notification.action_callback()
        self.action_clicked.emit()
        self._close()

    def show_at_position(self, x: int, y: int):
        """Show notification at specific position"""
        self.move(x, y)
        self.show()
        
        # Fade in animation
        self.setWindowOpacity(0)
        anim = QPropertyAnimation(self, b"windowOpacity")
        anim.setDuration(300)
        anim.setStartValue(0)
        anim.setEndValue(1)
        anim.start()


class NotificationManager:
    """Manages application notifications"""

    def __init__(self, parent_widget):
        self.parent = parent_widget
        self.active_notifications: List[NotificationWidget] = []
        self.notification_history: List[Notification] = []
        self.max_visible = 5
        self.spacing = 10

    def show_notification(self, title: str, message: str, 
                         notification_type: NotificationType = NotificationType.INFO,
                         action_text: str = None, action_callback = None):
        """Show a new notification"""
        notification = Notification(title, message, notification_type, action_text, action_callback)
        self.notification_history.append(notification)
        
        # Remove excess notifications
        if len(self.active_notifications) >= self.max_visible:
            oldest = self.active_notifications[0]
            oldest.close()
            self.active_notifications.pop(0)
        
        # Create and show widget
        widget = NotificationWidget(notification, self.parent)
        widget.closed.connect(lambda: self._remove_notification(widget))
        
        # Position notification
        self._position_notification(widget)
        
        self.active_notifications.append(widget)
        
        return widget

    def _position_notification(self, widget: NotificationWidget):
        """Position notification in the stack"""
        # Get screen geometry
        screen = self.parent.screen().geometry()
        
        # Calculate position (bottom-right corner)
        x = screen.width() - widget.width() - 20
        
        # Stack vertically
        total_height = sum(n.height() for n in self.active_notifications)
        y = screen.height() - widget.height() - 20 - total_height - (len(self.active_notifications) * self.spacing)
        
        widget.show_at_position(x, y)

    def _remove_notification(self, widget: NotificationWidget):
        """Remove notification from active list"""
        if widget in self.active_notifications:
            self.active_notifications.remove(widget)
            self._reposition_notifications()

    def _reposition_notifications(self):
        """Reposition all active notifications"""
        for widget in self.active_notifications:
            self._position_notification(widget)

    def clear_all(self):
        """Clear all active notifications"""
        for widget in self.active_notifications:
            widget.close()
        self.active_notifications.clear()

    # Convenience methods
    def info(self, title: str, message: str, action_text=None, action_callback=None):
        """Show info notification"""
        return self.show_notification(title, message, NotificationType.INFO, action_text, action_callback)

    def success(self, title: str, message: str, action_text=None, action_callback=None):
        """Show success notification"""
        return self.show_notification(title, message, NotificationType.SUCCESS, action_text, action_callback)

    def warning(self, title: str, message: str, action_text=None, action_callback=None):
        """Show warning notification"""
        return self.show_notification(title, message, NotificationType.WARNING, action_text, action_callback)

    def error(self, title: str, message: str, action_text=None, action_callback=None):
        """Show error notification"""
        return self.show_notification(title, message, NotificationType.ERROR, action_text, action_callback)

    def celebration(self, title: str, message: str, action_text=None, action_callback=None):
        """Show celebration notification"""
        return self.show_notification(title, message, NotificationType.CELEBRATION, action_text, action_callback)

    def reminder(self, title: str, message: str, action_text=None, action_callback=None):
        """Show reminder notification"""
        return self.show_notification(title, message, NotificationType.REMINDER, action_text, action_callback)


class SmartNotificationEngine:
    """Engine for generating smart, context-aware notifications"""

    def __init__(self, notification_manager: NotificationManager):
        self.manager = notification_manager
        self.last_deadline_check = None
        self.last_stale_check = None

    def check_deadlines(self, projects):
        """Check for upcoming deadlines and notify"""
        now = datetime.now()
        
        # Only check once per hour
        if self.last_deadline_check:
            if (now - self.last_deadline_check).seconds < 3600:
                return
        
        self.last_deadline_check = now
        
        for project in projects:
            if project.deadline and project.progress < 100:
                deadline = datetime.fromisoformat(project.deadline)
                days_until = (deadline - now).days
                
                # Notify for deadlines within 24 hours
                if days_until == 0:
                    self.manager.warning(
                        "Deadline Today!",
                        f"{project.name} is due today ({project.progress}% complete)",
                        "View Project"
                    )
                elif days_until == 1:
                    self.manager.reminder(
                        "Deadline Tomorrow",
                        f"{project.name} is due tomorrow ({project.progress}% complete)"
                    )
                elif days_until < 0:
                    self.manager.error(
                        "Overdue Project!",
                        f"{project.name} was due {abs(days_until)} days ago"
                    )

    def check_stale_projects(self, projects):
        """Check for stale projects and notify"""
        now = datetime.now()
        
        # Check once per day
        if self.last_stale_check:
            if (now - self.last_stale_check).days < 1:
                return
        
        self.last_stale_check = now
        
        stale_projects = []
        for project in projects:
            if 0 < project.progress < 100:
                updated = datetime.fromisoformat(project.updated_at)
                days_stale = (now - updated).days
                
                if days_stale >= 7:
                    stale_projects.append((project, days_stale))
        
        if stale_projects:
            project, days = stale_projects[0]
            self.manager.info(
                "Stale Project Detected",
                f"{project.name} hasn't been updated in {days} days",
                "View All Stale"
            )

    def celebrate_milestone(self, project, milestone: int):
        """Celebrate project milestones"""
        if milestone == 25:
            self.manager.success(
                "Quarter Way There!",
                f"{project.name} is 25% complete"
            )
        elif milestone == 50:
            self.manager.celebration(
                "Halfway Done!",
                f"{project.name} is 50% complete. Keep going!"
            )
        elif milestone == 75:
            self.manager.celebration(
                "Almost There!",
                f"{project.name} is 75% complete. Final push!"
            )
        elif milestone == 100:
            self.manager.celebration(
                "🎉 Project Completed!",
                f"{project.name} is now complete. Great job!",
                "View Stats"
            )

    def daily_summary(self, projects):
        """Generate daily summary notification"""
        active = sum(1 for p in projects if 0 < p.progress < 100)
        completed_today = sum(
            1 for p in projects
            if p.completed_at and 
            datetime.fromisoformat(p.completed_at).date() == datetime.now().date()
        )
        
        if active > 0 or completed_today > 0:
            message = f"{active} active project{'s' if active != 1 else ''}"
            if completed_today > 0:
                message += f", {completed_today} completed today"
            
            self.manager.info(
                "Daily Summary",
                message,
                "View Dashboard"
            )
