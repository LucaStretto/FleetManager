from config import Config
from resources import ResourceManager

print("🚗 VehicleFleetManager Configuration Test")
print(f"App: {Config.APP_NAME} v{Config.APP_VERSION}")
print(f"Database: {Config.get_database_path()}")

# Create directories
Config.create_directories()
print("✅ Directories created!")

# Test resource manager
rm = ResourceManager()
icon = rm.get_icon('vehicle')
print("✅ Resource manager working!")

print("\nReady για τον κύριο κώδικα! 🎉")
