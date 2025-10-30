"""
Database Management System
SQLite database operations for Vehicle Fleet Management
"""

import sqlite3
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from config import Config

class DatabaseManager:
    """Handles all database operations for the fleet management system"""
    
    def __init__(self):
        self.db_path = Config.get_database_path()
        self.connection = None
        self.connect()  # AUTO-CONNECT
        
    def connect(self):
        """Connect to the database"""
        try:
            self.connection = sqlite3.connect(str(self.db_path))
            self.connection.row_factory = sqlite3.Row
            return True
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")
            return False

    def get_vehicles_as_dict(self):
        """Get all vehicles as dictionaries - FIXED VERSION FOR WIDGETS"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT * FROM vehicles 
                WHERE status = 'ACTIVE' 
                ORDER BY brand, model, license_plate
            ''')
            rows = cursor.fetchall()
            
            # CONVERT sqlite3.Row TO DICT
            if rows:
                return [dict(row) for row in rows]
            else:
                return []
                
        except sqlite3.Error as e:
            print(f"❌ Get vehicles as dict error: {e}")
            return []
            
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            
    def init_database(self):
        """Initialize database with required tables"""
        if not self.connect():
            return False
            
        try:
            cursor = self.connection.cursor()
            
            # Create vehicles table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    license_plate TEXT UNIQUE NOT NULL,
                    brand TEXT NOT NULL,
                    model TEXT NOT NULL,
                    year INTEGER,
                    vehicle_type TEXT,
                    vin TEXT,
                    purchase_date DATE,
                    kteo_date DATE,
                    kteo_next_date DATE,
                    kek_date DATE,
                    kek_next_date DATE,
                    insurance_date DATE,
                    insurance_next_date DATE,
                    current_mileage INTEGER DEFAULT 0,
                    notes TEXT,
                    status TEXT DEFAULT 'ACTIVE',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create services table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS services (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_id INTEGER NOT NULL,
                    service_type TEXT NOT NULL,
                    service_date DATE NOT NULL,
                    mileage INTEGER,
                    garage TEXT,
                    cost DECIMAL(10,2),
                    next_service_date DATE,
                    next_service_mileage INTEGER,
                    description TEXT,
                    parts_used TEXT,
                    technician TEXT,
                    status TEXT DEFAULT 'COMPLETED',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (vehicle_id) REFERENCES vehicles (id) ON DELETE CASCADE
                )
            ''')
            
            # Create reminders table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_id INTEGER NOT NULL,
                    reminder_type TEXT NOT NULL,
                    due_date DATE NOT NULL,
                    due_mileage INTEGER,
                    priority TEXT DEFAULT 'NORMAL',
                    status TEXT DEFAULT 'PENDING',
                    title TEXT NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    FOREIGN KEY (vehicle_id) REFERENCES vehicles (id) ON DELETE CASCADE
                )
            ''')
            
            # Create service_types table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS service_types (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    category TEXT NOT NULL,
                    default_interval_months INTEGER,
                    default_interval_mileage INTEGER,
                    description TEXT,
                    is_active BOOLEAN DEFAULT TRUE
                )
            ''')
            
            # Insert default service types
            for service_type in Config.DEFAULT_SERVICE_TYPES:
                cursor.execute('''
                    INSERT OR IGNORE INTO service_types 
                    (name, category, default_interval_months, default_interval_mileage, description)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    service_type['name'],
                    service_type['category'],
                    service_type['months'],
                    service_type['kilometers'],
                    service_type['description']
                ))
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_vehicles_plate ON vehicles(license_plate)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_services_vehicle ON services(vehicle_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_services_date ON services(service_date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_reminders_vehicle ON reminders(vehicle_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_reminders_due ON reminders(due_date)')
            
            self.connection.commit()
            return True
            
        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
            if self.connection:
                self.connection.rollback()
            return False
    
    # ================================
    # VEHICLE OPERATIONS - FIXED!
    # ================================
    
    def add_vehicle(self, vehicle_data):
        """Add a new vehicle"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO vehicles 
                (license_plate, brand, model, year, vehicle_type, vin, purchase_date,
                 kteo_date, kteo_next_date, kek_date, kek_next_date, 
                 insurance_date, insurance_next_date, current_mileage, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                vehicle_data.get('license_plate'),
                vehicle_data.get('brand'),
                vehicle_data.get('model'),
                vehicle_data.get('year'),
                vehicle_data.get('vehicle_type'),
                vehicle_data.get('vin_number'),  # Handles vin_number from form
                vehicle_data.get('purchase_date'),
                vehicle_data.get('kteo_date'),
                vehicle_data.get('kteo_next_date'),
                vehicle_data.get('kek_date'),
                vehicle_data.get('kek_next_date'),
                vehicle_data.get('insurance_date'),
                vehicle_data.get('insurance_next_date'),
                vehicle_data.get('current_mileage', 0),
                vehicle_data.get('notes')
            ))
            self.connection.commit()
            print(f"✅ Vehicle added: {vehicle_data.get('license_plate')}")
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"❌ Add vehicle error: {e}")
            self.connection.rollback()
            return None

    def update_vehicle(self, vehicle_data):
        """Update existing vehicle in database - THE MISSING METHOD!"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                UPDATE vehicles SET 
                    brand = ?, 
                    model = ?, 
                    year = ?, 
                    vehicle_type = ?, 
                    vin = ?, 
                    license_plate = ?,
                    kteo_date = ?,
                    kteo_next_date = ?,
                    kek_date = ?,
                    kek_next_date = ?,
                    insurance_date = ?, 
                    insurance_next_date = ?, 
                    current_mileage = ?,
                    notes = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (
                vehicle_data.get('brand'),
                vehicle_data.get('model'), 
                vehicle_data.get('year'),
                vehicle_data.get('vehicle_type'),
                vehicle_data.get('vin_number'),  # Note: vin_number -> vin
                vehicle_data.get('license_plate'),
                vehicle_data.get('kteo_date'),
                vehicle_data.get('kteo_next_date'),
                vehicle_data.get('kek_date'),
                vehicle_data.get('kek_next_date'),
                vehicle_data.get('insurance_date'),
                vehicle_data.get('insurance_next_date'),
                vehicle_data.get('current_mileage', 0),
                vehicle_data.get('notes'),
                vehicle_data.get('id')  # WHERE condition - LAST!
            ))
            
            self.connection.commit()
            print(f"✅ Vehicle updated: ID {vehicle_data.get('id')}")
            return True
            
        except sqlite3.Error as e:
            print(f"❌ Error updating vehicle: {e}")
            self.connection.rollback()
            return False

    def delete_vehicle(self, vehicle_id):
        """Delete vehicle (soft delete by setting status to INACTIVE)"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                UPDATE vehicles SET 
                    status = 'INACTIVE',
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (vehicle_id,))
            
            self.connection.commit()
            print(f"✅ Vehicle deleted: ID {vehicle_id}")
            return True
            
        except sqlite3.Error as e:
            print(f"❌ Error deleting vehicle: {e}")
            self.connection.rollback()
            return False
            
    def get_all_vehicles(self):
        """Get all vehicles"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT * FROM vehicles 
                WHERE status = 'ACTIVE' 
                ORDER BY brand, model, license_plate
            ''')
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Get vehicles error: {e}")
            return []
            
    def get_vehicle(self, vehicle_id):
        """Get specific vehicle"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM vehicles WHERE id = ?', (vehicle_id,))
            return cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Get vehicle error: {e}")
            return None
            
    def get_vehicle_count(self):
        """Get total count of active vehicles"""
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM vehicles WHERE status = 'ACTIVE'")
            result = cursor.fetchone()
            return result[0] if result else 0
        except sqlite3.Error as e:
            print(f"Get vehicle count error: {e}")
            return 0
            
    # SERVICE OPERATIONS
    def add_service(self, service_data):
        """Add a new service record"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO services 
                (vehicle_id, service_type, service_date, mileage, garage, cost,
                 next_service_date, next_service_mileage, description, parts_used, technician)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                service_data.get('vehicle_id'),
                service_data.get('service_type'),
                service_data.get('service_date'),
                service_data.get('mileage'),
                service_data.get('garage'),
                service_data.get('cost'),
                service_data.get('next_service_date'),
                service_data.get('next_service_mileage'),
                service_data.get('description'),
                service_data.get('parts_used'),
                service_data.get('technician')
            ))
            
            # Update vehicle mileage if provided
            if service_data.get('mileage'):
                cursor.execute('''
                    UPDATE vehicles SET current_mileage = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND (current_mileage < ? OR current_mileage IS NULL)
                ''', (service_data.get('mileage'), service_data.get('vehicle_id'), service_data.get('mileage')))
            
            self.connection.commit()
            service_id = cursor.lastrowid
            
            # Create automatic reminder if next service date is specified
            if service_data.get('next_service_date'):
                self.create_service_reminder(service_id, service_data)
                
            return service_id
        except sqlite3.Error as e:
            print(f"Add service error: {e}")
            self.connection.rollback()
            return None
            
    def get_all_services(self):
        """Get all services with vehicle info"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT s.*, v.license_plate, v.brand, v.model
                FROM services s
                JOIN vehicles v ON s.vehicle_id = v.id
                WHERE v.status = 'ACTIVE'
                ORDER BY s.service_date DESC
            ''')
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Get all services error: {e}")
            return []
            
    def get_service_types(self):
        """Get all service types"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('SELECT * FROM service_types WHERE is_active = 1 ORDER BY category, name')
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Get service types error: {e}")
            return []
            
    # REMINDER OPERATIONS
    def create_service_reminder(self, service_id, service_data):
        """Create automatic reminder based on service"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                INSERT INTO reminders 
                (vehicle_id, reminder_type, due_date, due_mileage, title, description, priority)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                service_data.get('vehicle_id'),
                service_data.get('service_type'),
                service_data.get('next_service_date'),
                service_data.get('next_service_mileage'),
                f"Επόμενο {service_data.get('service_type')}",
                f"Επόμενη συντήρηση για {service_data.get('service_type')}",
                'NORMAL'
            ))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            print(f"Create reminder error: {e}")
            self.connection.rollback()
            return False
            
    def get_all_reminders(self):
        """Get all pending reminders"""
        try:
            cursor = self.connection.cursor()
            cursor.execute('''
                SELECT r.*, v.license_plate, v.brand, v.model, v.current_mileage
                FROM reminders r
                JOIN vehicles v ON r.vehicle_id = v.id
                WHERE r.status = 'PENDING' AND v.status = 'ACTIVE'
                ORDER BY r.due_date ASC
            ''')
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Get reminders error: {e}")
            return []
            
    # BACKUP/RESTORE OPERATIONS
    def backup_database(self, backup_path):
        """Create database backup"""
        try:
            shutil.copy2(self.db_path, backup_path)
            return True
        except Exception as e:
            print(f"Backup error: {e}")
            return False
            
    def restore_database(self, backup_path):
        """Restore database from backup"""
        try:
            self.close()
            shutil.copy2(backup_path, self.db_path)
            self.connect()
            return True
        except Exception as e:
            print(f"Restore error: {e}")
            return False
