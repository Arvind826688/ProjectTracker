#!/usr/bin/env python3
"""
Notification System - Production Ready
Comprehensive notification management with multiple delivery methods
"""

import sys
from enum import Enum
from typing import Optional
from datetime import datetime

try:
    from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QLabel, QGraphicsOpacityEffect
    from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect
    from PySide6.QtGui import QIcon
except ImportError:
    print("WARNING: PySide6 not available")


class NotificationType(Enum):
    """Notification types"""
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    CELEBRATION = "celebration"


class NotificationManager:
    """Enhanced notification manager with multiple delivery methods"""
    
    def __init__(self, settings_manager=None, system_tray: Optional[QSystemTrayIcon] = None):
        self.settings = settings_manager
        self.system_tray = system_tray
        self.active_toasts = []
    
    def notify(self, title: str, message: str, notification_type: NotificationType = NotificationType.INFO, duration: int = 3000):
        """Send notification via all enabled channels"""
        # Check if notifications are enabled
        if self.settings and not self.settings.get_notifications_enabled():
            return
        
        # System tray notification
        if self.system_tray and self.system_tray.supportsMessages():
            self._send_tray_notification(title, message, notification_type)
        
        # Play sound if enabled
        if self.settings and self.settings.get_notification_sound():
            self._play_notification_sound(notification_type)
        
        # Console log (for debugging)
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {notification_type.value.upper()}: {title} - {message}")
    
    def _send_tray_notification(self, title: str, message: str, notification_type: NotificationType):
        """Send system tray notification"""
        if not self.system_tray:
            return
        
        # Map notification type to icon
        icon_map = {
            NotificationType.INFO: QSystemTrayIcon.Information,
            NotificationType.SUCCESS: QSystemTrayIcon.Information,
            NotificationType.WARNING: QSystemTrayIcon.Warning,
            NotificationType.ERROR: QSystemTrayIcon.Critical,
            NotificationType.CELEBRATION: QSystemTrayIcon.Information
        }
        
        icon = icon_map.get(notification_type, QSystemTrayIcon.Information)
        self.system_tray.showMessage(title, message, icon, 3000)
    
    def _play_notification_sound(self, notification_type: NotificationType):
        """Play notification sound"""
        try:
            # Use system beep for now
            # TODO: Implement custom sounds per notification type
            if notification_type == NotificationType.CELEBRATION:
                # Multiple beeps for celebration
                for _ in range(3):
                    QApplication.beep()
                    QTimer.singleShot(100, lambda: None)  # Small delay
            else:
                QApplication.beep()
        except Exception as e:
            print(f"Error playing sound: {e}")
    
    def show_toast(self, parent_widget, message: str, notification_type: NotificationType = NotificationType.INFO, duration: int = 3000):
        """Show in-app toast notification"""
        try:
            toast = ToastNotification(parent_widget, message, notification_type)
            toast.show(duration)
            self.active_toasts.append(toast)
            
            # Clean up after duration
            QTimer.singleShot(duration + 500, lambda: self._cleanup_toast(toast))
        except Exception as e:
            print(f"Error showing toast: {e}")
    
    def _cleanup_toast(self, toast):
        """Clean up expired toast"""
        if toast in self.active_toasts:
            self.active_toasts.remove(toast)
    
    def notify_completion(self, project_name: str):
        """Special notification for project completion"""
        if self.settings and self.settings.get_notify_on_completion():
            self.notify(
                "🎉 Project Completed!",
                f"Congratulations! '{project_name}' is now complete!",
                NotificationType.CELEBRATION,
                duration=5000
            )
    
    def notify_deadline_warning(self, project_name: str, days_left: int):
        """Notify about approaching deadline"""
        if days_left <= 0:
            self.notify(
                "⚠️ Deadline Passed!",
                f"'{project_name}' is overdue!",
                NotificationType.WARNING
            )
        else:
            self.notify(
                "⏰ Deadline Approaching",
                f"'{project_name}' is due in {days_left} day(s)",
                NotificationType.WARNING
            )
    
    def notify_active_limit(self):
        """Notify when active project limit is reached"""
        self.notify(
            "🚫 Limit Reached",
            "Maximum 5 active projects allowed. Complete or archive some projects first.",
            NotificationType.WARNING
        )
    
    def notify_save(self, success: bool = True):
        """Notify about save operation"""
        if success:
            self.notify(
                "✓ Saved",
                "Data saved successfully",
                NotificationType.SUCCESS,
                duration=2000
            )
        else:
            self.notify(
                "✗ Save Failed",
                "Error saving data. Please try again.",
                NotificationType.ERROR
            )
    
    def notify_export(self, filepath: str, success: bool = True):
        """Notify about export operation"""
        if success:
            self.notify(
                "💾 Export Complete",
                f"Data exported to {filepath}",
                NotificationType.SUCCESS
            )
        else:
            self.notify(
                "✗ Export Failed",
                "Error exporting data",
                NotificationType.ERROR
            )
    
    def notify_import(self, count: int, success: bool = True):
        """Notify about import operation"""
        if success:
            self.notify(
                "📥 Import Complete",
                f"Imported {count} project(s) successfully",
                NotificationType.SUCCESS
            )
        else:
            self.notify(
                "✗ Import Failed",
                "Error importing data",
                NotificationType.ERROR
            )


class ToastNotification(QLabel):
    """In-app toast notification widget"""
    
    def __init__(self, parent, message: str, notification_type: NotificationType = NotificationType.INFO):
        super().__init__(parent)
        self.message = message
        self.notification_type = notification_type
        self._init_ui()
    
    def _init_ui(self):
        """Initialize toast UI"""
        self.setText(self.message)
        self.setWordWrap(True)
        self.setMaximumWidth(400)
        
        # Style based on type
        colors = {
            NotificationType.INFO: "#2196F3",
            NotificationType.SUCCESS: "#4CAF50",
            NotificationType.WARNING: "#FF9800",
            NotificationType.ERROR: "#F44336",
            NotificationType.CELEBRATION: "#9C27B0"
        }
        
        color = colors.get(self.notification_type, "#2196F3")
        
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {color};
                color: white;
                padding: 12px 20px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 500;
            }}
        """)
        
        # Position at bottom right of parent
        self.setAlignment(Qt.AlignCenter)
        self.adjustSize()
        self._position_toast()
        
        # Initially hidden
        self.setWindowOpacity(0)
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
    
    def _position_toast(self):
        """Position toast at bottom right"""
        if self.parent():
            parent_rect = self.parent().geometry()
            x = parent_rect.right() - self.width() - 20
            y = parent_rect.bottom() - self.height() - 20
            self.move(x, y)
    
    def show(self, duration: int = 3000):
        """Show toast with fade in/out animation"""
        super().show()
        
        # Fade in
        self.fade_in = QPropertyAnimation(self, b"windowOpacity")
        self.fade_in.setDuration(300)
        self.fade_in.setStartValue(0)
        self.fade_in.setEndValue(0.95)
        self.fade_in.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_in.start()
        
        # Schedule fade out
        QTimer.singleShot(duration, self._fade_out)
    
    def _fade_out(self):
        """Fade out animation"""
        self.fade_out = QPropertyAnimation(self, b"windowOpacity")
        self.fade_out.setDuration(300)
        self.fade_out.setStartValue(0.95)
        self.fade_out.setEndValue(0)
        self.fade_out.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_out.finished.connect(self.close)
        self.fade_out.start()
