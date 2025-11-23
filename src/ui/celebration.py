"""Celebration Effects"""

import random
import math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush


class Particle:
    """Single celebration particle"""
    def __init__(self, x, y, vx, vy, color, size=4):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.lifetime = 1.0
        self.gravity = 0.5
    
    def update(self, dt=0.016):
        """Update particle position"""
        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60
        self.vy += self.gravity
        self.lifetime -= dt
        return self.lifetime > 0


class CelebrationWidget(QWidget):
    """Widget for displaying celebration effects"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.particles = []
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        
        # Make widget transparent and overlay
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Position over parent
        if parent:
            self.setGeometry(parent.rect())
    
    def celebrate(self):
        """Start celebration animation"""
        self.particles.clear()
        
        # Create confetti particles
        colors = [
            QColor('#6366F1'),
            QColor('#8B5CF6'),
            QColor('#10B981'),
            QColor('#F59E0B'),
            QColor('#EF4444')
        ]
        
        width = self.width()
        height = self.height()
        
        # Create confetti from top
        for _ in range(50):
            x = random.uniform(0, width)
            y = -20
            vx = random.uniform(-2, 2)
            vy = random.uniform(2, 5)
            color = random.choice(colors)
            self.particles.append(Particle(x, y, vx, vy, color))
        
        # Create fireworks
        for _ in range(3):
            center_x = random.uniform(width * 0.2, width * 0.8)
            center_y = random.uniform(height * 0.2, height * 0.4)
            
            for angle in range(0, 360, 18):
                rad = math.radians(angle)
                speed = random.uniform(3, 6)
                vx = math.cos(rad) * speed
                vy = math.sin(rad) * speed
                color = random.choice(colors)
                self.particles.append(Particle(center_x, center_y, vx, vy, color, 3))
        
        self.show()
        self.raise_()
        self.timer.start(16)  # ~60 FPS
    
    def update_animation(self):
        """Update animation frame"""
        self.particles = [p for p in self.particles if p.update()]
        
        if not self.particles:
            self.timer.stop()
            self.hide()
        
        self.update()  # Trigger repaint
    
    def paintEvent(self, event):
        """Paint particles"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        for particle in self.particles:
            painter.setPen(Qt.PenStyle.NoPen)
            alpha = int(particle.lifetime * 255)
            color = QColor(particle.color)
            color.setAlpha(alpha)
            painter.setBrush(QBrush(color))
            
            painter.drawEllipse(
                QRectF(
                    particle.x - particle.size / 2,
                    particle.y - particle.size / 2,
                    particle.size,
                    particle.size
                )
            )
