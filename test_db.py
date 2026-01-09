from app.core.database import SessionLocal
from app.models.conflict_data import ConflictData

db = SessionLocal()

# Count total records
count = db.query(ConflictData).count()
print(f"Total records: {count}")

# Show first 5 records
records = db.query(ConflictData).limit(5).all()
print("\nFirst 5 records:")
for r in records:
    print(f"  {r.country} - {r.admin1}: {r.events} events, score {r.score}")

db.close()