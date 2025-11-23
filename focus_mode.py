#!/usr/bin/env python3
"""
Focus Mode Module
Provides distraction-free mode for single project concentration

Features:
- Single project spotlight view
- Fullscreen timer overlay
- Distraction-free interface
- Session statistics
- Ambient background options
"""

import sys
from datetime import datetime, timedelta
from typing import Optional

try:
    from PySide6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
        QProgressBar, QTextEdit, QListWidget, QListWidgetItem,
        QFrame, QDialog, QCheckBox, QSpinBox, QComboBox, QGroupBox,
        QApplication, QMessageBox
    )
    from PySide6.QtCore import Qt, QTimer, Signal, QSize, QPropertyAnimation, QEasingCurve
    from PySide6.QtGui import QFont, QPalette, QColor, QPainter, QLinearGradient, QBrush
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)


class FocusModeTimer(QWidget):
    """
    Fullscreen overlay timer for focus sessions
    """
    
    session_complete = Signal(int)
    session_cancelled = Signal()
    
    def __init__(self, duration_minutes: int = 25, parent=None):
        super().__init__(parent)
        self.duration_minutes = duration_minutes
        self.remaining_seconds = duration_minutes * 60
        self.is_running = False
        self.session_start_time = None
        
        # Make this a fullscreen overlay
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self._init_ui()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)
    
    def _init_ui(self):
        """Initialize UI components"""
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(30, 30, 30, 240);
            }
            QLabel {
                color: white;
            }
            QPushButton {
                background-color: rgba(60, 60, 60, 200);
                color: white;
                border: 2px solid rgba(80, 80, 80, 150);
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(80, 80, 80, 200);
            }
            #timerDisplay {
                font-size: 96px;
                font-weight: bold;
                color: #4CAF50;
            }
            #sessionInfo {
                font-size: 18px;
                color: #B0B0B0;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(30)
        
        # Timer display
        self.time_label = QLabel(self._format_time(self.remaining_seconds))
        self.time_label.setObjectName("timerDisplay")
        self.time_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.time_label)
        
        # Session info
        self.info_label = QLabel(f"Focus Session - {self.duration_minutes} minutes")
        self.info_label.setObjectName("sessionInfo")
        self.info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.info_label)
        
        # Progress circle/bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(self.duration_minutes * 60)
        self.progress_bar.setValue(self.remaining_seconds)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setMaximumWidth(600)
        self.progress_bar.setMinimumHeight(20)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid rgba(60, 60, 60, 150);
                border-radius: 10px;
                background-color: rgba(40, 40, 40, 150);
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4CAF50, stop:1 #66BB6A);
                border-radius: 8px;
            }
        """)
        layout.addWidget(self.progress_bar, 0, Qt.AlignCenter)
        
        # Controls
        controls = QHBoxLayout()
        controls.setSpacing(15)
        
        self.start_btn = QPushButton("▶️ Start")
        self.start_btn.clicked.connect(self.start)
        controls.addWidget(self.start_btn)
        
        self.pause_btn = QPushButton("⏸️ Pause")
        self.pause_btn.clicked.connect(self.pause)
        self.pause_btn.setEnabled(False)
        controls.addWidget(self.pause_btn)
        
        self.stop_btn = QPushButton("⏹️ Stop")
        self.stop_btn.clicked.connect(self.stop)
        controls.addWidget(self.stop_btn)
        
        layout.addLayout(controls)
        
        # Instruction hint
        hint = QLabel("Press ESC to exit focus mode")
        hint.setStyleSheet("color: #808080; font-size: 12px;")
        hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint)
    
    def _format_time(self, seconds: int) -> str:
        """Format seconds as MM:SS"""
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins:02d}:{secs:02d}"
    
    def _tick(self):
        """Timer tick handler"""
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.time_label.setText(self._format_time(self.remaining_seconds))
            self.progress_bar.setValue(self.remaining_seconds)
        else:
            self._complete_session()
    
    def start(self):
        """Start the timer"""
        if not self.is_running:
            self.is_running = True
            if self.session_start_time is None:
                self.session_start_time = datetime.now()
            self.timer.start(1000)
            self.start_btn.setEnabled(False)
            self.pause_btn.setEnabled(True)
            self.info_label.setText("Stay focused...")
    
    def pause(self):
        """Pause the timer"""
        if self.is_running:
            self.is_running = False
            self.timer.stop()
            self.start_btn.setEnabled(True)
            self.pause_btn.setEnabled(False)
            self.info_label.setText("Paused - Take a breath")
    
    def stop(self):
        """Stop the timer and exit"""
        reply = QMessageBox.question(
            self, 'Stop Session',
            'Are you sure you want to stop the focus session?',
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.timer.stop()
            self.session_cancelled.emit()
            self.close()
    
    def _complete_session(self):
        """Handle session completion"""
        self.timer.stop()
        self.is_running = False
        elapsed_minutes = self.duration_minutes
        self.session_complete.emit(elapsed_minutes)
        
        # Celebration animation
        self.time_label.setText("🎉 Complete!")
        self.info_label.setText(f"Great job! {elapsed_minutes} minutes of focused work")
        
        QApplication.beep()
        
        # Auto-close after 3 seconds
        QTimer.singleShot(3000, self.close)
    
    def keyPressEvent(self, event):
        """Handle key presses"""
        if event.key() == Qt.Key_Escape:
            self.stop()
        else:
            super().keyPressEvent(event)
    
    def showEvent(self, event):
        """Center on screen when shown"""
        super().showEvent(event)
        screen_geometry = QApplication.primaryScreen().geometry()
        self.setGeometry(screen_geometry)


class FocusModeWidget(QWidget):
    """
    Single project focus view with minimal distractions
    """
    
    exit_focus_mode = Signal()
    
    def __init__(self, project, parent=None):
        super().__init__(parent)
        self.project = project
        self.timer_overlay = None
        self._init_ui()
    
    def _init_ui(self):
        """Initialize focus mode UI"""
        self.setStyleSheet("""
            QWidget {
                background-color: #1A1A1A;
                color: #E0E0E0;
            }
            #projectTitle {
                font-size: 36px;
                font-weight: bold;
                color: #4CAF50;
                padding: 20px;
            }
            #projectDescription {
                font-size: 16px;
                color: #B0B0B0;
                padding: 10px;
                background-color: #252525;
                border-radius: 8px;
                border: 1px solid #303030;
            }
            QProgressBar {
                border: 2px solid #303030;
                border-radius: 10px;
                text-align: center;
                background-color: #252525;
                min-height: 30px;
                font-size: 14px;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4CAF50, stop:1 #66BB6A);
                border-radius: 8px;
            }
            QPushButton {
                background-color: #2D2D2D;
                color: #E0E0E0;
                border: 1px solid #404040;
                padding: 12px 24px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3D3D3D;
            }
            #focusButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 15px 30px;
                font-size: 16px;
            }
            #focusButton:hover {
                background-color: #5CBF60;
            }
            QListWidget {
                background-color: #252525;
                border: 1px solid #303030;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 4px;
            }
            QListWidget::item:hover {
                background-color: #2D2D2D;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 30, 50, 30)
        layout.setSpacing(20)
        
        # Header with exit button
        header = QHBoxLayout()
        
        title = QLabel(self.project.name)
        title.setObjectName("projectTitle")
        header.addWidget(title)
        
        header.addStretch()
        
        exit_btn = QPushButton("✕ Exit Focus Mode")
        exit_btn.clicked.connect(self._exit_focus_mode)
        header.addWidget(exit_btn)
        
        layout.addLayout(header)
        
        # Project description
        if self.project.description:
            desc = QLabel(self.project.description)
            desc.setObjectName("projectDescription")
            desc.setWordWrap(True)
            desc.setMaximumHeight(100)
            layout.addWidget(desc)
        
        # Progress section
        progress_group = QGroupBox("📊 Progress")
        progress_layout = QVBoxLayout()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(self.project.progress)
        self.progress_bar.setFormat(f"{self.project.progress}% Complete")
        progress_layout.addWidget(self.progress_bar)
        
        progress_controls = QHBoxLayout()
        minus_btn = QPushButton("-5%")
        minus_btn.clicked.connect(lambda: self._adjust_progress(-5))
        progress_controls.addWidget(minus_btn)
        
        plus_btn = QPushButton("+5%")
        plus_btn.clicked.connect(lambda: self._adjust_progress(5))
        progress_controls.addWidget(plus_btn)
        
        complete_btn = QPushButton("✓ Mark Complete")
        complete_btn.clicked.connect(lambda: self._adjust_progress(100 - self.project.progress))
        progress_controls.addWidget(complete_btn)
        
        progress_layout.addLayout(progress_controls)
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # Sub-tasks section
        if self.project.sub_tasks:
            tasks_group = QGroupBox(f"✓ Tasks ({self._completed_tasks_count()}/{len(self.project.sub_tasks)})")
            tasks_layout = QVBoxLayout()
            
            self.tasks_list = QListWidget()
            self._populate_tasks()
            self.tasks_list.itemChanged.connect(self._on_task_toggled)
            tasks_layout.addWidget(self.tasks_list)
            
            tasks_group.setLayout(tasks_layout)
            layout.addWidget(tasks_group)
        
        # Focus session launcher
        focus_group = QGroupBox("🎯 Focus Session")
        focus_layout = QVBoxLayout()
        
        session_controls = QHBoxLayout()
        
        session_controls.addWidget(QLabel("Duration:"))
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(5, 120)
        self.duration_spin.setValue(25)
        self.duration_spin.setSuffix(" minutes")
        session_controls.addWidget(self.duration_spin)
        
        session_controls.addStretch()
        
        start_focus_btn = QPushButton("🚀 Start Focus Session")
        start_focus_btn.setObjectName("focusButton")
        start_focus_btn.clicked.connect(self._start_focus_session)
        session_controls.addWidget(start_focus_btn)
        
        focus_layout.addLayout(session_controls)
        
        # Session stats
        total_time = self.project.get_total_time_minutes()
        if total_time > 0:
            stats_label = QLabel(f"⏱️ Total time logged: {total_time} minutes ({total_time/60:.1f} hours)")
            stats_label.setStyleSheet("color: #808080; font-size: 12px;")
            focus_layout.addWidget(stats_label)
        
        focus_group.setLayout(focus_layout)
        layout.addWidget(focus_group)
        
        layout.addStretch()
        
        # Keyboard shortcuts hint
        hint = QLabel("💡 Tip: Use this mode to eliminate distractions and focus on a single project")
        hint.setStyleSheet("color: #606060; font-size: 11px; font-style: italic;")
        hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint)
    
    def _populate_tasks(self):
        """Populate sub-tasks list"""
        self.tasks_list.clear()
        for task in self.project.sub_tasks:
            item = QListWidgetItem(task.name)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Checked if task.completed else Qt.Unchecked)
            item.setData(Qt.UserRole, task.id)
            self.tasks_list.addItem(item)
    
    def _completed_tasks_count(self) -> int:
        """Count completed tasks"""
        return sum(1 for task in self.project.sub_tasks if task.completed)
    
    def _on_task_toggled(self, item: QListWidgetItem):
        """Handle task checkbox toggle"""
        task_id = item.data(Qt.UserRole)
        task = next((t for t in self.project.sub_tasks if t.id == task_id), None)
        if task:
            task.completed = item.checkState() == Qt.Checked
            self.project.calculate_progress_from_subtasks()
            self._refresh_display()
    
    def _adjust_progress(self, delta: int):
        """Adjust project progress"""
        new_progress = max(0, min(100, self.project.progress + delta))
        self.project.update_progress(new_progress)
        self._refresh_display()
    
    def _refresh_display(self):
        """Refresh UI after changes"""
        self.progress_bar.setValue(self.project.progress)
        self.progress_bar.setFormat(f"{self.project.progress}% Complete")
    
    def _start_focus_session(self):
        """Start fullscreen focus timer"""
        duration = self.duration_spin.value()
        self.timer_overlay = FocusModeTimer(duration, self)
        self.timer_overlay.session_complete.connect(self._on_session_complete)
        self.timer_overlay.session_cancelled.connect(self._on_session_cancelled)
        self.timer_overlay.showFullScreen()
    
    def _on_session_complete(self, duration_minutes: int):
        """Handle completed focus session"""
        from project_tracker_enhanced import TimeEntry
        entry = TimeEntry(duration_minutes)
        entry.note = f"Focus session - {duration_minutes} minutes"
        self.project.time_entries.append(entry)
        
        QMessageBox.information(
            self,
            "Session Complete",
            f"Great work! You focused for {duration_minutes} minutes.\n"
            f"Total time: {self.project.get_total_time_minutes()} minutes"
        )
    
    def _on_session_cancelled(self):
        """Handle cancelled focus session"""
        pass  # Just return to focus mode
    
    def _exit_focus_mode(self):
        """Exit focus mode"""
        self.exit_focus_mode.emit()


class FocusModeDialog(QDialog):
    """
    Dialog wrapper for focus mode
    """
    
    def __init__(self, project, parent=None):
        super().__init__(parent)
        self.project = project
        self.setWindowTitle(f"Focus Mode - {project.name}")
        self.setModal(False)
        self.setWindowFlags(Qt.Window)
        
        # Make it maximized
        self.showMaximized()
        
        self._init_ui()
    
    def _init_ui(self):
        """Initialize dialog UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.focus_widget = FocusModeWidget(self.project, self)
        self.focus_widget.exit_focus_mode.connect(self.accept)
        layout.addWidget(self.focus_widget)


def show_focus_mode(project, parent=None):
    """
    Show focus mode for a project
    
    Args:
        project: Project object to focus on
        parent: Parent widget
    
    Returns:
        QDialog.DialogCode
    """
    dialog = FocusModeDialog(project, parent)
    return dialog.exec()
