from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QPushButton
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
import os

class PremiumVehiclePanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(180)
        self.current_vehicle = None
        self.setup_ui()
        
        self.update_vehicle_info({
            'brand': 'PEUGEOT',
            'model': 'Expert Van'
        })
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)
        
        # === TOP ROW ===
        top_row = QHBoxLayout()
        top_row.setSpacing(15)
        top_row.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Logo
        self.logo_label = QLabel()
        self.logo_label.setFixedSize(90, 90)
        self.logo_label.setText("🚗")
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_label.setStyleSheet("""
            background: #f9f9f9;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            font-size: 36px;
        """)
        top_row.addWidget(self.logo_label)
        
        # Brand Info
        brand_layout = QVBoxLayout()
        brand_layout.setSpacing(0)
        brand_layout.setContentsMargins(0, 0, 0, 0)
        
        self.brand_label = QLabel("")
        self.brand_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #000; margin: 0; padding: 0;")
        
        self.model_label = QLabel("")
        self.model_label.setStyleSheet("font-size: 16px; font-style: italic; color: #666; margin: 0; padding: 0;")
        
        brand_layout.addWidget(self.brand_label)
        brand_layout.addWidget(self.model_label)
        brand_layout.addStretch(5)
        
        top_row.addLayout(brand_layout, 1)
        top_row.addStretch()
        
        # === 3 ΚΟΥΜΠΙΑ ΚΑΘΕΤΑ! ===
        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(25)
        
        self.btn_licence = QPushButton("Άδεια Κυκλοφορίας")
        self.btn_licence.setFixedSize(150, 36)
        self.btn_licence.setStyleSheet("""
            QPushButton {
                background: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                font-size: 9px;
            }
            QPushButton:hover {
                background: #45a049;
            }
        """)
        self.btn_licence.clicked.connect(self.view_licence_document)
        
        self.btn_insurance = QPushButton("Ασφαλιστήριο")
        self.btn_insurance.setFixedSize(150, 36)
        self.btn_insurance.setStyleSheet("""
            QPushButton {
                background: #f44336;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                font-size: 9px;
            }
            QPushButton:hover {
                background: #da190b;
            }
        """)
        self.btn_insurance.clicked.connect(self.view_insurance_document)
        
        self.btn_kteo = QPushButton("Έλεγχος ΚΤΕΟ")
        self.btn_kteo.setFixedSize(150, 36)
        self.btn_kteo.setStyleSheet("""
            QPushButton {
                background: #2196F3;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                font-size: 9px;
            }
            QPushButton:hover {
                background: #0b7dda;
            }
        """)
        self.btn_kteo.clicked.connect(self.view_kteo_document)
        
        buttons_layout.addWidget(self.btn_licence)
        buttons_layout.addWidget(self.btn_insurance)
        buttons_layout.addWidget(self.btn_kteo)
        
        top_row.addLayout(buttons_layout)
        
        main_layout.addLayout(top_row)
        
        # === SEPARATOR ===
        main_layout.addSpacing(10)
        
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: #e0e0e0; max-height: 1px; min-height: 1px; border: none;")
        main_layout.addWidget(sep)
        
        # === BOTTOM ROW ===
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(10)
        bottom_row.setAlignment(Qt.AlignmentFlag.AlignLeft)

        bottom_row.addWidget(self._indicator("Αρ. Κυκλοφορίας:", "ΧΕΡ 4096", "resources/icons/license_plate.png"))
        self.year_indicator = self._indicator("Έτος Κυκλοφορίας:", "2003", "resources/icons/year.png")
        bottom_row.addWidget(self.year_indicator)
        bottom_row.addWidget(self._indicator("Ασφαλισμένο εως:", "05/09/22", "resources/icons/insurance.png"))
        bottom_row.addWidget(self._indicator("Επόμενος Έλεγχος ΚΤΕΟ:", "05/09/22", "resources/icons/inspection.png"))
        bottom_row.addWidget(self._indicator("Ανανέωση ΚΕΚ:", "05/09/22", "resources/icons/kek.png"))
        
        main_layout.addLayout(bottom_row)
        
        self.setStyleSheet("""
            PremiumVehiclePanel {
                background: white;
                border: 1px solid #d0d0d0;
                border-radius: 8px;
            }
        """)
    
    def _indicator(self, title, value, icon_path):
        w = QWidget()
        w.setStyleSheet("background: transparent; border: none;")
        
        layout = QHBoxLayout(w)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        icon_label = QLabel()
        icon_label.setFixedSize(48, 48)
        
        if os.path.exists(icon_path):
            pixmap = QPixmap(icon_path)
            icon_label.setPixmap(pixmap.scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            icon_label.setStyleSheet("background: transparent; border: none;")
        else:
            icon_label.setStyleSheet("background: #0066CC; border: none;")
        
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        html_text = f'<span style="font-size:13px;color:#888">{title}</span><br><b style="font-size:12px;color:#000">{value}</b>'
        text_label = QLabel(html_text)
        text_label.setStyleSheet("background: transparent; border: none; padding: 0px; margin: 0px;")
        text_label.setContentsMargins(0, 0, 0, 0)
        
        layout.addWidget(icon_label)
        layout.addWidget(text_label)
        
        return w

    def _vsep(self):
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent; border: none;")
        
        wrapper_layout = QHBoxLayout(wrapper)
        wrapper_layout.setContentsMargins(0, 4, 0, 4)
        wrapper_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setStyleSheet("background: #d0d0d0; max-width: 1px;")
        line.setFixedSize(1, 40)
        
        wrapper_layout.addWidget(line)
        
        return wrapper

    def _load_brand_logo(self, brand_name):
        if not brand_name:
            return
            
        brand_normalized = brand_name.upper().strip().replace(" ", "_")
        logo_path = f"resources/brands/{brand_normalized}.png"
        
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            self.logo_label.setPixmap(pixmap.scaled(84, 84, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            self.logo_label.setStyleSheet("background: white;")
        else:
            self.logo_label.setText(brand_name[0].upper() if brand_name else "?")
            self.logo_label.setStyleSheet("""
                background: #0066CC;
                border: 1px solid #0052A3;
                border-radius: 8px;
                color: white;
                font-size: 32px;
                font-weight: bold;
            """)
    
    def update_vehicle_info(self, data):
        brand = data.get('brand', '')
        model = data.get('model', '')
        
        self.brand_label.setText(brand)
        self.model_label.setText(model)
        
        self.current_vehicle = data
        
        if brand:
            self._load_brand_logo(brand)
    
    # ========== DOCUMENT VIEWING FUNCTIONS ==========
    def view_licence_document(self):
        if self.current_vehicle and self.current_vehicle.get('license_plate'):
            self.show_document_dialog('LICENCE', self.current_vehicle, 'licence')
    
    def view_insurance_document(self):
        if self.current_vehicle and self.current_vehicle.get('license_plate'):
            self.show_document_dialog('INSURANCE', self.current_vehicle, 'insurance')
    
    def view_kteo_document(self):
        if self.current_vehicle and self.current_vehicle.get('license_plate'):
            self.show_document_dialog('KTEO', self.current_vehicle, 'kteo')
    
    def show_document_dialog(self, doc_type, vehicle, field_prefix):
        """Show DocumentViewer dialog for the specified document type"""
        from components.document_viewer import DocumentViewer
        
        # 🔥 CUSTOM TITLES - ΒΑΛΕ ΟΤΙ ΘΕΛΕΙΣ!
        titles = {
            'LICENCE': 'Άδεια Κυκλοφορίας Οχήματος',
            'INSURANCE': 'Ένεργό Ασφαλιστήριο Οχήματος',
            'KTEO': 'Έγγραφο Ελέγχου ΚΤΕΟ & Κάρτας Καυσαερίων'
        }
        
        dialog = DocumentViewer(
            self,
            titles.get(doc_type, 'Έγγραφο Οχήματος'),
            vehicle,
            field_prefix
        )
        dialog.exec()


