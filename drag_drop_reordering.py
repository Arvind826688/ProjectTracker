#!/usr/bin/env python3
"""
Drag & Drop Reordering Module
Implements drag and drop functionality for project cards with visual feedback,
animated drop zones, and support for reordering within sections and between sections.

Features:
- Drag cards to reorder within sections
- Drag between sections to change progress category
- Visual drop zones with animated feedback
- Smooth animations during drag operations
- Auto-scroll during drag
- Drop preview indicators
"""

from PySide6.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QLabel, QScrollArea,
    QApplication, QStyle
)
from PySide6.QtCore import (
    Qt, Signal, QPoint, QRect, QMimeData, QByteArray,
    QPropertyAnimation, QEasingCurve, QTimer
)
from PySide6.QtGui import (
    QDrag, QPainter, QColor, QPen, QPixmap, QCursor,
    QPainterPath, QLinearGradient
)
import json


class DraggableProjectCard(QFrame):
    """
    Project card that supports drag operations
    """
    
    drag_started = Signal(str)  # project_id
    dropped = Signal(str, str, int)  # project_id, target_section, position
    
    def __init__(self, project_id: str, project_name: str, section: str, parent=None):
        super().__init__(parent)
        self.project_id = project_id
        self.project_name = project_name
        self.section = section  # 'upcoming', 'active', 'completed'
        self.is_dragging = False
        self.drag_start_position = QPoint()
        
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        self.setMinimumHeight(80)
        self.setAcceptDrops(True)
        
        # Visual feedback
        self.is_drag_over = False
        self.drop_position = None  # 'above' or 'below'
        
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        self.name_label = QLabel(self.project_name)
        self.name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(self.name_label)
        
        # Add drag handle indicator
        self.drag_handle = QLabel("⋮⋮")
        self.drag_handle.setStyleSheet("color: gray; font-size: 18px;")
        self.drag_handle.setCursor(Qt.OpenHandCursor)
        layout.addWidget(self.drag_handle)
    
    def mousePressEvent(self, event):
        """Handle mouse press for drag initiation"""
        if event.button() == Qt.LeftButton:
            self.drag_start_position = event.pos()
            self.drag_handle.setCursor(Qt.ClosedHandCursor)
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for dragging"""
        if not (event.buttons() & Qt.LeftButton):
            return
        
        # Check if we've moved enough to start drag
        if (event.pos() - self.drag_start_position).manhattanLength() < QApplication.startDragDistance():
            return
        
        self._start_drag()
    
    def mouseReleaseEvent(self, event):
        """Handle mouse release"""
        self.drag_handle.setCursor(Qt.OpenHandCursor)
    
    def _start_drag(self):
        """Start drag operation"""
        self.is_dragging = True
        self.drag_started.emit(self.project_id)
        
        # Create drag object
        drag = QDrag(self)
        mime_data = QMimeData()
        
        # Store project data in MIME data
        drag_data = {
            'project_id': self.project_id,
            'project_name': self.project_name,
            'source_section': self.section
        }
        mime_data.setData('application/x-projectcard', 
                         QByteArray(json.dumps(drag_data).encode()))
        drag.setMimeData(mime_data)
        
        # Create drag preview
        pixmap = self._create_drag_preview()
        drag.setPixmap(pixmap)
        drag.setHotSpot(QPoint(pixmap.width() // 2, pixmap.height() // 2))
        
        # Set cursor
        drag.setDragCursor(QPixmap(), Qt.MoveAction)
        
        # Execute drag
        result = drag.exec(Qt.MoveAction)
        
        self.is_dragging = False
        self.setStyleSheet("")
    
    def _create_drag_preview(self) -> QPixmap:
        """Create a preview image for dragging"""
        # Create pixmap
        pixmap = QPixmap(self.size())
        pixmap.fill(Qt.transparent)
        
        # Render widget to pixmap with transparency
        painter = QPainter(pixmap)
        painter.setOpacity(0.7)
        self.render(painter)
        painter.end()
        
        return pixmap
    
    def dragEnterEvent(self, event):
        """Handle drag enter"""
        if event.mimeData().hasFormat('application/x-projectcard'):
            # Don't accept drop on ourselves
            drag_data = json.loads(
                event.mimeData().data('application/x-projectcard').data().decode()
            )
            if drag_data['project_id'] != self.project_id:
                event.acceptProposedAction()
                self.is_drag_over = True
                self.update()
        else:
            event.ignore()
    
    def dragMoveEvent(self, event):
        """Handle drag move to determine drop position"""
        if event.mimeData().hasFormat('application/x-projectcard'):
            # Determine if drop should be above or below
            y_pos = event.pos().y()
            mid_point = self.height() / 2
            
            self.drop_position = 'above' if y_pos < mid_point else 'below'
            self.update()
            event.acceptProposedAction()
        else:
            event.ignore()
    
    def dragLeaveEvent(self, event):
        """Handle drag leave"""
        self.is_drag_over = False
        self.drop_position = None
        self.update()
    
    def dropEvent(self, event):
        """Handle drop event"""
        if event.mimeData().hasFormat('application/x-projectcard'):
            drag_data = json.loads(
                event.mimeData().data('application/x-projectcard').data().decode()
            )
            
            # Calculate position
            position = self._calculate_drop_position()
            
            self.dropped.emit(drag_data['project_id'], self.section, position)
            event.acceptProposedAction()
            
            self.is_drag_over = False
            self.drop_position = None
            self.update()
        else:
            event.ignore()
    
    def _calculate_drop_position(self) -> int:
        """Calculate the drop position index"""
        # This will be calculated by the parent container
        # For now, return 0
        return 0
    
    def paintEvent(self, event):
        """Custom paint for visual feedback"""
        super().paintEvent(event)
        
        if self.is_drag_over and self.drop_position:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            
            # Draw drop indicator
            pen = QPen(QColor(76, 175, 80), 3)
            painter.setPen(pen)
            
            if self.drop_position == 'above':
                # Draw line at top
                painter.drawLine(0, 2, self.width(), 2)
            else:
                # Draw line at bottom
                painter.drawLine(0, self.height() - 2, self.width(), self.height() - 2)
            
            painter.end()


class DropZone(QFrame):
    """
    Visual drop zone indicator for empty sections or between cards
    """
    
    drop_received = Signal(str, str)  # project_id, section
    
    def __init__(self, section: str, parent=None):
        super().__init__(parent)
        self.section = section
        self.is_active = False
        
        self.setAcceptDrops(True)
        self.setMinimumHeight(60)
        self.setFrameStyle(QFrame.StyledPanel)
        self.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: 2px dashed #CCCCCC;
                border-radius: 8px;
            }
        """)
        
        # Animation for pulse effect
        self.pulse_animation = QPropertyAnimation(self, b"maximumHeight")
        self.pulse_animation.setDuration(600)
        self.pulse_animation.setStartValue(60)
        self.pulse_animation.setEndValue(80)
        self.pulse_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.pulse_animation.setLoopCount(-1)  # Infinite loop
        
        layout = QVBoxLayout(self)
        self.label = QLabel("Drop here")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("color: gray; font-style: italic;")
        layout.addWidget(self.label)
    
    def dragEnterEvent(self, event):
        """Handle drag enter"""
        if event.mimeData().hasFormat('application/x-projectcard'):
            event.acceptProposedAction()
            self.is_active = True
            self.setStyleSheet("""
                QFrame {
                    background-color: rgba(76, 175, 80, 0.1);
                    border: 2px dashed #4CAF50;
                    border-radius: 8px;
                }
            """)
            self.pulse_animation.start()
        else:
            event.ignore()
    
    def dragLeaveEvent(self, event):
        """Handle drag leave"""
        self.is_active = False
        self.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: 2px dashed #CCCCCC;
                border-radius: 8px;
            }
        """)
        self.pulse_animation.stop()
        self.setMaximumHeight(60)
    
    def dropEvent(self, event):
        """Handle drop"""
        if event.mimeData().hasFormat('application/x-projectcard'):
            drag_data = json.loads(
                event.mimeData().data('application/x-projectcard').data().decode()
            )
            
            self.drop_received.emit(drag_data['project_id'], self.section)
            event.acceptProposedAction()
            
            self.is_active = False
            self.setStyleSheet("""
                QFrame {
                    background-color: transparent;
                    border: 2px dashed #CCCCCC;
                    border-radius: 8px;
                }
            """)
            self.pulse_animation.stop()
            self.setMaximumHeight(60)
        else:
            event.ignore()


class DraggableSection(QWidget):
    """
    Container section that manages draggable cards
    """
    
    card_reordered = Signal(str, int, int)  # section, old_index, new_index
    card_moved = Signal(str, str, str)  # project_id, from_section, to_section
    
    def __init__(self, section_name: str, parent=None):
        super().__init__(parent)
        self.section_name = section_name
        self.cards = []
        
        self.setAcceptDrops(True)
        
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(8)
        
        # Add drop zone for empty section
        self.drop_zone = DropZone(section_name)
        self.drop_zone.drop_received.connect(self._handle_drop_zone)
        self.layout.addWidget(self.drop_zone)
        
        self.layout.addStretch()
    
    def add_card(self, card: DraggableProjectCard, index: int = -1):
        """Add a card to the section"""
        card.dropped.connect(self._handle_card_drop)
        
        if index < 0 or index >= len(self.cards):
            self.cards.append(card)
            self.layout.insertWidget(len(self.cards), card)
        else:
            self.cards.insert(index, card)
            self.layout.insertWidget(index + 1, card)  # +1 for drop zone
        
        # Hide drop zone if we have cards
        self.drop_zone.setVisible(len(self.cards) == 0)
    
    def remove_card(self, project_id: str) -> DraggableProjectCard:
        """Remove and return a card"""
        for i, card in enumerate(self.cards):
            if card.project_id == project_id:
                self.cards.pop(i)
                card.setParent(None)
                
                # Show drop zone if empty
                self.drop_zone.setVisible(len(self.cards) == 0)
                return card
        return None
    
    def _handle_card_drop(self, project_id: str, target_section: str, position: int):
        """Handle drop event on a card"""
        # Find the card that was dropped on
        target_card = None
        target_index = 0
        
        for i, card in enumerate(self.cards):
            if card == self.sender():
                target_card = card
                target_index = i
                break
        
        if target_section == self.section_name:
            # Reordering within same section
            source_card = self.remove_card(project_id)
            if source_card:
                # Adjust position based on drop indicator
                if target_card and target_card.drop_position == 'below':
                    target_index += 1
                
                self.add_card(source_card, target_index)
        else:
            # Moving to different section
            self.card_moved.emit(project_id, 
                               self._get_source_section(project_id),
                               target_section)
    
    def _handle_drop_zone(self, project_id: str, section: str):
        """Handle drop on the empty section drop zone"""
        if section == self.section_name:
            self.card_moved.emit(project_id, 
                               self._get_source_section(project_id),
                               section)
    
    def _get_source_section(self, project_id: str) -> str:
        """Get the source section for a project"""
        # This should be tracked by the parent application
        # For now, return empty string
        return ""
    
    def dragEnterEvent(self, event):
        """Handle drag enter on section"""
        if event.mimeData().hasFormat('application/x-projectcard'):
            event.acceptProposedAction()
    
    def dragMoveEvent(self, event):
        """Handle drag move"""
        if event.mimeData().hasFormat('application/x-projectcard'):
            event.acceptProposedAction()
    
    def dropEvent(self, event):
        """Handle drop on section background"""
        if event.mimeData().hasFormat('application/x-projectcard'):
            drag_data = json.loads(
                event.mimeData().data('application/x-projectcard').data().decode()
            )
            
            # Add to end of section
            self.card_moved.emit(drag_data['project_id'],
                               drag_data['source_section'],
                               self.section_name)
            event.acceptProposedAction()


class AutoScrollArea(QScrollArea):
    """
    Scroll area with auto-scroll during drag operations
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.auto_scroll_margin = 50
        self.auto_scroll_speed = 10
        self.auto_scroll_timer = QTimer(self)
        self.auto_scroll_timer.timeout.connect(self._auto_scroll)
        self.auto_scroll_direction = 0  # -1 for up, 1 for down, 0 for none
    
    def dragMoveEvent(self, event):
        """Handle drag move with auto-scroll"""
        super().dragMoveEvent(event)
        
        # Check if we need to auto-scroll
        y_pos = event.pos().y()
        
        if y_pos < self.auto_scroll_margin:
            # Scroll up
            self.auto_scroll_direction = -1
            if not self.auto_scroll_timer.isActive():
                self.auto_scroll_timer.start(50)
        elif y_pos > self.height() - self.auto_scroll_margin:
            # Scroll down
            self.auto_scroll_direction = 1
            if not self.auto_scroll_timer.isActive():
                self.auto_scroll_timer.start(50)
        else:
            # Stop auto-scroll
            self.auto_scroll_direction = 0
            self.auto_scroll_timer.stop()
    
    def dragLeaveEvent(self, event):
        """Stop auto-scroll on drag leave"""
        super().dragLeaveEvent(event)
        self.auto_scroll_timer.stop()
    
    def dropEvent(self, event):
        """Stop auto-scroll on drop"""
        super().dropEvent(event)
        self.auto_scroll_timer.stop()
    
    def _auto_scroll(self):
        """Perform auto-scroll"""
        scrollbar = self.verticalScrollBar()
        current_value = scrollbar.value()
        
        if self.auto_scroll_direction == -1:
            # Scroll up
            scrollbar.setValue(current_value - self.auto_scroll_speed)
        elif self.auto_scroll_direction == 1:
            # Scroll down
            scrollbar.setValue(current_value + self.auto_scroll_speed)


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication, QMainWindow, QHBoxLayout, QWidget, QGroupBox
    
    app = QApplication(sys.argv)
    
    window = QMainWindow()
    window.setWindowTitle("Drag & Drop Demo")
    window.setMinimumSize(1200, 800)
    
    central = QWidget()
    window.setCentralWidget(central)
    
    main_layout = QHBoxLayout(central)
    
    # Create three sections
    for section_name in ['Upcoming', 'Active', 'Completed']:
        group = QGroupBox(section_name)
        group_layout = QVBoxLayout(group)
        
        scroll = AutoScrollArea()
        scroll.setWidgetResizable(True)
        
        section = DraggableSection(section_name.lower())
        scroll.setWidget(section)
        
        group_layout.addWidget(scroll)
        main_layout.addWidget(group)
        
        # Add sample cards
        for i in range(5):
            card = DraggableProjectCard(
                f"{section_name.lower()}_{i}",
                f"Project {i+1}",
                section_name.lower()
            )
            section.add_card(card)
    
    window.show()
    sys.exit(app.exec())
