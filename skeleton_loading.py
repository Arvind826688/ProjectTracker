#!/usr/bin/env python3
"""
Skeleton Loading Module for Project Tracker
Implements skeleton UI with shimmer effects for perceived performance

Features:
- Skeleton project cards during data loading
- Shimmer animation effects
- Progressive loading states
- Smooth transitions from skeleton to actual content
- Customizable skeleton shapes
"""

from typing import Optional, List
import math

try:
    from PySide6.QtWidgets import (
        QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel
    )
    from PySide6.QtCore import (
        Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, Property, Signal
    )
    from PySide6.QtGui import (
        QPainter, QColor, QLinearGradient, QPaintEvent, QBrush, QPen
    )
except ImportError:
    print("ERROR: PySide6 not installed. Install with: pip install PySide6")
    raise


class SkeletonWidget(QWidget):
    """
    Base skeleton widget with shimmer effect animation
    """
    
    def __init__(self, width: int = 200, height: int = 20, 
                 base_color: str = "#2D2D2D", 
                 shimmer_color: str = "#404040",
                 parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setMinimumSize(width, height)
        self.setMaximumHeight(height)
        
        self.base_color = QColor(base_color)
        self.shimmer_color = QColor(shimmer_color)
        self._shimmer_position = 0.0
        
        # Animation setup
        self.animation = QPropertyAnimation(self, b"shimmerPosition")
        self.animation.setDuration(1500)  # 1.5 seconds
        self.animation.setStartValue(-1.0)
        self.animation.setEndValue(2.0)
        self.animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.animation.setLoopCount(-1)  # Infinite loop
        self.animation.start()
    
    def get_shimmer_position(self) -> float:
        return self._shimmer_position
    
    def set_shimmer_position(self, position: float):
        self._shimmer_position = position
        self.update()
    
    shimmerPosition = Property(float, get_shimmer_position, set_shimmer_position)
    
    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw base rectangle
        rect = self.rect()
        painter.fillRect(rect, self.base_color)
        
        # Create shimmer gradient
        gradient = QLinearGradient(
            rect.width() * self._shimmer_position, 0,
            rect.width() * (self._shimmer_position + 0.5), 0
        )
        
        gradient.setColorAt(0, QColor(self.base_color))
        gradient.setColorAt(0.5, self.shimmer_color)
        gradient.setColorAt(1, QColor(self.base_color))
        
        # Draw shimmer overlay
        painter.fillRect(rect, QBrush(gradient))
        
        # Round corners
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(self.base_color))
    
    def stop_animation(self):
        """Stop the shimmer animation"""
        self.animation.stop()


class SkeletonProjectCard(QFrame):
    """
    Skeleton representation of a project card
    Mimics the layout of actual project cards
    """
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        self.setObjectName("skeletonCard")
        self._init_ui()
        self._apply_styling()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        
        # Title skeleton
        title_layout = QHBoxLayout()
        self.title_skeleton = SkeletonWidget(300, 24)
        title_layout.addWidget(self.title_skeleton)
        title_layout.addStretch()
        
        # Buttons skeleton
        button1 = SkeletonWidget(30, 30)
        button2 = SkeletonWidget(30, 30)
        title_layout.addWidget(button1)
        title_layout.addWidget(button2)
        layout.addLayout(title_layout)
        
        # Tags skeleton
        tags_layout = QHBoxLayout()
        tag1 = SkeletonWidget(60, 16)
        tag2 = SkeletonWidget(80, 16)
        tags_layout.addWidget(tag1)
        tags_layout.addWidget(tag2)
        tags_layout.addStretch()
        layout.addLayout(tags_layout)
        
        # Info row skeleton
        info_layout = QHBoxLayout()
        category = SkeletonWidget(100, 18)
        time = SkeletonWidget(60, 18)
        deadline = SkeletonWidget(80, 18)
        info_layout.addWidget(category)
        info_layout.addWidget(time)
        info_layout.addStretch()
        info_layout.addWidget(deadline)
        layout.addLayout(info_layout)
        
        # Progress bar skeleton
        self.progress_skeleton = SkeletonWidget(400, 20)
        layout.addWidget(self.progress_skeleton)
        
        # Controls skeleton
        controls_layout = QHBoxLayout()
        btn_minus = SkeletonWidget(60, 32)
        btn_plus = SkeletonWidget(60, 32)
        input_field = SkeletonWidget(80, 32)
        controls_layout.addWidget(btn_minus)
        controls_layout.addWidget(btn_plus)
        controls_layout.addWidget(input_field)
        controls_layout.addStretch()
        layout.addLayout(controls_layout)
    
    def _apply_styling(self):
        stylesheet = """
            #skeletonCard {
                background-color: #2D2D2D;
                border: 1px solid #404040;
                border-radius: 10px;
                padding: 12px;
                margin: 5px;
            }
        """
        self.setStyleSheet(stylesheet)
    
    def stop_animations(self):
        """Stop all skeleton animations"""
        for child in self.findChildren(SkeletonWidget):
            child.stop_animation()


class SkeletonList(QWidget):
    """
    Container for multiple skeleton cards
    Simulates loading a list of projects
    """
    
    loading_complete = Signal()
    
    def __init__(self, count: int = 3, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.skeleton_cards: List[SkeletonProjectCard] = []
        self._init_ui(count)
    
    def _init_ui(self, count: int):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        for i in range(count):
            card = SkeletonProjectCard()
            self.skeleton_cards.append(card)
            layout.addWidget(card)
        
        layout.addStretch()
    
    def start_progressive_load(self, delay_ms: int = 500):
        """
        Simulate progressive loading by showing cards one by one
        
        Args:
            delay_ms: Delay between showing each card in milliseconds
        """
        for i, card in enumerate(self.skeleton_cards):
            card.hide()
            QTimer.singleShot(i * delay_ms, card.show)
    
    def stop_all_animations(self):
        """Stop animations on all skeleton cards"""
        for card in self.skeleton_cards:
            card.stop_animations()
    
    def fade_out_and_remove(self):
        """Fade out skeleton cards and emit completion signal"""
        self.stop_all_animations()
        # Simple hide (could add fade animation here)
        self.hide()
        self.loading_complete.emit()


class LoadingStateManager:
    """
    Manages loading states and transitions between skeleton and actual content
    """
    
    def __init__(self):
        self.is_loading = False
        self.skeleton_widget: Optional[SkeletonList] = None
    
    def show_loading(self, parent_widget: QWidget, count: int = 3) -> SkeletonList:
        """
        Show skeleton loading UI
        
        Args:
            parent_widget: Parent widget to add skeleton to
            count: Number of skeleton cards to show
            
        Returns:
            SkeletonList widget instance
        """
        self.is_loading = True
        self.skeleton_widget = SkeletonList(count, parent_widget)
        self.skeleton_widget.start_progressive_load()
        return self.skeleton_widget
    
    def hide_loading(self):
        """Hide skeleton loading UI"""
        if self.skeleton_widget:
            self.skeleton_widget.fade_out_and_remove()
            self.skeleton_widget = None
        self.is_loading = False
    
    def transition_to_content(self, skeleton_widget: SkeletonList, 
                             content_widget: QWidget, 
                             duration_ms: int = 300):
        """
        Smooth transition from skeleton to actual content
        
        Args:
            skeleton_widget: Skeleton widget to fade out
            content_widget: Actual content widget to fade in
            duration_ms: Transition duration in milliseconds
        """
        # Stop skeleton animations
        skeleton_widget.stop_all_animations()
        
        # Hide skeleton
        QTimer.singleShot(duration_ms, skeleton_widget.hide)
        
        # Show content (could add fade-in animation)
        content_widget.hide()
        QTimer.singleShot(duration_ms, content_widget.show)
        
        self.is_loading = False


class SkeletonButton(SkeletonWidget):
    """Skeleton for button elements"""
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(100, 36, parent=parent)


class SkeletonText(SkeletonWidget):
    """Skeleton for text elements"""
    def __init__(self, width: int = 200, parent: Optional[QWidget] = None):
        super().__init__(width, 16, parent=parent)


class SkeletonCircle(QWidget):
    """Circular skeleton (for avatars, icons, etc.)"""
    
    def __init__(self, diameter: int = 40, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setFixedSize(diameter, diameter)
        self.base_color = QColor("#2D2D2D")
        self.shimmer_color = QColor("#404040")
        self._shimmer_position = 0.0
        
        self.animation = QPropertyAnimation(self, b"shimmerPosition")
        self.animation.setDuration(1500)
        self.animation.setStartValue(-1.0)
        self.animation.setEndValue(2.0)
        self.animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.animation.setLoopCount(-1)
        self.animation.start()
    
    def get_shimmer_position(self) -> float:
        return self._shimmer_position
    
    def set_shimmer_position(self, position: float):
        self._shimmer_position = position
        self.update()
    
    shimmerPosition = Property(float, get_shimmer_position, set_shimmer_position)
    
    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw base circle
        rect = self.rect()
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(self.base_color))
        painter.drawEllipse(rect)
        
        # Create shimmer gradient
        gradient = QLinearGradient(
            rect.width() * self._shimmer_position, 0,
            rect.width() * (self._shimmer_position + 0.5), 0
        )
        gradient.setColorAt(0, QColor(self.base_color))
        gradient.setColorAt(0.5, self.shimmer_color)
        gradient.setColorAt(1, QColor(self.base_color))
        
        # Draw shimmer overlay
        painter.setBrush(QBrush(gradient))
        painter.drawEllipse(rect)


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    print("Skeleton Loading System - Usage Example")
    print("=======================================")
    print()
    print("Integration Instructions:")
    print("-" * 50)
    print("1. Import LoadingStateManager")
    print("2. Create instance: loading_mgr = LoadingStateManager()")
    print("3. Before loading data:")
    print("   skeleton = loading_mgr.show_loading(container_widget, count=5)")
    print("4. After data loads:")
    print("   loading_mgr.transition_to_content(skeleton, actual_content)")
    print()
    print("Components:")
    print("  - SkeletonProjectCard: Full project card skeleton")
    print("  - SkeletonButton: Button skeleton")
    print("  - SkeletonText: Text line skeleton")
    print("  - SkeletonCircle: Circular skeleton for avatars")
    print("  - SkeletonList: Container for multiple skeletons")
