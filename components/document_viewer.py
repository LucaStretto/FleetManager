"""
Document Viewer Dialog
Shows vehicle documents with PDF preview and information
"""

import os
import platform
import subprocess
from datetime import datetime
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QWidget, QHBoxLayout, QPushButton
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap

try:
    import fitz  # PyMuPDF - για PDF preview
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False
    print("⚠️ PyMuPDF not installed - PDF preview disabled")


class DocumentViewer(QDialog):
    """Dialog για προβολή εγγράφων οχήματος"""
    
    def __init__(self, parent, title, vehicle, field_prefix):
        super().__init__(parent)
        
        # ΠΡΩΤΑ ΟΡΙΣΕ ΤΑ VARIABLES! ✅
        self.vehicle = vehicle
        self.field_prefix = field_prefix
        self.title = title
        
        # ΜΕΤΑ ΧΡΗΣΙΜΟΠΟΙΗΣΕ ΤΑ! ✅
        self.setWindowTitle(f"{title} ({self.vehicle['license_plate']})")
        self.setModal(True)
        self.resize(570, 520)
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the dialog UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)
        self.setStyleSheet("background-color: white;")
        
        # HEADER
        vehicle_info = QLabel(self.title)
        vehicle_info.setStyleSheet("""
            font-size: 15px;
            font-weight: bold;
            color: #2c3e50;
            padding: 10px 0px;
            margin: 0px;
        """)
        vehicle_info.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(vehicle_info)
        layout.addSpacing(2)
        
        # DOCUMENT CONTAINER
        doc_container = QWidget()
        doc_container.setFixedSize(540, 300)
        doc_container.setStyleSheet("""
            QWidget {
                background: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 6px;
            }
        """)
        
        doc_layout = QVBoxLayout(doc_container)
        doc_layout.setContentsMargins(0, 0, 0, 0)
        doc_layout.setSpacing(0)
        
        # FIND DOCUMENT FILE
        doc_file = self.find_document_file()
        
        # SHOW DOCUMENT CONTENT
        if doc_file:
            if doc_file.lower().endswith(('.jpg', '.jpeg', '.png')):
                # IMAGE FILE
                pixmap = QPixmap(doc_file)
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(520, 320, Qt.AspectRatioMode.KeepAspectRatio, 
                                                  Qt.TransformationMode.SmoothTransformation)
                    image_label = QLabel()
                    image_label.setPixmap(scaled_pixmap)
                    image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    image_label.setStyleSheet("border: none; background: transparent;")
                    doc_layout.addWidget(image_label)
            elif doc_file.lower().endswith('.pdf'):
                # PDF FILE
                thumbnail = self.generate_pdf_thumbnail(doc_file)
                if thumbnail:
                    image_label = QLabel()
                    image_label.setPixmap(thumbnail)
                    image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    image_label.setStyleSheet("border: 2px solid #bdc3c7; border-radius: 8px;")
                    image_label.mousePressEvent = lambda event: self.open_pdf_file(doc_file)
                    image_label.setCursor(Qt.CursorShape.PointingHandCursor)
                    doc_layout.addWidget(image_label)
        else:
            # NO FILE FOUND
            no_file_label = QLabel("Δεν βρέθηκε αρχείο")
            no_file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_file_label.setStyleSheet("color: #e74c3c; font-size: 16px;")
            doc_layout.addWidget(no_file_label)
            
        layout.addWidget(doc_container, 0, Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(10)
        
        # DOCUMENT INFORMATION
        info_text = self.generate_info_text()
        if info_text.strip():
            info_label = QLabel(info_text)
            info_label.setWordWrap(True)
            info_label.setTextFormat(Qt.TextFormat.RichText)
            info_label.setStyleSheet("padding: 0px; margin: 0px;")
            info_label.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(info_label)
        
        # CLOSE BUTTON
        layout.addStretch()
        btn_layout = QHBoxLayout()
        btn_close = QPushButton("Κλείσιμο")
        btn_close.setFixedSize(100, 35)
        btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("""
            QPushButton {
                background: #f44336;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #da190b;
            }
        """)
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)
        layout.addLayout(btn_layout)
        
    def find_document_file(self):
        """Find document file path"""
        license_plate = self.vehicle['license_plate']
        clean_plate = license_plate.replace("-", "_").replace(" ", "").replace("/", "_").upper()
        
        app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        files_dir = os.path.join(app_dir, "database", "files")
        
        if self.field_prefix == 'kteo':
            file_prefix = f"{clean_plate}_KTEO"
        elif self.field_prefix == 'insurance':
            file_prefix = f"{clean_plate}_INSURANCE"
        elif self.field_prefix == 'licence':
            file_prefix = f"{clean_plate}_LICENCE"
        else:
            return None
            
        for ext in ['.pdf', '.jpg', '.jpeg', '.png']:
            file_path = os.path.join(files_dir, f"{file_prefix}{ext}")
            if os.path.exists(file_path):
                return file_path
                
        return None
        
    def generate_pdf_thumbnail(self, pdf_path, max_size=(520, 320)):
        """Generate PDF thumbnail"""
        if not PDF_SUPPORT:
            return None
            
        try:
            doc = fitz.open(pdf_path)
            page = doc[0]
            
            mat = fitz.Matrix(2, 2)
            pix = page.get_pixmap(matrix=mat)
            
            img_data = pix.tobytes("png")
            pixmap = QPixmap()
            pixmap.loadFromData(img_data)
            
            if not pixmap.isNull():
                scaled = pixmap.scaled(max_size[0], max_size[1],
                                      Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)
                doc.close()
                return scaled
                
            doc.close()
        except Exception as e:
            print(f"PDF thumbnail error: {e}")
            
        return None
        
    def open_pdf_file(self, file_path):
        """Open PDF file with default system viewer"""
        try:
            if platform.system() == 'Windows':
                os.startfile(file_path)
            elif platform.system() == 'Darwin':
                subprocess.run(['open', file_path])
            else:
                subprocess.run(['xdg-open', file_path])
        except Exception as e:
            print(f"Error opening PDF: {e}")
            
    def generate_info_text(self):
        """Generate information text based on document type"""
        
        def format_date(date_str):
            if date_str and date_str != 'Δεν έχει οριστεί':
                try:
                    date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                    return date_obj.strftime('%d/%m/%Y')
                except:
                    return date_str
            return 'Δεν έχει οριστεί'
            
        def get_status(next_date):
            if not next_date or next_date == 'Δεν έχει οριστεί':
                return "<b>Κατάσταση:</b> Δεν έχει οριστεί"
                
            try:
                next_date_obj = datetime.strptime(next_date, '%Y-%m-%d').date()
                today = datetime.now().date()
                days_until = (next_date_obj - today).days
                
                if days_until < 0:
                    return f"<b>Κατάσταση:</b> <span style='color: #e74c3c; font-weight: bold;'>ΕΚΠΡΟΘΕΣΜΟ ({abs(days_until)} ημέρες)</span>"
                elif days_until < 30:
                    return f"<b>Κατάσταση:</b> <span style='color: #f39c12; font-weight: bold;'>ΛΉΓΕΙ ΣΎΝΤΟΜΑ ({days_until} ημέρες)</span>"
                else:
                    return f"<b>Κατάσταση:</b> <span style='color: #27ae60; font-weight: bold;'>ΕΝΕΡΓΟ ({days_until} ημέρες)</span>"
            except:
                return "<b>Κατάσταση:</b> Δεν έχει οριστεί"
        
        # LICENCE
        if self.field_prefix == 'licence':
            return f"<p style='color: #2c3e50; margin: 0px; padding: 0px; font-size: 13px; font-weight: bold; line-height: 1.0;'>{self.vehicle['brand']} {self.vehicle['model']} ({self.vehicle['license_plate']})</p>"
            
        # INSURANCE
        elif self.field_prefix == 'insurance':
            current_date = self.vehicle.get('insurance_date')
            next_date = self.vehicle.get('insurance_next_date')
            
            current_formatted = format_date(current_date)
            next_formatted = format_date(next_date)
            status = get_status(next_date)
            
            return f"""
            <div style='background: transparent; padding: 0px; margin: 0px;'>
                <h3 style='color: #2c3e50; margin: 4px 0; font-size: 14px;'>{self.vehicle['brand']} {self.vehicle['model']} ({self.vehicle['license_plate']})</h3>
                <p style='font-size: 13px; margin: 2px 0; line-height: 1.2;'><b>Ασφάλεια Τρέχουσα:</b> {current_formatted} | <b>Ασφάλεια Επόμενη:</b> {next_formatted}</p>
                <p style='font-size: 13px; margin: 2px 0; line-height: 1.2;'>{status}</p>
            </div>
            """
            
        # KTEO
        elif self.field_prefix == 'kteo':
            current_date = self.vehicle.get('kteo_date')
            next_date = self.vehicle.get('kteo_next_date')
            kek_current_date = self.vehicle.get('kek_date')
            kek_next_date = self.vehicle.get('kek_next_date')
            
            current_formatted = format_date(current_date)
            next_formatted = format_date(next_date)
            kek_current_formatted = format_date(kek_current_date)
            kek_next_formatted = format_date(kek_next_date)
            
            kteo_status = get_status(next_date)
            kek_status = get_status(kek_next_date)
            
            info = f"""
            <div style='background: transparent; padding: 0px; margin: 0px;'>
                <h3 style='color: #2c3e50; margin: 4px 0; font-size: 14px;'>{self.vehicle['brand']} {self.vehicle['model']} ({self.vehicle['license_plate']})</h3>
                <h4 style='color: #2c3e50; margin: 4px 0; font-size: 13px;'>Έλεγχος ΚΤΕΟ:</h4>
                <p style='font-size: 13px; margin: 2px 0; line-height: 1.2;'><b>ΚΤΕΟ Τρέχουσα:</b> {current_formatted} | <b>ΚΤΕΟ Επόμενη:</b> {next_formatted}</p>
                <p style='font-size: 13px; margin: 2px 0; line-height: 1.2;'>{kteo_status}</p>
            """
            
            if kek_current_date or kek_next_date:
                info += f"""
                <h4 style='color: #2c3e50; margin: 4px 0; font-size: 13px;'>Κάρτα Ελέγχου Καυσαερίων:</h4>
                <p style='font-size: 13px; margin: 2px 0; line-height: 1.2;'><b>ΚΕΚ Τρέχουσα:</b> {kek_current_formatted} | <b>ΚΕΚ Επόμενη:</b> {kek_next_formatted}</p>
                <p style='font-size: 13px; margin: 2px 0; line-height: 1.2;'>{kek_status}</p>
                """
                
            info += "</div>"
            return info
            
        return ""
