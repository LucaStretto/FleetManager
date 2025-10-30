"""
Resource Management System
Handles icons, images, and styles with smart fallback between folder and embedded resources
"""

import os
import base64
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QPen, QColor
from PyQt6.QtCore import QByteArray, Qt, QRect, QPoint
from config import Config

class ResourceManager:
    """Smart resource manager that handles both folder and embedded resources"""
    
    def __init__(self):
        self.icons_path = Config.ICONS_DIR
        
    def get_icon(self, icon_name, size=24):
        """Get icon with fallback to embedded base64"""
        try:
            # Try folder first (development mode)
            icon_file = self.icons_path / f"{icon_name}.png"
            if icon_file.exists():
                return QIcon(str(icon_file))
            
            # Fallback to embedded (production mode)
            if icon_name in EMBEDDED_ICONS:
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(EMBEDDED_ICONS[icon_name]))
                if size != 24:
                    pixmap = pixmap.scaled(size, size)
                return QIcon(pixmap)
            
            # Default fallback
            return QIcon()
            
        except Exception as e:
            print(f"Error loading icon {icon_name}: {e}")
            return QIcon()
            
    def get_pixmap(self, icon_name, width=24, height=24):
        """Get pixmap with specified dimensions"""
        try:
            # Try folder first
            icon_file = self.icons_path / f"{icon_name}.png"
            if icon_file.exists():
                return QPixmap(str(icon_file)).scaled(width, height)
            
            # Fallback to embedded
            if icon_name in EMBEDDED_ICONS:
                pixmap = QPixmap()
                pixmap.loadFromData(base64.b64decode(EMBEDDED_ICONS[icon_name]))
                return pixmap.scaled(width, height)
            
            # Create default pixmap
            pixmap = QPixmap(width, height)
            pixmap.fill()
            return pixmap
            
        except Exception as e:
            print(f"Error loading pixmap {icon_name}: {e}")
            pixmap = QPixmap(width, height)
            pixmap.fill()
            return pixmap

    def get_tab_icon(self, icon_name, selected=False):
        """Get tab icon - black for unselected, white for selected"""
        try:
            # Choose color based on selection
            color_suffix = "white" if selected else "black"
            full_name = f"{icon_name}_{color_suffix}"
            
            # Try to load the specific colored icon
            icon_file = self.icons_path / f"{full_name}.png"
            if icon_file.exists():
                return QIcon(str(icon_file))
            
            # Fallback - create programmatically
            return self.create_tab_icon(icon_name, selected)
            
        except Exception as e:
            print(f"Error loading tab icon {icon_name}: {e}")
            return QIcon()

def create_tab_icon(self, icon_name, selected=False, size=28):
    """Create tab icon programmatically - black/white"""
    try:
        pixmap = QPixmap(size, size)
        pixmap.fill(QColor('transparent'))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Choose color based on selection
        color = "#ffffff" if selected else "#424242"
        painter.setPen(QPen(QColor(color), 2))
        painter.setBrush(QColor(color))
        
        # Center point for all icons
        center = size // 2
        
        # Draw icon based on type - ALL PERFECTLY CENTERED
        if icon_name == 'vehicle':
            # Car icon - CENTERED
            rect = QRect(center-8, center-2, 16, 4)
            painter.drawRect(rect)
            # Wheels
            painter.drawEllipse(center-6, center+2, 4, 4)
            painter.drawEllipse(center+2, center+2, 4, 4)
            # Window
            painter.drawRect(center-6, center-6, 12, 4)
            
        elif icon_name == 'service':
            # Wrench icon - CENTERED
            painter.drawRect(center-1, center-10, 2, 20)
            painter.drawRect(center-10, center-1, 20, 2)
            
        elif icon_name == 'reminder':
            # Clock icon - PERFECTLY CENTERED
            painter.drawEllipse(center-10, center-10, 20, 20)
            # Clock hands
            painter.drawLine(center, center, center, center-6)
            painter.drawLine(center, center, center+4, center)
            
        elif icon_name == 'reports':
            # Bar chart icon - PERFECTLY CENTERED  
            painter.drawRect(center-8, center+2, 3, 8)   # Short bar
            painter.drawRect(center-2, center-2, 3, 12)  # Medium bar
            painter.drawRect(center+4, center, 3, 10)    # Tall bar
            
        else:
            # Default square - CENTERED
            painter.drawRect(center-6, center-6, 12, 12)
            
        painter.end()
        return QIcon(pixmap)
        
    except Exception as e:
        print(f"Error creating tab icon {icon_name}: {e}")
        return QIcon()


    def create_svg_icon(self, svg_content, color="#616161", size=24):
        """Create QIcon with custom drawn geometric shapes (backup method)"""
        try:
            pixmap = QPixmap(size, size)
            pixmap.fill(QColor('transparent'))
            
            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            # Set color
            painter.setPen(QPen(QColor(color), 2))
            painter.setBrush(QColor(color))
            
            # Determine icon type and draw accordingly
            if 'vehicle' in str(svg_content).lower():
                # Draw car shape
                rect = QRect(3, size//2-2, size-6, 4)
                painter.drawRect(rect)
                # Wheels
                painter.drawEllipse(5, size//2+2, 4, 4)
                painter.drawEllipse(size-9, size//2+2, 4, 4)
                # Window
                painter.drawRect(7, size//2-6, size-14, 4)
                
            elif 'service' in str(svg_content).lower():
                # Draw wrench
                painter.drawRect(size//2-1, 4, 2, size-8)
                painter.drawRect(4, size//2-1, size-8, 2)
                
            elif 'reminder' in str(svg_content).lower():
                # Draw clock
                center = size // 2
                painter.drawEllipse(3, 3, size-6, size-6)
                # Clock hands
                painter.drawLine(center, center, center, center-4)
                painter.drawLine(center, center, center+3, center)
                
            elif 'reports' in str(svg_content).lower():
                # Draw bar chart
                painter.drawRect(4, size-8, 3, 6)
                painter.drawRect(9, size-12, 3, 10)
                painter.drawRect(14, size-6, 3, 4)
                
            else:
                # Default: simple square
                painter.drawRect(4, 4, size-8, size-8)
                
            painter.end()
            return QIcon(pixmap)
            
        except Exception as e:
            print(f"Error creating geometric icon: {e}")
            return QIcon()

    def get_svg_icon(self, icon_name, color="#616161", size=20):
        """Get geometric icon by name (backup method)"""
        # Create fake SVG content with icon name
        fake_svg = f'<svg>{icon_name}</svg>'
        return self.create_svg_icon(fake_svg, color, size)

# Embedded Base64 Icons (simplified for now)
EMBEDDED_ICONS = {
    'app_icon': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAICSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2N''',
    'vehicle': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAHCSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2N''',
    'service': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAGCSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2N''',
    'reminder': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAFCSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2N''',
    'reports': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAGCSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2N''',
    'settings': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAGCSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2NjY2NjY2NjY2N''',
    'backup': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAFCSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2NjY2NjY2N''',
    'restore': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAFCSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2N''',
    'asem_logo': '''iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAICSURBVFhH7ZY9SwNBEIafgJ2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2N'''
}

# Modern Material Design Styles
APP_STYLES = {
    'main_window': '''
        QMainWindow {
            background-color: #fafafa;
            font-family: "Segoe UI", "Roboto", "Arial", sans-serif;
            font-size: 9pt;
        }
        QMenuBar {
            background-color: #263238;
            color: white;
            border: none;
            padding: 5px;
            font-weight: 500;
        }
        QMenuBar::item {
            background-color: transparent;
            padding: 8px 16px;
            margin: 0px 2px;
            border-radius: 4px;
        }
        QMenuBar::item:selected {
            background-color: #37474f;
        }
        QMenuBar::item:pressed {
            background-color: #455a64;
        }
        QStatusBar {
            background-color: #f5f5f5;
            border-top: 1px solid #e0e0e0;
            padding: 8px;
            color: #424242;
        }
    ''',
    
    'tab_widget': '''
        QTabWidget::pane {
            border: 1px solid #e0e0e0;
            background-color: white;
            border-radius: 8px;
        }
        QTabWidget::tab-bar {
            left: 8px;
        }
        QTabBar::tab {
            background-color: #f5f5f5;
            border: 1px solid #e0e0e0;
            padding: 8px 12px;
            margin-right: 4px;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
            font-weight: 500;
            color: #616161;
            min-width: 120px;
            text-align: center;
        }
        QTabBar::tab QToolTip {
            text-align: center;
        }


        QTabBar::tab:selected {
            background-color: #005aab;
            color: white;
            border: 1px solid #1976d2;
            border-bottom: none;
        }
        QTabBar::tab:hover:!selected {
            background-color: #f5f5f5;  # <- ΙΔΙΟ ΜΕ ΤΟ ΚΑΝΟΝΙΚΟ
            color: #616161;             # <- ΙΔΙΟ ΜΕ ΤΟ ΚΑΝΟΝΙΚΟ
            border-color: #e0e0e0;      # <- ΙΔΙΟ ΜΕ ΤΟ ΚΑΝΟΝΙΚΟ
        }
            ''',
    
    'button_style': '''
        QPushButton {
            background-color: #1976d2;
            border: none;
            color: white;
            padding: 12px 24px;
            text-align: center;
            font-size: 10pt;
            font-weight: 500;
            border-radius: 6px;
            min-width: 100px;
        }
        QPushButton:hover {
            background-color: #0064be;
            box-shadow: 0px 2px 4px rgba(0,0,0,0.2);
        }
        QPushButton:pressed {
            background-color: #0d47a1;
        }
        QPushButton:disabled {
            background-color: #e0e0e0;
            color: #9e9e9e;
        }
    ''',
    
    'button_secondary': '''
        QPushButton {
            background-color: #f5f5f5;
            border: 1px solid #e0e0e0;
            color: #424242;
            padding: 12px 24px;
            text-align: center;
            font-size: 10pt;
            font-weight: 500;
            border-radius: 6px;
            min-width: 100px;
        }
        QPushButton:hover {
            background-color: #eeeeee;
            border-color: #bdbdbd;
        }
        QPushButton:pressed {
            background-color: #e0e0e0;
        }
    ''',
    
    'button_danger': '''
        QPushButton {
            background-color: #d32f2f;
            border: none;
            color: white;
            padding: 12px 24px;
            text-align: center;
            font-size: 10pt;
            font-weight: 500;
            border-radius: 6px;
            min-width: 100px;
        }
        QPushButton:hover {
            background-color: #c62828;
            box-shadow: 0px 2px 4px rgba(0,0,0,0.2);
        }
        QPushButton:pressed {
            background-color: #b71c1c;
        }
    ''',
    
    'table_style': '''
        QTableWidget {
                outline: 0 !important;
                show-decoration-selected: 0;
            }
            
            QTableWidget::item {
                outline: none !important;
                border: none !important;
            }
            
            QTableWidget::item:focus {
                outline: none !important;
                border: none !important;
                background-color: transparent;
            }
            
            QTableWidget::item:selected:focus {
                outline: none !important;
                border: none !important;
            }
            
            QTableWidget QWidget {
                outline: none !important;
            }
        
        QTableWidget {
            background-color: white;
            alternate-background-color: #fafafa;
            selection-background-color: #e3f2fd;
            selection-color: #1976d2;
            gridline-color: #e0e0e0;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            font-size: 9pt;
        }
        QTableWidget::item {
            padding: 12px 8px;
            border: none;
            border-bottom: 1px solid #f0f0f0;
        }
        QTableWidget::item:selected {
            background-color: #0069c7;
            color: #ffffff;
            outline: none !important;
        }
        QHeaderView::section {
            background-color: #fafafa;
            color: #424242;
            padding: 12px 8px;
            border: none;
            border-bottom: 2px solid #e0e0e0;
            font-weight: 600;
            font-size: 9pt;
        }
        QTableWidget::item:alternate {
            background-color: #fafafa;
        }

    ''',
    
    'card_style': '''
        QWidget {
            background-color: white;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            margin: 4px;
        }
        QLabel {
            color: #424242;
            font-weight: 500;
            padding: 8px;
            background: transparent;
            border: none;
        }
    ''',
    
    'search_style': '''
        QLineEdit {
            background-color: white;
            border: 2px solid #e0e0e0;
            border-radius: 24px;
            padding: 8px 16px;
            font-size: 10pt;
            selection-background-color: #1976d2;
        }
        QLineEdit:focus {
            border-color: #1976d2;
            outline: none;
        }
        QLineEdit:hover {
            border-color: #bdbdbd;
        }
    ''',
    
    'form_style': '''
        QLineEdit, QComboBox, QSpinBox, QDateEdit {
            background-color: white;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 8px 12px;
            font-size: 10pt;
            selection-background-color: #1976d2;
        }
        QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus {
            border-color: #1976d2;
            outline: none;
        }
        QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDateEdit:hover {
            border-color: #bdbdbd;
        }
        QTextEdit {
            background-color: white;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 8px;
            font-size: 10pt;
            selection-background-color: #1976d2;
        }
        QTextEdit:focus {
            border-color: #1976d2;
            outline: none;
        }
        QLabel {
            color: #424242;
            font-weight: 500;
        }
    ''',
    
    'header_style': '''
        QWidget {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #263238, stop:1 #37474f);
            border-radius: 8px;
            margin: 4px;
        }
        QLabel {
            color: white;
            background: transparent;
            border: none;
        }
    ''',
    
    'info_panel_style': '''
        QWidget {
            background-color: white;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            margin: 4px 0px;
        }
        QLabel {
            color: #424242;
            font-weight: 500;
            padding: 8px;
            background: transparent;
            border: none;
        }
    '''
}
