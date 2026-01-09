from sqlalchemy import Column, Integer, String, Float, Index
from app.core.database import Base

class ConflictData(Base):
    __tablename__ = "conflict_data"
    
    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, index=True, nullable=False)
    admin1 = Column(String, index=True, nullable=False)
    population = Column(Integer, nullable=True)
    events = Column(Integer, nullable=False)
    score = Column(Integer, nullable=False)
    
    # Composite index for efficient queries
    __table_args__ = (
        Index('idx_country_admin1', 'country', 'admin1'),
    )