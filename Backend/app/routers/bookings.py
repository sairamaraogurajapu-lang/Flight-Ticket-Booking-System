from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.dependencies import get_db, get_current_user, get_current_admin, get_current_passenger
from app.schemas.booking import BookingCreate, BookingResponse, BookingUpdateStatus
from app.models.user import User
from app.services import booking_service
from app.crud import booking as booking_crud

router = APIRouter(prefix="/bookings", tags=["Bookings"])

@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def book_flight(
    booking_in: BookingCreate,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Book a flight. Restricts overbooking, checks seats availability, 
    decrements available seats, and creates a unique booking reference. (Passenger/Admin)
    """
    return booking_service.book_flight_for_user(db, booking_in, current_user.id)

@router.get("/history", response_model=List[BookingResponse])
def get_booking_history(
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get booking history for the logged-in passenger. (Passenger/Admin)
    """
    return booking_crud.get_user_bookings(db, current_user.id)

@router.get("/", response_model=List[BookingResponse])
def read_all_bookings(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve all bookings. (Admin Only)
    """
    return booking_crud.get_bookings(db, skip=skip, limit=limit)

@router.get("/{booking_id}", response_model=BookingResponse)
def read_booking_by_id(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get details of a specific booking. User must be the owner of the booking or an Admin.
    """
    booking = booking_crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found."
        )
        
    if current_user.role != "Admin" and booking.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view this booking."
        )
        
    return booking

@router.get("/{booking_id}/boarding-pass", response_model=BookingResponse)
def read_boarding_pass(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve boarding pass details for a booking. Owner or Admin check is enforced.
    """
    return booking_service.get_boarding_pass(db, booking_id, current_user.id, current_user.role)

@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Cancel an existing booking and release the held seats back to the flight. 
    User must be the owner of the booking or an Admin.
    """
    return booking_service.cancel_booking_for_user(db, booking_id, current_user.id, current_user.role)

@router.put("/{booking_id}/status", response_model=BookingResponse)
def update_booking_status(
    booking_id: int,
    status_update: BookingUpdateStatus,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update booking status directly (e.g. set status to Confirmed/Cancelled). (Admin Only)
    """
    booking = booking_crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found."
        )
    return booking_crud.update_booking_status(db, booking_id, status_update.booking_status)
