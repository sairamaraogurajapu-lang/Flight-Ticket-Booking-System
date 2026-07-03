from datetime import date
from typing import List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.dependencies import get_db, get_current_admin
from app.schemas.flight import FlightCreate, FlightUpdate, FlightResponse
from app.models.user import User
from app.services import flight_service

router = APIRouter(prefix="/flights", tags=["Flights"])

@router.get("", response_model=List[FlightResponse])
def search_flights(
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    departure_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
) -> Any:
    """
    Search and filter flights dynamically. Can filter by:
    - **origin**: Origin city name (case-insensitive substring)
    - **destination**: Destination city name (case-insensitive substring)
    - **departure_date**: Precise departure date (YYYY-MM-DD)
    """
    return flight_service.search_and_filter_flights(
        db, origin=origin, destination=destination, departure_date=departure_date, skip=skip, limit=limit
    )

@router.get("/{flight_id}", response_model=FlightResponse)
def get_flight_by_id(flight_id: int, db: Session = Depends(get_db)) -> Any:
    """
    Get detailed information about a specific flight by ID.
    """
    return flight_service.get_flight_details(db, flight_id)

@router.post("", response_model=FlightResponse, status_code=status.HTTP_201_CREATED)
def create_flight(
    flight_in: FlightCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Add a new flight. (Admin Only)
    """
    return flight_service.create_new_flight(db, flight_in)

@router.put("/{flight_id}", response_model=FlightResponse)
def update_flight(
    flight_id: int,
    flight_in: FlightUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update flight details. (Admin Only)
    """
    return flight_service.update_existing_flight(db, flight_id, flight_in)

@router.post("/{flight_id}/cancel", response_model=FlightResponse)
def cancel_flight(
    flight_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Cancel a flight (marks status as 'Cancelled'). (Admin Only)
    """
    return flight_service.cancel_flight_by_id(db, flight_id)

@router.delete("/{flight_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_flight(
    flight_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> None:
    """
    Delete a flight from the system. (Admin Only)
    """
    flight_service.delete_existing_flight(db, flight_id)
    return None
