#!/usr/bin/env python3
"""
Project Card Widget - Production Ready
Comprehensive project display with all interactions
"""

import sys
from typing import Optional
from datetime import datetime

try:
    from PySide6.QtWidgets import (
        QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
        QLineEdit, QProgressBar, QSpinBox, QMessageBox
    )
    from PySide6.QtCore import Qt, Signal, QTimer, QPropertyAnimation, QEasingCurve
    from PySide6.QtGui import QFont
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)

try:
    from core.models import Project
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from core.models import Project


class ProjectCard(QFrame):
    """Enhanced project card with full feature support"""
    
    # Signals
    deleted = Signal(str)  # project_id
    progress_changed = Signal(str, int)  # project_id, new_progress
    edit_requested = Signal(str)  # project_id
    name_changed = Signal(str, str)  # project_id, new_name
    
    def __init__(self, project: Project, progress_step: int = 5, parent=None):
        super().__init__(parent)
        self.project = project
        self.progress_step = progress_step
        self._init_ui()
    
    def _init_ui(self):
        """Initialize card UI"""
        self.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        self.setObjectName("projectCard")
        self.setAcceptDrops(True)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # === Header Row ===
        header = QHBoxLayout()
        
        # Name (editable)
        self.name_input = QLineEdit(self.project.name)
        self.name_input.setObjectName("projectName")
        self.name_input.setReadOnly(True)
        self.name_input.returnPressed.connect(self._finish_name_edit)
        self.name_input.textChanged.connect(self._on_name_changed)
        header.addWidget(self.name_input)
        
        # Edit button
        edit_btn = QPushButton("✏️")
        edit_btn.setMaximumWidth(30)
        edit_btn.setToolTip("Edit project details")
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(self.project.id))
        header.addWidget(edit_btn)
        
        # Rename button
        self.rename_btn = QPushButton("📝")
        self.rename_btn.setMaximumWidth(30)
        self.rename_btn.setToolTip("Rename project")
        self.rename_btn.clicked.connect(self._toggle_name_edit)
        header.addWidget(self.rename_btn)
        
        # Delete button
        delete_btn = QPushButton("🗑️")
        delete_btn.setMaximumWidth(30)
        delete_btn.setToolTip("Delete project")
        delete_btn.clicked.connect(self._on_delete_clicked)
        header.addWidget(delete_btn)
        
        layout.addLayout(header)
        
        # === Tags Row ===
        if self.project.tags:
            tags_layout = QHBoxLayout()
            for tag in self.project.tags[:5]:  # Limit to 5 tags
                tag_label = QLabel(f"#{tag.name}")
                tag_label.setStyleSheet(f"""
                    QLabel {{
                        background-color: {tag.color};
                        color: white;
                        padding: 2px 6px;
                        border-radius: 3px;
                        font-size: 10px;
                    }}
                """)
                tags_layout.addWidget(tag_label)
            tags_layout.addStretch()
            layout.addLayout(tags_layout)
        
        # === Info Row ===
        info_layout = QHBoxLayout()
        
        # Category
        self.category_label = QLabel(f"📁 {self.project.category}")
        self.category_label.setStyleSheet("font-size: 11px; color: #888;")
        info_layout.addWidget(self.category_label)
        
        # Time tracking
        total_time = self.project.get_total_time_minutes()
        if total_time > 0:
            hours = total_time / 60
            time_label = QLabel(f"⏱️ {hours:.1f}h")
            time_label.setStyleSheet("font-size: 11px; color: #888;")
            info_layout.addWidget(time_label)
        
        info_layout.addStretch()
        
        # Deadline with status
        if self.project.deadline:
            days_left = self.project.days_until_deadline()
            if days_left is not None:
                if days_left < 0:
                    # Overdue
                    deadline_text = f"⚠️ Overdue by {abs(days_left)}d"
                    deadline_color = "#F44336"
                elif days_left == 0:
                    deadline_text = "⏰ Due Today!"
                    deadline_color = "#FF9800"
                elif days_left <= 3:
                    deadline_text = f"⏰ {days_left}d left"
                    deadline_color = "#FF9800"
                else:
                    deadline_text = f"📅 {days_left}d left"
                    deadline_color = "#4CAF50"
                
                deadline_label = QLabel(deadline_text)
                deadline_label.setStyleSheet(f"font-size: 11px; color: {deadline_color}; font-weight: bold;")
                info_layout.addWidget(deadline_label)
                
                # Show prediction warning
                if self.project.progress < 100:
                    predicted = self.project.predict_completion_date()
                    if predicted:
                        pred_date = datetime.fromisoformat(predicted)
                        deadline_date = datetime.fromisoformat(self.project.deadline)
                        if pred_date > deadline_date:
                            warning = QLabel("📈 Behind")
                            warning.setStyleSheet("font-size: 10px; color: #F44336; font-weight: bold;")
                            info_layout.addWidget(warning)
        
        layout.addLayout(info_layout)
        
        # === Sub-tasks indicator ===
        if self.project.sub_tasks:
            completed = sum(1 for t in self.project.sub_tasks if t.completed)
            total = len(self.project.sub_tasks)
            subtask_label = QLabel(f"✓ {completed}/{total} tasks")
            subtask_label.setStyleSheet("font-size: 11px; color: #888;")
            layout.addWidget(subtask_label)
        
        # === Progress Bar ===
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(self.project.progress)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        self.progress_bar.setMaximumHeight(24)
        layout.addWidget(self.progress_bar)
        
        # === Progress Controls ===
        controls = QHBoxLayout()
        
        # Decrease button
        self.minus_btn = QPushButton(f"-{self.progress_step}")
        self.minus_btn.clicked.connect(self._decrease_progress)
        self.minus_btn.setToolTip(f"Decrease progress by {self.progress_step}%")
        controls.addWidget(self.minus_btn)
        
        # Increase button
        self.plus_btn = QPushButton(f"+{self.progress_step}")
        self.plus_btn.clicked.connect(self._increase_progress)
        self.plus_btn.setToolTip(f"Increase progress by {self.progress_step}%")
        controls.addWidget(self.plus_btn)
        
        # Manual input
        self.progress_input = QSpinBox()
        self.progress_input.setRange(0, 100)
        self.progress_input.setValue(self.project.progress)
        self.progress_input.setSuffix("%")
        self.progress_input.setToolTip("Set exact progress")
        self.progress_input.valueChanged.connect(self._on_progress_manual)
        controls.addWidget(self.progress_input)
        
        layout.addLayout(controls)
        
        # === Status indicators ===
        status_layout = QHBoxLayout()
        
        if self.project.paused:
            paused_label = QLabel("⏸️ Paused")
            paused_label.setStyleSheet("font-size: 10px; color: #FF9800;")
            status_layout.addWidget(paused_label)
        
        if self.project.archived:
            archived_label = QLabel("🗄️ Archived")
            archived_label.setStyleSheet("font-size: 10px; color: #888;")
            status_layout.addWidget(archived_label)
        
        status_layout.addStretch()
        
        if status_layout.count() > 1:  # Has status indicators
            layout.addLayout(status_layout)
    
    def _toggle_name_edit(self):
        """Toggle name editing mode"""
        if self.name_input.isReadOnly():
            self.name_input.setReadOnly(False)
            self.name_input.setFocus()
            self.name_input.selectAll()
            self.rename_btn.setText("✔")
            self.rename_btn.setToolTip("Save name")
        else:
            self._finish_name_edit()
    
    def _finish_name_edit(self):
        """Finish name editing"""
        new_name = self.name_input.text().strip()
        
        if not new_name:
            # Restore original name
            self.name_input.setText(self.project.name)
            QMessageBox.warning(self, "Invalid Name", "Project name cannot be empty")
        elif new_name != self.project.name:
            # Validate length
            if len(new_name) > Project.MAX_NAME_LENGTH:
                self.name_input.setText(self.project.name)
                QMessageBox.warning(
                    self, "Name Too Long",
                    f"Project name must be {Project.MAX_NAME_LENGTH} characters or less"
                )
            else:
                # Update name
                self.project.name = new_name
                self.project.updated_at = datetime.now().isoformat()
                self.name_changed.emit(self.project.id, new_name)
        
        self.name_input.setReadOnly(True)
        self.rename_btn.setText("📝")
        self.rename_btn.setToolTip("Rename project")
    
    def _on_name_changed(self):
        """Handle name text change (real-time validation)"""
        if not self.name_input.isReadOnly():
            text = self.name_input.text()
            if len(text) > Project.MAX_NAME_LENGTH:
                self.name_input.setStyleSheet("color: #F44336;")
            else:
                self.name_input.setStyleSheet("")
    
    def _increase_progress(self):
        """Increase progress by step"""
        new_value = min(100, self.project.progress + self.progress_step)
        self._set_progress(new_value)
    
    def _decrease_progress(self):
        """Decrease progress by step"""
        new_value = max(0, self.project.progress - self.progress_step)
        self._set_progress(new_value)
    
    def _on_progress_manual(self, value: int):
        """Handle manual progress input"""
        self._set_progress(value)
    
    def _set_progress(self, value: int):
        """Set progress value with validation and effects"""
        old_value = self.project.progress
        
        # Update project
        self.project.update_progress(value)
        
        # Update UI
        self.progress_bar.setValue(value)
        if self.progress_input.value() != value:
            self.progress_input.blockSignals(True)
            self.progress_input.setValue(value)
            self.progress_input.blockSignals(False)
        
        # Emit signal
        self.progress_changed.emit(self.project.id, value)
        
        # Celebration on completion
        if old_value < 100 and value == 100:
            self._celebrate_completion()
    
    def _celebrate_completion(self):
        """Celebration animation on 100% completion"""
        # Flash animation
        original_style = self.styleSheet()
        
        def flash(color: str, duration: int):
            self.setStyleSheet(f"QFrame#projectCard {{ background-color: {color}; }}")
            QTimer.singleShot(duration, lambda: self.setStyleSheet(original_style))
        
        # Green flash sequence
        flash("#4CAF50", 150)
        QTimer.singleShot(150, lambda: flash("#66BB6A", 150))
        QTimer.singleShot(300, lambda: flash("#4CAF50", 150))
        
        # Beep (if available)
        try:
            from PySide6.QtWidgets import QApplication
            QApplication.beep()
        except:
            pass
    
    def _on_delete_clicked(self):
        """Handle delete button click"""
        reply = QMessageBox.question(
            self,
            'Confirm Delete',
            f'Are you sure you want to delete "{self.project.name}"?\n\nThis action cannot be undone.',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.deleted.emit(self.project.id)
    
    def update_progress_step(self, step: int):
        """Update progress step size"""
        self.progress_step = step
        self.minus_btn.setText(f"-{step}")
        self.plus_btn.setText(f"+{step}")
        self.minus_btn.setToolTip(f"Decrease progress by {step}%")
        self.plus_btn.setToolTip(f"Increase progress by {step}%")
    
    def refresh_display(self):
        """Refresh card display after project update"""
        # Recreate UI (simple approach)
        # Clear layout
        while self.layout().count():
            item = self.layout().takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Reinitialize
        self._init_ui()
    
    # === Drag & Drop Support ===
    
    def mousePressEvent(self, event):
        """Handle mouse press for drag"""
        if event.button() == Qt.LeftButton:
            # Start drag (to be implemented)
            pass
        super().mousePressEvent(event)
    
    def dragEnterEvent(self, event):
        """Accept drag enter"""
        event.accept()
    
    def dropEvent(self, event):
        """Handle drop"""
        event.accept()
