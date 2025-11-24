#!/usr/bin/env python3
"""
Data Storage System - Production Ready
Implements secure persistence, backup, versioning, and export
"""

import json
import shutil
import csv
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import threading
import time

try:
    from .models import Project
except ImportError:
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from core.models import Project


class DataStore:
    """Enhanced persistence with version history and atomic writes"""
    
    VERSION = "2.0"
    MAX_BACKUPS = 10
    AUTO_SAVE_INTERVAL = 30  # seconds
    
    def __init__(self, filename: str = "projects_data.json"):
        self.filepath = Path.home() / ".project_tracker" / filename
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        
        # Version history
        self.version_history_dir = self.filepath.parent / "history"
        self.version_history_dir.mkdir(exist_ok=True)
        
        # Backup directory
        self.backup_dir = self.filepath.parent / "backups"
        self.backup_dir.mkdir(exist_ok=True)
        
        # Debounce mechanism
        self._save_timer: Optional[threading.Timer] = None
        self._pending_save = False
        self._lock = threading.Lock()
    
    def load_projects(self) -> List[Project]:
        """Load projects from disk with error recovery"""
        if not self.filepath.exists():
            return []
        
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                # Version compatibility
                version = data.get('version', '1.0')
                if version != self.VERSION:
                    print(f"Loading data from version {version}, current version is {self.VERSION}")
                
                projects_data = data.get('projects', [])
                return [Project.from_dict(p) for p in projects_data]
        
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON: {e}")
            # Try to restore from backup
            return self._restore_from_latest_backup()
        
        except Exception as e:
            print(f"Error loading data: {e}")
            return self._restore_from_latest_backup()
    
    def save_projects(self, projects: List[Project], debounce: bool = True):
        """Save projects with debouncing and atomic writes"""
        if debounce:
            self._schedule_debounced_save(projects)
        else:
            self._immediate_save(projects)
    
    def _schedule_debounced_save(self, projects: List[Project]):
        """Schedule a debounced save operation"""
        with self._lock:
            # Cancel existing timer
            if self._save_timer is not None:
                self._save_timer.cancel()
            
            # Schedule new save
            self._save_timer = threading.Timer(
                2.0,  # Wait 2 seconds after last change
                lambda: self._immediate_save(projects)
            )
            self._save_timer.start()
    
    def _immediate_save(self, projects: List[Project]):
        """Perform immediate save with version history"""
        with self._lock:
            data = {
                'projects': [p.to_dict() for p in projects],
                'last_saved': datetime.now().isoformat(),
                'version': self.VERSION,
                'metadata': {
                    'total_projects': len(projects),
                    'active_projects': len([p for p in projects if 0 < p.progress < 100]),
                    'completed_projects': len([p for p in projects if p.progress == 100])
                }
            }
            
            try:
                # Create version history if file exists
                if self.filepath.exists():
                    self._create_version_backup()
                
                # Write to temporary file first (atomic write)
                temp_path = self.filepath.with_suffix('.tmp')
                with open(temp_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                
                # Atomic rename
                temp_path.replace(self.filepath)
                
                print(f"✓ Data saved successfully at {datetime.now().strftime('%H:%M:%S')}")
            
            except Exception as e:
                print(f"✗ Error saving data: {e}")
    
    def _create_version_backup(self):
        """Create versioned backup of current data"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            version_file = self.version_history_dir / f"version_{timestamp}.json"
            
            # Copy current file to version history
            shutil.copy2(self.filepath, version_file)
            
            # Clean old versions (keep only MAX_BACKUPS)
            versions = sorted(self.version_history_dir.glob("version_*.json"))
            if len(versions) > self.MAX_BACKUPS:
                for old_version in versions[:-self.MAX_BACKUPS]:
                    old_version.unlink()
        
        except Exception as e:
            print(f"Warning: Could not create version backup: {e}")
    
    def get_version_history(self) -> List[dict]:
        """Get list of available version backups"""
        versions = sorted(
            self.version_history_dir.glob("version_*.json"),
            reverse=True
        )
        
        result = []
        for version_file in versions:
            try:
                stat = version_file.stat()
                result.append({
                    'filename': version_file.name,
                    'path': str(version_file),
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'readable_time': datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                })
            except Exception as e:
                print(f"Error reading version {version_file.name}: {e}")
        
        return result
    
    def restore_version(self, version_filename: str) -> bool:
        """Restore from a specific version"""
        version_path = self.version_history_dir / version_filename
        
        if not version_path.exists():
            print(f"Version file not found: {version_filename}")
            return False
        
        try:
            # Create backup of current state before restoring
            if self.filepath.exists():
                backup_path = self.backup_dir / f"before_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                shutil.copy2(self.filepath, backup_path)
            
            # Restore version
            shutil.copy2(version_path, self.filepath)
            print(f"✓ Restored from version: {version_filename}")
            return True
        
        except Exception as e:
            print(f"✗ Error restoring version: {e}")
            return False
    
    def _restore_from_latest_backup(self) -> List[Project]:
        """Restore from the latest available backup"""
        versions = self.get_version_history()
        
        if not versions:
            print("No backup versions available")
            return []
        
        latest = versions[0]
        print(f"Attempting to restore from latest backup: {latest['readable_time']}")
        
        try:
            with open(latest['path'], 'r', encoding='utf-8') as f:
                data = json.load(f)
                projects_data = data.get('projects', [])
                print(f"✓ Restored {len(projects_data)} projects from backup")
                return [Project.from_dict(p) for p in projects_data]
        
        except Exception as e:
            print(f"✗ Error restoring from backup: {e}")
            return []
    
    def export_json(self, projects: List[Project], export_path: str):
        """Export projects to JSON file"""
        data = {
            'projects': [p.to_dict() for p in projects],
            'exported_at': datetime.now().isoformat(),
            'version': self.VERSION,
            'source': 'Project Tracker'
        }
        
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"✓ Exported to JSON: {export_path}")
        
        except Exception as e:
            print(f"✗ Error exporting to JSON: {e}")
            raise
    
    def export_csv(self, projects: List[Project], export_path: str):
        """Export projects to CSV format"""
        try:
            with open(export_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Header
                writer.writerow([
                    'ID', 'Name', 'Progress', 'Category', 'Status', 
                    'Created', 'Completed', 'Deadline', 'Total Time (hours)',
                    'Sub-Tasks', 'Tags', 'Paused', 'Archived'
                ])
                
                # Data rows
                for project in projects:
                    status = project.get_status().value
                    total_hours = project.get_total_time_hours()
                    tags = ', '.join([tag.name for tag in project.tags])
                    subtask_info = f"{sum(1 for t in project.sub_tasks if t.completed)}/{len(project.sub_tasks)}"
                    
                    writer.writerow([
                        project.id,
                        project.name,
                        f"{project.progress}%",
                        project.category,
                        status,
                        project.created_at[:10],
                        project.completed_at[:10] if project.completed_at else 'N/A',
                        project.deadline[:10] if project.deadline else 'N/A',
                        f"{total_hours:.2f}",
                        subtask_info if project.sub_tasks else '0/0',
                        tags,
                        'Yes' if project.paused else 'No',
                        'Yes' if project.archived else 'No'
                    ])
            
            print(f"✓ Exported to CSV: {export_path}")
        
        except Exception as e:
            print(f"✗ Error exporting to CSV: {e}")
            raise
    
    def import_json(self, import_path: str) -> List[Project]:
        """Import projects from JSON file"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                projects_data = data.get('projects', [])
                projects = [Project.from_dict(p) for p in projects_data]
                print(f"✓ Imported {len(projects)} projects from JSON")
                return projects
        
        except Exception as e:
            print(f"✗ Error importing from JSON: {e}")
            raise
    
    def create_manual_backup(self, backup_name: Optional[str] = None) -> str:
        """Create a manual backup with custom name"""
        if backup_name:
            filename = f"{backup_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        else:
            filename = f"manual_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        backup_path = self.backup_dir / filename
        
        try:
            if self.filepath.exists():
                shutil.copy2(self.filepath, backup_path)
                print(f"✓ Manual backup created: {filename}")
                return str(backup_path)
            else:
                print("No data file to backup")
                return ""
        
        except Exception as e:
            print(f"✗ Error creating backup: {e}")
            raise
    
    def cleanup(self):
        """Cleanup pending operations"""
        with self._lock:
            if self._save_timer is not None:
                self._save_timer.cancel()
                self._save_timer = None
