"""Settings Dialog"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QSlider, QCheckBox, QPushButton, QGroupBox
)
from PyQt6.QtCore import Qt

from core.settings_manager import SettingsManager


class SettingsDialog(QDialog):
    """Dialog for application settings"""
    
    def __init__(self, settings_manager: SettingsManager, parent=None):
        super().__init__(parent)
        self.settings_manager = settings_manager
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("Settings")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        # Progress settings
        progress_group = QGroupBox("Progress")
        progress_layout = QVBoxLayout(progress_group)
        
        step_layout = QHBoxLayout()
        step_layout.addWidget(QLabel("Step Size:"))
        self.step_combo = QComboBox()
        self.step_combo.addItems(["1%", "5%", "10%"])
        current_step = self.settings_manager.get_setting('progressStep', 5)
        self.step_combo.setCurrentText(f"{current_step}%")
        step_layout.addWidget(self.step_combo)
        step_layout.addStretch()
        progress_layout.addLayout(step_layout)
        
        layout.addWidget(progress_group)
        
        # Overlay settings
        overlay_group = QGroupBox("Overlay")
        overlay_layout = QVBoxLayout(overlay_group)
        
        # Opacity
        opacity_layout = QHBoxLayout()
        opacity_layout.addWidget(QLabel("Opacity:"))
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setMinimum(50)
        self.opacity_slider.setMaximum(100)
        self.opacity_slider.setValue(
            int(self.settings_manager.get_setting('overlayOpacity', 0.9) * 100)
        )
        self.opacity_value_label = QLabel(f"{self.opacity_slider.value()}%")
        self.opacity_slider.valueChanged.connect(
            lambda v: self.opacity_value_label.setText(f"{v}%")
        )
        opacity_layout.addWidget(self.opacity_slider)
        opacity_layout.addWidget(self.opacity_value_label)
        overlay_layout.addLayout(opacity_layout)
        
        # Position
        position_layout = QHBoxLayout()
        position_layout.addWidget(QLabel("Position:"))
        self.position_combo = QComboBox()
        self.position_combo.addItems(["Top Left", "Top Right", "Bottom Left", "Bottom Right"])
        current_pos = self.settings_manager.get_setting('overlayPosition', 'top-right')
        pos_map = {
            'top-left': 'Top Left',
            'top-right': 'Top Right',
            'bottom-left': 'Bottom Left',
            'bottom-right': 'Bottom Right'
        }
        self.position_combo.setCurrentText(pos_map.get(current_pos, 'Top Right'))
        position_layout.addWidget(self.position_combo)
        position_layout.addStretch()
        overlay_layout.addLayout(position_layout)
        
        layout.addWidget(overlay_group)
        
        # Other settings
        other_group = QGroupBox("Other")
        other_layout = QVBoxLayout(other_group)
        
        self.sounds_checkbox = QCheckBox("Enable Sound Effects")
        self.sounds_checkbox.setChecked(
            self.settings_manager.get_setting('enableSounds', True)
        )
        other_layout.addWidget(self.sounds_checkbox)
        
        # Sort order
        sort_layout = QHBoxLayout()
        sort_layout.addWidget(QLabel("Default Sort:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Manual", "Name", "Progress", "Deadline", "Created"])
        current_sort = self.settings_manager.get_setting('sortOrder', 'manual')
        sort_map = {
            'manual': 'Manual',
            'name': 'Name',
            'progress': 'Progress',
            'deadline': 'Deadline',
            'created': 'Created'
        }
        self.sort_combo.setCurrentText(sort_map.get(current_sort, 'Manual'))
        sort_layout.addWidget(self.sort_combo)
        sort_layout.addStretch()
        other_layout.addLayout(sort_layout)
        
        layout.addWidget(other_group)
        
        # Data management buttons
        data_layout = QVBoxLayout()
        
        backup_btn = QPushButton("Backup Data Now")
        backup_btn.clicked.connect(self.backup_data)
        data_layout.addWidget(backup_btn)
        
        export_btn = QPushButton("Export to CSV")
        export_btn.clicked.connect(self.export_csv)
        data_layout.addWidget(export_btn)
        
        layout.addLayout(data_layout)
        
        layout.addStretch()
        
        # Save button
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_btn = QPushButton("Save Settings")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self.save_and_close)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
    
    def save_and_close(self):
        """Save settings and close"""
        # Map UI values to settings
        step_text = self.step_combo.currentText()
        step = int(step_text.rstrip('%'))
        
        pos_map = {
            'Top Left': 'top-left',
            'Top Right': 'top-right',
            'Bottom Left': 'bottom-left',
            'Bottom Right': 'bottom-right'
        }
        position = pos_map.get(self.position_combo.currentText(), 'top-right')
        
        sort_map = {
            'Manual': 'manual',
            'Name': 'name',
            'Progress': 'progress',
            'Deadline': 'deadline',
            'Created': 'created'
        }
        sort_order = sort_map.get(self.sort_combo.currentText(), 'manual')
        
        settings = {
            'progressStep': step,
            'overlayOpacity': self.opacity_slider.value() / 100.0,
            'overlayPosition': position,
            'enableSounds': self.sounds_checkbox.isChecked(),
            'sortOrder': sort_order
        }
        
        self.settings_manager.save_settings(settings)
        self.accept()
    
    def backup_data(self):
        """Trigger backup"""
        # This will be handled by the main window
        pass
    
    def export_csv(self):
        """Trigger CSV export"""
        # This will be handled by the main window
        pass
