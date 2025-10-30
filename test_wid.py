import sys
from PyQt6.QtWidgets import QApplication
from widgets import VehicleFormDialog
from database import DatabaseManager
from resources import ResourceManager

app = QApplication(sys.argv)

# Test form dialog
db = DatabaseManager()
db.init_database()
rm = ResourceManager()

dialog = VehicleFormDialog(db, rm)
dialog.show()

sys.exit(app.exec())
