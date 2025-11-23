#!/usr/bin/env python3
"""
Statistics Dashboard Module for Project Tracker
Provides comprehensive analytics and visualizations
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox, 
    QScrollArea, QWidget, QGridLayout, QPushButton, QTabWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPainter, QColor, QPen
from datetime import datetime, timedelta
from typing import List
from collections import defaultdict
import json


class StatisticsCalculator:
    """Calculate various statistics from projects"""

    @staticmethod
    def completion_rate(projects) -> float:
        """Calculate overall completion rate"""
        if not projects:
            return 0.0
        completed = sum(1 for p in projects if p.progress == 100)
        return (completed / len(projects)) * 100

    @staticmethod
    def average_progress(projects) -> float:
        """Calculate average progress across all projects"""
        if not projects:
            return 0.0
        return sum(p.progress for p in projects) / len(projects)

    @staticmethod
    def average_completion_time(projects) -> float:
        """Calculate average time to complete projects (in days)"""
        completed_projects = [
            p for p in projects 
            if p.completed_at and p.created_at
        ]
        
        if not completed_projects:
            return 0.0
        
        total_days = 0
        for p in completed_projects:
            created = datetime.fromisoformat(p.created_at)
            completed = datetime.fromisoformat(p.completed_at)
            days = (completed - created).days
            total_days += days
        
        return total_days / len(completed_projects)

    @staticmethod
    def category_distribution(projects) -> dict:
        """Get distribution of projects by category"""
        distribution = defaultdict(int)
        for p in projects:
            distribution[p.category] += 1
        return dict(distribution)

    @staticmethod
    def progress_velocity(projects) -> float:
        """Calculate average progress per week"""
        total_velocity = 0
        count = 0
        
        for p in projects:
            if len(p.progress_history) >= 2:
                first = p.progress_history[0]
                last = p.progress_history[-1]
                
                start_time = datetime.fromisoformat(first['timestamp'])
                end_time = datetime.fromisoformat(last['timestamp'])
                
                weeks = (end_time - start_time).days / 7
                if weeks > 0:
                    progress_change = last['new_value'] - first['old_value']
                    velocity = progress_change / weeks
                    total_velocity += velocity
                    count += 1
        
        return total_velocity / count if count > 0 else 0

    @staticmethod
    def upcoming_deadlines(projects, days: int = 7) -> List:
        """Get projects with deadlines in the next N days"""
        now = datetime.now()
        upcoming = []
        
        for p in projects:
            if p.deadline and p.progress < 100:
                deadline = datetime.fromisoformat(p.deadline)
                days_until = (deadline - now).days
                if 0 <= days_until <= days:
                    upcoming.append({
                        'project': p,
                        'days_until': days_until
                    })
        
        return sorted(upcoming, key=lambda x: x['days_until'])

    @staticmethod
    def stale_projects(projects, days: int = 7) -> List:
        """Get projects with no progress in N days"""
        now = datetime.now()
        stale = []
        
        for p in projects:
            if 0 < p.progress < 100:
                updated = datetime.fromisoformat(p.updated_at)
                days_stale = (now - updated).days
                if days_stale >= days:
                    stale.append({
                        'project': p,
                        'days_stale': days_stale
                    })
        
        return sorted(stale, key=lambda x: x['days_stale'], reverse=True)

    @staticmethod
    def completion_trend(projects, weeks: int = 4) -> dict:
        """Get weekly completion trend"""
        now = datetime.now()
        trend = {}
        
        for i in range(weeks):
            week_start = now - timedelta(weeks=i+1)
            week_end = now - timedelta(weeks=i)
            
            completed_this_week = sum(
                1 for p in projects
                if p.completed_at and 
                week_start <= datetime.fromisoformat(p.completed_at) < week_end
            )
            
            trend[f"Week {weeks-i}"] = completed_this_week
        
        return trend


class StatisticsCard(QGroupBox):
    """Widget displaying a single statistic"""

    def __init__(self, title: str, value: str, icon: str = "📊", parent=None):
        super().__init__(parent)
        self.setTitle("")
        
        layout = QVBoxLayout(self)
        
        # Icon and title
        header = QHBoxLayout()
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 32px;")
        header.addWidget(icon_label)
        header.addStretch()
        layout.addLayout(header)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            font-size: 12px;
            color: #B0B0B0;
            font-weight: normal;
        """)
        layout.addWidget(title_label)
        
        # Value
        value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(24)
        value_font.setBold(True)
        value_label.setFont(value_font)
        value_label.setStyleSheet("color: #4CAF50;")
        layout.addWidget(value_label)
        
        self.setStyleSheet("""
            QGroupBox {
                background-color: #2D2D2D;
                border: 1px solid #404040;
                border-radius: 10px;
                padding: 15px;
                margin: 5px;
            }
        """)


class StatisticsDashboard(QDialog):
    """Statistics dashboard dialog"""

    def __init__(self, projects, parent=None):
        super().__init__(parent)
        self.projects = projects
        self.calculator = StatisticsCalculator()
        self.setWindowTitle("Statistics Dashboard")
        self.setModal(True)
        self.setMinimumSize(900, 700)
        self._init_ui()

    def _init_ui(self):
        """Initialize dashboard UI"""
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("📊 Statistics Dashboard")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Tabs for different views
        tabs = QTabWidget()
        
        # Overview tab
        overview_tab = self._create_overview_tab()
        tabs.addTab(overview_tab, "Overview")
        
        # Trends tab
        trends_tab = self._create_trends_tab()
        tabs.addTab(trends_tab, "Trends")
        
        # Insights tab
        insights_tab = self._create_insights_tab()
        tabs.addTab(insights_tab, "Insights")
        
        layout.addWidget(tabs)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def _create_overview_tab(self) -> QWidget:
        """Create overview statistics tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Key metrics grid
        metrics_grid = QGridLayout()
        
        # Calculate statistics
        total_projects = len(self.projects)
        completion_rate = self.calculator.completion_rate(self.projects)
        avg_progress = self.calculator.average_progress(self.projects)
        active_count = sum(1 for p in self.projects if 0 < p.progress < 100)
        completed_count = sum(1 for p in self.projects if p.progress == 100)
        avg_completion_days = self.calculator.average_completion_time(self.projects)
        
        # Create stat cards
        cards = [
            ("Total Projects", str(total_projects), "📁"),
            ("Completion Rate", f"{completion_rate:.1f}%", "✅"),
            ("Average Progress", f"{avg_progress:.1f}%", "📈"),
            ("Active Projects", str(active_count), "🚀"),
            ("Completed", str(completed_count), "🎉"),
            ("Avg. Completion", f"{avg_completion_days:.1f} days", "⏱️"),
        ]
        
        for i, (title, value, icon) in enumerate(cards):
            card = StatisticsCard(title, value, icon)
            metrics_grid.addWidget(card, i // 3, i % 3)
        
        layout.addLayout(metrics_grid)

        # Category distribution
        cat_group = QGroupBox("Category Distribution")
        cat_layout = QVBoxLayout()
        
        distribution = self.calculator.category_distribution(self.projects)
        for category, count in sorted(distribution.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total_projects) * 100 if total_projects > 0 else 0
            label = QLabel(f"{category}: {count} projects ({percentage:.1f}%)")
            cat_layout.addWidget(label)
        
        cat_group.setLayout(cat_layout)
        layout.addWidget(cat_group)
        
        layout.addStretch()
        return tab

    def _create_trends_tab(self) -> QWidget:
        """Create trends analysis tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Completion trend
        trend_group = QGroupBox("Completion Trend (Last 4 Weeks)")
        trend_layout = QVBoxLayout()
        
        trend_data = self.calculator.completion_trend(self.projects, 4)
        for week, count in trend_data.items():
            label = QLabel(f"{week}: {count} completed")
            trend_layout.addWidget(label)
        
        trend_group.setLayout(trend_layout)
        layout.addWidget(trend_group)

        # Velocity
        velocity = self.calculator.progress_velocity(self.projects)
        velocity_label = QLabel(f"Average Progress Velocity: {velocity:.1f}% per week")
        velocity_label.setStyleSheet("font-size: 14px; font-weight: bold; margin: 10px;")
        layout.addWidget(velocity_label)
        
        layout.addStretch()
        return tab

    def _create_insights_tab(self) -> QWidget:
        """Create insights and recommendations tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Upcoming deadlines
        deadline_group = QGroupBox("⚠️ Upcoming Deadlines (Next 7 Days)")
        deadline_layout = QVBoxLayout()
        
        upcoming = self.calculator.upcoming_deadlines(self.projects, 7)
        if upcoming:
            for item in upcoming:
                project = item['project']
                days = item['days_until']
                urgency = "🔴" if days <= 1 else "🟡" if days <= 3 else "🟢"
                label = QLabel(
                    f"{urgency} {project.name} - {days} day{'s' if days != 1 else ''} remaining "
                    f"({project.progress}% complete)"
                )
                deadline_layout.addWidget(label)
        else:
            deadline_layout.addWidget(QLabel("No upcoming deadlines"))
        
        deadline_group.setLayout(deadline_layout)
        layout.addWidget(deadline_group)

        # Stale projects
        stale_group = QGroupBox("💤 Stale Projects (No Progress in 7+ Days)")
        stale_layout = QVBoxLayout()
        
        stale = self.calculator.stale_projects(self.projects, 7)
        if stale:
            for item in stale[:10]:  # Show top 10
                project = item['project']
                days = item['days_stale']
                label = QLabel(
                    f"{project.name} - No update for {days} days ({project.progress}% complete)"
                )
                stale_layout.addWidget(label)
        else:
            stale_layout.addWidget(QLabel("All projects are being actively worked on!"))
        
        stale_group.setLayout(stale_layout)
        layout.addWidget(stale_group)
        
        layout.addStretch()
        return tab
