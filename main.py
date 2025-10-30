#!/usr/bin/env python3
"""
Vehicle Fleet Management System
Professional PyQt6 Application
Author: Luca Stretto Corp
Version: 1.0.0
"""

import sys
import os
from datetime import datetime
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtCore import QSize
from PyQt6.QtGui import *


# Import custom modules
from config import Config
from resources import ResourceManager, APP_STYLES
from database import DatabaseManager
from widgets import VehicleListWidget  
from qss_live_editor import LiveQSSEditor #σβηστο στο τελος


class VehicleFleetManager(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Initialize managers
        self.resource_manager = ResourceManager()
        self.db_manager = DatabaseManager()
        
        # Initialize database
        if not self.db_manager.init_database():
            QMessageBox.critical(None, "Σφάλμα", "Αποτυχία αρχικοποίησης βάσης δεδομένων!")
            sys.exit(1)
        
        # Setup window
        self.setWindowTitle(f"{Config.APP_NAME} v{Config.APP_VERSION}")
        self.setWindowIcon(self.resource_manager.get_icon('app_icon'))
        self.setGeometry(100, 100, Config.WINDOW_MIN_WIDTH, Config.WINDOW_MIN_HEIGHT)
        self.setMinimumSize(Config.WINDOW_MIN_WIDTH, Config.WINDOW_MIN_HEIGHT)
        
        # Apply styles
        self.setStyleSheet(APP_STYLES['main_window'])
        
        self.init_ui()
        self.center_window()
        self.setup_live_editor() #σβηστο στο τελος
        
    #Σβηστο στο τελος
    def setup_live_editor(self):
        """Setup Ctrl+Shift+I for live editor"""
        shortcut = QShortcut(QKeySequence("Ctrl+Shift+I"), self)
        shortcut.activated.connect(self.open_live_editor)

    def open_live_editor(self):
        """Open the live CSS editor"""
        self.editor = LiveQSSEditor(self)
        self.editor.show()
        print("🔥 Live Editor Opened! Press F5 to apply changes.")
        
    def init_ui(self):
        """Initialize the main user interface"""
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)
        
        # Create header
        self.create_header(main_layout)
        
        # Create main tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet(APP_STYLES['tab_widget'])
        main_layout.addWidget(self.tab_widget)
        
        # Create tabs
        self.create_tabs()
        
        # Create status bar
        self.create_status_bar()
        
        # Create menu bar
        self.create_menu_bar()
        
    def create_header(self, layout):
        """Create application header with logo and title"""
        header_widget = QWidget()
        header_widget.setFixedHeight(80)
        header_widget.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #024d91, stop:1 #005aab);
                border-radius: 8px;
                margin-bottom: 5px;
            }
        """)
        
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 10, 20, 10)
        
        # Company Logo - PERFECT SCALING
        logo_label = QLabel()
        try:
            logo_pixmap = QPixmap('resources/icons/company_logo.png')
            
            if not logo_pixmap.isNull():
                scaled_logo = logo_pixmap.scaled(
                    241, 39, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                logo_label.setPixmap(scaled_logo)
            else:
                raise Exception("Logo not found")
                
            logo_label.setStyleSheet("""
                QLabel {
                    background: transparent;
                    border: none;
                    margin: 10px;
                }
            """)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
        except Exception as e:
            print(f"Logo loading error: {e}")
            logo_label.setText("ASEM")
            logo_label.setStyleSheet("""
                QLabel {
                    background: transparent;
                    color: white;
                    font-size: 18px;
                    font-weight: bold;
                    margin: 10px;
                }
            """)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_layout.addWidget(logo_label)
        header_layout.addStretch()
        
        # Title στα δεξιά - μόνο κύριος τίτλος
        title_right_layout = QVBoxLayout()
        
        # Spacer για να κατέβει ο τίτλος
        title_right_layout.addStretch()
        
        main_title_right = QLabel("Διαχείριση Οχημάτων")
        main_title_right.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
                text-align: right;
                padding: 10px;
            }
        """)
        main_title_right.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        title_right_layout.addWidget(main_title_right)
        title_right_layout.addStretch()
        
        header_layout.addLayout(title_right_layout)
        
        layout.addSpacing(15)
        layout.addWidget(header_widget)
        layout.addSpacing(15)
        
    def create_tabs(self):
        """Create all application tabs with dynamic black/white icons"""
        
        # Tab names for reference
        self.tab_names = ['vehicle', 'service', 'reminder', 'reports']
        
        # Vehicle List Tab
        self.vehicle_list_widget = VehicleListWidget(self.db_manager, self.resource_manager)
        vehicle_icon = self.resource_manager.get_tab_icon('vehicle', False)  # Black icon
        self.tab_widget.addTab(
            self.vehicle_list_widget, 
            vehicle_icon,
            "  Λίστα Οχημάτων  "
        )
        
        # Service Records Tab
        self.service_widget = QLabel("Service Records - Coming Soon")
        self.service_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.service_widget.setStyleSheet("font-size: 16px; color: #7f8c8d; padding: 50px;")
        service_icon = self.resource_manager.get_tab_icon('service', False)  # Black icon
        self.tab_widget.addTab(
            self.service_widget,
            service_icon,
            " Service Οχημάτων"
        )
        
        # Reminders Tab
        self.reminders_widget = QLabel("Reminders - Coming Soon")
        self.reminders_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.reminders_widget.setStyleSheet("font-size: 16px; color: #7f8c8d; padding: 50px;")
        reminder_icon = self.resource_manager.get_tab_icon('reminder', False)  # Black icon
        self.tab_widget.addTab(
            self.reminders_widget,
            reminder_icon,
            "  Υπενθυμίσεις"
        )
        
        # Reports Tab
        self.reports_widget = QLabel("Reports - Coming Soon")
        self.reports_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.reports_widget.setStyleSheet("font-size: 16px; color: #7f8c8d; padding: 50px;")
        reports_icon = self.resource_manager.get_tab_icon('reports', False)  # Black icon
        self.tab_widget.addTab(
            self.reports_widget,
            reports_icon,
            "  Αναφορές"
        )
        
        # Set tab icon size to 28x28 pixels
        self.tab_widget.setIconSize(QSize(28, 28))
        
        # Connect tab change signal to update icons
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        
        # Set initial tab icons (first tab selected)
        self.on_tab_changed(0)
        
        # Connect signals - only for vehicle widget
        self.vehicle_list_widget.vehicle_selected.connect(self.on_vehicle_selected)

    def on_tab_changed(self, index):
        """Update tab icons when tab changes - selected = white, others = black"""
        try:
            for i, name in enumerate(self.tab_names):
                selected = (i == index)
                icon = self.resource_manager.get_tab_icon(name, selected)
                self.tab_widget.setTabIcon(i, icon)
        except Exception as e:
            print(f"Error updating tab icons: {e}")
        
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu('📁 Αρχείο')
        
        # Database operations
        backup_action = QAction('💾 Backup Database', self)
        backup_action.setShortcut('Ctrl+B')
        backup_action.triggered.connect(self.backup_database)
        file_menu.addAction(backup_action)
        
        restore_action = QAction('📥 Restore Database', self)
        restore_action.triggered.connect(self.restore_database)
        file_menu.addAction(restore_action)
        
        file_menu.addSeparator()
        
        # Export
        export_menu = file_menu.addMenu('📤 Export')
        
        export_vehicles_action = QAction('Export Vehicles (CSV)', self)
        export_vehicles_action.triggered.connect(self.export_vehicles)
        export_menu.addAction(export_vehicles_action)
        
        export_services_action = QAction('Export Services (CSV)', self)
        export_services_action.triggered.connect(self.export_services)
        export_menu.addAction(export_services_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('❌ Έξοδος', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Tools Menu
        tools_menu = menubar.addMenu('🔧 Εργαλεία')
        
        refresh_action = QAction('🔄 Ανανέωση Δεδομένων', self)
        refresh_action.setShortcut('F5')
        refresh_action.triggered.connect(self.refresh_all_data)
        tools_menu.addAction(refresh_action)
        
        tools_menu.addSeparator()
        
        settings_action = QAction('⚙️ Ρυθμίσεις', self)
        settings_action.triggered.connect(self.show_settings)
        tools_menu.addAction(settings_action)
        
        # Help Menu
        help_menu = menubar.addMenu('❓ Βοήθεια')
        
        about_action = QAction('ℹ️ Σχετικά', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
        manual_action = QAction('📖 Εγχειρίδιο', self)
        manual_action.triggered.connect(self.show_manual)
        help_menu.addAction(manual_action)
        
    def create_status_bar(self):
        """Create application status bar"""
        status_bar = self.statusBar()
        
        # Database status
        self.db_status_label = QLabel("🗄️ Database: Connected")
        self.db_status_label.setStyleSheet("color: #27ae60; font-weight: bold; padding: 5px;")
        status_bar.addWidget(self.db_status_label)
        
        status_bar.addWidget(QLabel("|"))
        
        # Vehicle count
        self.vehicle_count_label = QLabel()
        self.update_vehicle_count()
        self.vehicle_count_label.setStyleSheet("padding: 5px;")
        status_bar.addWidget(self.vehicle_count_label)
        
        status_bar.addWidget(QLabel("|"))
        
        # Current user (placeholder)
        user_label = QLabel(f"👤 User: {os.getenv('USERNAME', 'Admin')}")
        user_label.setStyleSheet("padding: 5px;")
        status_bar.addWidget(user_label)
        
        # Spacer
        status_bar.addPermanentWidget(QLabel(""))
        
        # Version info
        version_label = QLabel(f"v{Config.APP_VERSION}")
        version_label.setStyleSheet("color: #7f8c8d; padding: 5px;")
        status_bar.addPermanentWidget(version_label)
        
        status_bar.showMessage("Έτοιμο", 3000)
        
    def center_window(self):
        """Center the window on screen"""
        screen = QApplication.primaryScreen()
        if screen:
            screen_geometry = screen.geometry()
            window_geometry = self.frameGeometry()
            center_point = screen_geometry.center()
            window_geometry.moveCenter(center_point)
            self.move(window_geometry.topLeft())
        
    def on_vehicle_selected(self, vehicle_id):
        """Handle vehicle selection from vehicle list"""
        # Future service/reminder widgets will be connected here
        pass
        
    def refresh_reminders(self):
        """Refresh reminders after service addition"""
        # Future implementation
        pass
        
    def refresh_all_data(self):
        """Refresh all data in all widgets"""
        self.vehicle_list_widget.load_vehicles()
        self.update_vehicle_count()
        self.statusBar().showMessage("Δεδομένα ανανεώθηκαν", 2000)
        
    def update_vehicle_count(self):
        """Update vehicle count in status bar"""
        count = self.db_manager.get_vehicle_count()
        self.vehicle_count_label.setText(f"🚗 Οχήματα: {count}")
        
    def backup_database(self):
        """Create database backup"""
        Config.create_directories()
        
        default_name = f"fleet_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Backup Database", 
            str(Config.BACKUPS_DIR / default_name),
            "Database Files (*.db);;All Files (*)"
        )
        
        if file_path:
            try:
                if self.db_manager.backup_database(file_path):
                    QMessageBox.information(self, "Επιτυχία", "Backup δημιουργήθηκε επιτυχώς!")
                    self.statusBar().showMessage(f"Backup saved: {file_path}", 5000)
                else:
                    QMessageBox.critical(self, "Σφάλμα", "Αποτυχία δημιουργίας backup!")
            except Exception as e:
                QMessageBox.critical(self, "Σφάλμα", f"Σφάλμα backup: {str(e)}")
                
    def restore_database(self):
        """Restore database from backup"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Restore Database", 
            str(Config.BACKUPS_DIR),
            "Database Files (*.db);;All Files (*)"
        )
        
        if file_path:
            reply = QMessageBox.question(
                self, "⚠️ Επιβεβαίωση", 
                "Είστε βέβαιοι; Θα χαθούν τα τρέχοντα δεδομένα!\n\n"
                "Προτείνεται να κάνετε backup πρώτα.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                try:
                    if self.db_manager.restore_database(file_path):
                        QMessageBox.information(self, "Επιτυχία", "Database επαναφέρθηκε επιτυχώς!")
                        self.refresh_all_data()
                    else:
                        QMessageBox.critical(self, "Σφάλμα", "Αποτυχία restore!")
                except Exception as e:
                    QMessageBox.critical(self, "Σφάλμα", f"Σφάλμα restore: {str(e)}")
                    
    def export_vehicles(self):
        """Export vehicles to CSV"""
        Config.create_directories()
        
        default_name = f"vehicles_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Vehicles", 
            str(Config.REPORTS_DIR / default_name),
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            try:
                vehicles = self.db_manager.get_all_vehicles()
                import csv
                
                with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ['license_plate', 'brand', 'model', 'year', 'vehicle_type', 'current_mileage', 'kteo_next_date', 'insurance_next_date']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    
                    writer.writeheader()
                    for vehicle in vehicles:
                        writer.writerow({field: vehicle[field] for field in fieldnames})
                
                QMessageBox.information(self, "Επιτυχία", f"Vehicles exported to {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "Σφάλμα", f"Export error: {str(e)}")
                
    def export_services(self):
        """Export services to CSV"""
        Config.create_directories()
        
        default_name = f"services_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Services", 
            str(Config.REPORTS_DIR / default_name),
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_path:
            try:
                services = self.db_manager.get_all_services()
                import csv
                
                with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ['license_plate', 'brand', 'model', 'service_type', 'service_date', 'mileage', 'garage', 'cost']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    
                    writer.writeheader()
                    for service in services:
                        writer.writerow({field: service[field] for field in fieldnames})
                
                QMessageBox.information(self, "Επιτυχία", f"Services exported to {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "Σφάλμα", f"Export error: {str(e)}")
        
    def show_settings(self):
        """Show settings dialog"""
        QMessageBox.information(
            self, "⚙️ Ρυθμίσεις", 
            "Settings panel - Coming in next version!\n\n"
            "Planned features:\n"
            "• UI theme selection\n"
            "• Default service intervals\n" 
            "• Notification preferences\n"
            "• Database settings"
        )
        
    def show_manual(self):
        """Show user manual"""
        QMessageBox.information(
            self, "📖 Εγχειρίδιο Χρήσης",
            """<h3>Vehicle Fleet Management System</h3>
            
            <h4>🚗 Διαχείριση Οχημάτων:</h4>
            • Προσθήκη νέων οχημάτων<br>
            • Επεξεργασία στοιχείων<br>
            • Παρακολούθηση ΚΤΕΟ/Ασφάλειας<br>
            
            <h4>🔧 Service Records:</h4>
            • Καταγραφή συντηρήσεων<br>
            • Αυτόματες υπενθυμίσεις<br>
            • Ιστορικό εργασιών<br>
            
            <h4>📊 Αναφορές:</h4>
            • Export δεδομένων<br>
            • Backup/Restore<br>
            • Στατιστικά<br>
            
            <p><b>Tip:</b> Χρησιμοποιείτε τα shortcuts (Ctrl+B, F5, κτλ) για γρηγορότερη πρόσβαση!</p>
            """
        )
        
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self, "Σχετικά",
            f"""<h2>🚗 {Config.APP_NAME} v{Config.APP_VERSION}</h2>
            
            <p><b>Professional Vehicle Fleet Management System</b></p>
            
            <p>Comprehensive solution for managing vehicle fleets, service records, 
            and maintenance schedules with automated reminders and reporting capabilities.</p>
            
            <h3>🎯 Key Features:</h3>
            <ul>
            <li>✅ Vehicle database management</li>
            <li>✅ Service records tracking</li>  
            <li>✅ Automated reminders (ΚΤΕΟ, Insurance, etc.)</li>
            <li>✅ Professional reporting & exports</li>
            <li>✅ Database backup/restore</li>
            <li>✅ Modern, user-friendly interface</li>
            </ul>
            
            <h3>🛠️ Technical Stack:</h3>
            <p>• Python 3.11+ & PyQt6<br>
            • SQLite Database<br>
            • Modern Material Design UI</p>
            
            <p><b>© 2025 {Config.APP_COMPANY}</b><br>
            Developed with ❤️ using AI assistance</p>
            
            <p><i>Built for reliability, designed for professionals.</i></p>
            """
        )
        
    def closeEvent(self, event):
        """Handle application close event"""
        reply = QMessageBox.question(
            self, "Έξοδος", 
            "Είστε βέβαιοι ότι θέλετε να κλείσετε την εφαρμογή;",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Clean shutdown
            if self.db_manager:
                self.db_manager.close()
            
            self.statusBar().showMessage("Κλείσιμο εφαρμογής...", 1000)
            event.accept()
        else:
            event.ignore()

def main():
    """Main application entry point"""
    
    # Create application
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName(Config.APP_NAME)
    app.setApplicationVersion(Config.APP_VERSION)
    app.setOrganizationName(Config.APP_COMPANY)
    
    # Create and show main window
    try:
        window = VehicleFleetManager()
        window.show()
        
        # Run application
        sys.exit(app.exec())
        
    except Exception as e:
        QMessageBox.critical(None, "Critical Error", f"Application failed to start: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()
