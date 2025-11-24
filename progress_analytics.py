#!/usr/bin/env python3
"""
Progress Analytics - Historical tracking, statistics, and predictive completion estimates
Production-ready analytics engine with data persistence
"""

import sys
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass, asdict
from collections import defaultdict
import statistics

try:
    from PySide6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
        QFrame, QTabWidget, QTextEdit, QApplication, QGroupBox
    )
    from PySide6.QtCore import Qt, QTimer
    from PySide6.QtGui import QFont
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)


@dataclass
class ProgressEntry:
    """Single progress change entry"""
    timestamp: str
    project_id: str
    old_value: int
    new_value: int
    delta: int

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'ProgressEntry':
        return cls(**data)


@dataclass
class DailyStats:
    """Daily progress statistics"""
    date: str
    projects_worked: int
    total_progress_gained: int
    projects_completed: int
    avg_progress_per_project: float

    def to_dict(self) -> dict:
        return asdict(self)


class ProgressHistoryStore:
    """
    Persistent storage for progress history
    
    Features:
    - Efficient storage of progress changes
    - Daily aggregation
    - Historical queries
    - Data pruning for old entries
    """

    def __init__(self, filename: str = "progress_history.json"):
        self.filepath = Path.home() / ".project_tracker" / filename
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self.entries: List[ProgressEntry] = []
        self._load()

    def add_entry(self, project_id: str, old_value: int, new_value: int):
        """Add new progress entry"""
        entry = ProgressEntry(
            timestamp=datetime.now().isoformat(),
            project_id=project_id,
            old_value=old_value,
            new_value=new_value,
            delta=new_value - old_value
        )
        self.entries.append(entry)
        self._save_debounced()

    def get_entries(self, project_id: Optional[str] = None, 
                    start_date: Optional[datetime] = None,
                    end_date: Optional[datetime] = None) -> List[ProgressEntry]:
        """Get filtered progress entries"""
        filtered = self.entries

        if project_id:
            filtered = [e for e in filtered if e.project_id == project_id]

        if start_date:
            start_iso = start_date.isoformat()
            filtered = [e for e in filtered if e.timestamp >= start_iso]

        if end_date:
            end_iso = end_date.isoformat()
            filtered = [e for e in filtered if e.timestamp <= end_iso]

        return filtered

    def get_daily_stats(self, days: int = 30) -> List[DailyStats]:
        """Calculate daily statistics"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        # Group entries by date
        daily_entries: Dict[str, List[ProgressEntry]] = defaultdict(list)
        for entry in self.get_entries(start_date=start_date, end_date=end_date):
            date_key = entry.timestamp[:10]  # YYYY-MM-DD
            daily_entries[date_key].append(entry)

        # Calculate stats for each day
        stats = []
        current_date = start_date
        while current_date <= end_date:
            date_key = current_date.strftime("%Y-%m-%d")
            entries = daily_entries.get(date_key, [])

            if entries:
                projects = set(e.project_id for e in entries)
                total_progress = sum(e.delta for e in entries if e.delta > 0)
                completions = sum(1 for e in entries if e.new_value == 100 and e.old_value < 100)
                avg_progress = total_progress / len(projects) if projects else 0.0

                stats.append(DailyStats(
                    date=date_key,
                    projects_worked=len(projects),
                    total_progress_gained=total_progress,
                    projects_completed=completions,
                    avg_progress_per_project=round(avg_progress, 2)
                ))
            else:
                stats.append(DailyStats(
                    date=date_key,
                    projects_worked=0,
                    total_progress_gained=0,
                    projects_completed=0,
                    avg_progress_per_project=0.0
                ))

            current_date += timedelta(days=1)

        return stats

    def prune_old_entries(self, days: int = 90):
        """Remove entries older than specified days"""
        cutoff = datetime.now() - timedelta(days=days)
        cutoff_iso = cutoff.isoformat()
        self.entries = [e for e in self.entries if e.timestamp >= cutoff_iso]
        self._save()

    def _load(self):
        """Load history from disk"""
        if not self.filepath.exists():
            return

        try:
            with open(self.filepath, 'r') as f:
                data = json.load(f)
                self.entries = [ProgressEntry.from_dict(e) for e in data.get('entries', [])]
        except Exception as e:
            print(f"Error loading progress history: {e}")

    def _save(self):
        """Save history to disk"""
        try:
            data = {
                'entries': [e.to_dict() for e in self.entries],
                'last_saved': datetime.now().isoformat()
            }
            with open(self.filepath, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving progress history: {e}")

    def _save_debounced(self):
        """Save with debouncing (implement with QTimer in UI context)"""
        self._save()


class ProgressAnalyzer:
    """
    Analyzes progress patterns and makes predictions
    
    Features:
    - Average daily progress calculation
    - Completion time prediction
    - Velocity tracking
    - Trend analysis
    """

    def __init__(self, history_store: ProgressHistoryStore):
        self.store = history_store

    def calculate_velocity(self, project_id: str, days: int = 7) -> float:
        """
        Calculate average daily progress velocity
        
        Returns:
            Average progress points per day
        """
        start_date = datetime.now() - timedelta(days=days)
        entries = self.store.get_entries(project_id=project_id, start_date=start_date)

        if not entries:
            return 0.0

        # Calculate total positive progress
        total_progress = sum(e.delta for e in entries if e.delta > 0)

        # Get unique days worked
        dates = set(e.timestamp[:10] for e in entries)
        days_worked = len(dates)

        if days_worked == 0:
            return 0.0

        return total_progress / days_worked

    def predict_completion(self, project_id: str, current_progress: int) -> Optional[datetime]:
        """
        Predict project completion date based on velocity
        
        Returns:
            Estimated completion datetime or None if cannot predict
        """
        if current_progress >= 100:
            return None

        velocity = self.calculate_velocity(project_id, days=14)

        if velocity <= 0:
            return None

        remaining = 100 - current_progress
        days_to_complete = remaining / velocity

        return datetime.now() + timedelta(days=days_to_complete)

    def get_productivity_trend(self, days: int = 30) -> str:
        """
        Analyze overall productivity trend
        
        Returns:
            Trend description: 'increasing', 'stable', 'decreasing'
        """
        stats = self.store.get_daily_stats(days=days)

        if len(stats) < 7:
            return 'insufficient_data'

        # Split into two halves
        mid = len(stats) // 2
        first_half = stats[:mid]
        second_half = stats[mid:]

        avg_first = statistics.mean(s.total_progress_gained for s in first_half)
        avg_second = statistics.mean(s.total_progress_gained for s in second_half)

        if avg_second > avg_first * 1.2:
            return 'increasing'
        elif avg_second < avg_first * 0.8:
            return 'decreasing'
        else:
            return 'stable'

    def get_most_productive_time(self, project_id: Optional[str] = None) -> Dict[str, int]:
        """
        Find most productive hours of the day
        
        Returns:
            Dictionary mapping hour to progress count
        """
        entries = self.store.get_entries(project_id=project_id)
        hourly_progress = defaultdict(int)

        for entry in entries:
            if entry.delta > 0:
                hour = datetime.fromisoformat(entry.timestamp).hour
                hourly_progress[str(hour)] += entry.delta

        return dict(hourly_progress)

    def get_statistics_summary(self, days: int = 30) -> Dict[str, any]:
        """
        Get comprehensive statistics summary
        
        Returns:
            Dictionary with various statistics
        """
        daily_stats = self.store.get_daily_stats(days=days)

        total_progress = sum(s.total_progress_gained for s in daily_stats)
        total_completions = sum(s.projects_completed for s in daily_stats)
        avg_daily_progress = total_progress / len(daily_stats) if daily_stats else 0

        return {
            'total_progress_gained': total_progress,
            'total_projects_completed': total_completions,
            'avg_daily_progress': round(avg_daily_progress, 2),
            'days_analyzed': days,
            'productivity_trend': self.get_productivity_trend(days),
            'total_entries': len(self.store.entries)
        }


class ProgressHistoryWidget(QWidget):
    """
    UI widget displaying progress history and analytics
    
    Features:
    - Historical timeline view
    - Statistics dashboard
    - Predictions display
    - Trend visualization
    """

    def __init__(self, analyzer: ProgressAnalyzer, parent=None):
        super().__init__(parent)
        self.analyzer = analyzer
        self._init_ui()
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self.refresh_data)
        self._refresh_timer.start(60000)  # Refresh every minute

    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("📊 Progress Analytics")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50;")
        layout.addWidget(title)

        # Tabs for different views
        tabs = QTabWidget()

        # Statistics tab
        stats_widget = self._create_statistics_widget()
        tabs.addTab(stats_widget, "📈 Statistics")

        # Daily activity tab
        daily_widget = self._create_daily_activity_widget()
        tabs.addTab(daily_widget, "📅 Daily Activity")

        # Timeline tab
        timeline_widget = self._create_timeline_widget()
        tabs.addTab(timeline_widget, "⏱️ Timeline")

        layout.addWidget(tabs)

    def _create_statistics_widget(self) -> QWidget:
        """Create statistics overview widget"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMaximumHeight(300)
        layout.addWidget(self.stats_text)

        return widget

    def _create_daily_activity_widget(self) -> QWidget:
        """Create daily activity widget"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        self.daily_container = QWidget()
        self.daily_layout = QVBoxLayout(self.daily_container)
        scroll.setWidget(self.daily_container)

        layout.addWidget(scroll)
        return widget

    def _create_timeline_widget(self) -> QWidget:
        """Create timeline widget"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        self.timeline_text = QTextEdit()
        self.timeline_text.setReadOnly(True)
        layout.addWidget(self.timeline_text)

        return widget

    def refresh_data(self):
        """Refresh all analytics data"""
        self._update_statistics()
        self._update_daily_activity()
        self._update_timeline()

    def _update_statistics(self):
        """Update statistics view"""
        stats = self.analyzer.get_statistics_summary(30)

        text = f"""
<h3>30-Day Statistics</h3>
<ul>
<li><b>Total Progress Gained:</b> {stats['total_progress_gained']}%</li>
<li><b>Projects Completed:</b> {stats['total_projects_completed']}</li>
<li><b>Average Daily Progress:</b> {stats['avg_daily_progress']}%</li>
<li><b>Productivity Trend:</b> {stats['productivity_trend'].title()}</li>
<li><b>Total History Entries:</b> {stats['total_entries']}</li>
</ul>
"""
        self.stats_text.setHtml(text)

    def _update_daily_activity(self):
        """Update daily activity view"""
        # Clear existing
        while self.daily_layout.count():
            item = self.daily_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Get daily stats
        daily_stats = self.analyzer.store.get_daily_stats(14)

        for stat in reversed(daily_stats):  # Most recent first
            if stat.projects_worked > 0:
                day_widget = QFrame()
                day_widget.setFrameStyle(QFrame.StyledPanel)
                day_widget.setStyleSheet("""
                    QFrame {
                        background-color: #2D2D2D;
                        border-radius: 5px;
                        padding: 8px;
                        margin: 3px;
                    }
                """)

                day_layout = QVBoxLayout(day_widget)

                date_label = QLabel(f"<b>{stat.date}</b>")
                day_layout.addWidget(date_label)

                info_label = QLabel(
                    f"Projects: {stat.projects_worked} | "
                    f"Progress: +{stat.total_progress_gained}% | "
                    f"Completed: {stat.projects_completed}"
                )
                info_label.setStyleSheet("color: #B0B0B0; font-size: 11px;")
                day_layout.addWidget(info_label)

                self.daily_layout.addWidget(day_widget)

        self.daily_layout.addStretch()

    def _update_timeline(self):
        """Update timeline view"""
        entries = self.analyzer.store.get_entries()[-50:]  # Last 50 entries

        text = "<h3>Recent Activity</h3><ul>"
        for entry in reversed(entries):
            timestamp = datetime.fromisoformat(entry.timestamp)
            time_str = timestamp.strftime("%Y-%m-%d %H:%M")
            color = "#4CAF50" if entry.delta > 0 else "#F44336"
            text += f'<li><span style="color: {color};">{time_str}</span>: '
            text += f'Progress {entry.old_value}% → {entry.new_value}% '
            text += f'({entry.delta:+d}%)</li>'
        text += "</ul>"

        self.timeline_text.setHtml(text)


def create_progress_tracker(history_store: ProgressHistoryStore) -> Tuple[ProgressAnalyzer, ProgressHistoryWidget]:
    """
    Factory function to create progress tracking system
    
    Returns:
        Tuple of (analyzer, widget)
    """
    analyzer = ProgressAnalyzer(history_store)
    widget = ProgressHistoryWidget(analyzer)
    return analyzer, widget


# Example usage
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Create history store
    store = ProgressHistoryStore("test_history.json")

    # Add sample data
    for i in range(20):
        store.add_entry("project1", i * 5, (i + 1) * 5)

    # Create analyzer and widget
    analyzer, widget = create_progress_tracker(store)
    widget.refresh_data()
    widget.resize(600, 500)
    widget.show()

    sys.exit(app.exec())
