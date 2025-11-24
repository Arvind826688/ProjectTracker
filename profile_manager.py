#!/usr/bin/env python3
"""
Profile Manager - Multi-profile support with complete data isolation
Production-ready with secure profile switching and management
"""

import sys
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict
from dataclasses import dataclass, asdict

try:
    from PySide6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
        QDialog, QLineEdit, QListWidget, QListWidgetItem,
        QMessageBox, QTextEdit, QApplication, QGroupBox, QFrame
    )
    from PySide6.QtCore import Qt, QSettings, Signal
    from PySide6.QtGui import QFont, QIcon
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)


@dataclass
class Profile:
    """User profile data"""
    id: str
    name: str
    description: str
    created_at: str
    last_used: str
    projects_count: int = 0
    color: str = "#4CAF50"

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Profile':
        return cls(**data)


class ProfileStore:
    """
    Manages profile storage and data isolation
    
    Features:
    - Profile metadata storage
    - Data directory management
    - Profile switching
    - Backup and restore
    - Data isolation
    """

    def __init__(self, base_path: Optional[Path] = None):
        self.base_path = base_path or (Path.home() / ".project_tracker")
        self.profiles_file = self.base_path / "profiles.json"
        self.profiles: List[Profile] = []
        self.current_profile: Optional[Profile] = None
        
        # Ensure directories exist
        self.base_path.mkdir(parents=True, exist_ok=True)
        self._load_profiles()
        self._ensure_default_profile()

    def _load_profiles(self):
        """Load profiles from disk"""
        if not self.profiles_file.exists():
            return

        try:
            with open(self.profiles_file, 'r') as f:
                data = json.load(f)
                self.profiles = [Profile.from_dict(p) for p in data.get('profiles', [])]
                current_id = data.get('current_profile')
                if current_id:
                    self.current_profile = next(
                        (p for p in self.profiles if p.id == current_id),
                        None
                    )
        except Exception as e:
            print(f"Error loading profiles: {e}")

    def _save_profiles(self):
        """Save profiles to disk"""
        try:
            data = {
                'profiles': [p.to_dict() for p in self.profiles],
                'current_profile': self.current_profile.id if self.current_profile else None,
                'last_saved': datetime.now().isoformat()
            }
            with open(self.profiles_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving profiles: {e}")

    def _ensure_default_profile(self):
        """Ensure at least one profile exists"""
        if not self.profiles:
            default = Profile(
                id="default",
                name="Default",
                description="Default profile",
                created_at=datetime.now().isoformat(),
                last_used=datetime.now().isoformat()
            )
            self.profiles.append(default)
            self.current_profile = default
            self._create_profile_directory(default)
            self._save_profiles()

    def _create_profile_directory(self, profile: Profile):
        """Create profile data directory"""
        profile_dir = self.get_profile_path(profile)
        profile_dir.mkdir(parents=True, exist_ok=True)

    def get_profile_path(self, profile: Profile) -> Path:
        """Get profile data directory path"""
        return self.base_path / "profiles" / profile.id

    def create_profile(self, name: str, description: str = "") -> Optional[Profile]:
        """
        Create new profile
        
        Args:
            name: Profile name
            description: Profile description
        
        Returns:
            Created Profile or None if name exists
        """
        # Check for duplicate names
        if any(p.name.lower() == name.lower() for p in self.profiles):
            return None

        profile = Profile(
            id=f"profile_{datetime.now().timestamp()}",
            name=name,
            description=description,
            created_at=datetime.now().isoformat(),
            last_used=datetime.now().isoformat()
        )

        self.profiles.append(profile)
        self._create_profile_directory(profile)
        self._save_profiles()

        return profile

    def delete_profile(self, profile: Profile) -> bool:
        """
        Delete profile and its data
        
        Args:
            profile: Profile to delete
        
        Returns:
            True if successful
        """
        if len(self.profiles) <= 1:
            return False  # Cannot delete last profile

        if profile == self.current_profile:
            return False  # Cannot delete active profile

        # Remove profile directory
        profile_dir = self.get_profile_path(profile)
        if profile_dir.exists():
            shutil.rmtree(profile_dir)

        # Remove from list
        self.profiles = [p for p in self.profiles if p.id != profile.id]
        self._save_profiles()

        return True

    def switch_profile(self, profile: Profile) -> bool:
        """
        Switch to different profile
        
        Args:
            profile: Target profile
        
        Returns:
            True if successful
        """
        if profile not in self.profiles:
            return False

        self.current_profile = profile
        profile.last_used = datetime.now().isoformat()
        self._save_profiles()

        return True

    def rename_profile(self, profile: Profile, new_name: str) -> bool:
        """
        Rename profile
        
        Args:
            profile: Profile to rename
            new_name: New name
        
        Returns:
            True if successful
        """
        # Check for duplicate names
        if any(p.name.lower() == new_name.lower() and p.id != profile.id 
               for p in self.profiles):
            return False

        profile.name = new_name
        self._save_profiles()
        return True

    def backup_profile(self, profile: Profile, backup_path: Path) -> bool:
        """
        Backup profile data
        
        Args:
            profile: Profile to backup
            backup_path: Destination path for backup
        
        Returns:
            True if successful
        """
        try:
            profile_dir = self.get_profile_path(profile)
            if profile_dir.exists():
                shutil.copytree(profile_dir, backup_path / profile.id)
            return True
        except Exception as e:
            print(f"Backup error: {e}")
            return False

    def restore_profile(self, backup_path: Path, new_name: str) -> Optional[Profile]:
        """
        Restore profile from backup
        
        Args:
            backup_path: Path to backup
            new_name: Name for restored profile
        
        Returns:
            Restored Profile or None if failed
        """
        try:
            # Create new profile
            profile = self.create_profile(new_name, "Restored from backup")
            if not profile:
                return None

            # Copy data
            profile_dir = self.get_profile_path(profile)
            shutil.rmtree(profile_dir)  # Remove empty directory
            shutil.copytree(backup_path, profile_dir)

            return profile
        except Exception as e:
            print(f"Restore error: {e}")
            return None

    def get_all_profiles(self) -> List[Profile]:
        """Get all profiles"""
        return self.profiles.copy()

    def get_current_profile(self) -> Optional[Profile]:
        """Get current active profile"""
        return self.current_profile

    def update_project_count(self, profile: Profile, count: int):
        """Update project count for profile"""
        profile.projects_count = count
        self._save_profiles()


class CreateProfileDialog(QDialog):
    """Dialog for creating new profile"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Profile")
        self.setModal(True)
        self.setMinimumWidth(400)
        self._init_ui()

    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)

        # Name
        layout.addWidget(QLabel("Profile Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter profile name...")
        layout.addWidget(self.name_input)

        # Description
        layout.addWidget(QLabel("Description (optional):"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        self.desc_input.setPlaceholderText("Enter profile description...")
        layout.addWidget(self.desc_input)

        # Buttons
        button_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        create_btn = QPushButton("Create Profile")
        create_btn.clicked.connect(self.accept)
        create_btn.setDefault(True)
        button_layout.addWidget(create_btn)

        layout.addLayout(button_layout)

    def get_profile_data(self) -> Optional[Dict[str, str]]:
        """Get profile data from dialog"""
        name = self.name_input.text().strip()
        if not name:
            return None

        return {
            'name': name,
            'description': self.desc_input.toPlainText().strip()
        }


class ProfileManagerWidget(QWidget):
    """
    UI widget for managing profiles
    
    Features:
    - List all profiles
    - Create new profile
    - Delete profile
    - Switch profile
    - Rename profile
    - Backup/restore
    """

    profile_switched = Signal(Profile)

    def __init__(self, profile_store: ProfileStore, parent=None):
        super().__init__(parent)
        self.store = profile_store
        self._init_ui()
        self._refresh_profiles()

    def _init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("👤 Profile Manager")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50;")
        layout.addWidget(title)

        # Current profile display
        current_group = QGroupBox("Current Profile")
        current_layout = QHBoxLayout()
        self.current_label = QLabel()
        self.current_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        current_layout.addWidget(self.current_label)
        current_group.setLayout(current_layout)
        layout.addWidget(current_group)

        # Profile list
        list_group = QGroupBox("All Profiles")
        list_layout = QVBoxLayout()
        self.profile_list = QListWidget()
        self.profile_list.itemDoubleClicked.connect(self._on_profile_double_click)
        list_layout.addWidget(self.profile_list)
        list_group.setLayout(list_layout)
        layout.addWidget(list_group)

        # Actions
        actions_layout = QHBoxLayout()

        create_btn = QPushButton("➕ Create")
        create_btn.clicked.connect(self._create_profile)
        actions_layout.addWidget(create_btn)

        switch_btn = QPushButton("🔄 Switch")
        switch_btn.clicked.connect(self._switch_profile)
        actions_layout.addWidget(switch_btn)

        rename_btn = QPushButton("✏️ Rename")
        rename_btn.clicked.connect(self._rename_profile)
        actions_layout.addWidget(rename_btn)

        delete_btn = QPushButton("🗑️ Delete")
        delete_btn.clicked.connect(self._delete_profile)
        actions_layout.addWidget(delete_btn)

        layout.addLayout(actions_layout)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)

    def _refresh_profiles(self):
        """Refresh profile list"""
        self.profile_list.clear()

        current = self.store.get_current_profile()
        if current:
            self.current_label.setText(f"{current.name} ({current.projects_count} projects)")

        for profile in self.store.get_all_profiles():
            item_text = f"{profile.name}"
            if profile == current:
                item_text += " ✔ (Active)"
            item_text += f" - {profile.projects_count} projects"

            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, profile)
            self.profile_list.addItem(item)

    def _create_profile(self):
        """Create new profile"""
        dialog = CreateProfileDialog(self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_profile_data()
            if data:
                profile = self.store.create_profile(data['name'], data['description'])
                if profile:
                    self._refresh_profiles()
                    QMessageBox.information(
                        self, "Success",
                        f"Profile '{profile.name}' created successfully!"
                    )
                else:
                    QMessageBox.warning(
                        self, "Error",
                        "A profile with this name already exists."
                    )

    def _switch_profile(self):
        """Switch to selected profile"""
        current_item = self.profile_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Error", "Please select a profile.")
            return

        profile = current_item.data(Qt.UserRole)
        if profile == self.store.get_current_profile():
            QMessageBox.information(self, "Info", "This profile is already active.")
            return

        reply = QMessageBox.question(
            self, 'Confirm Switch',
            f'Switch to profile "{profile.name}"?\n\n'
            'The application will need to reload.',
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            if self.store.switch_profile(profile):
                self.profile_switched.emit(profile)
                self._refresh_profiles()
                QMessageBox.information(
                    self, "Success",
                    f"Switched to profile '{profile.name}'.\nPlease restart the application."
                )

    def _rename_profile(self):
        """Rename selected profile"""
        current_item = self.profile_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Error", "Please select a profile.")
            return

        profile = current_item.data(Qt.UserRole)
        new_name, ok = QLineEdit().getText(
            self, "Rename Profile",
            "Enter new name:",
            text=profile.name
        )

        if ok and new_name.strip():
            if self.store.rename_profile(profile, new_name.strip()):
                self._refresh_profiles()
                QMessageBox.information(self, "Success", "Profile renamed successfully!")
            else:
                QMessageBox.warning(self, "Error", "A profile with this name already exists.")

    def _delete_profile(self):
        """Delete selected profile"""
        current_item = self.profile_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Error", "Please select a profile.")
            return

        profile = current_item.data(Qt.UserRole)

        if profile == self.store.get_current_profile():
            QMessageBox.warning(
                self, "Error",
                "Cannot delete the active profile. Switch to another profile first."
            )
            return

        if len(self.store.get_all_profiles()) <= 1:
            QMessageBox.warning(
                self, "Error",
                "Cannot delete the last profile."
            )
            return

        reply = QMessageBox.question(
            self, 'Confirm Delete',
            f'Delete profile "{profile.name}"?\n\n'
            'All data for this profile will be permanently deleted!',
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            if self.store.delete_profile(profile):
                self._refresh_profiles()
                QMessageBox.information(self, "Success", "Profile deleted successfully!")

    def _on_profile_double_click(self, item):
        """Handle profile double-click"""
        self._switch_profile()


def create_profile_manager(base_path: Optional[Path] = None) -> Tuple[ProfileStore, ProfileManagerWidget]:
    """
    Factory function to create profile management system
    
    Args:
        base_path: Base directory for profiles
    
    Returns:
        Tuple of (ProfileStore, ProfileManagerWidget)
    """
    store = ProfileStore(base_path)
    widget = ProfileManagerWidget(store)
    return store, widget


# Example usage
if __name__ == "__main__":
    from typing import Tuple
    
    app = QApplication(sys.argv)

    store, widget = create_profile_manager()
    widget.resize(500, 400)
    widget.show()

    sys.exit(app.exec())
