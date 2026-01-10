from app.core.database import SessionLocal
from app.models.user import User

db = SessionLocal()

try:
    # Find the admin user
    admin = db.query(User).filter(User.username == "admin").first()
    
    if admin:
        # Update to admin
        admin.is_admin = True
        db.commit()
        
        print("✓ Admin user updated successfully!")
        print(f"   Username: {admin.username}")
        print(f"   Email: {admin.email}")
        print(f"   Is Admin: {admin.is_admin}")
    else:
        print("✗ Admin user not found!")
        print("   Run: python create_admin.py")
        
except Exception as e:
    print(f"✗ Error: {e}")
    db.rollback()
finally:
    db.close()