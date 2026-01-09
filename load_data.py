import pandas as pd
from app.core.database import SessionLocal, engine, Base
from app.models.conflict_data import ConflictData

# Create all tables
Base.metadata.create_all(bind=engine)

print("Loading CSV data...")

# Load CSV
df = pd.read_csv('sample_data.csv')

# Clean data - handle empty strings for population
df['population'] = df['population'].replace('', None)
df['population'] = pd.to_numeric(df['population'], errors='coerce')

db = SessionLocal()

try:
    # Add data to database
    for idx, row in df.iterrows():
        conflict = ConflictData(
            country=row['country'],
            admin1=row['admin1'],
            population=int(row['population']) if pd.notna(row['population']) else None,
            events=int(row['events']),
            score=int(row['score'])
        )
        db.add(conflict)
        
        # Commit in batches for performance
        if (idx + 1) % 1000 == 0:
            db.commit()
            print(f"Loaded {idx + 1} rows...")
    
    # Final commit
    db.commit()
    print(f"✓ Successfully loaded {len(df)} rows!")
    
except Exception as e:
    print(f"Error: {e}")
    db.rollback()
finally:
    db.close()