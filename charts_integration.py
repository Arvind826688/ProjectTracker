#!/usr/bin/env python3
"""
Charts Integration Module
Provides comprehensive data visualization for project statistics

Features:
- Line charts for progress trends
- Pie charts for category distribution
- Burndown charts for deadline tracking
- Bar charts for completion rates
- Time tracking visualizations
- Velocity charts
"""

import sys
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import json

try:
    from PySide6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
        QSizePolicy, QTabWidget, QComboBox, QPushButton
    )
    from PySide6.QtCore import Qt, QRect, QPoint, QSize
    from PySide6.QtGui import (
        QPainter, QPen, QColor, QBrush, QFont, QPainterPath,
        QLinearGradient, QRadialGradient
    )
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)


class ChartWidget(QWidget):
    """
    Base class for all chart widgets
    """
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(parent)
        self.title = title
        self.setMinimumSize(400, 300)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
    
    def paintEvent(self, event):
        """Base paint event - override in subclasses"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw background
        painter.fillRect(self.rect(), QColor("#2D2D2D"))
        
        # Draw title
        if self.title:
            painter.setPen(QColor("#E0E0E0"))
            font = QFont()
            font.setPointSize(12)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(20, 30, self.title)


class LineChart(ChartWidget):
    """
    Line chart for trend visualization
    """
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(title, parent)
        self.data_series: List[Dict[str, Any]] = []
        self.x_labels: List[str] = []
        self.y_range = (0, 100)
        self.show_grid = True
        self.show_points = True
    
    def set_data(self, series: List[Dict[str, Any]], x_labels: List[str]):
        """
        Set chart data
        
        Args:
            series: List of data series, each with 'name', 'data', 'color'
            x_labels: Labels for x-axis
        """
        self.data_series = series
        self.x_labels = x_labels
        
        # Calculate y-range
        all_values = []
        for s in series:
            all_values.extend(s['data'])
        if all_values:
            min_val = min(all_values)
            max_val = max(all_values)
            padding = (max_val - min_val) * 0.1
            self.y_range = (max(0, min_val - padding), max_val + padding)
        
        self.update()
    
    def paintEvent(self, event):
        """Paint the line chart"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw background
        painter.fillRect(self.rect(), QColor("#2D2D2D"))
        
        # Margins
        margin_left = 60
        margin_right = 40
        margin_top = 50
        margin_bottom = 60
        
        chart_width = self.width() - margin_left - margin_right
        chart_height = self.height() - margin_top - margin_bottom
        
        if chart_width <= 0 or chart_height <= 0:
            return
        
        # Draw title
        if self.title:
            painter.setPen(QColor("#E0E0E0"))
            font = QFont()
            font.setPointSize(14)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(20, 30, self.title)
        
        # Draw grid
        if self.show_grid:
            painter.setPen(QPen(QColor("#404040"), 1, Qt.DotLine))
            num_h_lines = 5
            for i in range(num_h_lines + 1):
                y = margin_top + (chart_height * i / num_h_lines)
                painter.drawLine(margin_left, int(y), margin_left + chart_width, int(y))
        
        # Draw axes
        painter.setPen(QPen(QColor("#606060"), 2))
        painter.drawLine(margin_left, margin_top, margin_left, margin_top + chart_height)
        painter.drawLine(margin_left, margin_top + chart_height, margin_left + chart_width, margin_top + chart_height)
        
        # Draw y-axis labels
        painter.setPen(QColor("#B0B0B0"))
        font = QFont()
        font.setPointSize(9)
        painter.setFont(font)
        
        num_y_labels = 6
        y_min, y_max = self.y_range
        for i in range(num_y_labels):
            value = y_min + (y_max - y_min) * i / (num_y_labels - 1)
            y = margin_top + chart_height - (chart_height * i / (num_y_labels - 1))
            label = f"{value:.0f}"
            painter.drawText(10, int(y + 5), label)
        
        # Draw x-axis labels
        if self.x_labels:
            label_spacing = chart_width / max(len(self.x_labels) - 1, 1)
            for i, label in enumerate(self.x_labels):
                x = margin_left + (i * label_spacing)
                painter.save()
                painter.translate(x, margin_top + chart_height + 15)
                painter.rotate(-45)
                painter.drawText(0, 0, label[:10])
                painter.restore()
        
        # Draw data series
        if not self.data_series or not self.x_labels:
            return
        
        num_points = len(self.x_labels)
        point_spacing = chart_width / max(num_points - 1, 1)
        
        for series in self.data_series:
            data = series['data']
            color = QColor(series.get('color', '#4CAF50'))
            
            if len(data) < 2:
                continue
            
            # Draw line
            path = QPainterPath()
            first_point = True
            
            for i, value in enumerate(data[:num_points]):
                if value is None:
                    continue
                
                x = margin_left + (i * point_spacing)
                normalized = (value - y_min) / (y_max - y_min) if y_max > y_min else 0
                y = margin_top + chart_height - (normalized * chart_height)
                
                if first_point:
                    path.moveTo(x, y)
                    first_point = False
                else:
                    path.lineTo(x, y)
            
            # Draw the line with gradient
            painter.setPen(QPen(color, 3))
            painter.drawPath(path)
            
            # Draw points
            if self.show_points:
                painter.setBrush(color)
                for i, value in enumerate(data[:num_points]):
                    if value is None:
                        continue
                    
                    x = margin_left + (i * point_spacing)
                    normalized = (value - y_min) / (y_max - y_min) if y_max > y_min else 0
                    y = margin_top + chart_height - (normalized * chart_height)
                    painter.drawEllipse(QPoint(int(x), int(y)), 4, 4)
        
        # Draw legend
        legend_y = margin_top
        for series in self.data_series:
            color = QColor(series.get('color', '#4CAF50'))
            name = series.get('name', 'Series')
            
            # Color box
            painter.fillRect(self.width() - margin_right - 120, legend_y, 15, 15, color)
            
            # Name
            painter.setPen(QColor("#E0E0E0"))
            painter.drawText(self.width() - margin_right - 100, legend_y + 12, name)
            
            legend_y += 25


class PieChart(ChartWidget):
    """
    Pie chart for proportion visualization
    """
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(title, parent)
        self.data: List[Dict[str, Any]] = []
        self.show_percentages = True
    
    def set_data(self, data: List[Dict[str, Any]]):
        """
        Set pie chart data
        
        Args:
            data: List of dicts with 'label', 'value', 'color'
        """
        self.data = data
        self.update()
    
    def paintEvent(self, event):
        """Paint the pie chart"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw background
        painter.fillRect(self.rect(), QColor("#2D2D2D"))
        
        # Draw title
        if self.title:
            painter.setPen(QColor("#E0E0E0"))
            font = QFont()
            font.setPointSize(14)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(20, 30, self.title)
        
        if not self.data:
            return
        
        # Calculate total
        total = sum(item['value'] for item in self.data if item['value'] > 0)
        if total == 0:
            return
        
        # Chart dimensions
        margin = 100
        chart_size = min(self.width() - margin * 2, self.height() - margin)
        radius = chart_size // 2
        center_x = margin + radius
        center_y = 50 + radius
        
        # Draw slices
        start_angle = 0
        
        for item in self.data:
            if item['value'] <= 0:
                continue
            
            span_angle = int((item['value'] / total) * 360 * 16)  # Qt uses 1/16th degree
            
            color = QColor(item.get('color', '#4CAF50'))
            painter.setBrush(color)
            painter.setPen(QPen(QColor("#1E1E1E"), 2))
            
            painter.drawPie(
                center_x - radius,
                center_y - radius,
                radius * 2,
                radius * 2,
                start_angle,
                span_angle
            )
            
            # Draw percentage label
            if self.show_percentages:
                percentage = (item['value'] / total) * 100
                if percentage >= 5:  # Only show if slice is large enough
                    angle_mid = (start_angle + span_angle / 2) / 16  # Convert to degrees
                    angle_rad = angle_mid * 3.14159 / 180
                    
                    label_radius = radius * 0.7
                    label_x = center_x + label_radius * cos(angle_rad)
                    label_y = center_y - label_radius * sin(angle_rad)
                    
                    painter.setPen(QColor("#FFFFFF"))
                    font = QFont()
                    font.setPointSize(10)
                    font.setBold(True)
                    painter.setFont(font)
                    painter.drawText(int(label_x - 20), int(label_y + 5), f"{percentage:.1f}%")
            
            start_angle += span_angle
        
        # Draw legend
        legend_x = self.width() - 200
        legend_y = 80
        
        painter.setFont(QFont())
        for item in self.data:
            if item['value'] <= 0:
                continue
            
            color = QColor(item.get('color', '#4CAF50'))
            label = item.get('label', '')
            
            # Color box
            painter.fillRect(legend_x, legend_y, 20, 20, color)
            
            # Label and value
            painter.setPen(QColor("#E0E0E0"))
            painter.drawText(legend_x + 30, legend_y + 15, f"{label} ({item['value']})")
            
            legend_y += 30


class BarChart(ChartWidget):
    """
    Bar chart for comparison visualization
    """
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(title, parent)
        self.data: List[Dict[str, Any]] = []
        self.horizontal = False
    
    def set_data(self, data: List[Dict[str, Any]], horizontal: bool = False):
        """
        Set bar chart data
        
        Args:
            data: List of dicts with 'label', 'value', 'color'
            horizontal: If True, draw horizontal bars
        """
        self.data = data
        self.horizontal = horizontal
        self.update()
    
    def paintEvent(self, event):
        """Paint the bar chart"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw background
        painter.fillRect(self.rect(), QColor("#2D2D2D"))
        
        # Draw title
        if self.title:
            painter.setPen(QColor("#E0E0E0"))
            font = QFont()
            font.setPointSize(14)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(20, 30, self.title)
        
        if not self.data:
            return
        
        # Margins
        margin_left = 80
        margin_right = 40
        margin_top = 60
        margin_bottom = 80
        
        chart_width = self.width() - margin_left - margin_right
        chart_height = self.height() - margin_top - margin_bottom
        
        if chart_width <= 0 or chart_height <= 0:
            return
        
        max_value = max(item['value'] for item in self.data if item['value'] > 0) if self.data else 1
        
        if not self.horizontal:
            # Vertical bars
            bar_width = chart_width / (len(self.data) * 1.5)
            spacing = bar_width * 0.5
            
            for i, item in enumerate(self.data):
                value = item['value']
                label = item.get('label', '')
                color = QColor(item.get('color', '#4CAF50'))
                
                # Calculate bar dimensions
                bar_height = (value / max_value) * chart_height
                x = margin_left + i * (bar_width + spacing)
                y = margin_top + chart_height - bar_height
                
                # Draw bar with gradient
                gradient = QLinearGradient(x, y, x, y + bar_height)
                gradient.setColorAt(0, color.lighter(120))
                gradient.setColorAt(1, color)
                painter.setBrush(gradient)
                painter.setPen(QPen(color.darker(120), 1))
                painter.drawRect(int(x), int(y), int(bar_width), int(bar_height))
                
                # Draw value on top
                painter.setPen(QColor("#E0E0E0"))
                font = QFont()
                font.setPointSize(9)
                font.setBold(True)
                painter.setFont(font)
                painter.drawText(int(x), int(y - 5), int(bar_width), 20, Qt.AlignCenter, str(value))
                
                # Draw label
                painter.save()
                painter.translate(x + bar_width / 2, margin_top + chart_height + 10)
                painter.rotate(-45)
                painter.drawText(0, 0, label[:15])
                painter.restore()
        
        else:
            # Horizontal bars
            bar_height = chart_height / (len(self.data) * 1.5)
            spacing = bar_height * 0.5
            
            for i, item in enumerate(self.data):
                value = item['value']
                label = item.get('label', '')
                color = QColor(item.get('color', '#4CAF50'))
                
                # Calculate bar dimensions
                bar_width = (value / max_value) * chart_width
                x = margin_left
                y = margin_top + i * (bar_height + spacing)
                
                # Draw bar
                painter.setBrush(color)
                painter.setPen(QPen(color.darker(120), 1))
                painter.drawRect(int(x), int(y), int(bar_width), int(bar_height))
                
                # Draw value
                painter.setPen(QColor("#E0E0E0"))
                font = QFont()
                font.setPointSize(9)
                painter.setFont(font)
                painter.drawText(int(x + bar_width + 5), int(y + bar_height / 2 + 5), str(value))
                
                # Draw label
                painter.drawText(10, int(y + bar_height / 2 + 5), label[:20])


class BurndownChart(LineChart):
    """
    Specialized burndown chart for deadline tracking
    """
    
    def __init__(self, title: str = "Burndown Chart", parent=None):
        super().__init__(title, parent)
    
    def set_project_data(self, project):
        """
        Set data from a project with deadline
        
        Args:
            project: Project object with progress_history and deadline
        """
        if not project.deadline or not project.progress_history:
            return
        
        deadline_date = datetime.fromisoformat(project.deadline)
        created_date = datetime.fromisoformat(project.created_at)
        
        # Calculate ideal burndown line
        days = (deadline_date - created_date).days
        ideal_data = [100 - (100 * i / days) for i in range(days + 1)]
        
        # Calculate actual progress
        actual_data = []
        date_labels = []
        
        current_date = created_date
        for i in range(days + 1):
            date_labels.append(current_date.strftime("%m/%d"))
            
            # Find progress at this date
            progress = 0
            for entry in project.progress_history:
                entry_date = datetime.fromisoformat(entry['timestamp'])
                if entry_date.date() <= current_date.date():
                    progress = 100 - entry['new_value']
            
            actual_data.append(progress if progress > 0 else 100)
            current_date += timedelta(days=1)
        
        series = [
            {
                'name': 'Ideal',
                'data': ideal_data,
                'color': '#808080'
            },
            {
                'name': 'Actual',
                'data': actual_data,
                'color': '#4CAF50'
            }
        ]
        
        self.set_data(series, date_labels)


class ChartsDashboard(QWidget):
    """
    Comprehensive dashboard with multiple chart types
    """
    
    def __init__(self, projects: List, parent=None):
        super().__init__(parent)
        self.projects = projects
        self._init_ui()
    
    def _init_ui(self):
        """Initialize dashboard UI"""
        layout = QVBoxLayout(self)
        
        # Tab widget for different chart views
        tabs = QTabWidget()
        
        # Progress trends tab
        trends_tab = self._create_trends_tab()
        tabs.addTab(trends_tab, "📈 Trends")
        
        # Category distribution tab
        categories_tab = self._create_categories_tab()
        tabs.addTab(categories_tab, "🎂 Distribution")
        
        # Completion rate tab
        completion_tab = self._create_completion_tab()
        tabs.addTab(completion_tab, "✅ Completion")
        
        # Time tracking tab
        time_tab = self._create_time_tab()
        tabs.addTab(time_tab, "⏱️ Time")
        
        layout.addWidget(tabs)
    
    def _create_trends_tab(self) -> QWidget:
        """Create progress trends visualization"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        chart = LineChart("Project Progress Over Time")
        
        # Prepare data for active projects
        active_projects = [p for p in self.projects if 0 < p.progress < 100][:5]
        
        if active_projects:
            # Get date range
            all_dates = []
            for project in active_projects:
                for entry in project.progress_history:
                    date = datetime.fromisoformat(entry['timestamp']).date()
                    if date not in all_dates:
                        all_dates.append(date)
            
            all_dates.sort()
            date_labels = [d.strftime("%m/%d") for d in all_dates[-30:]]  # Last 30 days
            
            # Build series
            series = []
            colors = ['#4CAF50', '#2196F3', '#FF9800', '#E91E63', '#9C27B0']
            
            for i, project in enumerate(active_projects):
                data = []
                for date in all_dates[-30:]:
                    progress = 0
                    for entry in project.progress_history:
                        entry_date = datetime.fromisoformat(entry['timestamp']).date()
                        if entry_date <= date:
                            progress = entry['new_value']
                    data.append(progress)
                
                series.append({
                    'name': project.name[:20],
                    'data': data,
                    'color': colors[i % len(colors)]
                })
            
            chart.set_data(series, date_labels)
        
        layout.addWidget(chart)
        return widget
    
    def _create_categories_tab(self) -> QWidget:
        """Create category distribution pie chart"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        chart = PieChart("Projects by Category")
        
        # Count projects by category
        categories = {}
        for project in self.projects:
            if not project.archived:
                cat = project.category
                categories[cat] = categories.get(cat, 0) + 1
        
        # Prepare pie data
        colors = ['#4CAF50', '#2196F3', '#FF9800', '#E91E63', '#9C27B0', '#00BCD4', '#FFC107']
        data = []
        for i, (cat, count) in enumerate(sorted(categories.items())):
            data.append({
                'label': cat,
                'value': count,
                'color': colors[i % len(colors)]
            })
        
        chart.set_data(data)
        layout.addWidget(chart)
        return widget
    
    def _create_completion_tab(self) -> QWidget:
        """Create completion rate bar chart"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        chart = BarChart("Completion Rate by Category")
        
        # Calculate completion rates by category
        categories = {}
        for project in self.projects:
            if not project.archived:
                cat = project.category
                if cat not in categories:
                    categories[cat] = {'total': 0, 'completed': 0}
                categories[cat]['total'] += 1
                if project.progress == 100:
                    categories[cat]['completed'] += 1
        
        # Prepare bar data
        data = []
        for cat, stats in sorted(categories.items()):
            rate = int((stats['completed'] / stats['total']) * 100) if stats['total'] > 0 else 0
            data.append({
                'label': cat,
                'value': rate,
                'color': '#4CAF50' if rate >= 50 else '#FF9800'
            })
        
        chart.set_data(data)
        layout.addWidget(chart)
        return widget
    
    def _create_time_tab(self) -> QWidget:
        """Create time tracking bar chart"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        chart = BarChart("Time Logged by Project", horizontal=True)
        
        # Get projects with time entries
        projects_with_time = []
        for project in self.projects:
            total_time = project.get_total_time_minutes()
            if total_time > 0:
                projects_with_time.append((project.name, total_time))
        
        # Sort by time
        projects_with_time.sort(key=lambda x: x[1], reverse=True)
        projects_with_time = projects_with_time[:10]  # Top 10
        
        # Prepare data
        data = []
        for name, time in projects_with_time:
            data.append({
                'label': name[:20],
                'value': time,
                'color': '#2196F3'
            })
        
        chart.set_data(data, horizontal=True)
        layout.addWidget(chart)
        return widget


# Helper function for pie chart
def cos(angle_degrees):
    """Cosine in degrees"""
    import math
    return math.cos(math.radians(angle_degrees))


def sin(angle_degrees):
    """Sine in degrees"""
    import math
    return math.sin(math.radians(angle_degrees))
