from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.dependencies import get_db
from app.services.ai_service import AIService
from typing import Any

router = APIRouter(prefix="/ai", tags=["AI Smart Trip Planner"])

class TripPlannerRequest(BaseModel):
    query: str

@router.post("/trip-planner")
def ai_trip_planner(
    payload: TripPlannerRequest,
    db: Session = Depends(get_db)
) -> Any:
    """
    NLP search and ranking endpoint that takes a natural language trip query
    and returns ranked recommended flights with match scores and explanations.
    """
    if not payload.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Trip description query cannot be empty."
        )
    try:
        recommendations = AIService.get_recommendations(payload.query, db)
        return recommendations
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while planning your trip: {str(e)}"
        )
