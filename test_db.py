from database import DatabaseManager

print("🗄️ Database Test Starting...")

# Initialize database manager
db = DatabaseManager()

# Test connection and initialization
if db.init_database():
    print("✅ Database initialized successfully!")
    
    # Test adding a vehicle
    test_vehicle = {
        'license_plate': 'XEP-4096',
        'brand': 'PEUGEOT',
        'model': 'Expert Van',
        'year': 2018,
        'vehicle_type': 'Van',
        'current_mileage': 65000,
        'notes': 'Test vehicle για development'
    }
    
    vehicle_id = db.add_vehicle(test_vehicle)
    if vehicle_id:
        print(f"✅ Test vehicle added with ID: {vehicle_id}")
        
        # Get all vehicles
        vehicles = db.get_all_vehicles()
        print(f"✅ Total vehicles: {len(vehicles)}")
        
        # Get service types
        service_types = db.get_service_types()
        print(f"✅ Service types loaded: {len(service_types)}")
        
        for st in service_types[:3]:  # Show first 3
            print(f"   - {st['name']} ({st['category']})")
    
    db.close()
    print("🎉 Database test completed!")
else:
    print("❌ Database initialization failed!")
