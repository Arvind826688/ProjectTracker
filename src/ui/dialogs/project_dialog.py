"""Project Dialog for creating/editing projects"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QDateEdit, QPushButton
)
from PyQt6.QtCore import QDate


class ProjectDialog(QDialog):
    """Dialog for project creation/editing"""
    
    def __init__(self, parent=None, project: dict = None):
        super().__init__(parent)
        self.project = project
        self.setup_ui()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("Edit Project" if self.project else "New Project")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        
        # Project name
        name_layout = QVBoxLayout()
        name_layout.addWidget(QLabel("Project Name *"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter project name")
        if self.project:
            self.name_input.setText(self.project.get('name', ''))
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)
        
        # Description
        desc_layout = QVBoxLayout()
        desc_layout.addWidget(QLabel("Description"))
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Optional description")
        self.desc_input.setMaximumHeight(100)
        if self.project:
            self.desc_input.setText(self.project.get('description', ''))
        desc_layout.addWidget(self.desc_input)
        layout.addLayout(desc_layout)
        
        # Row: Deadline and Category
        row_layout = QHBoxLayout()
        
        # Deadline
        deadline_layout = QVBoxLayout()
        deadline_layout.addWidget(QLabel("Deadline"))
        self.deadline_input = QDateEdit()
        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setDate(QDate.currentDate())
        if self.project and self.project.get('deadline'):
            from datetime import datetime
            try:
                dt = datetime.fromisoformat(self.project['deadline'])
                self.deadline_input.setDate(QDate(dt.year, dt.month, dt.day))
            except:
                pass
        deadline_layout.addWidget(self.deadline_input)
        row_layout.addLayout(deadline_layout)
        
        # Category
        category_layout = QVBoxLayout()
        category_layout.addWidget(QLabel("Category"))
        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText("e.g., Work, Personal")
        if self.project:
            self.category_input.setText(self.project.get('category', ''))
        category_layout.addWidget(self.category_input)
        row_layout.addLayout(category_layout)
        
        layout.addLayout(row_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save Project")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self.accept)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
    
    def get_data(self) -> dict:
        """Get project data from form"""
        data = {
            'name': self.name_input.text().strip(),
            'description': self.desc_input.toPlainText().strip(),
            'category': self.category_input.text().strip()
        }
        
        # Add deadline if set
        date = self.deadline_input.date()
        if date.isValid() and date != QDate.currentDate():
            data['deadline'] = date.toString(Qt.DateFormat.ISODate)
        
        return data
