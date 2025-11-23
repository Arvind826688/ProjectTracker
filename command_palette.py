#!/usr/bin/env python3
"""
Command Palette Module for Project Tracker
Implements Ctrl+K style command palette with fuzzy search
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QLabel
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from typing import List, Dict, Callable, Any
import re


class Command:
    """Represents a single command in the palette"""

    def __init__(self, name: str, description: str, category: str, 
                 handler: Callable, icon: str = "⚡", keywords: List[str] = None):
        self.name = name
        self.description = description
        self.category = category
        self.handler = handler
        self.icon = icon
        self.keywords = keywords or []
        self.keywords.extend(name.lower().split())

    def matches(self, query: str) -> int:
        """Check if command matches query and return relevance score"""
        query = query.lower()
        score = 0

        # Exact match in name
        if query in self.name.lower():
            score += 100

        # Match in description
        if query in self.description.lower():
            score += 50

        # Match in keywords
        for keyword in self.keywords:
            if query in keyword:
                score += 30

        # Fuzzy match - consecutive characters
        if self._fuzzy_match(query, self.name.lower()):
            score += 20

        return score

    def _fuzzy_match(self, query: str, text: str) -> bool:
        """Check if query characters appear in order in text"""
        query_idx = 0
        for char in text:
            if query_idx < len(query) and char == query[query_idx]:
                query_idx += 1
        return query_idx == len(query)


class CommandPalette(QDialog):
    """Command palette dialog with fuzzy search"""

    command_executed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.commands: List[Command] = []
        self.filtered_commands: List[Command] = []
        self._init_ui()
        self._register_default_commands()

    def _init_ui(self):
        """Initialize command palette UI"""
        self.setWindowTitle("Command Palette")
        self.setModal(True)
        self.setMinimumSize(700, 500)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)

        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # Search input
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Type a command or search...")
        self.search_input.textChanged.connect(self._on_search_changed)
        self.search_input.returnPressed.connect(self._execute_selected)
        
        # Style search input
        search_font = QFont()
        search_font.setPointSize(14)
        self.search_input.setFont(search_font)
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 15px;
                border: none;
                border-bottom: 2px solid #4CAF50;
                background-color: #2D2D2D;
                color: #E0E0E0;
            }
        """)
        layout.addWidget(self.search_input)

        # Results list
        self.results_list = QListWidget()
        self.results_list.itemClicked.connect(self._on_item_clicked)
        self.results_list.setStyleSheet("""
            QListWidget {
                border: none;
                background-color: #252525;
                color: #E0E0E0;
                outline: none;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #3D3D3D;
            }
            QListWidget::item:selected {
                background-color: #3D3D3D;
                color: #FFFFFF;
            }
            QListWidget::item:hover {
                background-color: #353535;
            }
        """)
        layout.addWidget(self.results_list)

        # Status bar
        self.status_label = QLabel("Press Enter to execute, Esc to cancel")
        self.status_label.setStyleSheet("""
            QLabel {
                padding: 8px;
                background-color: #1E1E1E;
                color: #B0B0B0;
                border-top: 1px solid #3D3D3D;
                font-size: 11px;
            }
        """)
        layout.addWidget(self.status_label)

    def _register_default_commands(self):
        """Register default commands"""
        # These will be connected to main window methods when shown
        default_commands = [
            Command("Create Project", "Add a new project", "Project", None, "➕", ["new", "add"]),
            Command("Delete Project", "Delete selected project", "Project", None, "🗑️", ["remove"]),
            Command("Search Projects", "Focus search bar", "Navigation", None, "🔍", ["find"]),
            Command("Show Statistics", "Open statistics dashboard", "View", None, "📊", ["dashboard", "stats"]),
            Command("Export Data", "Export all projects", "Data", None, "💾", ["save", "backup"]),
            Command("Import Data", "Import projects from file", "Data", None, "📥", ["load"]),
            Command("Settings", "Open settings", "Application", None, "⚙️", ["preferences", "config"]),
            Command("Toggle Theme", "Switch between dark and light theme", "View", None, "🌓"),
            Command("Sort by Progress", "Sort projects by progress", "Sort", None, "📈"),
            Command("Sort by Deadline", "Sort projects by deadline", "Sort", None, "📅"),
            Command("Sort Alphabetically", "Sort projects alphabetically", "Sort", None, "🔤"),
            Command("Filter Upcoming", "Show only upcoming projects", "Filter", None, "📋"),
            Command("Filter Active", "Show only active projects", "Filter", None, "🚀"),
            Command("Filter Completed", "Show only completed projects", "Filter", None, "✅"),
            Command("Create Backup", "Create data backup", "Data", None, "💾", ["save"]),
            Command("Keyboard Shortcuts", "Show all keyboard shortcuts", "Help", None, "⌨️"),
            Command("Generate Report", "Generate project report", "Reports", None, "📄"),
            Command("Project Templates", "Manage project templates", "Templates", None, "📑"),
            Command("Focus Mode", "Enter focus mode", "View", None, "🎯"),
            Command("Quick Progress +5", "Increase progress by 5%", "Progress", None, "⬆️"),
            Command("Quick Progress -5", "Decrease progress by 5%", "Progress", None, "⬇️"),
        ]
        
        self.commands.extend(default_commands)

    def register_command(self, command: Command):
        """Register a new command"""
        self.commands.append(command)

    def register_commands(self, commands: List[Command]):
        """Register multiple commands"""
        self.commands.extend(commands)

    def show_palette(self):
        """Show the command palette"""
        self.search_input.clear()
        self.search_input.setFocus()
        self._refresh_results()
        self.exec()

    def _on_search_changed(self, text: str):
        """Handle search text change"""
        self._refresh_results(text)

    def _refresh_results(self, query: str = ""):
        """Refresh command results based on query"""
        self.results_list.clear()
        
        if not query:
            # Show all commands grouped by category
            self.filtered_commands = self.commands[:20]  # Limit initial display
        else:
            # Filter and sort by relevance
            scored_commands = []
            for cmd in self.commands:
                score = cmd.matches(query)
                if score > 0:
                    scored_commands.append((score, cmd))
            
            scored_commands.sort(key=lambda x: x[0], reverse=True)
            self.filtered_commands = [cmd for score, cmd in scored_commands[:20]]

        # Populate list
        for cmd in self.filtered_commands:
            item_text = f"{cmd.icon}  {cmd.name}\n    {cmd.description} • {cmd.category}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, cmd)
            self.results_list.addItem(item)

        # Select first item
        if self.results_list.count() > 0:
            self.results_list.setCurrentRow(0)

        # Update status
        self.status_label.setText(
            f"{self.results_list.count()} commands found • Press Enter to execute"
        )

    def _execute_selected(self):
        """Execute the currently selected command"""
        current_item = self.results_list.currentItem()
        if current_item:
            cmd = current_item.data(Qt.UserRole)
            if cmd and cmd.handler:
                self.accept()
                cmd.handler()
            self.command_executed.emit(cmd.name if cmd else "")

    def _on_item_clicked(self, item):
        """Handle item click"""
        self._execute_selected()

    def keyPressEvent(self, event):
        """Handle key press events"""
        if event.key() == Qt.Key_Escape:
            self.reject()
        elif event.key() == Qt.Key_Down:
            current = self.results_list.currentRow()
            if current < self.results_list.count() - 1:
                self.results_list.setCurrentRow(current + 1)
        elif event.key() == Qt.Key_Up:
            current = self.results_list.currentRow()
            if current > 0:
                self.results_list.setCurrentRow(current - 1)
        else:
            super().keyPressEvent(event)
