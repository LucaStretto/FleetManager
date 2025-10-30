from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

class LiveQSSEditor(QDialog):
    def __init__(self, target_widget):
        super().__init__()
        self.target = target_widget
        self.setWindowTitle("Live CSS Editor 🔥")
        self.resize(800, 600)
        
        layout = QVBoxLayout()
        
        # Instructions
        info = QLabel("✨ Edit CSS below and press F5 to apply instantly!")
        info.setStyleSheet("background: #2c3e50; color: white; padding: 10px; font-size: 14px;")
        layout.addWidget(info)
        
        # CSS Editor
        self.editor = QTextEdit()
        self.editor.setPlainText(self.target.styleSheet())
        self.editor.setFont(QFont("Consolas", 11))
        layout.addWidget(self.editor)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        apply_btn = QPushButton("✅ Apply (F5)")
        apply_btn.clicked.connect(self.apply_styles)
        apply_btn.setShortcut(QKeySequence("F5"))
        apply_btn.setStyleSheet("background: #27ae60; color: white; padding: 10px; font-weight: bold;")
        btn_layout.addWidget(apply_btn)
        
        color_btn = QPushButton("🎨 Color Picker")
        color_btn.clicked.connect(self.pick_color)
        color_btn.setStyleSheet("background: #3498db; color: white; padding: 10px;")
        btn_layout.addWidget(color_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def apply_styles(self):
        """Apply CSS instantly!"""
        css = self.editor.toPlainText()
        self.target.setStyleSheet(css)
        print("✅ CSS Applied!")
    
    def pick_color(self):
        """Open color picker"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.editor.insertPlainText(color.name())
