# Phase 3 Features Integration Guide

This guide explains how to integrate the newly implemented Phase 3 features into your `project_tracker_enhanced.py` application.

## Table of Contents
1. [Context Menus](#1-context-menus)
2. [Skeleton Loading](#2-skeleton-loading)
3. [Rich Text Editor](#3-rich-text-editor)
4. [Onboarding Tutorial](#4-onboarding-tutorial)

---

## 1. Context Menus (#29)

### Overview
Adds right-click context menus to project cards with quick actions like duplicate, archive, copy/paste, and more.

### Integration Steps

#### Step 1: Import the Module
```python
from context_menus import ContextMenuManager, ProjectContextMenu
```

#### Step 2: Initialize Manager in Main Window
```python
class ProjectTrackerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # ... existing code ...
        self.context_menu_manager = ContextMenuManager()
```

#### Step 3: Enable Context Menus in ProjectCard
```python
class ProjectCard(QFrame):
    def __init__(self, project: Project, progress_step: int = 5):
        super().__init__()
        # ... existing code ...
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
    
    def _show_context_menu(self, pos: QPoint):
        """Show context menu on right-click"""
        # Get reference to menu manager from parent
        main_window = self.window()
        if hasattr(main_window, 'context_menu_manager'):
            menu = main_window.context_menu_manager.create_project_menu(
                self.project.to_dict(), 
                self
            )
            
            # Connect signals
            menu.duplicate_requested.connect(main_window._duplicate_project)
            menu.archive_requested.connect(main_window._toggle_archive_project)
            menu.edit_requested.connect(main_window._edit_project)
            menu.delete_requested.connect(self._on_delete)
            menu.move_to_category_requested.connect(main_window._move_project_to_category)
            menu.export_project_requested.connect(main_window._export_single_project)
            
            # Show menu at cursor position
            menu.exec(self.mapToGlobal(pos))
```

#### Step 4: Implement Handler Methods in Main Window
```python
def _duplicate_project(self, project_id: str):
    """Duplicate a project"""
    project = next((p for p in self.projects if p.id == project_id), None)
    if project:
        new_project_data = self.context_menu_manager.duplicate_project(project.to_dict())
        new_project = Project.from_dict(new_project_data)
        self.projects.append(new_project)
        self._refresh_ui()
        self._auto_save()
        self._show_notification("Project Duplicated", f"Created copy of '{project.name}'")

def _toggle_archive_project(self, project_id: str):
    """Archive or unarchive a project"""
    project = next((p for p in self.projects if p.id == project_id), None)
    if project:
        project.archived = not project.archived
        status = "archived" if project.archived else "unarchived"
        self._refresh_ui()
        self._auto_save()
        self._show_notification("Project Updated", f"'{project.name}' {status}")

def _move_project_to_category(self, project_id: str, category: str):
    """Move project to a different category"""
    project = next((p for p in self.projects if p.id == project_id), None)
    if project:
        project.category = category
        project.updated_at = datetime.now().isoformat()
        self._refresh_ui()
        self._auto_save()

def _export_single_project(self, project_id: str):
    """Export a single project"""
    project = next((p for p in self.projects if p.id == project_id), None)
    if project:
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export Project", f"{project.name}.json", "JSON Files (*.json)"
        )
        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(project.to_dict(), f, indent=2)
            self._show_notification("Export Complete", f"'{project.name}' exported")
```

### Testing
1. Right-click on any project card
2. Context menu should appear with all actions
3. Test duplicate, archive, and clipboard operations

---

## 2. Skeleton Loading (#26)

### Overview
Shows animated skeleton screens while loading projects, improving perceived performance.

### Integration Steps

#### Step 1: Import the Module
```python
from skeleton_loading import LoadingStateManager, SkeletonList
```

#### Step 2: Initialize Manager
```python
class ProjectTrackerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # ... existing code ...
        self.loading_manager = LoadingStateManager()
```

#### Step 3: Show Loading UI During Data Load
```python
def _load_data(self):
    """Load projects with skeleton loading UI"""
    # Show skeleton loading
    skeleton = self.loading_manager.show_loading(self.active_container, count=3)
    
    # Simulate async loading (replace with actual async loading if available)
    QTimer.singleShot(1000, lambda: self._finish_loading(skeleton))

def _finish_loading(self, skeleton: SkeletonList):
    """Complete loading and show actual content"""
    # Load actual data
    self.projects = self.data_store.load_projects()
    self._update_category_filter()
    
    # Hide skeleton and show content
    self.loading_manager.hide_loading()
    self._refresh_ui()
```

#### Step 4: Use During Refresh Operations
```python
def _refresh_with_loading(self):
    """Refresh UI with loading animation"""
    if len(self.projects) > 20:  # Only show for large datasets
        skeleton = self.loading_manager.show_loading(self.active_container, count=5)
        QTimer.singleShot(300, lambda: (
            self.loading_manager.hide_loading(),
            self._refresh_ui()
        ))
    else:
        self._refresh_ui()
```

### Testing
1. Start the application
2. Skeleton cards should appear briefly before actual projects load
3. Verify smooth shimmer animation
4. Check transition from skeleton to actual content

---

## 3. Rich Text Editor (#8)

### Overview
Replaces plain text description fields with a Markdown editor featuring live preview, syntax highlighting, and interactive checklists.

### Integration Steps

#### Step 1: Import the Module
```python
from rich_text_editor import RichTextEditor, RichTextDialog
```

#### Step 2: Replace QTextEdit with RichTextEditor in ProjectDetailDialog

Find this code in `_create_basic_tab`:
```python
# OLD CODE:
layout.addWidget(QLabel("<b>Description:</b>"))
self.desc_input = QTextEdit()
self.desc_input.setPlainText(self.project.description)
self.desc_input.setMaximumHeight(100)
layout.addWidget(self.desc_input)
```

Replace with:
```python
# NEW CODE:
layout.addWidget(QLabel("<b>Description (Markdown):</b>"))
self.desc_input = RichTextEditor(self.project.description)
layout.addWidget(self.desc_input)
```

#### Step 3: Update get_project Method

Find this code:
```python
# OLD CODE:
self.project.description = self.desc_input.toPlainText().strip()
```

Replace with:
```python
# NEW CODE:
self.project.description = self.desc_input.get_text().strip()
```

#### Step 4: Add Markdown Support to Project Cards (Optional)

To show rendered Markdown in project cards:
```python
class ProjectCard(QFrame):
    def _init_ui(self):
        # ... existing code ...
        
        # Add description preview if available
        if self.project.description:
            # Show first line of description
            first_line = self.project.description.split('\n')[0][:50]
            desc_label = QLabel(first_line + "..." if len(first_line) == 50 else first_line)
            desc_label.setStyleSheet("font-size: 10px; color: #888; font-style: italic;")
            layout.addWidget(desc_label)
```

### Supported Markdown Syntax
- **Headers**: `# ## ###`
- **Bold**: `**text**` or `__text__`
- **Italic**: `*text*` or `_text_`
- **Code**: `` `code` ``
- **Links**: `[text](url)`
- **Lists**: `- item`
- **Checkboxes**: `- [ ] task` or `- [x] completed`

### Testing
1. Create or edit a project
2. Enter Markdown in the description field
3. Verify syntax highlighting in the editor
4. Check live preview renders correctly
5. Test interactive checkboxes in preview

---

## 4. Onboarding Tutorial (#28)

### Overview
Provides an interactive first-run experience with step-by-step walkthrough, tooltips, and sample project creation.

### Integration Steps

#### Step 1: Import Modules
```python
from onboarding_tutorial import OnboardingTutorial, WelcomeDialog
```

#### Step 2: Add First-Run Check to Main Window
```python
class ProjectTrackerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # ... existing initialization ...
        
        # Check for first run after UI is ready
        QTimer.singleShot(500, self._check_first_run)
    
    def _check_first_run(self):
        """Check if this is the first run and show onboarding"""
        is_first_run = self.settings_manager.get('first_run', 'true') == 'true'
        
        if is_first_run:
            # Show welcome dialog
            welcome = WelcomeDialog(self)
            welcome.start_tutorial.connect(self._start_onboarding)
            
            result = welcome.exec()
            
            # Mark as not first run if user chose so
            if not welcome.should_show_again():
                self.settings_manager.set('first_run', 'false')
            
            # Start tutorial if user clicked "Start Tutorial"
            if result == QDialog.Accepted:
                self._start_onboarding()
    
    def _start_onboarding(self):
        """Start the interactive onboarding tutorial"""
        tutorial = OnboardingTutorial(self)
        tutorial.tutorial_completed.connect(self._on_tutorial_completed)
        tutorial.tutorial_skipped.connect(self._on_tutorial_skipped)
        tutorial.start()
    
    def _on_tutorial_completed(self):
        """Handle tutorial completion"""
        self.settings_manager.set('first_run', 'false')
        
        # Create sample project
        sample_project_data = OnboardingTutorial(self)._create_sample_project()
        sample_project = Project.from_dict(sample_project_data)
        self.projects.append(sample_project)
        
        self._refresh_ui()
        self._auto_save()
        
        self._show_notification(
            "Welcome!", 
            "Tutorial completed! We've created a sample project to get you started."
        )
    
    def _on_tutorial_skipped(self):
        """Handle tutorial skip"""
        self.settings_manager.set('first_run', 'false')
```

#### Step 3: Set Object Names for Tutorial Targets

In your `_create_header` method:
```python
def _create_header(self) -> QHBoxLayout:
    header = QHBoxLayout()
    # ... existing code ...
    
    # Add object names for tutorial targeting
    add_btn.setObjectName("add_button")
    stats_btn.setObjectName("stats_button")
    templates_btn = QPushButton("📋 Templates")
    templates_btn.setObjectName("templates_button")
    # ... rest of code ...
```

In your `_create_filters` method:
```python
def _create_filters(self) -> QHBoxLayout:
    filters = QHBoxLayout()
    
    self.search_input = QLineEdit()
    self.search_input.setObjectName("search_input")  # Add this
    # ... rest of code ...
```

In your `_init_ui` method:
```python
def _init_ui(self):
    # ... existing code ...
    
    self.active_group = QGroupBox("🚀 Active (0/5)")
    self.active_group.setObjectName("active_group")  # Add this
    # ... rest of code ...
```

#### Step 4: Add Manual Tutorial Trigger (Optional)

Add a menu item or button to restart the tutorial:
```python
def _show_tutorial_again(self):
    """Show tutorial again (for testing or help)"""
    tutorial = OnboardingTutorial(self)
    tutorial.tutorial_completed.connect(lambda: self._show_notification(
        "Tutorial Complete", 
        "Thanks for reviewing the tutorial!"
    ))
    tutorial.start()
```

### Testing
1. Delete settings file to simulate first run: `~/.project_tracker/`
2. Start the application
3. Welcome dialog should appear
4. Click "Start Tutorial"
5. Follow through all tutorial steps
6. Verify sample project is created
7. Restart app - tutorial should not show again

---

## Complete Integration Example

Here's a minimal complete example showing all features together:

```python
#!/usr/bin/env python3
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QDialog

# Import new modules
from context_menus import ContextMenuManager
from skeleton_loading import LoadingStateManager
from rich_text_editor import RichTextEditor
from onboarding_tutorial import OnboardingTutorial, WelcomeDialog

# Import existing modules
from project_tracker_enhanced import ProjectTrackerApp, Project

class EnhancedProjectTrackerApp(ProjectTrackerApp):
    """Extended version with Phase 3 features"""
    
    def __init__(self):
        super().__init__()
        
        # Initialize new managers
        self.context_menu_manager = ContextMenuManager()
        self.loading_manager = LoadingStateManager()
        
        # Check first run
        QTimer.singleShot(500, self._check_first_run)
    
    def _check_first_run(self):
        is_first_run = self.settings_manager.get('first_run', 'true') == 'true'
        if is_first_run:
            welcome = WelcomeDialog(self)
            if welcome.exec() == QDialog.Accepted:
                tutorial = OnboardingTutorial(self)
                tutorial.tutorial_completed.connect(self._on_tutorial_completed)
                tutorial.start()
    
    def _on_tutorial_completed(self):
        self.settings_manager.set('first_run', 'false')
        # Add sample project
        sample_data = OnboardingTutorial(self)._create_sample_project()
        self.projects.append(Project.from_dict(sample_data))
        self._refresh_ui()
        self._auto_save()
    
    # Add context menu handlers
    def _duplicate_project(self, project_id: str):
        project = next((p for p in self.projects if p.id == project_id), None)
        if project:
            new_data = self.context_menu_manager.duplicate_project(project.to_dict())
            self.projects.append(Project.from_dict(new_data))
            self._refresh_ui()
            self._auto_save()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = EnhancedProjectTrackerApp()
    window.show()
    sys.exit(app.exec())
```

---

## Troubleshooting

### Context Menus Not Appearing
- Verify `setContextMenuPolicy(Qt.CustomContextMenu)` is called
- Check that signal is connected: `customContextMenuRequested.connect()`
- Ensure parent window has `context_menu_manager` attribute

### Skeleton Loading Not Showing
- Check that loading is shown before actual data loads
- Verify parent widget is correct container
- Increase delay in `QTimer.singleShot()` for testing

### Rich Text Editor Not Rendering
- Ensure Markdown syntax is correct
- Check that `get_text()` is used instead of `toPlainText()`
- Verify preview panel is visible (check splitter)

### Onboarding Not Triggering
- Delete settings file: `rm -rf ~/.project_tracker/`
- Check `first_run` setting: `settings.get('first_run')`
- Verify timer delay is sufficient: `QTimer.singleShot(500, ...)`

---

## Next Steps

After integrating Phase 3 features, consider implementing:

### Phase 4 - Performance
- Lazy loading/virtualization (#22)
- SQLite database migration (#24)

### Phase 5 - Advanced UX  
- Variable typography (#2)
- Enhanced color system (#4)
- Progress charts (#10)
- Heatmap calendar (#12)

### Phase 6 - Ecosystem
- Plugin system (#25)
- Cloud sync (#21)
- Encrypted backups (#31)

---

## Support

For issues or questions:
1. Check the module docstrings for detailed API documentation
2. Review the example code in each module's `if __name__ == "__main__"` section
3. Test individual features in isolation before full integration

Happy coding! 🚀
