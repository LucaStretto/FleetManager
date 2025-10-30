"""
Vehicle Form Dialog - HORIZONTAL LAYOUT with KEK SECTION
Clean Modern Design με Grouped Sections
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QFormLayout, QLineEdit, QPushButton, QMessageBox,
                            QLabel, QSpinBox, QComboBox, QDateEdit, QTextEdit,
                            QWidget, QFileDialog, QGroupBox, QFrame)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QPixmap, QIcon
from datetime import datetime
import os
import shutil

class Config:
    VEHICLE_TYPES = ["Επιβατικό", "Φορτηγάκι", "Μοτοσικλέτα", "Van", "Άλλο"]

class VehicleFormDialog(QDialog):
    """HORIZONTAL LAYOUT with KEK SECTION - EXACT MOCKUP MATCH"""
    
    def __init__(self, db_manager, resource_manager, parent=None, vehicle=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.resource_manager = resource_manager
        self.vehicle = vehicle
        self.is_edit_mode = vehicle is not None
        
        # File paths storage
        self.licence_file_path = None
        self.insurance_file_path = None  
        self.kteo_file_path = None
        
        self.init_ui()
        if self.is_edit_mode:
            self.populate_fields()
            self.load_existing_files()  # 🔥 ΠΡΟΣΘΗΚΗ!

    def init_ui(self):
        """Initialize the horizontal layout UI"""
        self.setWindowTitle("Επεξεργασία Οχήματος" if self.is_edit_mode else "Νέο Όχημα")
        self.setFixedSize(1000, 950)  # INCREASED HEIGHT για ΚΕΚ
        self.setModal(True)
        
        # MAIN LAYOUT
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # === SECTION 1: ΠΛΗΡΟΦΟΡΙΕΣ ΟΧΗΜΑΤΟΣ ===
        vehicle_group = self.create_vehicle_info_section()
        layout.addWidget(vehicle_group)
        
        # === SECTION 2: ΑΣΦΑΛΙΣΤΗΡΙΟ ===
        insurance_group = self.create_insurance_section()
        layout.addWidget(insurance_group)
        
        # === SECTION 3: ΚΤΕΟ ===
        kteo_group = self.create_kteo_section()
        layout.addWidget(kteo_group)
        
        # === 🔥 NEW SECTION 4: ΚΕΚ (ΚΑΥΣΑΕΡΙΑ) ===
        kek_group = self.create_kek_section()
        layout.addWidget(kek_group)
        
        # === SECTION 5: ΣΗΜΕΙΩΣΕΙΣ ===
        notes_group = self.create_notes_section()
        layout.addWidget(notes_group)
        
        # === BOTTOM BUTTONS ===
        buttons_layout = self.create_bottom_buttons()
        layout.addLayout(buttons_layout)
        
        # STYLING
        self.apply_modern_styling()

    def create_vehicle_info_section(self):
        """Πληροφορίες Οχήματος - ROW 1-3"""
        group = QGroupBox("Πληροφορίες Οχήματος")
        group.setStyleSheet(self.get_group_style())
        
        # GRID LAYOUT για HORIZONTAL ARRANGEMENT
        grid = QGridLayout(group)
        grid.setSpacing(15)
        grid.setContentsMargins(15, 25, 15, 15)
        
        # === ROW 1: Μάρκα | Μοντέλο | Έτος ===
        # Μάρκα
        grid.addWidget(QLabel("Μάρκα:"), 0, 0)
        self.brand_field = QLineEdit()
        self.brand_field.setMinimumHeight(30)
        grid.addWidget(self.brand_field, 0, 1)
        
        # Μοντέλο  
        grid.addWidget(QLabel("Μοντέλο:"), 0, 2)
        self.model_field = QLineEdit()
        self.model_field.setMinimumHeight(30)
        grid.addWidget(self.model_field, 0, 3)
        
        # Έτος
        grid.addWidget(QLabel("Έτος:"), 0, 4)
        self.year_field = QSpinBox()
        self.year_field.setRange(1900, 2030)
        self.year_field.setValue(2020)
        self.year_field.setMinimumHeight(30)
        grid.addWidget(self.year_field, 0, 5)
        
        # === ROW 2: Τύπος | VIN | Αρ. Πινακίδας ===
        # Τύπος
        grid.addWidget(QLabel("Τύπος:"), 1, 0)
        self.type_field = QComboBox()
        self.type_field.addItems(Config.VEHICLE_TYPES)
        self.type_field.setMinimumHeight(30)
        grid.addWidget(self.type_field, 1, 1)
        
        # VIN
        grid.addWidget(QLabel("VIN:"), 1, 2)
        self.vin_field = QLineEdit()
        self.vin_field.setMinimumHeight(30)
        grid.addWidget(self.vin_field, 1, 3)
        
        # Αρ. Πινακίδας
        grid.addWidget(QLabel("Αρ. Πινακίδας:"), 1, 4)
        self.license_plate_field = QLineEdit()
        self.license_plate_field.setMinimumHeight(30)
        grid.addWidget(self.license_plate_field, 1, 5)
        
        # === ROW 3: Άδεια Κυκλοφορίας + BUTTONS ===
        grid.addWidget(QLabel("Άδεια Κυκλοφορίας:"), 2, 0)
        
        # FILE DISPLAY + BUTTONS
        licence_layout = QHBoxLayout()
        self.licence_label = QLabel("Δεν έχει επισυναφθεί αρχείο")
        self.licence_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        licence_layout.addWidget(self.licence_label)
        
        # ATTACH BUTTON - GREEN
        self.licence_attach_btn = QPushButton("Επισύναψη")
        self.licence_attach_btn.clicked.connect(lambda: self.upload_document('licence'))
        licence_layout.addWidget(self.licence_attach_btn)
        
        # REMOVE BUTTON - RED
        self.licence_remove_btn = QPushButton("Αφαίρεση")
        self.licence_remove_btn.clicked.connect(lambda: self.remove_document('licence'))
        self.licence_remove_btn.setEnabled(False)
        licence_layout.addWidget(self.licence_remove_btn)
        
        grid.addLayout(licence_layout, 2, 1, 1, 5)  # SPAN 5 COLUMNS
        
        return group

    def create_insurance_section(self):
        """Πληροφορίες Ασφαλιστηρίου"""
        group = QGroupBox("Πληροφορίες Ασφαλιστηρίου")
        group.setStyleSheet(self.get_group_style())
        
        grid = QGridLayout(group)
        grid.setSpacing(15)
        grid.setContentsMargins(15, 25, 15, 15)
        
        # === ROW: Ενεργό: Από-Έως | Επόμενο Ασφαλ. | Ασφαλιστήριο + BUTTONS ===
        # Ενεργό: Από
        grid.addWidget(QLabel("Ενεργό:"), 0, 0)
        from_layout = QHBoxLayout()
        from_layout.addWidget(QLabel("Από:"))
        self.insurance_from_field = QDateEdit()
        self.insurance_from_field.setDate(QDate.currentDate())
        self.insurance_from_field.setMinimumHeight(30)
        from_layout.addWidget(self.insurance_from_field)
        grid.addLayout(from_layout, 0, 1)
        
        # Έως
        to_layout = QHBoxLayout()
        to_layout.addWidget(QLabel("Έως:"))
        self.insurance_to_field = QDateEdit()
        self.insurance_to_field.setDate(QDate.currentDate().addYears(1))
        self.insurance_to_field.setMinimumHeight(30)
        to_layout.addWidget(self.insurance_to_field)
        grid.addLayout(to_layout, 0, 2)
        
        # Επόμενο Ασφαλ.
        grid.addWidget(QLabel("Επόμενο Ασφαλ.:"), 0, 3)
        self.insurance_next_field = QDateEdit()
        self.insurance_next_field.setDate(QDate.currentDate().addYears(1))
        self.insurance_next_field.setMinimumHeight(30)
        grid.addWidget(self.insurance_next_field, 0, 4)
        
        # Ασφαλιστήριο + BUTTONS
        grid.addWidget(QLabel("Ασφαλιστήριο:"), 0, 5)
        
        insurance_layout = QHBoxLayout()
        self.insurance_label = QLabel("Δεν έχει επισυναφθεί αρχείο")
        self.insurance_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        insurance_layout.addWidget(self.insurance_label)
        
        self.insurance_attach_btn = QPushButton("Επισύναψη")
        self.insurance_attach_btn.clicked.connect(lambda: self.upload_document('insurance'))
        insurance_layout.addWidget(self.insurance_attach_btn)
        
        self.insurance_remove_btn = QPushButton("Αφαίρεση")
        self.insurance_remove_btn.clicked.connect(lambda: self.remove_document('insurance'))
        self.insurance_remove_btn.setEnabled(False)
        insurance_layout.addWidget(self.insurance_remove_btn)
        
        grid.addLayout(insurance_layout, 1, 0, 1, 6)  # NEW ROW SPAN 6 COLUMNS
        
        return group

    def create_kteo_section(self):
        """Πληροφορίες ΚΤΕΟ"""
        group = QGroupBox("Πληροφορίες ΚΤΕΟ")
        group.setStyleSheet(self.get_group_style())
        
        grid = QGridLayout(group)
        grid.setSpacing(15)
        grid.setContentsMargins(15, 25, 15, 15)
        
        # === ROW: Ενεργό: Από-Έως | Επόμενο ΚΤΕΟ | ΚΤΕΟ + BUTTONS ===
        # Ενεργό: Από
        grid.addWidget(QLabel("Ενεργό:"), 0, 0)
        from_layout = QHBoxLayout()
        from_layout.addWidget(QLabel("Από:"))
        self.kteo_from_field = QDateEdit()
        self.kteo_from_field.setDate(QDate.currentDate())
        self.kteo_from_field.setMinimumHeight(30)
        from_layout.addWidget(self.kteo_from_field)
        grid.addLayout(from_layout, 0, 1)
        
        # Έως
        to_layout = QHBoxLayout()
        to_layout.addWidget(QLabel("Έως:"))
        self.kteo_to_field = QDateEdit()
        self.kteo_to_field.setDate(QDate.currentDate().addYears(1))
        self.kteo_to_field.setMinimumHeight(30)
        to_layout.addWidget(self.kteo_to_field)
        grid.addLayout(to_layout, 0, 2)
        
        # Επόμενο ΚΤΕΟ
        grid.addWidget(QLabel("Επόμενο ΚΤΕΟ:"), 0, 3)
        self.kteo_next_field = QDateEdit()
        self.kteo_next_field.setDate(QDate.currentDate().addYears(1))
        self.kteo_next_field.setMinimumHeight(30)
        grid.addWidget(self.kteo_next_field, 0, 4)
        
        # ΚΤΕΟ + BUTTONS
        grid.addWidget(QLabel("ΚΤΕΟ:"), 0, 5)
        
        kteo_layout = QHBoxLayout()
        self.kteo_label = QLabel("Δεν έχει επισυναφθεί αρχείο")
        self.kteo_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        kteo_layout.addWidget(self.kteo_label)
        
        self.kteo_attach_btn = QPushButton("Επισύναψη")
        self.kteo_attach_btn.clicked.connect(lambda: self.upload_document('kteo'))
        kteo_layout.addWidget(self.kteo_attach_btn)
        
        self.kteo_remove_btn = QPushButton("Αφαίρεση")
        self.kteo_remove_btn.clicked.connect(lambda: self.remove_document('kteo'))
        self.kteo_remove_btn.setEnabled(False)
        kteo_layout.addWidget(self.kteo_remove_btn)
        
        grid.addLayout(kteo_layout, 1, 0, 1, 6)  # NEW ROW SPAN 6 COLUMNS
        
        return group

    # 🔥 ΝΕΑ ΚΕΚ SECTION!
    def create_kek_section(self):
        """Κάρτα Ελέγχου Καυσαερίων (ΚΕΚ)"""
        group = QGroupBox("Κάρτα Ελέγχου Καυσαερίων (ΚΕΚ)")
        group.setStyleSheet(self.get_group_style())
        
        grid = QGridLayout(group)
        grid.setSpacing(15)
        grid.setContentsMargins(15, 25, 15, 15)
        
        # === ROW: ΚΕΚ Από | ΚΕΚ Έως | ΚΕΚ Επόμενη ===
        # ΚΕΚ Από
        grid.addWidget(QLabel("ΚΕΚ Από:"), 0, 0)
        self.kek_from_field = QDateEdit()
        self.kek_from_field.setDate(QDate.currentDate())
        self.kek_from_field.setMinimumHeight(30)
        self.kek_from_field.setCalendarPopup(True)
        grid.addWidget(self.kek_from_field, 0, 1)
        
        # ΚΕΚ Έως
        grid.addWidget(QLabel("ΚΕΚ Έως:"), 0, 2)
        self.kek_to_field = QDateEdit()
        self.kek_to_field.setDate(QDate.currentDate().addYears(1))
        self.kek_to_field.setMinimumHeight(30)
        self.kek_to_field.setCalendarPopup(True)
        grid.addWidget(self.kek_to_field, 0, 3)
        
        # ΚΕΚ Επόμενη
        grid.addWidget(QLabel("ΚΕΚ Επόμενη:"), 0, 4)
        self.kek_next_field = QDateEdit()
        self.kek_next_field.setDate(QDate.currentDate().addYears(1))
        self.kek_next_field.setMinimumHeight(30)
        self.kek_next_field.setCalendarPopup(True)
        grid.addWidget(self.kek_next_field, 0, 5)
        
        return group

    def create_notes_section(self):
        """Σημειώσεις"""
        group = QGroupBox("Σημειώσεις")
        group.setStyleSheet(self.get_group_style())
        
        layout = QVBoxLayout(group)
        layout.setContentsMargins(15, 25, 15, 15)
        
        self.notes_field = QTextEdit()
        self.notes_field.setMaximumHeight(80)
        self.notes_field.setPlaceholderText("Προαιρετικές σημειώσεις για το όχημα...")
        layout.addWidget(self.notes_field)
        
        return group

    def create_bottom_buttons(self):
        """Bottom action buttons"""
        layout = QHBoxLayout()
        layout.addStretch()
        
        # CANCEL
        cancel_btn = QPushButton("Ακύρωση")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setMinimumSize(100, 35)
        layout.addWidget(cancel_btn)
        
        # SAVE
        save_btn = QPushButton("Αποθήκευση" if self.is_edit_mode else "Δημιουργία")
        save_btn.clicked.connect(self.save_vehicle)
        save_btn.setMinimumSize(100, 35)
        layout.addWidget(save_btn)
        
        return layout

    def get_group_style(self):
        """Get consistent group styling"""
        return """
            QGroupBox {
                font-weight: bold;
                font-size: 13px;
                color: #2c3e50;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                background-color: white;
            }
        """

    def apply_modern_styling(self):
        """Apply modern styling to the dialog"""
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
            QLineEdit, QSpinBox, QComboBox, QDateEdit, QTextEdit {
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 8px;
                background-color: white;
                font-size: 12px;
            }
            QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QDateEdit:focus, QTextEdit:focus {
                border: 2px solid #3498db;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)

    # === 🔥 ΔΙΟΡΘΩΜΕΝΗ FILE UPLOAD SYSTEM ===
    def upload_document(self, doc_type):
        """Upload document file με ΣΩΣΤΟ PREFIX NAMING"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f"Επιλέξτε αρχείο για {doc_type}",
            "",
            "All Files (*);;PDF Files (*.pdf);;Image Files (*.png *.jpg *.jpeg)"
        )
        
        if file_path:
            try:
                # GET THE LICENSE PLATE 
                license_plate = self.license_plate_field.text().strip()
                if not license_plate:
                    QMessageBox.warning(self, "Προσοχή", "Εισάγετε πρώτα τον αριθμό κυκλοφορίας!")
                    return
                    
                # 🔥 ΣΩΣΤΟ CLEAN PLATE - NO EXTRA UNDERSCORE  
                clean_plate = license_plate.replace("-", "_").replace(" ", "").replace("/", "_").upper()
                
                # SET THE CORRECT PREFIX BASED ON DOC TYPE
                if doc_type == "licence":
                    prefix = f"{clean_plate}_LICENCE"
                    label = self.licence_label
                    remove_btn = self.licence_remove_btn
                elif doc_type == "insurance":  
                    prefix = f"{clean_plate}_INSURANCE"
                    label = self.insurance_label
                    remove_btn = self.insurance_remove_btn
                elif doc_type == "kteo":
                    prefix = f"{clean_plate}_KTEO"
                    label = self.kteo_label
                    remove_btn = self.kteo_remove_btn
                else:
                    prefix = f"{clean_plate}_{doc_type.upper()}"
                    return
                
                # GET FILE EXTENSION
                file_ext = os.path.splitext(file_path)[1]
                
                # CREATE FILES DIR IF NOT EXISTS
                files_dir = os.path.join('database', 'files')
                os.makedirs(files_dir, exist_ok=True)
                
                # COPY FILE WITH CORRECT NAME
                dest_path = os.path.join(files_dir, f"{prefix}{file_ext}")
                
                # REMOVE OLD FILE IF EXISTS
                for ext in ['.pdf', '.jpg', '.jpeg', '.png']:
                    old_file = os.path.join(files_dir, f"{prefix}{ext}")
                    if os.path.exists(old_file):
                        os.remove(old_file)
                
                # COPY NEW FILE  
                shutil.copy2(file_path, dest_path)
                
                # UPDATE UI
                label.setText(f"📄 {os.path.basename(dest_path)}")
                label.setStyleSheet("color: #27ae60; font-weight: bold;")
                remove_btn.setEnabled(True)
                
                QMessageBox.information(self, "Επιτυχία", f"Το αρχείο αποθηκεύτηκε ως:\n{os.path.basename(dest_path)}")
                
            except Exception as e:
                QMessageBox.critical(self, "Σφάλμα", f"Σφάλμα κατά την αποθήκευση: {str(e)}")

    def remove_document(self, doc_type):
        """Remove document file"""
        if doc_type == "licence":
            label = self.licence_label
            remove_btn = self.licence_remove_btn
        elif doc_type == "insurance":
            label = self.insurance_label  
            remove_btn = self.insurance_remove_btn
        elif doc_type == "kteo":
            label = self.kteo_label
            remove_btn = self.kteo_remove_btn
        else:
            return
            
        label.setText("Δεν έχει επισυναφθεί αρχείο")
        label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        remove_btn.setEnabled(False)

    # === 🔥 ΝΕΑ METHOD - ΦΟΡΤΩΣΗ ΥΠΑΡΧΟΝΤΩΝ ΑΡΧΕΙΩΝ ===
    def load_existing_files(self):
        """Load existing files for vehicle"""
        if not self.vehicle:
            return
            
        # 🔥 ΣΩΣΤΟ CLEAN PLATE
        license_plate = self.vehicle['license_plate']  # XEP 4096
        clean_plate = license_plate.replace("-", "_").replace(" ", "").replace("/", "_").upper()  # XEP4096
        
        files_dir = os.path.join('database', 'files')
        
        # Check for licence file
        for ext in ['.pdf', '.jpg', '.jpeg', '.png']:
            licence_path = os.path.join(files_dir, f"{clean_plate}_LICENCE{ext}")
            if os.path.exists(licence_path):
                self.licence_file_path = licence_path
                self.licence_label.setText(f"📄 {os.path.basename(licence_path)}")
                self.licence_label.setStyleSheet("color: #27ae60; font-weight: bold;")
                self.licence_remove_btn.setEnabled(True)
                break
        
        # Check for insurance file  
        for ext in ['.pdf', '.jpg', '.jpeg', '.png']:
            insurance_path = os.path.join(files_dir, f"{clean_plate}_INSURANCE{ext}")
            if os.path.exists(insurance_path):
                self.insurance_file_path = insurance_path
                self.insurance_label.setText(f"📄 {os.path.basename(insurance_path)}")
                self.insurance_label.setStyleSheet("color: #27ae60; font-weight: bold;")
                self.insurance_remove_btn.setEnabled(True)
                break
                
        # Check for KTEO file
        for ext in ['.pdf', '.jpg', '.jpeg', '.png']:
            kteo_path = os.path.join(files_dir, f"{clean_plate}_KTEO{ext}")
            if os.path.exists(kteo_path):
                self.kteo_file_path = kteo_path  
                self.kteo_label.setText(f"📄 {os.path.basename(kteo_path)}")
                self.kteo_label.setStyleSheet("color: #27ae60; font-weight: bold;")
                self.kteo_remove_btn.setEnabled(True)
                break

    # === DATA OPERATIONS ===
    def populate_fields(self):
        """Populate fields with existing vehicle data"""
        if not self.vehicle:
            return
        
        # Basic info
        self.brand_field.setText(self.vehicle.get('brand', ''))
        self.model_field.setText(self.vehicle.get('model', ''))
        self.vin_field.setText(self.vehicle.get('vin_number', ''))
        self.license_plate_field.setText(self.vehicle.get('license_plate', ''))
        self.notes_field.setText(self.vehicle.get('notes', ''))
        
        if self.vehicle.get('year'):
            self.year_field.setValue(int(self.vehicle['year']))
            
        if self.vehicle.get('vehicle_type'):
            index = self.type_field.findText(self.vehicle['vehicle_type'])
            if index >= 0:
                self.type_field.setCurrentIndex(index)
        
        # Dates
        self.populate_date_fields()

    def populate_date_fields(self):
        """Populate date fields including KEK"""
        # Insurance dates
        if self.vehicle.get('insurance_date'):
            date = QDate.fromString(self.vehicle['insurance_date'], 'yyyy-MM-dd')
            self.insurance_from_field.setDate(date)
            
        if self.vehicle.get('insurance_next_date'):
            date = QDate.fromString(self.vehicle['insurance_next_date'], 'yyyy-MM-dd')
            self.insurance_to_field.setDate(date)
            self.insurance_next_field.setDate(date)
            
        # KTEO dates
        if self.vehicle.get('kteo_date'):
            date = QDate.fromString(self.vehicle['kteo_date'], 'yyyy-MM-dd')
            self.kteo_from_field.setDate(date)
            
        if self.vehicle.get('kteo_next_date'):
            date = QDate.fromString(self.vehicle['kteo_next_date'], 'yyyy-MM-dd')
            self.kteo_to_field.setDate(date)
            self.kteo_next_field.setDate(date)
        
        # 🔥 KEK DATES - NEW!
        if self.vehicle.get('kek_date'):
            date = QDate.fromString(self.vehicle['kek_date'], 'yyyy-MM-dd')
            self.kek_from_field.setDate(date)
            
        if self.vehicle.get('kek_next_date'):
            date = QDate.fromString(self.vehicle['kek_next_date'], 'yyyy-MM-dd')
            self.kek_to_field.setDate(date)
            self.kek_next_field.setDate(date)

    def save_vehicle(self):
        """Save vehicle data including KEK"""
        # Validation
        if not self.license_plate_field.text().strip():
            QMessageBox.warning(self, "Σφάλμα", "Παρακαλώ εισάγετε αριθμό κυκλοφορίας!")
            return
            
        # Collect data
        vehicle_data = {
            'license_plate': self.license_plate_field.text().strip(),
            'brand': self.brand_field.text().strip(),
            'model': self.model_field.text().strip(),
            'year': self.year_field.value(),
            'vehicle_type': self.type_field.currentText(),
            'vin_number': self.vin_field.text().strip(),
            'notes': self.notes_field.toPlainText().strip(),
            'insurance_date': self.insurance_from_field.date().toString('yyyy-MM-dd'),
            'insurance_next_date': self.insurance_next_field.date().toString('yyyy-MM-dd'),
            'kteo_date': self.kteo_from_field.date().toString('yyyy-MM-dd'),
            'kteo_next_date': self.kteo_next_field.date().toString('yyyy-MM-dd'),
            # 🔥 KEK DATA - NEW!
            'kek_date': self.kek_from_field.date().toString('yyyy-MM-dd'),
            'kek_next_date': self.kek_next_field.date().toString('yyyy-MM-dd'),
            'current_mileage': 0  # Default
        }
        
        try:
            if self.is_edit_mode:
                vehicle_data['id'] = self.vehicle['id']
                self.db_manager.update_vehicle(vehicle_data)
            else:
                self.db_manager.add_vehicle(vehicle_data)
                
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Σφάλμα", f"Σφάλμα αποθήκευσης:\n{str(e)}")
