from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict

from app.core.database import get_db
from app.core.security import get_current_user, get_admin_user
from app.models.conflict_data import ConflictData
from app.models.feedback import UserFeedback
from app.models.user import User
from app.schemas.conflict import ConflictDataResponse, RiskScoreResponse

router = APIRouter(prefix="/conflictdata", tags=["conflict-data"])


@router.get("/", response_model=Dict)
def get_conflict_data(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """
    Get conflict data with pagination.
    Returns 20 countries per page by default.
    """
    offset = (page - 1) * page_size
    
    # Get unique countries for this page
    countries_subquery = (
        db.query(ConflictData.country)
        .distinct()
        .offset(offset)
        .limit(page_size)
        .subquery()
    )
    
    # Get all data for these countries (efficient - no N+1)
    data = (
        db.query(ConflictData)
        .filter(ConflictData.country.in_(countries_subquery))
        .all()
    )
    
    # Get total count of unique countries
    total_countries = db.query(func.count(func.distinct(ConflictData.country))).scalar()
    
    return {
        "page": page,
        "page_size": page_size,
        "total_countries": total_countries,
        "total_pages": (total_countries + page_size - 1) // page_size,
        "data": [ConflictDataResponse.from_orm(item) for item in data]
    }


@router.get("/{countries}")
def get_country_details(countries: str, db: Session = Depends(get_db)):
    """
    Get details for one or more countries.
    Supports multiple countries separated by comma: /conflictdata/Kenya,Uganda
    """
    # Parse countries (support comma-separated)
    country_list = [c.strip() for c in countries.split(',')]
    
    # Fetch data
    results = (
        db.query(ConflictData)
        .filter(ConflictData.country.in_(country_list))
        .all()
    )
    
    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No data found for countries: {', '.join(country_list)}"
        )
    
    # Group by country
    grouped = {}
    for item in results:
        if item.country not in grouped:
            grouped[item.country] = []
        grouped[item.country].append({
            "admin1": item.admin1,
            "score": item.score,
            "population": item.population,
            "events": item.events
        })
    
    return grouped

@router.get("/{country}/riskscore", response_model=RiskScoreResponse)
def get_risk_score(country: str, db: Session = Depends(get_db)):
    """
    Get average risk score for a country.
    Uses background calculation (simulated with direct query for simplicity).
    """
    # Calculate average score
    avg_score = (
        db.query(func.avg(ConflictData.score))
        .filter(ConflictData.country == country)
        .scalar()
    )
    
    if avg_score is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Country '{country}' not found"
        )
    
    return {
        "country": country,
        "average_risk_score": round(float(avg_score), 2)
    }


@router.post("/{admin1}/userfeedback", status_code=status.HTTP_201_CREATED)
def submit_feedback(
    admin1: str,
    feedback_text: str = Query(..., min_length=10, max_length=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submit feedback for an admin1 region.
    Requires authentication.
    """
    # Verify admin1 exists
    exists = db.query(ConflictData).filter(ConflictData.admin1 == admin1).first()
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Admin1 region '{admin1}' not found"
        )
    
    # Create feedback
    feedback = UserFeedback(
        admin1=admin1,
        user_id=current_user.id,
        feedback_text=feedback_text
    )
    
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    
    return {
        "message": "Feedback submitted successfully",
        "feedback_id": feedback.id,
        "admin1": admin1
    }


@router.delete("/", status_code=status.HTTP_200_OK)
def delete_entry(
    country: str = Query(..., description="Country name"),
    admin1: str = Query(..., description="Admin1 region name"),
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Delete a conflict data entry.
    Admin only.
    """
    # Find entry
    entry = (
        db.query(ConflictData)
        .filter(
            ConflictData.country == country,
            ConflictData.admin1 == admin1
        )
        .first()
    )
    
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Entry not found for country='{country}', admin1='{admin1}'"
        )
    
    # Delete
    db.delete(entry)
    db.commit()
    
    return {
        "message": "Entry deleted successfully",
        "country": country,
        "admin1": admin1
    }