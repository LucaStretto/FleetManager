"""
Custom Widget Classes for Vehicle Fleet Manager
UI Components and Forms
"""

import sys
import os
import shutil
import subprocess
import platform
import glob
from datetime import datetime, timedelta

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import QPixmap, QColor, QIcon, QShortcut, QKeySequence

from config import Config
from resources import APP_STYLES


def load_icon(icon_name, size=16, fallback_text=""):
    """Helper function to load PNG icons with fallback"""
    possible_paths = [
        os.path.join(os.path.dirname(__file__), "resources", "icons", f"{icon_name}.png"),
        os.path.join(os.getcwd(), "resources", "icons", f"{icon_name}.png"),
        f"resources/icons/{icon_name}.png",
        f"{icon_name}.png"
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                return pixmap.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    return None

def create_icon_label(icon_name, text, size=16):
    """Create label with icon + text or fallback text"""
    container = QWidget()
    layout = QHBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(5)
    
    pixmap = load_icon(icon_name, size)
    if pixmap:
        icon_label = QLabel()
        icon_label.setPixmap(pixmap)
        layout.addWidget(icon_label)
    
    text_label = QLabel(text)
    layout.addWidget(text_label)
    
    return container
class VehicleListWidget(QWidget):
    """Vehicle list and management widget"""
    vehicle_selected = pyqtSignal(int)
    
    def __init__(self, db_manager, resource_manager):
        super().__init__()
        self.db_manager = db_manager
        self.resource_manager = resource_manager
        self.preview_dialog = None
        self.preview_timer = None
        
        # ANIMATION PROPERTIES
        from PyQt6.QtCore import QPropertyAnimation, QEasingCurve
        self.panel_animation = None
        self.search_animation = None
        self.search_visible = False
        
        self.init_ui()
        self.load_vehicles()
        QTimer.singleShot(100, self.force_button_colors)
        
        # SETUP KEYBOARD SHORTCUTS
        self.setup_keyboard_shortcuts()
    
    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts for common actions"""
        print("⌨️ Setting up keyboard shortcuts...")
        
        # Ctrl+N: NEW VEHICLE
        self.shortcut_new = QShortcut(QKeySequence("Ctrl+N"), self)
        self.shortcut_new.activated.connect(self.add_vehicle)
        
        # Ctrl+E: EDIT VEHICLE
        self.shortcut_edit = QShortcut(QKeySequence("Ctrl+E"), self)
        self.shortcut_edit.activated.connect(self.edit_vehicle)
        
        # Delete: DELETE VEHICLE
        self.shortcut_delete = QShortcut(QKeySequence("Delete"), self)
        self.shortcut_delete.activated.connect(self.delete_vehicle)
        
        # F5: REFRESH
        self.shortcut_refresh = QShortcut(QKeySequence("F5"), self)
        self.shortcut_refresh.activated.connect(self.load_vehicles)
        
        # Ctrl+R: ALTERNATIVE REFRESH
        self.shortcut_refresh2 = QShortcut(QKeySequence("Ctrl+R"), self)
        self.shortcut_refresh2.activated.connect(self.load_vehicles)
        
        # Escape: CLEAR SELECTION
        self.shortcut_escape = QShortcut(QKeySequence("Escape"), self)
        self.shortcut_escape.activated.connect(self.clear_selection)
        
        # Ctrl+F: FOCUS SEARCH
        self.shortcut_search = QShortcut(QKeySequence("Ctrl+F"), self)
        self.shortcut_search.activated.connect(self.focus_search)
        
        print("✅ Keyboard shortcuts setup complete!")
    
    def focus_search(self):
        """Focus on search input or show search bar"""
        print("🔍 Focus search triggered...")
        try:
            if not self.search_visible:
                print("Search bar hidden - showing it...")
                self.toggle_search_bar()
            else:
                print("Search bar visible - focusing input...")
                self.search_input.setFocus()
                self.search_input.selectAll()
        except Exception as e:
            print(f"❌ Error focusing search: {e}")
    
    def clear_selection(self):
        """Clear table selection and reset states"""
        print("🔄 Clearing selection...")
        try:
            self.vehicles_table.clearSelection()
            self.edit_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
            print("✅ Selection cleared successfully")
        except Exception as e:
            print(f"❌ Error clearing selection: {e}")
    def init_ui(self):
        """Initialize the UI"""
        layout = QVBoxLayout(self)
        
        # Header (WITHOUT ADD BUTTON)
        header_layout = QHBoxLayout()
        
        header_pixmap = load_icon("vehicle_black", 32)
        if header_pixmap:
            header_container = QWidget()
            container_layout = QHBoxLayout(header_container)
            container_layout.setContentsMargins(0, 6, 0, 0)
            container_layout.setSpacing(12)
            
            icon_label = QLabel()
            icon_label.setPixmap(header_pixmap)
            
            text_label = QLabel("Διαχείριση Οχημάτων")
            text_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
            
            container_layout.addWidget(icon_label)
            container_layout.addWidget(text_label)
            header_layout.addWidget(header_container)
        else:
            header_label = QLabel("■ Διαχείριση Οχημάτων")
            header_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
            header_layout.addWidget(header_label)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        layout.addSpacing(10)
        
        # CLICKABLE SEARCH ICON + ANIMATED SEARCH BAR + ADD BUTTON
        search_layout = QHBoxLayout()
        
        # CLICKABLE SEARCH ICON (ΑΡΙΣΤΕΡΑ)
        self.search_icon_btn = QPushButton()
        search_pixmap = load_icon("search", 20)
        if search_pixmap:
            self.search_icon_btn.setIcon(QIcon(search_pixmap))
            self.search_icon_btn.setIconSize(QSize(20, 20))
        self.search_icon_btn.setFixedSize(32, 35)
        self.search_icon_btn.setToolTip("Αναζήτηση")
        self.search_icon_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 0px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #ecf0f1;
            }
            QPushButton:pressed {
                background-color: #bdc3c7;
            }
        """)
        self.search_icon_btn.clicked.connect(self.toggle_search_bar)
        search_layout.addWidget(self.search_icon_btn)
        
        # ANIMATED SEARCH INPUT
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Αριθμός κυκλοφορίας, μάρκα ή μοντέλο...")
        self.search_input.textChanged.connect(self.filter_vehicles)
        self.search_input.setMaximumWidth(400)
        self.search_input.setMinimumHeight(35)
        
        # START HIDDEN
        self.search_input.setVisible(False)
        self.search_input.setFixedWidth(0)
        search_layout.addWidget(self.search_input)
        
        search_layout.addStretch()
        
        # ADD BUTTON (ΔΕΞΙΑ - ΙΔΙΟ ALIGNMENT ΜΕ SEARCH)
        self.add_vehicle_btn = QPushButton()
        add_pixmap = load_icon("add", 22)
        if add_pixmap:
            self.add_vehicle_btn.setIcon(QIcon(add_pixmap))
            self.add_vehicle_btn.setIconSize(QSize(22, 22))
        self.add_vehicle_btn.setToolTip("Νέο Όχημα")
        self.add_vehicle_btn.setMinimumSize(16, 16)
        self.add_vehicle_btn.setMaximumSize(24, 24)
        self.add_vehicle_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 0px;
            }
            QPushButton:disabled { opacity: 0.3; }
        """)
        self.add_vehicle_btn.clicked.connect(self.add_vehicle)
        search_layout.addWidget(self.add_vehicle_btn)
        
        layout.addLayout(search_layout)
        
        # ANIMATED INFO PANEL
        self.info_panel = self.create_info_panel()
        layout.addWidget(self.info_panel)
        
        # Table
        self.vehicles_table = QTableWidget()
        self.vehicles_table.setStyleSheet(APP_STYLES['table_style'])
        self.vehicles_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.vehicles_table.setAlternatingRowColors(True)
        self.vehicles_table.itemSelectionChanged.connect(self.on_vehicle_selection_changed)
        self.vehicles_table.itemDoubleClicked.connect(self.edit_vehicle)
        
        headers = ["ID", "Πινακίδα", "Μάρκα", "Μοντέλο", "Έτος", "Τύπος", "Χιλιόμετρα", "ΚΤΕΟ", "Ασφάλεια", "Σημειώσεις"]
        self.vehicles_table.setColumnCount(len(headers))
        self.vehicles_table.setHorizontalHeaderLabels(headers)
        self.vehicles_table.setColumnHidden(0, True)  # Hide ID column
        
        layout.addWidget(self.vehicles_table)
        
        # Bottom Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(0, 10, 0, 10)
        
        # Edit button
        self.edit_btn = QPushButton()
        edit_pixmap = load_icon("edit", 22)
        if edit_pixmap:
            self.edit_btn.setIcon(QIcon(edit_pixmap))
            self.edit_btn.setIconSize(QSize(22, 22))
        self.edit_btn.setMinimumSize(16, 16)
        self.edit_btn.setMaximumSize(24, 24)
        self.edit_btn.setToolTip("Επεξεργασία")
        self.edit_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 0px;
            }
            QPushButton:disabled { opacity: 0.3; }
        """)
        self.edit_btn.clicked.connect(self.edit_vehicle)
        self.edit_btn.setEnabled(False)
        
        # Delete button
        self.delete_btn = QPushButton()
        delete_pixmap = load_icon("delete", 22)
        if delete_pixmap:
            self.delete_btn.setIcon(QIcon(delete_pixmap))
            self.delete_btn.setIconSize(QSize(22, 22))
        self.delete_btn.setMinimumSize(16, 16)
        self.delete_btn.setMaximumSize(24, 24)
        self.delete_btn.setToolTip("Διαγραφή")
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 0px;
            }
            QPushButton:disabled { opacity: 0.3; }
        """)
        self.delete_btn.clicked.connect(self.delete_vehicle)
        self.delete_btn.setEnabled(False)
        
        # Refresh button
        self.refresh_btn = QPushButton()
        refresh_pixmap = load_icon("refresh", 22)
        if refresh_pixmap:
            self.refresh_btn.setIcon(QIcon(refresh_pixmap))
            self.refresh_btn.setIconSize(QSize(22, 22))
        self.refresh_btn.setMinimumSize(16, 16)
        self.refresh_btn.setMaximumSize(24, 24)
        self.refresh_btn.setToolTip("Ανανέωση")
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 0px;
            }
        """)
        self.refresh_btn.clicked.connect(self.load_vehicles)
        
        buttons_layout.addWidget(self.edit_btn)
        buttons_layout.addSpacing(4)
        buttons_layout.addWidget(self.delete_btn)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.refresh_btn)
        
        layout.addLayout(buttons_layout)
    def toggle_search_bar(self):
        """Toggle search bar visibility with smooth animation"""
        from PyQt6.QtCore import QPropertyAnimation, QEasingCurve
        
        # STOP ANY RUNNING ANIMATION
        if self.search_animation:
            self.search_animation.stop()
        
        # CREATE SMOOTH ANIMATION
        self.search_animation = QPropertyAnimation(self.search_input, b"maximumWidth")
        self.search_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.search_animation.setDuration(350)  # 350ms smooth animation
        
        if not self.search_visible:
            # SHOW SEARCH BAR
            self.search_input.setVisible(True)
            self.search_animation.setStartValue(0)
            self.search_animation.setEndValue(400)
            self.search_visible = True
            
            # FOCUS ON INPUT AFTER ANIMATION
            self.search_animation.finished.connect(
                lambda: self.search_input.setFocus()
            )
        else:
            # HIDE SEARCH BAR
            self.search_animation.setStartValue(400)
            self.search_animation.setEndValue(0)
            self.search_visible = False
            
            # CLEAR TEXT AND HIDE AFTER ANIMATION
            self.search_input.clear()
            self.filter_vehicles()  # Reset filter
            self.search_animation.finished.connect(
                lambda: self.search_input.setVisible(False)
            )
        
        # START ANIMATION
        self.search_animation.start()
    
    def create_info_panel(self):
        """Create animated collapsible info panel with PREMIUM CARD"""
        from components.premium_vehicle_panel import PremiumVehiclePanel
        
        panel = QWidget()
        panel.setFixedHeight(0)  # START HIDDEN
        panel.setVisible(False)
        panel.setStyleSheet("""
            QWidget {
                background-color: transparent;
                border: none;
                margin: 5px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # PREMIUM INFO PANEL
        self.premium_panel = PremiumVehiclePanel(parent=panel)
        layout.addWidget(self.premium_panel)
        
        return panel
    
    def force_button_colors(self):
        """FORCE button colors - NUCLEAR OPTION"""
        pass  # Buttons removed - no longer needed
    
    def on_vehicle_selection_changed(self):
        """Handle vehicle selection with smooth animation"""
        from PyQt6.QtCore import QPropertyAnimation, QEasingCurve
        
        selected_rows = self.vehicles_table.selectionModel().selectedRows()
        has_selection = len(selected_rows) > 0
        
        self.edit_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)
        
        # STOP ANY RUNNING ANIMATION
        if self.panel_animation:
            self.panel_animation.stop()
        
        # CREATE SMOOTH ANIMATION
        self.panel_animation = QPropertyAnimation(self.info_panel, b"maximumHeight")
        self.panel_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.panel_animation.setDuration(300)  # 300ms smooth animation
        
        if has_selection:
            # EXPAND ANIMATION
            self.info_panel.setVisible(True)
            self.panel_animation.setStartValue(0)
            self.panel_animation.setEndValue(200)
            
            # LOAD VEHICLE DATA
            row = selected_rows[0].row()
            vehicle_id = int(self.vehicles_table.item(row, 0).text())
            vehicle = self.db_manager.get_vehicle(vehicle_id)
            
            # UPDATE PREMIUM PANEL
            if vehicle:
                self.premium_panel.update_vehicle_info(dict(vehicle))
            
            self.vehicle_selected.emit(vehicle_id)
        else:
            # COLLAPSE ANIMATION
            self.panel_animation.setStartValue(200)
            self.panel_animation.setEndValue(0)
            
            # HIDE AFTER ANIMATION COMPLETES
            self.panel_animation.finished.connect(
                lambda: self.info_panel.setVisible(False)
            )
        
        # START ANIMATION
        self.panel_animation.start()
    def load_vehicles(self):
        """Load vehicles from database"""
        vehicles = self.db_manager.get_all_vehicles()
        self.vehicles_table.setRowCount(len(vehicles))
        
        for row, vehicle in enumerate(vehicles):
            self.vehicles_table.setItem(row, 0, QTableWidgetItem(str(vehicle['id'])))
            self.vehicles_table.setItem(row, 1, QTableWidgetItem(vehicle['license_plate'] or ''))
            self.vehicles_table.setItem(row, 2, QTableWidgetItem(vehicle['brand'] or ''))
            self.vehicles_table.setItem(row, 3, QTableWidgetItem(vehicle['model'] or ''))
            self.vehicles_table.setItem(row, 4, QTableWidgetItem(str(vehicle['year']) if vehicle['year'] else ''))
            self.vehicles_table.setItem(row, 5, QTableWidgetItem(vehicle['vehicle_type'] or ''))
            self.vehicles_table.setItem(row, 6, QTableWidgetItem(f"{vehicle['current_mileage']:,} km" if vehicle['current_mileage'] else '0 km'))
            
            # KTEO date with color coding
            kteo_item = QTableWidgetItem(vehicle['kteo_next_date'] or '-')
            if vehicle['kteo_next_date']:
                try:
                    kteo_date = datetime.strptime(vehicle['kteo_next_date'], '%Y-%m-%d').date()
                    days_until = (kteo_date - datetime.now().date()).days
                    if days_until < 0:
                        kteo_item.setBackground(QColor('#e74c3c'))
                        kteo_item.setForeground(QColor('white'))
                    elif days_until < 30:
                        kteo_item.setBackground(QColor('#f39c12'))
                        kteo_item.setForeground(QColor('white'))
                except:
                    pass
            self.vehicles_table.setItem(row, 7, kteo_item)
            
            # Insurance date with color coding
            ins_item = QTableWidgetItem(vehicle['insurance_next_date'] or '-')
            if vehicle['insurance_next_date']:
                try:
                    ins_date = datetime.strptime(vehicle['insurance_next_date'], '%Y-%m-%d').date()
                    days_until = (ins_date - datetime.now().date()).days
                    if days_until < 0:
                        ins_item.setBackground(QColor('#e74c3c'))
                        ins_item.setForeground(QColor('white'))
                    elif days_until < 30:
                        ins_item.setBackground(QColor('#f39c12'))
                        ins_item.setForeground(QColor('white'))
                except:
                    pass
            self.vehicles_table.setItem(row, 8, ins_item)
            
            self.vehicles_table.setItem(row, 9, QTableWidgetItem(vehicle['notes'] or ''))
        
        # AUTO-FIT COLUMNS TO FULL WIDTH
        print("Setting up intelligent column widths...")
        self.vehicles_table.setColumnWidth(1, 120)  # Πινακίδα
        self.vehicles_table.setColumnWidth(2, 100)  # Μάρκα
        self.vehicles_table.setColumnWidth(3, 120)  # Μοντέλο
        self.vehicles_table.setColumnWidth(4, 60)   # Έτος
        self.vehicles_table.setColumnWidth(5, 100)  # Τύπος
        self.vehicles_table.setColumnWidth(6, 80)   # Χιλιόμετρα
        self.vehicles_table.setColumnWidth(7, 100)  # ΚΤΕΟ
        self.vehicles_table.setColumnWidth(8, 100)  # Ασφάλεια
        
        # ΣΗΜΕΙΩΣΕΙΣ παίρνει όλο το υπόλοιπο χώρο
        header = self.vehicles_table.horizontalHeader()
        
        # Πάγωσε τα πρώτα 9 columns σε συγκεκριμένα μεγέθη
        for i in range(9):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Fixed)
        
        # Το τελευταίο column (Σημειώσεις) τεντώνεται
        header.setSectionResizeMode(9, QHeaderView.ResizeMode.Stretch)
        
        print("Column widths set successfully!")
    
    def filter_vehicles(self):
        """Filter vehicles based on search input"""
        search_text = self.search_input.text().lower()
        
        for row in range(self.vehicles_table.rowCount()):
            show_row = False
            for col in range(1, self.vehicles_table.columnCount()):
                item = self.vehicles_table.item(row, col)
                if item and search_text in item.text().lower():
                    show_row = True
                    break
            self.vehicles_table.setRowHidden(row, not show_row)
    
    def add_vehicle(self):
        """Add new vehicle"""
        try:
            from dialogs.vehicle_form_dialog import VehicleFormDialog
            dialog = VehicleFormDialog(self.db_manager, self.resource_manager, self, vehicle=None)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_vehicles()
        except ImportError as e:
            QMessageBox.critical(self, "Σφάλμα", f"Vehicle form dialog not found!\n{e}")
        except Exception as e:
            QMessageBox.critical(self, "Σφάλμα", f"Error opening dialog:\n{e}")
    
    def edit_vehicle(self):
        """Edit selected vehicle"""
        selected_rows = self.vehicles_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, "Πληροφορία", "Παρακαλώ επιλέξτε όχημα για επεξεργασία!")
            return
        
        row = selected_rows[0].row()
        vehicle_id_item = self.vehicles_table.item(row, 0)
        if not vehicle_id_item:
            QMessageBox.warning(self, "Σφάλμα", "Δεν βρέθηκε ID οχήματος!")
            return
        
        vehicle_id = int(vehicle_id_item.text())
        
        try:
            vehicle_row = self.db_manager.get_vehicle(vehicle_id)
            if not vehicle_row:
                QMessageBox.warning(self, "Σφάλμα", "Δεν βρέθηκε το όχημα στη βάση δεδομένων!")
                return
            
            # Convert Row to dict
            vehicle = {}
            for key in vehicle_row.keys():
                vehicle[key] = vehicle_row[key]
            
            try:
                from dialogs.vehicle_form_dialog import VehicleFormDialog
                dialog = VehicleFormDialog(self.db_manager, self.resource_manager, self, vehicle)
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    self.load_vehicles()
            except ImportError:
                QMessageBox.critical(self, "Σφάλμα", "Το VehicleFormDialog δεν βρέθηκε!")
        except Exception as e:
            QMessageBox.critical(self, "Σφάλμα", f"Σφάλμα κατά την επεξεργασία: {str(e)}")
    
    def edit_vehicle_info(self, vehicle_id):
        """Edit vehicle by ID"""
        vehicle = self.db_manager.get_vehicle(vehicle_id)
        if vehicle:
            try:
                from dialogs.vehicle_form_dialog import VehicleFormDialog
                dialog = VehicleFormDialog(self.db_manager, self.resource_manager, self, vehicle)
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    self.load_vehicles()
            except ImportError:
                QMessageBox.critical(self, "Σφάλμα", "Το VehicleFormDialog δεν βρέθηκε!")
    def delete_vehicle(self):
        """Delete selected vehicle"""
        selected_rows = self.vehicles_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, "Πληροφορία", "Παρακαλώ επιλέξτε όχημα για διαγραφή!")
            return
        
        row = selected_rows[0].row()
        vehicle_id_item = self.vehicles_table.item(row, 0)
        vehicle_plate_item = self.vehicles_table.item(row, 1)
        
        if not vehicle_id_item or not vehicle_plate_item:
            QMessageBox.warning(self, "Σφάλμα", "Δεν βρέθηκαν δεδομένα οχήματος!")
            return
        
        vehicle_id = int(vehicle_id_item.text())
        vehicle_plate = vehicle_plate_item.text()
        
        # Confirmation dialog
        reply = QMessageBox.question(
            self,
            "Επιβεβαίωση Διαγραφής",
            f"Θέλετε να διαγράψετε το όχημα {vehicle_plate}?\n\nΗ ενέργεια αυτή δεν μπορεί να αναιρεθεί!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        try:
            cursor = self.db_manager.connection.cursor()
            cursor.execute("DELETE FROM vehicles WHERE id = ?", (vehicle_id,))
            self.db_manager.connection.commit()
            
            # Delete associated files
            self.delete_vehicle_files(vehicle_plate)
            
            QMessageBox.information(self, "Επιτυχία", f"Το όχημα {vehicle_plate} διαγράφηκε επιτυχώς!")
            
            # Reload the vehicle list
            self.load_vehicles()
        except Exception as e:
            QMessageBox.critical(self, "Σφάλμα", f"Σφάλμα κατά τη διαγραφή:\n{str(e)}")
    
    def delete_vehicle_files(self, license_plate):
        """Delete vehicle files from filesystem"""
        try:
            clean_plate = license_plate.replace("-", "_").replace(" ", "")
            files_dir = os.path.join(os.getcwd(), "database", "files")
            
            if os.path.exists(files_dir):
                # Find and delete all files for this vehicle
                file_patterns = [
                    f"{clean_plate}_LICENCE*",
                    f"{clean_plate}_INSURANCE*",
                    f"{clean_plate}_KTEO*"
                ]
                
                for pattern in file_patterns:
                    files = glob.glob(os.path.join(files_dir, pattern))
                    for file_path in files:
                        try:
                            os.remove(file_path)
                            print(f"Deleted file: {file_path}")
                        except Exception as e:
                            print(f"Could not delete file {file_path}: {e}")
        except Exception as e:
            print(f"Error deleting vehicle files: {e}")


# PLACEHOLDER CLASSES FOR OTHER WIDGETS
class ServiceRecordsWidget(QWidget):
    def __init__(self, db_manager, resource_manager):
        super().__init__()
        layout = QVBoxLayout(self)
        label = QLabel("Service Records - Under Development")
        layout.addWidget(label)


class RemindersWidget(QWidget):
    def __init__(self, db_manager, resource_manager):
        super().__init__()
        layout = QVBoxLayout(self)
        label = QLabel("Reminders - Under Development")
        layout.addWidget(label)


class ReportsWidget(QWidget):
    def __init__(self, db_manager, resource_manager):
        super().__init__()
        layout = QVBoxLayout(self)
        label = QLabel("Reports - Under Development")
        layout.addWidget(label)
