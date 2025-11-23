"""Notification System"""

from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QRect
from PyQt6.QtGui import QPalette


class NotificationManager:
    """Manages toast notifications"""
    
    def __init__(self, parent):
        self.parent = parent
        self.notification_widget = None
        self.hide_timer = QTimer()
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.hide)
    
    def show(self, message: str, notification_type: str = "info"):
        """Show notification"""
        # Create notification widget if not exists
        if not self.notification_widget:
            self.notification_widget = QLabel(self.parent)
            self.notification_widget.setObjectName("toast")
            self.notification_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.notification_widget.setWordWrap(True)
            self.notification_widget.setMinimumWidth(300)
            self.notification_widget.setMaximumWidth(400)
        
        # Set message and type
        self.notification_widget.setText(message)
        self.notification_widget.setProperty("notificationType", notification_type)
        
        # Update style
        self.notification_widget.style().unpolish(self.notification_widget)
        self.notification_widget.style().polish(self.notification_widget)
        
        # Position and show
        self.notification_widget.adjustSize()
        parent_rect = self.parent.rect()
        x = parent_rect.width() - self.notification_widget.width() - 32
        y = parent_rect.height() - self.notification_widget.height() - 32
        self.notification_widget.move(x, y)
        self.notification_widget.show()
        
        # Auto-hide after 3 seconds
        self.hide_timer.start(3000)
    
    def hide(self):
        """Hide notification"""
        if self.notification_widget:
            self.notification_widget.hide()
