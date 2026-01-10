from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

db = SessionLocal()

try:
    # Check if admin already exists
    existing_admin = db.query(User).filter(User.username == "admin").first()
    
    if existing_admin:
        print("⚠️  Admin user already exists!")
        print("   Username: admin")
        print("   To reset, delete the user from the database first.")
    else:
        # Create admin user
        admin = User(
            username="admin",
            email="admin@example.com",
            hashed_password=get_password_hash("admin123"),
            is_admin=True
        )
        
        db.add(admin)
        db.commit()
        
        print("✓ Admin user created successfully!")
        print("   Username: admin")
        print("   Password: admin123")
        print("   Admin: True")
        print("\n⚠️  Change these credentials in production!")
        
except Exception as e:
    print(f"✗ Error creating admin user: {e}")
    db.rollback()
finally:
    db.close()