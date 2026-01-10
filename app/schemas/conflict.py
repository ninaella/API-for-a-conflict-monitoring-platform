from pydantic import BaseModel
from typing import Optional, List

class ConflictDataResponse(BaseModel):
    id: int
    country: str
    admin1: str
    population: Optional[int]
    events: int
    score: int
    
    class Config:
        from_attributes = True

class CountryDetail(BaseModel):
    admin1: str
    score: int
    population: Optional[int]

class RiskScoreResponse(BaseModel):
    country: str
    average_risk_score: float

class FeedbackCreate(BaseModel):
    feedback_text: str
    
    class Config:
        # Validation
        str_min_length = 10
        str_max_length = 500