#!/usr/bin/env python3
"""
Rich Text Editor Module for Project Tracker
Implements Markdown editor with live preview and enhanced features

Features:
- Markdown syntax support
- Live preview rendering
- Syntax highlighting
- Interactive checklists
- Link parsing and preview
- Code block support
- Table support
- Image embedding
"""

from typing import Optional, List, Dict, Any
import re

try:
    from PySide6.QtWidgets import (
        QWidget, QTextEdit, QVBoxLayout, QHBoxLayout, QPushButton,
        QSplitter, QLabel, QDialog, QToolBar, QTabWidget, QCheckBox,
        QScrollArea, QFrame
    )
    from PySide6.QtCore import Qt, Signal, QTimer
    from PySide6.QtGui import (
        QSyntaxHighlighter, QTextCharFormat, QColor, QFont,
        QTextDocument, QTextCursor, QPainter
    )
except ImportError:
    print("ERROR: PySide6 not installed. Install with: pip install PySide6")
    raise


class MarkdownHighlighter(QSyntaxHighlighter):
    """
    Syntax highlighter for Markdown text
    """
    
    def __init__(self, document: QTextDocument):
        super().__init__(document)
        self._init_formats()
    
    def _init_formats(self):
        """Initialize text formats for different Markdown elements"""
        # Headers
        self.header_format = QTextCharFormat()
        self.header_format.setForeground(QColor("#4CAF50"))
        self.header_format.setFontWeight(QFont.Bold)
        self.header_format.setFontPointSize(14)
        
        # Bold
        self.bold_format = QTextCharFormat()
        self.bold_format.setFontWeight(QFont.Bold)
        self.bold_format.setForeground(QColor("#FFFFFF"))
        
        # Italic
        self.italic_format = QTextCharFormat()
        self.italic_format.setFontItalic(True)
        self.italic_format.setForeground(QColor("#B0B0B0"))
        
        # Code
        self.code_format = QTextCharFormat()
        self.code_format.setForeground(QColor("#FF6B6B"))
        self.code_format.setFontFamily("monospace")
        self.code_format.setBackground(QColor("#1E1E1E"))
        
        # Links
        self.link_format = QTextCharFormat()
        self.link_format.setForeground(QColor("#2196F3"))
        self.link_format.setFontUnderline(True)
        
        # Lists
        self.list_format = QTextCharFormat()
        self.list_format.setForeground(QColor("#FFC107"))
        
        # Checkbox
        self.checkbox_format = QTextCharFormat()
        self.checkbox_format.setForeground(QColor("#4CAF50"))
    
    def highlightBlock(self, text: str):
        """Highlight a block of Markdown text"""
        # Headers (# ## ###)
        header_pattern = r'^#{1,6}\s+(.+)$'
        for match in re.finditer(header_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.header_format)
        
        # Bold (**text** or __text__)
        bold_pattern = r'(\*\*|__)(.*?)\1'
        for match in re.finditer(bold_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.bold_format)
        
        # Italic (*text* or _text_)
        italic_pattern = r'(\*|_)(.*?)\1'
        for match in re.finditer(italic_pattern, text):
            if match.group(0) not in text[match.start():match.end()]:
                self.setFormat(match.start(), match.end() - match.start(), self.italic_format)
        
        # Inline code (`code`)
        code_pattern = r'`([^`]+)`'
        for match in re.finditer(code_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.code_format)
        
        # Links ([text](url))
        link_pattern = r'\[([^\]]+)\]\(([^\)]+)\)'
        for match in re.finditer(link_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.link_format)
        
        # Unordered lists (- or * or +)
        list_pattern = r'^[\*\-\+]\s+'
        for match in re.finditer(list_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.list_format)
        
        # Checkboxes (- [ ] or - [x])
        checkbox_pattern = r'^[\-\*]\s+\[([ xX])\]'
        for match in re.finditer(checkbox_pattern, text):
            self.setFormat(match.start(), match.end() - match.start(), self.checkbox_format)


class MarkdownPreview(QWidget):
    """
    Live preview of Markdown content with interactive elements
    """
    
    checkbox_toggled = Signal(int, bool)  # line_number, checked
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._init_ui()
        self.markdown_text = ""
        self.checkboxes: Dict[int, QCheckBox] = {}
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Scroll area for preview
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("markdownPreview")
        
        self.preview_container = QWidget()
        self.preview_layout = QVBoxLayout(self.preview_container)
        self.preview_layout.setAlignment(Qt.AlignTop)
        
        scroll.setWidget(self.preview_container)
        layout.addWidget(scroll)
        
        self._apply_styling()
    
    def update_preview(self, markdown_text: str):
        """Update preview with new Markdown content"""
        self.markdown_text = markdown_text
        self._render_markdown()
    
    def _render_markdown(self):
        """Render Markdown text as formatted widgets"""
        # Clear existing widgets
        for i in reversed(range(self.preview_layout.count())):
            widget = self.preview_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        
        self.checkboxes.clear()
        
        lines = self.markdown_text.split('\n')
        line_num = 0
        
        for line in lines:
            line = line.rstrip()
            
            # Headers
            if line.startswith('#'):
                level = len(line) - len(line.lstrip('#'))
                text = line.lstrip('#').strip()
                label = QLabel(text)
                label.setStyleSheet(f"font-size: {20-level*2}px; font-weight: bold; color: #4CAF50; margin: 10px 0;")
                self.preview_layout.addWidget(label)
            
            # Checkboxes
            elif re.match(r'^[\-\*]\s+\[([ xX])\]\s+(.+)$', line):
                match = re.match(r'^[\-\*]\s+\[([ xX])\]\s+(.+)$', line)
                if match:
                    is_checked = match.group(1).lower() == 'x'
                    text = match.group(2)
                    
                    checkbox = QCheckBox(self._parse_inline_formatting(text))
                    checkbox.setChecked(is_checked)
                    checkbox.toggled.connect(
                        lambda checked, ln=line_num: self.checkbox_toggled.emit(ln, checked)
                    )
                    self.checkboxes[line_num] = checkbox
                    self.preview_layout.addWidget(checkbox)
            
            # Unordered lists
            elif re.match(r'^[\-\*\+]\s+(.+)$', line):
                match = re.match(r'^[\-\*\+]\s+(.+)$', line)
                if match:
                    text = match.group(1)
                    label = QLabel(f"• {self._parse_inline_formatting(text)}")
                    label.setStyleSheet("margin-left: 20px; color: #E0E0E0;")
                    label.setTextFormat(Qt.RichText)
                    self.preview_layout.addWidget(label)
            
            # Regular paragraphs
            elif line.strip():
                formatted_text = self._parse_inline_formatting(line)
                label = QLabel(formatted_text)
                label.setWordWrap(True)
                label.setTextFormat(Qt.RichText)
                label.setStyleSheet("color: #E0E0E0; margin: 5px 0;")
                self.preview_layout.addWidget(label)
            
            # Empty lines (spacing)
            elif not line.strip():
                spacer = QLabel("")
                spacer.setFixedHeight(10)
                self.preview_layout.addWidget(spacer)
            
            line_num += 1
    
    def _parse_inline_formatting(self, text: str) -> str:
        """Parse inline Markdown formatting (bold, italic, code, links)"""
        # Bold
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'__(.+?)__', r'<b>\1</b>', text)
        
        # Italic
        text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
        text = re.sub(r'_(.+?)_', r'<i>\1</i>', text)
        
        # Code
        text = re.sub(r'`(.+?)`', r'<code style="background: #1E1E1E; color: #FF6B6B; padding: 2px 4px; border-radius: 3px;">\1</code>', text)
        
        # Links
        text = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2" style="color: #2196F3;">\1</a>', text)
        
        return text
    
    def _apply_styling(self):
        stylesheet = """
            #markdownPreview {
                background-color: #1E1E1E;
                border: 1px solid #404040;
                border-radius: 6px;
            }
            QCheckBox {
                color: #E0E0E0;
                spacing: 5px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #4CAF50;
                border-radius: 3px;
                background-color: #2D2D2D;
            }
            QCheckBox::indicator:checked {
                background-color: #4CAF50;
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTgiIGhlaWdodD0iMTgiIHZpZXdCb3g9IjAgMCAxOCAxOCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTE1IDRMNyAxMkw0IDkiIHN0cm9rZT0id2hpdGUiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+Cjwvc3ZnPg==);
            }
        """
        self.setStyleSheet(stylesheet)


class RichTextEditor(QWidget):
    """
    Complete rich text editor with Markdown support and live preview
    """
    
    text_changed = Signal(str)
    
    def __init__(self, initial_text: str = "", parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.initial_text = initial_text
        self._init_ui()
        self._init_toolbar()
        
        # Auto-save timer
        self.auto_update_timer = QTimer()
        self.auto_update_timer.timeout.connect(self._update_preview)
        self.auto_update_timer.setSingleShot(True)
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Splitter for editor and preview
        self.splitter = QSplitter(Qt.Horizontal)
        
        # Editor side
        editor_widget = QWidget()
        editor_layout = QVBoxLayout(editor_widget)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        
        # Text editor
        self.text_edit = QTextEdit()
        self.text_edit.setPlainText(self.initial_text)
        self.text_edit.textChanged.connect(self._on_text_changed)
        
        # Apply syntax highlighting
        self.highlighter = MarkdownHighlighter(self.text_edit.document())
        
        editor_layout.addWidget(self.text_edit)
        
        # Preview side
        preview_widget = QWidget()
        preview_layout = QVBoxLayout(preview_widget)
        preview_layout.setContentsMargins(0, 0, 0, 0)
        
        preview_label = QLabel("Preview")
        preview_label.setStyleSheet("font-weight: bold; padding: 5px; background: #2D2D2D; color: #E0E0E0;")
        preview_layout.addWidget(preview_label)
        
        self.preview = MarkdownPreview()
        self.preview.checkbox_toggled.connect(self._on_checkbox_toggled)
        preview_layout.addWidget(self.preview)
        
        # Add to splitter
        self.splitter.addWidget(editor_widget)
        self.splitter.addWidget(preview_widget)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 1)
        
        layout.addWidget(self.splitter)
        
        # Initial preview update
        if self.initial_text:
            self.preview.update_preview(self.initial_text)
        
        self._apply_styling()
    
    def _init_toolbar(self):
        """Initialize formatting toolbar"""
        # Toolbar is added by parent dialog if needed
        pass
    
    def _on_text_changed(self):
        """Handle text changes with debouncing"""
        self.auto_update_timer.stop()
        self.auto_update_timer.start(500)  # 500ms delay
    
    def _update_preview(self):
        """Update preview with current text"""
        text = self.text_edit.toPlainText()
        self.preview.update_preview(text)
        self.text_changed.emit(text)
    
    def _on_checkbox_toggled(self, line_num: int, checked: bool):
        """Handle checkbox toggle in preview"""
        lines = self.text_edit.toPlainText().split('\n')
        if line_num < len(lines):
            line = lines[line_num]
            if checked:
                lines[line_num] = re.sub(r'\[([ ])\]', '[x]', line)
            else:
                lines[line_num] = re.sub(r'\[([xX])\]', '[ ]', line)
            
            self.text_edit.setPlainText('\n'.join(lines))
    
    def get_text(self) -> str:
        """Get current editor text"""
        return self.text_edit.toPlainText()
    
    def set_text(self, text: str):
        """Set editor text"""
        self.text_edit.setPlainText(text)
        self.preview.update_preview(text)
    
    def insert_markdown(self, markdown: str):
        """Insert Markdown at cursor position"""
        cursor = self.text_edit.textCursor()
        cursor.insertText(markdown)
    
    def _apply_styling(self):
        stylesheet = """
            QTextEdit {
                background-color: #1E1E1E;
                color: #E0E0E0;
                border: 1px solid #404040;
                border-radius: 6px;
                padding: 10px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 13px;
            }
        """
        self.text_edit.setStyleSheet(stylesheet)


class RichTextDialog(QDialog):
    """
    Dialog wrapper for rich text editor
    """
    
    def __init__(self, initial_text: str = "", title: str = "Edit Description", 
                 parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(900, 600)
        self._init_ui(initial_text)
    
    def _init_ui(self, initial_text: str):
        layout = QVBoxLayout(self)
        
        # Toolbar
        toolbar = self._create_toolbar()
        layout.addWidget(toolbar)
        
        # Editor
        self.editor = RichTextEditor(initial_text, self)
        layout.addWidget(self.editor)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        save_btn.setDefault(True)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
    
    def _create_toolbar(self) -> QToolBar:
        """Create formatting toolbar"""
        toolbar = QToolBar()
        toolbar.setStyleSheet("QToolBar { background: #2D2D2D; border: 1px solid #404040; padding: 5px; }")
        
        # Formatting buttons
        bold_btn = QPushButton("B")
        bold_btn.setToolTip("Bold (Ctrl+B)")
        bold_btn.setStyleSheet("font-weight: bold;")
        bold_btn.clicked.connect(lambda: self.editor.insert_markdown("**text**"))
        toolbar.addWidget(bold_btn)
        
        italic_btn = QPushButton("I")
        italic_btn.setToolTip("Italic (Ctrl+I)")
        italic_btn.setStyleSheet("font-style: italic;")
        italic_btn.clicked.connect(lambda: self.editor.insert_markdown("*text*"))
        toolbar.addWidget(italic_btn)
        
        code_btn = QPushButton("</>")
        code_btn.setToolTip("Code")
        code_btn.clicked.connect(lambda: self.editor.insert_markdown("`code`"))
        toolbar.addWidget(code_btn)
        
        link_btn = QPushButton("🔗")
        link_btn.setToolTip("Link")
        link_btn.clicked.connect(lambda: self.editor.insert_markdown("[text](url)"))
        toolbar.addWidget(link_btn)
        
        list_btn = QPushButton("• List")
        list_btn.setToolTip("Bullet List")
        list_btn.clicked.connect(lambda: self.editor.insert_markdown("- Item\n"))
        toolbar.addWidget(list_btn)
        
        checkbox_btn = QPushButton("☐ Task")
        checkbox_btn.setToolTip("Checkbox")
        checkbox_btn.clicked.connect(lambda: self.editor.insert_markdown("- [ ] Task\n"))
        toolbar.addWidget(checkbox_btn)
        
        return toolbar
    
    def get_text(self) -> str:
        """Get edited text"""
        return self.editor.get_text()


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    print("Rich Text Editor - Usage Example")
    print("================================")
    print()
    print("Integration Instructions:")
    print("-" * 50)
    print("1. Replace QTextEdit with RichTextEditor")
    print("2. For description field in ProjectDetailDialog:")
    print("   self.desc_input = RichTextEditor(project.description)")
    print("3. To get Markdown text:")
    print("   markdown_text = self.desc_input.get_text()")
    print("4. For standalone editing:")
    print("   dialog = RichTextDialog(initial_text)")
    print("   if dialog.exec() == QDialog.Accepted:")
    print("       text = dialog.get_text()")
    print()
    print("Supported Markdown:")
    print("  - Headers: # ## ###")
    print("  - Bold: **text** or __text__")
    print("  - Italic: *text* or _text_")
    print("  - Code: `code`")
    print("  - Links: [text](url)")
    print("  - Lists: - item")
    print("  - Checkboxes: - [ ] task")
