"""
Configuration file for VehicleFleetManager
Application settings and constants
"""

import os
from pathlib import Path

class Config:
    """Application configuration class"""
    
    # Application Info
    APP_NAME = "Vehicle Fleet Manager"
    APP_VERSION = "1.0.0"
    APP_COMPANY = "ASEM M IKE"
    
    # Database Settings
    DATABASE_NAME = "fleet.db"
    DATABASE_DIR = Path("database")
    
    # Export Settings
    EXPORTS_DIR = Path("exports")
    BACKUPS_DIR = EXPORTS_DIR / "backups"
    REPORTS_DIR = EXPORTS_DIR / "reports"
    
    # Resources
    RESOURCES_DIR = Path("resources")
    ICONS_DIR = RESOURCES_DIR / "icons"
    STYLES_DIR = RESOURCES_DIR / "styles"
    
    # Default Vehicle Types
    VEHICLE_TYPES = [
        "Επιβατικό",
        "Φορτηγό", 
        "Μοτοσικλέτα",
        "Λεωφορείο",
        "Φορτηγάκι",
        "SUV",
        "Van"
    ]
    
    # Default Service Types with intervals
    DEFAULT_SERVICE_TYPES = [
        {
            'name': 'Αλλαγή Λαδιών',
            'category': 'ΜΗΧΑΝΗ',
            'months': 6,
            'kilometers': 10000,
            'description': 'Αλλαγή λαδιού κινητήρα και φίλτρου'
        },
        {
            'name': 'Μεγάλο Service',
            'category': 'ΓΕΝΙΚΟ', 
            'months': 12,
            'kilometers': 20000,
            'description': 'Πλήρης έλεγχος και συντήρηση οχήματος'
        },
        {
            'name': 'ΚΤΕΟ',
            'category': 'ΝΟΜΙΚΟ',
            'months': 12,
            'kilometers': None,
            'description': 'Τεχνικός έλεγχος οχήματος'
        },
        {
            'name': 'ΚΕΚ',
            'category': 'ΝΟΜΙΚΟ',
            'months': 24, 
            'kilometers': None,
            'description': 'Κάρτα ελέγχου κίνησης'
        },
        {
            'name': 'Ασφάλεια',
            'category': 'ΝΟΜΙΚΟ',
            'months': 12,
            'kilometers': None, 
            'description': 'Ανανέωση ασφάλισης'
        },
        {
            'name': 'Φρένα',
            'category': 'ΑΣΦΑΛΕΙΑ',
            'months': 18,
            'kilometers': 30000,
            'description': 'Έλεγχος και συντήρηση φρένων'  
        },
        {
            'name': 'Λάστιχα',
            'category': 'ΑΣΦΑΛΕΙΑ',
            'months': 36,
            'kilometers': 60000,
            'description': 'Αλλαγή ελαστικών'
        },
        {
            'name': 'Μπαταρία',
            'category': 'ΗΛΕΚΤΡΙΚΑ',
            'months': 48,
            'kilometers': None,
            'description': 'Αλλαγή μπαταρίας'
        }
    ]
    
    # UI Settings
    WINDOW_MIN_WIDTH = 1200
    WINDOW_MIN_HEIGHT = 800
    
    # Date Formats
    DATE_FORMAT = "dd/MM/yyyy"
    DATETIME_FORMAT = "dd/MM/yyyy hh:mm"
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist"""
        directories = [
            cls.DATABASE_DIR,
            cls.EXPORTS_DIR,
            cls.BACKUPS_DIR,
            cls.REPORTS_DIR,
            cls.RESOURCES_DIR,
            cls.ICONS_DIR,
            cls.STYLES_DIR
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_database_path(cls):
        """Get full database path"""
        cls.create_directories()
        return cls.DATABASE_DIR / cls.DATABASE_NAME
