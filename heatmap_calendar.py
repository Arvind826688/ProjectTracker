#!/usr/bin/env python3
"""
Heatmap Calendar View Module
GitHub-style contribution calendar for activity tracking

Features:
- Daily activity heatmap
- Progress tracking over time
- Contribution streaks
- Monthly/yearly views
- Activity intensity visualization
- Date-based filtering
"""

import sys
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import defaultdict

try:
    from PySide6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
        QScrollArea, QDialog, QToolTip, QPushButton, QComboBox
    )
    from PySide6.QtCore import Qt, QRect, QPoint, QSize, QDate, Signal
    from PySide6.QtGui import (
        QPainter, QPen, QColor, QBrush, QFont, QCursor
    )
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)


class HeatmapCell(QFrame):
    """
    Single cell in the heatmap representing one day
    """
    
    clicked = Signal(object)  # Emits date
    
    def __init__(self, date: datetime.date, activity_count: int = 0, parent=None):
        super().__init__(parent)
        self.date = date
        self.activity_count = activity_count
        self.setFixedSize(15, 15)
        self.setCursor(Qt.PointingHandCursor)
        self._update_color()
    
    def _update_color(self):
        """Update cell color based on activity count"""
        # Color intensity based on activity
        if self.activity_count == 0:
            color = "#2D2D2D"
        elif self.activity_count == 1:
            color = "#0e4429"
        elif self.activity_count <= 3:
            color = "#006d32"
        elif self.activity_count <= 5:
            color = "#26a641"
        else:
            color = "#39d353"
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border: 1px solid #1E1E1E;
                border-radius: 2px;
            }}
            QFrame:hover {{
                border: 1px solid #4CAF50;
            }}
        """)
    
    def set_activity(self, count: int):
        """Update activity count"""
        self.activity_count = count
        self._update_color()
    
    def enterEvent(self, event):
        """Show tooltip on hover"""
        date_str = self.date.strftime("%B %d, %Y")
        if self.activity_count == 0:
            tooltip = f"{date_str}\nNo activity"
        elif self.activity_count == 1:
            tooltip = f"{date_str}\n1 contribution"
        else:
            tooltip = f"{date_str}\n{self.activity_count} contributions"
        
        QToolTip.showText(QCursor.pos(), tooltip, self)
        super().enterEvent(event)
    
    def mousePressEvent(self, event):
        """Handle click"""
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.date)
        super().mousePressEvent(event)


class HeatmapCalendar(QWidget):
    """
    GitHub-style contribution calendar
    """
    
    date_selected = Signal(object)  # Emits selected date
    
    def __init__(self, projects: List = None, parent=None):
        super().__init__(parent)
        self.projects = projects or []
        self.activity_data: Dict[datetime.date, int] = {}
        self.cells: Dict[datetime.date, HeatmapCell] = {}
        self.weeks_to_show = 52  # Show last year
        self._init_ui()
        self._calculate_activity()
    
    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Title and legend
        header = QHBoxLayout()
        
        title = QLabel("📅 Activity Calendar")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #E0E0E0;")
        header.addWidget(title)
        
        header.addStretch()
        
        # Legend
        legend_layout = QHBoxLayout()
        legend_layout.addWidget(QLabel("Less"))
        
        for i in range(5):
            legend_cell = QFrame()
            legend_cell.setFixedSize(15, 15)
            colors = ["#2D2D2D", "#0e4429", "#006d32", "#26a641", "#39d353"]
            legend_cell.setStyleSheet(f"background-color: {colors[i]}; border: 1px solid #1E1E1E; border-radius: 2px;")
            legend_layout.addWidget(legend_cell)
        
        legend_layout.addWidget(QLabel("More"))
        header.addLayout(legend_layout)
        
        layout.addLayout(header)
        
        # Heatmap grid
        self.grid_container = QWidget()
        self.grid_layout = QHBoxLayout(self.grid_container)
        self.grid_layout.setSpacing(3)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.grid_container)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setMaximumHeight(150)
        
        layout.addWidget(scroll_area)
        
        # Stats
        self.stats_label = QLabel()
        self.stats_label.setStyleSheet("color: #B0B0B0; font-size: 12px;")
        layout.addWidget(self.stats_label)
        
        self._build_grid()
    
    def _build_grid(self):
        """Build the heatmap grid"""
        # Clear existing
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.cells.clear()
        
        # Calculate date range
        end_date = datetime.now().date()
        start_date = end_date - timedelta(weeks=self.weeks_to_show)
        
        # Align to start of week (Sunday)
        start_date = start_date - timedelta(days=start_date.weekday() + 1)
        if start_date.weekday() != 6:  # If not Sunday
            start_date = start_date - timedelta(days=(start_date.weekday() + 1) % 7)
        
        # Month labels container
        month_labels_layout = QVBoxLayout()
        month_labels_layout.addSpacing(20)  # Space for month labels
        
        # Day labels
        days_layout = QVBoxLayout()
        days_layout.setSpacing(3)
        day_labels = ['', 'Mon', '', 'Wed', '', 'Fri', '']
        for label in day_labels:
            day_label = QLabel(label)
            day_label.setFixedSize(30, 15)
            day_label.setStyleSheet("color: #808080; font-size: 9px;")
            days_layout.addWidget(day_label)
        
        self.grid_layout.addLayout(days_layout)
        
        # Build week columns
        current_date = start_date
        current_month = ""
        
        while current_date <= end_date:
            week_layout = QVBoxLayout()
            week_layout.setSpacing(3)
            
            # Add month label if new month
            month_name = current_date.strftime("%b")
            if month_name != current_month:
                month_label = QLabel(month_name)
                month_label.setFixedHeight(15)
                month_label.setStyleSheet("color: #808080; font-size: 9px;")
                week_layout.addWidget(month_label)
                current_month = month_name
            else:
                week_layout.addSpacing(15)
            
            # Add 7 days for the week
            for day in range(7):
                if current_date > end_date:
                    # Empty cell for future dates
                    spacer = QFrame()
                    spacer.setFixedSize(15, 15)
                    week_layout.addWidget(spacer)
                else:
                    activity_count = self.activity_data.get(current_date, 0)
                    cell = HeatmapCell(current_date, activity_count)
                    cell.clicked.connect(self._on_cell_clicked)
                    week_layout.addWidget(cell)
                    self.cells[current_date] = cell
                
                current_date += timedelta(days=1)
            
            self.grid_layout.addLayout(week_layout)
        
        self._update_stats()
    
    def _calculate_activity(self):
        """Calculate daily activity from projects"""
        self.activity_data.clear()
        
        for project in self.projects:
            # Count progress updates
            for entry in project.progress_history:
                date = datetime.fromisoformat(entry['timestamp']).date()
                self.activity_data[date] = self.activity_data.get(date, 0) + 1
            
            # Count time entries
            for time_entry in project.time_entries:
                date = datetime.fromisoformat(time_entry.start_time).date()
                self.activity_data[date] = self.activity_data.get(date, 0) + 1
            
            # Count creation date
            created_date = datetime.fromisoformat(project.created_at).date()
            self.activity_data[created_date] = self.activity_data.get(created_date, 0) + 1
        
        # Update existing cells
        for date, cell in self.cells.items():
            cell.set_activity(self.activity_data.get(date, 0))
    
    def _update_stats(self):
        """Update statistics display"""
        total_contributions = sum(self.activity_data.values())
        active_days = len([count for count in self.activity_data.values() if count > 0])
        
        # Calculate current streak
        current_streak = 0
        check_date = datetime.now().date()
        while self.activity_data.get(check_date, 0) > 0:
            current_streak += 1
            check_date -= timedelta(days=1)
        
        # Calculate longest streak
        longest_streak = 0
        temp_streak = 0
        for i in range(365):
            check_date = datetime.now().date() - timedelta(days=i)
            if self.activity_data.get(check_date, 0) > 0:
                temp_streak += 1
                longest_streak = max(longest_streak, temp_streak)
            else:
                temp_streak = 0
        
        stats_text = (
            f"📊 {total_contributions} contributions in the last year  •  "
            f"🔥 {current_streak} day streak  •  "
            f"🏆 {longest_streak} day longest streak  •  "
            f"📅 {active_days} active days"
        )
        self.stats_label.setText(stats_text)
    
    def _on_cell_clicked(self, date: datetime.date):
        """Handle cell click"""
        self.date_selected.emit(date)
    
    def set_projects(self, projects: List):
        """Update projects and recalculate activity"""
        self.projects = projects
        self._calculate_activity()
        self._update_stats()
    
    def refresh(self):
        """Refresh the calendar"""
        self._calculate_activity()
        self._build_grid()


class ActivityDetailsDialog(QDialog):
    """
    Show detailed activity for a specific date
    """
    
    def __init__(self, date: datetime.date, projects: List, parent=None):
        super().__init__(parent)
        self.date = date
        self.projects = projects
        self.setWindowTitle(f"Activity on {date.strftime('%B %d, %Y')}")
        self.setMinimumSize(500, 400)
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        
        # Header
        header = QLabel(f"📅 Activity on {self.date.strftime('%A, %B %d, %Y')}")
        header.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        layout.addWidget(header)
        
        # Activity list
        activities = self._gather_activities()
        
        if not activities:
            no_activity = QLabel("No activity recorded for this date.")
            no_activity.setStyleSheet("color: #808080; font-style: italic;")
            layout.addWidget(no_activity)
        else:
            from PySide6.QtWidgets import QListWidget, QListWidgetItem
            activity_list = QListWidget()
            activity_list.setStyleSheet("""
                QListWidget {
                    background-color: #2D2D2D;
                    border: 1px solid #404040;
                    border-radius: 4px;
                    padding: 5px;
                }
                QListWidget::item {
                    padding: 8px;
                    border-bottom: 1px solid #3D3D3D;
                }
            """)
            
            for activity in activities:
                item = QListWidgetItem(activity)
                activity_list.addItem(item)
            
            layout.addWidget(activity_list)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
    
    def _gather_activities(self) -> List[str]:
        """Gather all activities for the date"""
        activities = []
        
        for project in self.projects:
            # Check creation
            if datetime.fromisoformat(project.created_at).date() == self.date:
                activities.append(f"✨ Created project: {project.name}")
            
            # Check progress updates
            for entry in project.progress_history:
                if datetime.fromisoformat(entry['timestamp']).date() == self.date:
                    activities.append(
                        f"📈 {project.name}: Progress {entry['old_value']}% → {entry['new_value']}%"
                    )
            
            # Check time entries
            for time_entry in project.time_entries:
                if datetime.fromisoformat(time_entry.start_time).date() == self.date:
                    activities.append(
                        f"⏱️ {project.name}: Logged {time_entry.duration_minutes} minutes"
                    )
            
            # Check completion
            if project.completed_at:
                if datetime.fromisoformat(project.completed_at).date() == self.date:
                    activities.append(f"✅ Completed project: {project.name}")
        
        return activities


class HeatmapCalendarDialog(QDialog):
    """
    Dialog wrapper for heatmap calendar
    """
    
    def __init__(self, projects: List, parent=None):
        super().__init__(parent)
        self.projects = projects
        self.setWindowTitle("📅 Activity Heatmap")
        self.setMinimumSize(1000, 300)
        self._init_ui()
    
    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)
        
        # Heatmap
        self.heatmap = HeatmapCalendar(self.projects)
        self.heatmap.date_selected.connect(self._show_date_details)
        layout.addWidget(self.heatmap)
        
        # Controls
        controls = QHBoxLayout()
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.heatmap.refresh)
        controls.addWidget(refresh_btn)
        
        controls.addStretch()
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        controls.addWidget(close_btn)
        
        layout.addLayout(controls)
    
    def _show_date_details(self, date: datetime.date):
        """Show details for selected date"""
        dialog = ActivityDetailsDialog(date, self.projects, self)
        dialog.exec()


def show_heatmap_calendar(projects: List, parent=None):
    """
    Show heatmap calendar dialog
    
    Args:
        projects: List of Project objects
        parent: Parent widget
    
    Returns:
        QDialog.DialogCode
    """
    dialog = HeatmapCalendarDialog(projects, parent)
    return dialog.exec()
