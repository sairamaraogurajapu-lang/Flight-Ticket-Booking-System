from datetime import date
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.crud import flight as flight_crud
from app.schemas.flight import FlightCreate, FlightUpdate
from app.models.flight import Flight
from app.services.pricing_service import PricingService
from app.services.weather_service import WeatherService

def populate_extra_attributes(flight: Flight) -> Flight:
    """
    Appends dynamic pricing and weather forecast alert properties to the Flight database model.
    This enables seamless serialization by Pydantic's FlightResponse schema.
    """
    if flight:
        # 1. Dynamic Pricing Calculation
        pricing_info = PricingService.calculate_price(flight)
        flight.base_price = pricing_info["base_price"]
        flight.current_price = pricing_info["current_price"]
        flight.demand_level = pricing_info["demand_level"]
        flight.modifiers = pricing_info["modifiers"]
        # Override price field to match the latest calculated ticket pricing for display
        flight.price = pricing_info["current_price"]

        # 2. Weather Forecast Calculation
        weather_info = WeatherService.get_flight_weather_alert(
            origin=flight.origin_city,
            destination=flight.destination_city,
            travel_date=flight.departure_date
        )
        flight.origin_weather = weather_info["origin_weather"]
        flight.destination_weather = weather_info["destination_weather"]
        flight.weather_delay_risk = weather_info["weather_delay_risk"]
        flight.weather_recommendation = weather_info["weather_recommendation"]

    return flight

def populate_extra_attributes_list(flights: list[Flight]) -> list[Flight]:
    """
    Appends pricing and weather properties to a list of flights.
    """
    for f in flights:
        populate_extra_attributes(f)
    return flights

def create_new_flight(db: Session, flight_data: FlightCreate) -> Flight:
    """
    Create a new flight. Validates that the flight number is unique.
    """
    db_flight = flight_crud.get_flight_by_number(db, flight_data.flight_number)
    if db_flight:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Flight with number {flight_data.flight_number} already exists."
        )
    new_flight = flight_crud.create_flight(db, flight_data)
    return populate_extra_attributes(new_flight)

def update_existing_flight(db: Session, flight_id: int, flight_data: FlightUpdate) -> Flight:
    """
    Update flight details. Validates that updated flight number is unique.
    """
    db_flight = flight_crud.get_flight(db, flight_id)
    if not db_flight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Flight with ID {flight_id} not found."
        )
    
    # Validate uniqueness of new flight number if changed
    if flight_data.flight_number and flight_data.flight_number != db_flight.flight_number:
        clashing_flight = flight_crud.get_flight_by_number(db, flight_data.flight_number)
        if clashing_flight:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Flight with number {flight_data.flight_number} already exists."
            )
            
    updated_flight = flight_crud.update_flight(db, flight_id, flight_data)
    return populate_extra_attributes(updated_flight)

def delete_existing_flight(db: Session, flight_id: int) -> bool:
    """
    Delete a flight from the system.
    """
    db_flight = flight_crud.get_flight(db, flight_id)
    if not db_flight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Flight with ID {flight_id} not found."
        )
    return flight_crud.delete_flight(db, flight_id)

def get_flight_details(db: Session, flight_id: int) -> Flight:
    """
    Retrieve flight details by ID. Raises 404 if not found.
    """
    db_flight = flight_crud.get_flight(db, flight_id)
    if not db_flight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Flight with ID {flight_id} not found."
        )
    return populate_extra_attributes(db_flight)

def search_and_filter_flights(
    db: Session,
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    departure_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100
) -> list[Flight]:
    """
    Search and filter flights dynamically.
    """
    flights = flight_crud.get_flights(db, origin, destination, departure_date, skip, limit)
    return populate_extra_attributes_list(flights)

def cancel_flight_by_id(db: Session, flight_id: int) -> Flight:
    """
    Cancel a flight (Admin action). Sets flight status to "Cancelled".
    """
    db_flight = flight_crud.get_flight(db, flight_id)
    if not db_flight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Flight with ID {flight_id} not found."
        )
    flight_update = FlightUpdate(status="Cancelled")
    updated = flight_crud.update_flight(db, flight_id, flight_update)
    return populate_extra_attributes(updated)
