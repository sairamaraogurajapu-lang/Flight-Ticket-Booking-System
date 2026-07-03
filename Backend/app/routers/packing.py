from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_passenger
from app.models.user import User
from app.schemas.packing_checklist import (
    PackingChecklistCreate,
    PackingChecklistUpdate,
    PackingChecklistResponse
)
from app.services.packing_service import PackingService

router = APIRouter(prefix="/packing", tags=["Smart Packing Assistant"])

@router.post("/", response_model=PackingChecklistResponse, status_code=status.HTTP_201_CREATED)
def create_or_get_checklist(
    payload: PackingChecklistCreate,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Generate or retrieve a personalized packing checklist for a passenger booking.
    """
    return PackingService.create_or_get_checklist(
        db=db,
        booking_id=payload.booking_id,
        user_id=current_user.id,
        trip_duration=payload.trip_duration,
        travel_purpose=payload.travel_purpose
    )

@router.get("/booking/{booking_id}", response_model=PackingChecklistResponse)
def get_booking_checklist(
    booking_id: int,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve the packing checklist associated with a booking.
    """
    checklist = PackingService.get_checklist_by_booking(db, booking_id, current_user.id)
    if not checklist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No packing checklist found for this booking."
        )
    return checklist

@router.put("/{checklist_id}/items", response_model=PackingChecklistResponse)
def update_checklist_items(
    checklist_id: int,
    payload: PackingChecklistUpdate,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Save packing checklist item states (mark as packed/unpacked).
    """
    items_dict = [item.model_dump() for item in payload.items]
    return PackingService.update_checklist_items(db, checklist_id, current_user.id, items_dict)

@router.post("/{checklist_id}/reset", response_model=PackingChecklistResponse)
def reset_checklist(
    checklist_id: int,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Reset all packing items in a checklist to unpacked (packed=false).
    """
    return PackingService.reset_checklist(db, checklist_id, current_user.id)

@router.get("/reminders", response_model=List[Any])
def get_departure_reminders(
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve any upcoming departure packing reminder alerts (2 days, 1 day, 6 hours).
    """
    return PackingService.get_departure_reminders(db, current_user.id)
