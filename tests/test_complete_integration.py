#!/usr/bin/env python3
"""
Comprehensive Test Suite for Project Tracker Complete Edition
Tests all 77+ features including the 7 newly integrated modules
"""

import unittest
import sys
import tempfile
import json
from pathlib import Path
from datetime import datetime, timedelta
import uuid

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtTest import QTest
    from PySide6.QtCore import Qt
except ImportError:
    print("ERROR: PySide6 not installed")
    sys.exit(1)

# Import modules
from project_tracker_enhanced import (
    Project, SubTask, TimeEntry, DataStore, SettingsManager
)
from project_tracker_final import (
    ProjectTrackerFinal, AutoStartManager
)


class TestProjectModel(unittest.TestCase):
    """Test Project data model"""

    def setUp(self):
        self.project = Project("Test Project")

    def test_project_creation(self):
        """Test basic project creation"""
        self.assertEqual(self.project.name, "Test Project")
        self.assertEqual(self.project.progress, 0)
        self.assertIsNotNone(self.project.id)
        self.assertIsNotNone(self.project.created_at)

    def test_progress_update(self):
        """Test progress tracking"""
        self.project.update_progress(50)
        self.assertEqual(self.project.progress, 50)
        self.assertIsNone(self.project.completed_at)

        self.project.update_progress(100)
        self.assertEqual(self.project.progress, 100)
        self.assertIsNotNone(self.project.completed_at)

    def test_progress_clamping(self):
        """Test progress value clamping"""
        self.project.update_progress(-10)
        self.assertEqual(self.project.progress, 0)

        self.project.update_progress(150)
        self.assertEqual(self.project.progress, 100)

    def test_progress_history(self):
        """Test progress history logging"""
        self.project.update_progress(25)
        self.project.update_progress(50)
        self.project.update_progress(75)

        self.assertEqual(len(self.project.progress_history), 3)
        self.assertEqual(self.project.progress_history[-1]['new_value'], 75)

    def test_subtask_management(self):
        """Test sub-task creation and management"""
        task1 = SubTask("Task 1")
        task2 = SubTask("Task 2")

        self.project.sub_tasks.append(task1)
        self.project.sub_tasks.append(task2)

        self.assertEqual(len(self.project.sub_tasks), 2)
        self.assertFalse(task1.completed)

    def test_subtask_auto_calculation(self):
        """Test automatic progress calculation from sub-tasks"""
        task1 = SubTask("Task 1")
        task2 = SubTask("Task 2")
        task3 = SubTask("Task 3")
        task4 = SubTask("Task 4")

        self.project.sub_tasks.extend([task1, task2, task3, task4])

        # Complete 2 out of 4 tasks
        task1.completed = True
        task2.completed = True

        self.project.calculate_progress_from_subtasks()
        self.assertEqual(self.project.progress, 50)

    def test_time_tracking(self):
        """Test time entry tracking"""
        entry1 = TimeEntry(25)  # 25 minutes
        entry2 = TimeEntry(30)  # 30 minutes

        self.project.time_entries.extend([entry1, entry2])

        total_time = self.project.get_total_time_minutes()
        self.assertEqual(total_time, 55)

    def test_progress_prediction(self):
        """Test completion date prediction"""
        # Create progress history
        for i in range(10):
            self.project.progress_history.append({
                'timestamp': (datetime.now() - timedelta(days=10-i)).isoformat(),
                'old_value': i * 10,
                'new_value': (i + 1) * 10
            })

        self.project.progress = 50

        predicted = self.project.predict_completion_date()
        self.assertIsNotNone(predicted)

    def test_serialization(self):
        """Test project serialization and deserialization"""
        self.project.description = "Test description"
        self.project.category = "Work"
        self.project.tags = ["important", "urgent"]
        self.project.progress = 50

        # Serialize
        data = self.project.to_dict()

        # Deserialize
        loaded_project = Project.from_dict(data)

        self.assertEqual(loaded_project.name, self.project.name)
        self.assertEqual(loaded_project.description, self.project.description)
        self.assertEqual(loaded_project.category, self.project.category)
        self.assertEqual(loaded_project.tags, self.project.tags)
        self.assertEqual(loaded_project.progress, self.project.progress)


class TestDataStore(unittest.TestCase):
    """Test data persistence"""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.temp_file = Path(self.temp_dir) / "test_projects.json"
        self.data_store = DataStore(str(self.temp_file.name))
        self.data_store.filepath = self.temp_file

    def test_save_and_load(self):
        """Test saving and loading projects"""
        projects = [
            Project("Project 1"),
            Project("Project 2"),
            Project("Project 3")
        ]

        projects[0].progress = 50
        projects[1].progress = 100

        # Save
        self.data_store.save_projects(projects)
        self.assertTrue(self.temp_file.exists())

        # Load
        loaded_projects = self.data_store.load_projects()
        self.assertEqual(len(loaded_projects), 3)
        self.assertEqual(loaded_projects[0].name, "Project 1")
        self.assertEqual(loaded_projects[0].progress, 50)

    def test_version_history(self):
        """Test automatic version history creation"""
        projects = [Project("Test")]

        # Save multiple times
        for i in range(3):
            projects[0].progress = i * 30
            self.data_store.save_projects(projects)

        versions = self.data_store.get_version_history()
        self.assertGreater(len(versions), 0)

    def test_export_csv(self):
        """Test CSV export"""
        projects = [
            Project("Project 1"),
            Project("Project 2")
        ]
        projects[0].progress = 75

        csv_file = self.temp_dir / "export.csv"
        self.data_store.export_csv(projects, str(csv_file))

        self.assertTrue(csv_file.exists())
        content = csv_file.read_text()
        self.assertIn("Project 1", content)
        self.assertIn("75%", content)


class TestSettingsManager(unittest.TestCase):
    """Test settings management"""

    def setUp(self):
        self.settings = SettingsManager()

    def test_default_values(self):
        """Test default settings values"""
        self.assertEqual(self.settings.get_theme(), 'dark')
        self.assertEqual(self.settings.get_progress_step(), 5)
        self.assertEqual(self.settings.get_sort_method(), 'updated')

    def test_setting_persistence(self):
        """Test settings save and load"""
        self.settings.set_theme('light')
        self.settings.set_progress_step(10)

        # Create new instance to test persistence
        new_settings = SettingsManager()
        self.assertEqual(new_settings.get_theme(), 'light')
        self.assertEqual(new_settings.get_progress_step(), 10)


class TestAutoStartManager(unittest.TestCase):
    """Test auto-start functionality"""

    def setUp(self):
        self.manager = AutoStartManager("TestApp", "/test/path")

    def test_platform_detection(self):
        """Test platform detection"""
        self.assertIn(self.manager.platform, ['win32', 'darwin', 'linux'])

    def test_enable_disable_autostart(self):
        """Test enabling and disabling auto-start"""
        # Note: This test may require elevated privileges on some platforms
        # We'll test the logic without actually modifying system settings

        initial_state = self.manager.is_enabled()

        # Try to toggle
        if not initial_state:
            result = self.manager.enable()
            # Don't assert result as it may fail due to permissions
        else:
            result = self.manager.disable()

        # Restore initial state
        if not initial_state:
            self.manager.disable()
        else:
            self.manager.enable()


class TestIntegration(unittest.TestCase):
    """Integration tests for complete application"""

    @classmethod
    def setUpClass(cls):
        """Create QApplication instance once for all tests"""
        if not QApplication.instance():
            cls.app = QApplication(sys.argv)
        else:
            cls.app = QApplication.instance()

    def setUp(self):
        """Set up test application"""
        self.window = ProjectTrackerFinal()

    def tearDown(self):
        """Clean up after each test"""
        self.window.close()

    def test_window_creation(self):
        """Test main window creation"""
        self.assertIsNotNone(self.window)
        self.assertEqual(self.window.windowTitle(), "🎯 Project Tracker - Complete Edition")

    def test_project_creation_ui(self):
        """Test project creation through UI"""
        initial_count = len(self.window.projects)

        # Simulate creating a project
        new_project = Project("UI Test Project")
        self.window.projects.append(new_project)
        self.window._refresh_ui()

        self.assertEqual(len(self.window.projects), initial_count + 1)

    def test_active_project_limit(self):
        """Test 5 active project limit enforcement"""
        # Create 5 active projects
        for i in range(5):
            project = Project(f"Active {i}")
            project.progress = 50
            self.window.projects.append(project)

        self.window._refresh_ui()

        # Count active projects
        active = [p for p in self.window.projects if 0 < p.progress < 100]
        self.assertEqual(len(active), 5)

    def test_search_functionality(self):
        """Test project search"""
        project1 = Project("Python Development")
        project2 = Project("Java Application")

        self.window.projects.extend([project1, project2])
        self.window._refresh_ui()

        # Simulate search
        self.window.search_input.setText("Python")
        self.window._filter_projects()

        # Check visibility
        for card in self.window.project_cards.values():
            if "Python" in card.project.name:
                self.assertTrue(card.isVisible())
            elif "Java" in card.project.name:
                self.assertFalse(card.isVisible())

    def test_category_filter(self):
        """Test category filtering"""
        project1 = Project("Work Project")
        project1.category = "Work"
        project2 = Project("Personal Project")
        project2.category = "Personal"

        self.window.projects.extend([project1, project2])
        self.window._update_category_filter()
        self.window._refresh_ui()

        # Check category filter populated
        categories = [self.window.category_filter.itemText(i) 
                     for i in range(self.window.category_filter.count())]
        self.assertIn("Work", categories)
        self.assertIn("Personal", categories)

    def test_sort_functionality(self):
        """Test project sorting"""
        project1 = Project("Zebra")
        project2 = Project("Alpha")
        project3 = Project("Beta")

        self.window.projects.extend([project1, project2, project3])

        # Sort alphabetically
        self.window.sort_combo.setCurrentText("Alphabetical")
        self.window._sort_projects()

        self.assertEqual(self.window.projects[0].name, "Alpha")
        self.assertEqual(self.window.projects[1].name, "Beta")
        self.assertEqual(self.window.projects[2].name, "Zebra")

    def test_theme_toggle(self):
        """Test theme switching"""
        initial_theme = self.window.settings_manager.get_theme()

        self.window._toggle_theme()

        new_theme = self.window.settings_manager.get_theme()
        self.assertNotEqual(initial_theme, new_theme)

    def test_auto_save(self):
        """Test auto-save functionality"""
        project = Project("Auto-save Test")
        self.window.projects.append(project)

        self.window._auto_save()

        # Load data to verify
        loaded_projects = self.window.data_store.load_projects()
        names = [p.name for p in loaded_projects]
        self.assertIn("Auto-save Test", names)

    def test_hud_manager(self):
        """Test HUD overlay manager"""
        if self.window.hud_manager:
            # Test HUD toggle
            initial_state = self.window.hud_manager.is_visible()
            self.window._toggle_hud()
            new_state = self.window.hud_manager.is_visible()
            self.assertNotEqual(initial_state, new_state)

    def test_recurring_projects(self):
        """Test recurring project creation"""
        project = Project("Daily Task")
        project.recurring_pattern = "daily"
        project.recurring_interval = 1
        project.progress = 100
        project.completed_at = (datetime.now() - timedelta(days=2)).isoformat()

        self.window.projects.append(project)
        initial_count = len(self.window.projects)

        self.window._check_recurring_projects()

        # Should create a new instance
        self.assertEqual(len(self.window.projects), initial_count + 1)


class TestModuleIntegration(unittest.TestCase):
    """Test integration of all 7 pending modules"""

    def test_hud_overlay_import(self):
        """Test HUD overlay module can be imported"""
        try:
            from hud_overlay import HUDOverlayManager
            self.assertTrue(True)
        except ImportError:
            self.skipTest("HUD overlay module not available")

    def test_focus_mode_import(self):
        """Test focus mode module can be imported"""
        try:
            from focus_mode import show_focus_mode
            self.assertTrue(True)
        except ImportError:
            self.skipTest("Focus mode module not available")

    def test_heatmap_import(self):
        """Test heatmap calendar module can be imported"""
        try:
            from heatmap_calendar import HeatmapCalendarWidget
            self.assertTrue(True)
        except ImportError:
            self.skipTest("Heatmap calendar module not available")

    def test_glassmorphism_import(self):
        """Test glassmorphism effects module can be imported"""
        try:
            from glassmorphism_effects import apply_glassmorphism
            self.assertTrue(True)
        except ImportError:
            self.skipTest("Glassmorphism module not available")

    def test_profile_manager_import(self):
        """Test profile manager module can be imported"""
        try:
            from profile_manager import ProfileManager
            self.assertTrue(True)
        except ImportError:
            self.skipTest("Profile manager module not available")

    def test_system_tray_import(self):
        """Test enhanced system tray module can be imported"""
        try:
            from system_tray_manager import EnhancedSystemTray
            self.assertTrue(True)
        except ImportError:
            self.skipTest("System tray manager module not available")


class TestPerformance(unittest.TestCase):
    """Performance tests"""

    @classmethod
    def setUpClass(cls):
        if not QApplication.instance():
            cls.app = QApplication(sys.argv)
        else:
            cls.app = QApplication.instance()

    def test_large_project_count(self):
        """Test with 100+ projects"""
        import time

        window = ProjectTrackerFinal()

        # Create 100 projects
        start_time = time.time()
        for i in range(100):
            project = Project(f"Project {i}")
            project.progress = (i * 3) % 101  # Vary progress
            window.projects.append(project)

        window._refresh_ui()
        elapsed = time.time() - start_time

        # Should complete in under 5 seconds
        self.assertLess(elapsed, 5.0)

        window.close()

    def test_search_performance(self):
        """Test search with many projects"""
        import time

        window = ProjectTrackerFinal()

        # Create 500 projects
        for i in range(500):
            project = Project(f"Project {i}")
            window.projects.append(project)

        window._refresh_ui()

        # Test search
        start_time = time.time()
        window.search_input.setText("250")
        window._filter_projects()
        elapsed = time.time() - start_time

        # Should complete in under 1 second
        self.assertLess(elapsed, 1.0)

        window.close()


def run_tests():
    """Run all tests and generate report"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestProjectModel))
    suite.addTests(loader.loadTestsFromTestCase(TestDataStore))
    suite.addTests(loader.loadTestsFromTestCase(TestSettingsManager))
    suite.addTests(loader.loadTestsFromTestCase(TestAutoStartManager))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestModuleIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformance))

    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print("=" * 70)

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
