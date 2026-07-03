from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any

from app.dependencies import get_db, get_current_passenger
from app.models.user import User
from app.services.tracker_service import TrackerService

router = APIRouter(prefix="/tracker", tags=["Live Flight Tracker"])

@router.get("/track", response_model=Any)
@router.get("/track/", response_model=Any)
def track_flight(
    query: str,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:

    """
    Tracks a flight or booking reference, simulating coordinates, status progression, and events.
    """
    if not query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query cannot be empty."
        )
    return TrackerService.get_tracking_info(db, current_user.id, query)
