from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any, Optional

from app.dependencies import get_db, get_current_passenger
from app.models.user import User
from app.services.seat_service import SeatService

router = APIRouter(prefix="/seats", tags=["Smart Seat Recommendation"])

@router.get("/layout", response_model=Any)
def get_seat_layout(
    flight_id: int,
    preference: Optional[str] = None,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieves the seat map grid layout, pricing details, and recommendations for a flight.
    """
    return SeatService.get_seat_layout(db, flight_id, preference)
