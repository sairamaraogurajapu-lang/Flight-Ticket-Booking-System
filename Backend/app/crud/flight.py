from datetime import date
from typing import Optional
from sqlalchemy.orm import Session
from app.models.flight import Flight
from app.schemas.flight import FlightCreate, FlightUpdate

def get_flight(db: Session, flight_id: int) -> Flight:
    """
    Retrieve a single flight by its ID.
    """
    return db.query(Flight).filter(Flight.id == flight_id).first()

def get_flight_by_number(db: Session, flight_number: str) -> Flight:
    """
    Retrieve a flight by its unique flight number.
    """
    return db.query(Flight).filter(Flight.flight_number == flight_number).first()

def get_flights(
    db: Session,
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    departure_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100
) -> list[Flight]:
    """
    Retrieve flights with optional filtering by origin city, destination city, and departure date.
    """
    query = db.query(Flight)
    
    if origin:
        query = query.filter(Flight.origin_city.ilike(f"%{origin}%"))
    if destination:
        query = query.filter(Flight.destination_city.ilike(f"%{destination}%"))
    if departure_date:
        query = query.filter(Flight.departure_date == departure_date)
        
    return query.offset(skip).limit(limit).all()

def create_flight(db: Session, flight: FlightCreate) -> Flight:
    """
    Create a new flight in the database. Initially, available_seats equals total_seats.
    """
    db_flight = Flight(
        flight_number=flight.flight_number,
        origin_city=flight.origin_city,
        destination_city=flight.destination_city,
        departure_date=flight.departure_date,
        departure_time=flight.departure_time,
        arrival_time=flight.arrival_time,
        total_seats=flight.total_seats,
        available_seats=flight.total_seats,  # all seats available at launch
        price=flight.price,
        status=flight.status or "Available"
    )
    db.add(db_flight)
    db.commit()
    db.refresh(db_flight)
    return db_flight

def update_flight(db: Session, flight_id: int, flight_update: FlightUpdate) -> Flight:
    """
    Update flight details. Adjust available seats if total_seats is changed.
    """
    db_flight = get_flight(db, flight_id)
    if not db_flight:
        return None
    
    update_data = flight_update.model_dump(exclude_unset=True)
    
    # If updating total seats, adjust available seats by the capacity difference
    if "total_seats" in update_data:
        diff = update_data["total_seats"] - db_flight.total_seats
        db_flight.available_seats = max(0, db_flight.available_seats + diff)
        
    for key, value in update_data.items():
        setattr(db_flight, key, value)
        
    db.commit()
    db.refresh(db_flight)
    return db_flight

def delete_flight(db: Session, flight_id: int) -> bool:
    """
    Delete a flight.
    """
    db_flight = get_flight(db, flight_id)
    if db_flight:
        db.delete(db_flight)
        db.commit()
        return True
    return False
