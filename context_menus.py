#!/usr/bin/env python3
"""
Context Menus Module for Project Tracker
Implements right-click context menus with quick actions

Features:
- Right-click on project cards
- Quick actions: Duplicate, Archive, Delete, Copy/Paste
- Clipboard operations
- Keyboard shortcuts integration
- Custom menu styling
"""

from typing import Optional, Callable, Dict, Any, List
from datetime import datetime
import json
import uuid

try:
    from PySide6.QtWidgets import (
        QMenu, QWidget, QMessageBox
    )
    from PySide6.QtCore import Qt, Signal, QObject
    from PySide6.QtGui import QAction, QKeySequence, QClipboard
except ImportError:
    print("ERROR: PySide6 not installed. Install with: pip install PySide6")
    raise


class ProjectContextMenu(QMenu):
    """
    Enhanced context menu for project cards with quick actions
    """
    
    # Signals for actions
    duplicate_requested = Signal(str)  # project_id
    archive_requested = Signal(str)
    edit_requested = Signal(str)
    delete_requested = Signal(str)
    copy_requested = Signal(str)
    move_to_category_requested = Signal(str, str)  # project_id, category
    set_priority_requested = Signal(str, str)  # project_id, priority
    export_project_requested = Signal(str)
    
    def __init__(self, project_data: Dict[str, Any], parent: Optional[QWidget] = None):
        """
        Initialize context menu for a project
        
        Args:
            project_data: Dictionary containing project information
            parent: Parent widget
        """
        super().__init__(parent)
        self.project_data = project_data
        self.project_id = project_data.get('id')
        self.project_name = project_data.get('name', 'Unknown')
        self.is_archived = project_data.get('archived', False)
        self.is_completed = project_data.get('progress', 0) == 100
        
        self._init_menu()
        self._apply_styling()
    
    def _init_menu(self):
        """Initialize menu items"""
        # Edit action
        edit_action = QAction("✏️ Edit Project", self)
        edit_action.setShortcut(QKeySequence("Ctrl+E"))
        edit_action.triggered.connect(lambda: self.edit_requested.emit(self.project_id))
        self.addAction(edit_action)
        
        self.addSeparator()
        
        # Quick actions submenu
        quick_menu = QMenu("⚡ Quick Actions", self)
        
        # Duplicate
        duplicate_action = QAction("📋 Duplicate Project", self)
        duplicate_action.setShortcut(QKeySequence("Ctrl+D"))
        duplicate_action.triggered.connect(lambda: self.duplicate_requested.emit(self.project_id))
        quick_menu.addAction(duplicate_action)
        
        # Archive/Unarchive
        if self.is_archived:
            archive_action = QAction("📂 Unarchive Project", self)
            archive_action.triggered.connect(lambda: self.archive_requested.emit(self.project_id))
        else:
            archive_action = QAction("📦 Archive Project", self)
            archive_action.setShortcut(QKeySequence("Ctrl+A"))
            archive_action.triggered.connect(lambda: self.archive_requested.emit(self.project_id))
        quick_menu.addAction(archive_action)
        
        # Export single project
        export_action = QAction("💾 Export Project", self)
        export_action.triggered.connect(lambda: self.export_project_requested.emit(self.project_id))
        quick_menu.addAction(export_action)
        
        self.addMenu(quick_menu)
        
        # Clipboard operations submenu
        clipboard_menu = QMenu("📋 Clipboard", self)
        
        copy_action = QAction("📄 Copy Project Data", self)
        copy_action.setShortcut(QKeySequence("Ctrl+C"))
        copy_action.triggered.connect(self._copy_to_clipboard)
        clipboard_menu.addAction(copy_action)
        
        copy_name_action = QAction("📝 Copy Project Name", self)
        copy_name_action.triggered.connect(self._copy_name_to_clipboard)
        clipboard_menu.addAction(copy_name_action)
        
        copy_details_action = QAction("📊 Copy as Markdown", self)
        copy_details_action.triggered.connect(self._copy_as_markdown)
        clipboard_menu.addAction(copy_details_action)
        
        self.addMenu(clipboard_menu)
        
        self.addSeparator()
        
        # Category submenu
        category_menu = QMenu("📁 Move to Category", self)
        categories = ["General", "Work", "Personal", "Study", "Health", "Creative", "Finance"]
        for category in categories:
            cat_action = QAction(category, self)
            cat_action.triggered.connect(lambda checked, c=category: 
                                        self.move_to_category_requested.emit(self.project_id, c))
            category_menu.addAction(cat_action)
        self.addMenu(category_menu)
        
        # Priority submenu
        priority_menu = QMenu("🎯 Set Priority", self)
        priorities = [("🔴 High", "high"), ("🟡 Medium", "medium"), ("🟢 Low", "low")]
        for label, priority in priorities:
            priority_action = QAction(label, self)
            priority_action.triggered.connect(lambda checked, p=priority: 
                                             self.set_priority_requested.emit(self.project_id, p))
            priority_menu.addAction(priority_action)
        self.addMenu(priority_menu)
        
        self.addSeparator()
        
        # Delete action
        delete_action = QAction("🗑️ Delete Project", self)
        delete_action.setShortcut(QKeySequence("Delete"))
        delete_action.triggered.connect(self._confirm_delete)
        self.addAction(delete_action)
        
        # Info section
        self.addSeparator()
        info_action = QAction(f"ℹ️ Progress: {self.project_data.get('progress', 0)}%", self)
        info_action.setEnabled(False)
        self.addAction(info_action)
    
    def _copy_to_clipboard(self):
        """Copy full project data as JSON to clipboard"""
        try:
            from PySide6.QtWidgets import QApplication
            clipboard = QApplication.clipboard()
            project_json = json.dumps(self.project_data, indent=2)
            clipboard.setText(project_json)
            if self.parent():
                QMessageBox.information(self.parent(), "Copied", 
                                      "Project data copied to clipboard as JSON")
        except Exception as e:
            print(f"Error copying to clipboard: {e}")
    
    def _copy_name_to_clipboard(self):
        """Copy project name to clipboard"""
        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(self.project_name)
        if self.parent():
            QMessageBox.information(self.parent(), "Copied", 
                                  f"'{self.project_name}' copied to clipboard")
    
    def _copy_as_markdown(self):
        """Copy project as formatted Markdown"""
        markdown = f"""# {self.project_name}

**Category:** {self.project_data.get('category', 'N/A')}
**Progress:** {self.project_data.get('progress', 0)}%
**Created:** {self.project_data.get('created_at', 'N/A')[:10]}
**Deadline:** {self.project_data.get('deadline', 'N/A')[:10] if self.project_data.get('deadline') else 'None'}

## Description
{self.project_data.get('description', 'No description')}

## Tags
{', '.join(['#' + tag for tag in self.project_data.get('tags', [])])}

## Sub-Tasks ({len([t for t in self.project_data.get('sub_tasks', []) if t.get('completed')])}/{len(self.project_data.get('sub_tasks', []))})
{self._format_subtasks_markdown()}
"""
        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(markdown)
        if self.parent():
            QMessageBox.information(self.parent(), "Copied", 
                                  "Project copied as Markdown")
    
    def _format_subtasks_markdown(self) -> str:
        """Format sub-tasks as Markdown checklist"""
        subtasks = self.project_data.get('sub_tasks', [])
        if not subtasks:
            return "- No sub-tasks"
        
        lines = []
        for task in subtasks:
            checkbox = "[x]" if task.get('completed') else "[ ]"
            lines.append(f"- {checkbox} {task.get('name')}")
        return "\n".join(lines)
    
    def _confirm_delete(self):
        """Show confirmation dialog before deleting"""
        if self.parent():
            reply = QMessageBox.question(
                self.parent(),
                'Confirm Delete',
                f'Are you sure you want to delete "{self.project_name}"?\n\nThis action cannot be undone.',
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.delete_requested.emit(self.project_id)
    
    def _apply_styling(self):
        """Apply custom styling to menu"""
        stylesheet = """
            QMenu {
                background-color: #2D2D2D;
                color: #E0E0E0;
                border: 1px solid #404040;
                border-radius: 6px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 25px 8px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #4CAF50;
                color: white;
            }
            QMenu::item:disabled {
                color: #808080;
            }
            QMenu::separator {
                height: 1px;
                background: #404040;
                margin: 5px 10px;
            }
            QMenu::indicator {
                width: 18px;
                height: 18px;
            }
        """
        self.setStyleSheet(stylesheet)


class ContextMenuManager(QObject):
    """
    Manager class to handle context menu creation and clipboard operations
    """
    
    def __init__(self, parent: Optional[QObject] = None):
        super().__init__(parent)
        self.clipboard_data: Optional[Dict[str, Any]] = None
    
    def create_project_menu(self, project_data: Dict[str, Any], parent_widget: QWidget) -> ProjectContextMenu:
        """Create a context menu for a project card"""
        return ProjectContextMenu(project_data, parent_widget)
    
    def duplicate_project(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a duplicate of a project with a new ID"""
        new_project = project_data.copy()
        new_project['id'] = str(uuid.uuid4())
        new_project['name'] = f"{project_data['name']} (Copy)"
        new_project['created_at'] = datetime.now().isoformat()
        new_project['updated_at'] = datetime.now().isoformat()
        new_project['completed_at'] = None
        new_project['progress'] = 0
        new_project['progress_history'] = []
        new_project['time_entries'] = []
        
        if 'sub_tasks' in new_project:
            for task in new_project['sub_tasks']:
                task['id'] = str(uuid.uuid4())
                task['completed'] = False
        
        return new_project
