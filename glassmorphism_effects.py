#!/usr/bin/env python3
"""
Glasmorphism Effects Module
Implements true glassmorphic design with backdrop blur, Mica material effects,
and liquid glass styling for modern UI polish.

Features:
- Backdrop filter blur effects
- Mica material integration for Windows
- Elevation through lightness gradients
- Liquid glass effects with subtle color bleeding
- Frosted glass overlay panels
- Animated glass transitions
"""

from PySide6.QtWidgets import QWidget, QGraphicsBlurEffect, QGraphicsOpacityEffect
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect, QPoint
from PySide6.QtGui import QPainter, QColor, QLinearGradient, QRadialGradient, QPainterPath
import sys
import platform


class GlassmorphicPanel(QWidget):
    """
    Base glassmorphic panel with blur and transparency effects
    """
    
    def __init__(self, parent=None, blur_radius=20, opacity=0.8):
        super().__init__(parent)
        self.blur_radius = blur_radius
        self.panel_opacity = opacity
        self.glass_color = QColor(255, 255, 255, int(255 * opacity))
        self.border_color = QColor(255, 255, 255, 100)
        self.gradient_enabled = True
        
        # Set window flags for transparency
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Apply blur effect (simulation since Qt doesn't support backdrop-filter)
        self._setup_blur_effect()
    
    def _setup_blur_effect(self):
        """Setup blur effect for the panel"""
        blur = QGraphicsBlurEffect()
        blur.setBlurRadius(self.blur_radius)
        self.setGraphicsEffect(blur)
    
    def set_glass_color(self, color: QColor):
        """Set the base glass color"""
        self.glass_color = color
        self.update()
    
    def set_blur_radius(self, radius: int):
        """Set blur radius"""
        self.blur_radius = radius
        if self.graphicsEffect():
            self.graphicsEffect().setBlurRadius(radius)
        self.update()
    
    def paintEvent(self, event):
        """Custom paint event for glassmorphic effect"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # Create rounded rectangle path
        path = QPainterPath()
        path.addRoundedRect(rect.x(), rect.y(), rect.width(), rect.height(), 12, 12)
        
        # Draw gradient background for depth
        if self.gradient_enabled:
            gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
            
            # Create subtle gradient for glass effect
            color1 = QColor(self.glass_color)
            color2 = QColor(self.glass_color)
            color2.setAlpha(int(self.glass_color.alpha() * 0.7))
            
            gradient.setColorAt(0, color1)
            gradient.setColorAt(1, color2)
            
            painter.fillPath(path, gradient)
        else:
            painter.fillPath(path, self.glass_color)
        
        # Draw border for definition
        painter.setPen(self.border_color)
        painter.drawPath(path)
        
        # Add highlight effect at top
        highlight = QLinearGradient(rect.topLeft(), QPoint(rect.x(), rect.y() + 30))
        highlight.setColorAt(0, QColor(255, 255, 255, 60))
        highlight.setColorAt(1, QColor(255, 255, 255, 0))
        
        highlight_path = QPainterPath()
        highlight_path.addRoundedRect(rect.x() + 1, rect.y() + 1, 
                                      rect.width() - 2, 30, 12, 12)
        painter.fillPath(highlight_path, highlight)


class MicaMaterialWidget(QWidget):
    """
    Mica material effect for Windows 11 style backgrounds
    Implements layered transparency with subtle texture
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.base_color = QColor(243, 243, 243, 230)  # Light Mica
        self.is_dark_mode = False
        
        # Try to enable Mica on Windows 11
        if platform.system() == 'Windows':
            self._enable_windows_mica()
    
    def _enable_windows_mica(self):
        """Enable native Windows 11 Mica material if available"""
        try:
            # This requires Windows 11 and appropriate Qt configuration
            # Fallback to custom implementation if not available
            from ctypes import windll, c_int, byref
            
            hwnd = int(self.winId())
            # DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            # DWMWA_MICA_EFFECT = 1029
            windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 1029, byref(c_int(1)), 4
            )
        except Exception:
            # Fallback to custom Mica-like implementation
            pass
    
    def set_dark_mode(self, enabled: bool):
        """Switch between light and dark Mica"""
        self.is_dark_mode = enabled
        if enabled:
            self.base_color = QColor(32, 32, 32, 230)  # Dark Mica
        else:
            self.base_color = QColor(243, 243, 243, 230)  # Light Mica
        self.update()
    
    def paintEvent(self, event):
        """Paint Mica-style background"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # Base layer
        painter.fillRect(rect, self.base_color)
        
        # Add noise texture simulation
        painter.setOpacity(0.03)
        for i in range(0, rect.width(), 4):
            for j in range(0, rect.height(), 4):
                noise_color = QColor(255, 255, 255) if (i + j) % 8 == 0 else QColor(0, 0, 0)
                painter.fillRect(i, j, 2, 2, noise_color)
        
        painter.setOpacity(1.0)


class LiquidGlassEffect:
    """
    Liquid glass effect with color bleeding and smooth transitions
    """
    
    @staticmethod
    def apply_to_widget(widget: QWidget, accent_color: QColor = None):
        """
        Apply liquid glass styling to a widget
        
        Args:
            widget: Target widget
            accent_color: Optional accent color for glass tint
        """
        if accent_color is None:
            accent_color = QColor(76, 175, 80, 40)  # Default green tint
        
        # Create stylesheet with glass effect
        glass_style = f"""
            QWidget {{
                background-color: rgba({accent_color.red()}, {accent_color.green()}, 
                                      {accent_color.blue()}, {accent_color.alpha()});
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 12px;
            }}
            
            QWidget:hover {{
                background-color: rgba({accent_color.red()}, {accent_color.green()}, 
                                      {accent_color.blue()}, {min(accent_color.alpha() + 20, 255)});
                border: 1px solid rgba(255, 255, 255, 0.3);
            }}
        """
        
        widget.setStyleSheet(glass_style)
    
    @staticmethod
    def create_gradient_glass(start_color: QColor, end_color: QColor, rect: QRect) -> QLinearGradient:
        """
        Create a gradient with glass effect
        
        Args:
            start_color: Starting color
            end_color: Ending color
            rect: Rectangle for gradient
            
        Returns:
            QLinearGradient with glass effect
        """
        gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
        
        # Add glass-like color stops
        gradient.setColorAt(0, start_color)
        gradient.setColorAt(0.5, QColor(
            (start_color.red() + end_color.red()) // 2,
            (start_color.green() + end_color.green()) // 2,
            (start_color.blue() + end_color.blue()) // 2,
            (start_color.alpha() + end_color.alpha()) // 2
        ))
        gradient.setColorAt(1, end_color)
        
        return gradient


class ElevationGradient:
    """
    Elevation system using lightness gradients instead of shadows
    Better for glassmorphic and dark mode designs
    """
    
    ELEVATION_LEVELS = {
        0: (0, 0),      # No elevation
        1: (2, 0.05),   # Subtle
        2: (4, 0.08),   # Low
        3: (8, 0.12),   # Medium
        4: (12, 0.16),  # High
        5: (16, 0.20)   # Maximum
    }
    
    @staticmethod
    def apply_elevation(widget: QWidget, level: int = 2, is_dark_mode: bool = False):
        """
        Apply elevation effect using lightness gradients
        
        Args:
            widget: Target widget
            level: Elevation level (0-5)
            is_dark_mode: Whether dark mode is active
        """
        if level not in ElevationGradient.ELEVATION_LEVELS:
            level = 2
        
        offset, lightness_change = ElevationGradient.ELEVATION_LEVELS[level]
        
        # In dark mode, elevated elements should be lighter
        # In light mode, elevated elements should have subtle shadows
        if is_dark_mode:
            base_lightness = 30
            elevated_lightness = int(base_lightness + (lightness_change * 100))
            
            style = f"""
                QWidget {{
                    background-color: hsl(0, 0%, {elevated_lightness}%);
                    border: 1px solid hsl(0, 0%, {elevated_lightness + 5}%);
                    border-radius: 8px;
                }}
            """
        else:
            # Light mode: use subtle borders and backgrounds
            style = f"""
                QWidget {{
                    background-color: rgba(255, 255, 255, {0.9 + lightness_change});
                    border: 1px solid rgba(0, 0, 0, {0.1 + lightness_change});
                    border-radius: 8px;
                }}
            """
        
        widget.setStyleSheet(style)


class FrostedGlassOverlay(QWidget):
    """
    Frosted glass overlay for dialogs and modal panels
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        
        self.frost_color = QColor(255, 255, 255, 200)
        self.blur_amount = 25
        
        # Setup blur
        blur_effect = QGraphicsBlurEffect()
        blur_effect.setBlurRadius(self.blur_amount)
        self.setGraphicsEffect(blur_effect)
        
        # Fade in animation
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(300)
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.setEasingCurve(QEasingCurve.OutCubic)
    
    def show_animated(self):
        """Show overlay with fade-in animation"""
        self.show()
        self.fade_animation.start()
    
    def hide_animated(self):
        """Hide overlay with fade-out animation"""
        fade_out = QPropertyAnimation(self, b"windowOpacity")
        fade_out.setDuration(300)
        fade_out.setStartValue(1.0)
        fade_out.setEndValue(0.0)
        fade_out.setEasingCurve(QEasingCurve.InCubic)
        fade_out.finished.connect(self.hide)
        fade_out.start()
    
    def paintEvent(self, event):
        """Paint frosted glass effect"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        
        # Radial gradient for center focus
        gradient = QRadialGradient(rect.center(), rect.width() / 2)
        
        center_color = QColor(self.frost_color)
        center_color.setAlpha(220)
        edge_color = QColor(self.frost_color)
        edge_color.setAlpha(180)
        
        gradient.setColorAt(0, center_color)
        gradient.setColorAt(1, edge_color)
        
        painter.fillRect(rect, gradient)


class GlassStyleManager:
    """
    Centralized manager for glassmorphic styles across the application
    """
    
    def __init__(self, is_dark_mode: bool = False):
        self.is_dark_mode = is_dark_mode
        self.accent_color = QColor(76, 175, 80)  # Default accent
    
    def set_accent_color(self, color: QColor):
        """Set the accent color for glass effects"""
        self.accent_color = color
    
    def set_dark_mode(self, enabled: bool):
        """Toggle dark mode"""
        self.is_dark_mode = enabled
    
    def get_card_style(self) -> str:
        """Get glassmorphic card stylesheet"""
        if self.is_dark_mode:
            return """
                QFrame#projectCard {
                    background-color: rgba(45, 45, 45, 0.7);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 12px;
                    padding: 16px;
                }
                
                QFrame#projectCard:hover {
                    background-color: rgba(55, 55, 55, 0.8);
                    border: 1px solid rgba(255, 255, 255, 0.2);
                }
            """
        else:
            return """
                QFrame#projectCard {
                    background-color: rgba(255, 255, 255, 0.7);
                    border: 1px solid rgba(0, 0, 0, 0.1);
                    border-radius: 12px;
                    padding: 16px;
                }
                
                QFrame#projectCard:hover {
                    background-color: rgba(255, 255, 255, 0.85);
                    border: 1px solid rgba(0, 0, 0, 0.15);
                }
            """
    
    def get_panel_style(self) -> str:
        """Get glassmorphic panel stylesheet"""
        if self.is_dark_mode:
            return """
                QGroupBox {
                    background-color: rgba(30, 30, 30, 0.6);
                    border: 2px solid rgba(255, 255, 255, 0.1);
                    border-radius: 12px;
                    padding: 16px;
                    margin-top: 12px;
                    font-weight: bold;
                }
                
                QGroupBox::title {
                    subcontrol-origin: margin;
                    subcontrol-position: top left;
                    padding: 4px 8px;
                    background-color: rgba(45, 45, 45, 0.8);
                    border-radius: 6px;
                }
            """
        else:
            return """
                QGroupBox {
                    background-color: rgba(248, 246, 243, 0.6);
                    border: 2px solid rgba(0, 0, 0, 0.08);
                    border-radius: 12px;
                    padding: 16px;
                    margin-top: 12px;
                    font-weight: bold;
                }
                
                QGroupBox::title {
                    subcontrol-origin: margin;
                    subcontrol-position: top left;
                    padding: 4px 8px;
                    background-color: rgba(255, 255, 255, 0.8);
                    border-radius: 6px;
                }
            """
    
    def get_button_style(self) -> str:
        """Get glassmorphic button stylesheet"""
        return f"""
            QPushButton {{
                background-color: rgba({self.accent_color.red()}, {self.accent_color.green()}, 
                                      {self.accent_color.blue()}, 0.15);
                border: 1px solid rgba({self.accent_color.red()}, {self.accent_color.green()}, 
                                      {self.accent_color.blue()}, 0.3);
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: 500;
            }}
            
            QPushButton:hover {{
                background-color: rgba({self.accent_color.red()}, {self.accent_color.green()}, 
                                      {self.accent_color.blue()}, 0.25);
                border: 1px solid rgba({self.accent_color.red()}, {self.accent_color.green()}, 
                                      {self.accent_color.blue()}, 0.5);
            }}
            
            QPushButton:pressed {{
                background-color: rgba({self.accent_color.red()}, {self.accent_color.green()}, 
                                      {self.accent_color.blue()}, 0.35);
            }}
        """


if __name__ == "__main__":
    # Demo
    from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QLabel, QPushButton
    
    app = QApplication(sys.argv)
    
    window = QMainWindow()
    window.setWindowTitle("Glassmorphism Effects Demo")
    window.setMinimumSize(800, 600)
    
    # Create Mica background
    mica = MicaMaterialWidget()
    window.setCentralWidget(mica)
    
    layout = QVBoxLayout(mica)
    
    # Add glassmorphic panel
    panel = GlassmorphicPanel(mica, blur_radius=15, opacity=0.75)
    panel.setMinimumSize(400, 300)
    layout.addWidget(panel)
    
    panel_layout = QVBoxLayout(panel)
    panel_layout.addWidget(QLabel("Glassmorphic Panel"))
    
    # Add buttons with glass effect
    style_manager = GlassStyleManager(is_dark_mode=True)
    
    btn = QPushButton("Glass Button")
    btn.setStyleSheet(style_manager.get_button_style())
    panel_layout.addWidget(btn)
    
    window.show()
    sys.exit(app.exec())
