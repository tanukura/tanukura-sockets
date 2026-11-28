from pathlib import Path
#!/usr/bin/env python3
"""
Tanukura Bento Suite - Japanese Vacuum Tube Aesthetic GUI
A standalone PyQt5 application with pagoda-tiered glass envelope design.

Requirements: PyQt5 (pip install PyQt5)
"""

import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QFrame, 
                             QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPainter, QPixmap

class TanukuraBentoSuite(QMainWindow):
    """Main window for Tanukura Bento Suite - Japanese vacuum tube aesthetic GUI"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tanukura Bento Suite v0.0.1")
        self.setGeometry(100, 100, 1200, 800)
        
        # Initialize UI components
        self.init_ui()
    
    def init_ui(self):
        """Initialize all UI components"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create left sidebar and main workspace panels
        self.sidebar_panel = QWidget()
        self.workspace_panel = QWidget()
        
        # Split layout for sidebar and workspace
        split_layout = QVBoxLayout(self.sidebar_panel)
        split_layout.setContentsMargins(0, 0, 0, 0)
        split_layout.setSpacing(0)
        
        # Add sidebar and workspace panels
        sidebar_widget = QWidget()
        sidebar_widget.setFixedWidth(280)
        main_layout.addWidget(sidebar_widget)
        main_layout.addWidget(self.workspace_panel, stretch=1)
        
        # ==================== TOP BAR ====================
        self.top_bar = QWidget()
        self.top_bar.setStyleSheet("""
            QFrame {
                background-color: #2a2a2e;
                border-bottom: 2px solid #4a4a50;
            }
        """)
        
        top_layout = QHBoxLayout(self.top_bar)
        top_layout.setContentsMargins(20, 15, 20, 10)
        top_layout.setSpacing(15)
        
        # Title section (left-aligned)
        title_section = QWidget()
        title_layout = QVBoxLayout(title_section)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(4)
        
        self.title_label = QLabel("TANUKURA")
        self.title_label.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.title_label.setStyleSheet("""
            color: #ffffff;
            text-shadow: 0px 1px 3px rgba(0, 0, 0, 0.5);
        """)
        
        self.subtitle_label = QLabel("BENTO SUITE v0.0.1")
        self.subtitle_label.setFont(QFont("Segoe UI", 12))
        self.subtitle_label.setStyleSheet("""
            color: #c83622;
            text-shadow: 0px 1px 4px rgba(200, 54, 34, 0.6);
        """)
        
        title_layout.addWidget(self.title_label)
        title_layout.addSpacing(4)
        title_layout.addWidget(self.subtitle_label)
        
        top_layout.addWidget(title_section)
        
        # Navigation tubes section (right-aligned)
        self.nav_tubes_widget = QWidget()
        self.nav_tubes_widget.setStyleSheet("""
            QFrame {
                background-color: transparent;
            }
        """)
        
        self.tube_layout = QHBoxLayout(self.nav_tubes_widget)
        self.tube_layout.setContentsMargins(0, 0, 0, 0)
        self.tube_layout.setSpacing(15)
        
        # Create 10 tube-style connectors
        for i in range(10):
            tube = TubeWidget()
            if i == 0:  # First tube is active with glow effect
                tube.set_active(True)
            else:
                tube.set_active(False)
            self.tube_layout.addWidget(tube, stretch=1)
        
        top_layout.addStretch()
        top_layout.addWidget(self.nav_tubes_widget)
        
        # Add top bar to central widget (above sidebar/workspace)
        main_layout.insertWidget(0, self.top_bar)
    
    def init_sidebar(self):
        """Initialize the left sidebar"""
        self.sidebar = QWidget()
        self.sidebar.setStyleSheet("""
            QFrame {
                background-color: #1a1a20;
                border-right: 1px solid #3a3a40;
            }
        """)
        
        layout = QVBoxLayout(self.sidebar)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)
        
        # Header section with hanko stamp and close icon
        self.header_section = QWidget()
        header_layout = QHBoxLayout(self.header_section)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(15)
        
        # Hanko stamp image
        self.hanko_label = QLabel()
        hanko_path = str(Path(__file__).resolve().parent / "assets" / "tanukura-hanko-only.svg")
        
        try:
            # Try to load SVG as image
            pixmap = QPixmap(hanko_path)
            if not pixmap.isNull():
                self.hanko_label.setPixmap(pixmap.scaled(60, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            else:
                # Fallback: create a hanko stamp-like label
                self.hanko_label.setText("")
                self.hanko_label.setAlignment(Qt.AlignCenter)
        except Exception as e:
            print(f"Warning: Could not load hanko image: {e}")
            self.hanko_label.setText("")
            self.hanko_label.setAlignment(Qt.AlignCenter)
        
        # Close drawer icon (X button)
        close_btn = QPushButton("")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #8a8a95;
                border: 2px solid #3a3a40;
                border-radius: 10px;
                font-size: 16px;
                padding: 5px 15px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.1);
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: rgba(255, 255, 255, 0.15);
            }
        """)
        
        header_layout.addWidget(self.hanko_label)
        header_layout.addSpacing(15)
        header_layout.addWidget(close_btn)
        
        layout.addWidget(self.header_section)
        
        # Menu items section
        self.menu_items = QWidget()
        menu_layout = QVBoxLayout(self.menu_items)
        menu_layout.setContentsMargins(0, 0, 0, 0)
        menu_layout.setSpacing(8)
        
        # "Sockets" menu item (active/highlighted)
        self.sockets_item = MenuWidgetItem("Sockets", True)
        menu_layout.addWidget(self.sockets_item)
        
        # 4 additional empty module slots
        for i in range(4):
            empty_slot = MenuWidgetItem(f"Module Slot {i+2}", False)
            menu_layout.addWidget(empty_slot)
        
        layout.addWidget(self.menu_items)
    
    def init_workspace(self):
        """Initialize the main workspace panel"""
        self.workspace = QWidget()
        self.workspace.setStyleSheet("""
            QFrame {
                background-color: #0d0d12;
                border: 1px solid #3a3a40;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(self.workspace)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header for workspace
        self.workspace_header = QLabel("Workspace Ready")
        self.workspace_header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.workspace_header.setStyleSheet("""
            color: #a0a0b0;
            text-shadow: 0px 1px 2px rgba(0, 0, 0, 0.5);
        """)
        
        layout.addWidget(self.workspace_header)
        
        # Add some decorative circuit pattern elements
        self.circuit_decorations = CircuitDecorations()
        decoration_layout = QHBoxLayout()
        decoration_layout.addStretch()
        decoration_layout.addWidget(self.circuit_decorations, stretch=1)
        decoration_layout.addStretch()
        layout.addLayout(decoration_layout)
        
        # Placeholder area with grid pattern
        self.placeholder_area = QWidget()
        placeholder_layout = QVBoxLayout(self.placeholder_area)
        placeholder_layout.setContentsMargins(0, 20, 0, 20)
        placeholder_layout.setSpacing(15)
        
        self.placeholder_label = QLabel("Drop modules here to start working")
        self.placeholder_label.setFont(QFont("Segoe UI", 16))
        self.placeholder_label.setStyleSheet("""
            color: #4a4a58;
            font-style: italic;
        """)
        
        placeholder_layout.addWidget(self.placeholder_label)
        
        layout.addWidget(self.placeholder_area)
    
    def init_ui_complete(self):
        """Complete initialization after all components are ready"""
        self.sidebar_panel.setLayout(layout)
        self.workspace_panel.setLayout(layout)
        self.init_sidebar()
        self.init_workspace()


class TubeWidget(QWidget):
    """Tube-style navigation connector with glow effect"""
    
    def __init__(self, active=False):
        super().__init__()
        self.active = active
        
        if active:
            # Active state with red glow
            self.setStyleSheet("""
                QFrame {
                    background-color: #2a2a2e;
                    border-radius: 4px;
                    border-top: 3px solid #ff6b6b;
                    border-left: 1px solid #ff6b6b;
                    border-right: 1px solid #ff6b6b;
                    border-bottom: 1px solid #ff6b6b;
                }
            """)
        else:
            self.setStyleSheet("""
                QFrame {
                    background-color: #2a2a2e;
                    border-radius: 4px;
                    border-top: 3px solid #5a5a60;
                    border-left: 1px solid #3a3a40;
                    border-right: 1px solid #3a3a40;
                    border-bottom: 1px solid #3a3a40;
                }
            """)
        
        self.setFixedSize(45, 20)
    
    def set_active(self, active):
        """Toggle active state with glow effect"""
        self.active = active
        
        if active:
            # Add glow effect using QGraphicsDropShadowEffect
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(15)
            shadow.setColor(QColor(255, 107, 107))
            shadow.setOffset(0, 4)
            
            self.setGraphicsEffect(shadow)
        else:
            # Remove glow effect
            if hasattr(self, 'shadow'):
                self.setGraphicsEffect(None)


class MenuWidgetItem(QWidget):
    """Menu item with hover effects"""
    
    def __init__(self, text, active=False):
        super().__init__()
        self.text = text
        self.active = active
        
        self.setStyleSheet("""
            QFrame {
                background-color: #2a2a30;
                border-radius: 6px;
                padding: 10px 15px;
            }
            QFrame:hover {
                background-color: #3a3a45;
            }
        """)
        
        if active:
            self.setStyleSheet("""
                QFrame {
                    background-color: #2d2d38;
                    border-radius: 6px;
                    padding: 10px 15px;
                    border-left: 4px solid #c83622;
                }
            """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.label = QLabel(text)
        self.label.setFont(QFont("Segoe UI", 12))
        if active:
            self.label.setStyleSheet("""
                color: #ffffff;
                font-weight: bold;
            """)
        else:
            self.label.setStyleSheet("""
                color: #a0a0b0;
            """)
        
        layout.addWidget(self.label)


class CircuitDecorations(QWidget):
    """Circuit pattern decorations like calligraphy etchings"""
    
    def __init__(self):
        super().__init__()
        self.setStyleSheet("""
            QFrame {
                background-color: transparent;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Create decorative circuit lines using QLabel with custom styling
        self.decorations = []
        
        for i in range(3):
            dec = QWidget()
            dec.setStyleSheet("""
                QFrame {
                    background-color: transparent;
                }
            """)
            
            layout.addWidget(dec)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    window = TanukuraBentoSuite()
    window.show()
    
    sys.exit(app.exec_())
