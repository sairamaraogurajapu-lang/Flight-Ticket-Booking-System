from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.flight import FlightResponse

class BookingPassengerCreate(BaseModel):
    passenger_name: str = Field(..., min_length=2, max_length=100)
    passenger_age: int = Field(..., ge=0, le=120)
    passenger_gender: str
    relationship: str
    document_number: str
    phone: Optional[str] = None
    seat_number: Optional[str] = None
    seat_type: Optional[str] = None
    meal_name: Optional[str] = None
    meal_price: Optional[float] = 0.0
    meal_type: Optional[str] = None
    medical_profile: Optional[dict] = None

class BookingPassengerResponse(BaseModel):
    id: int
    booking_id: int
    passenger_name: str
    passenger_age: int
    passenger_gender: str
    relationship: str
    document_number: str
    phone: Optional[str] = None
    seat_number: Optional[str] = None
    seat_type: Optional[str] = None
    meal_name: Optional[str] = None
    meal_price: Optional[float] = 0.0
    meal_type: Optional[str] = None
    medical_profile: Optional[dict] = None

    model_config = ConfigDict(from_attributes=True)

class BookingCreate(BaseModel):
    flight_id: int = Field(..., description="ID of the flight to book")
    passenger_name: str = Field(..., min_length=2, max_length=100, description="Full name of the passenger")
    passenger_age: int = Field(..., ge=0, le=120, description="Age of the passenger")
    passenger_gender: str = Field(..., description="Gender of the passenger (e.g. Male, Female, Other)")
    passenger_phone: str = Field(..., description="Contact phone number")
    seats_booked: int = Field(1, ge=1, le=10, description="Number of seats to book (limit 1-10 per booking)")
    seat_number: Optional[str] = Field(None, description="Selected seat number")
    seat_type: Optional[str] = Field(None, description="Selected seat type (Window, Aisle, Extra Legroom, Business)")
    meal_name: Optional[str] = Field(None, description="Selected meal option")
    meal_price: Optional[float] = Field(0.0, description="Price of selected meal")
    meal_type: Optional[str] = Field(None, description="Type of selected meal")
    medical_profile: Optional[dict] = Field(None, description="Optional medical emergency info snapshot")
    passengers: Optional[List[BookingPassengerCreate]] = Field(None, description="Optional list of group/family booking passengers")

class BookingUpdateStatus(BaseModel):
    booking_status: str = Field(..., description="Booking status: Confirmed or Cancelled")

class BookingResponse(BaseModel):
    id: int
    booking_reference: str
    user_id: int
    flight_id: int
    passenger_name: str
    passenger_age: int
    passenger_gender: str
    passenger_phone: str
    seats_booked: int
    total_price: float
    base_price: float
    booked_price: float
    booking_status: str
    booked_at: datetime
    seat_number: Optional[str] = None
    seat_type: Optional[str] = None
    user_email: Optional[str] = None
    meal_name: Optional[str] = None
    meal_price: Optional[float] = 0.0
    meal_type: Optional[str] = None
    medical_profile: Optional[dict] = None
    passengers: Optional[List[BookingPassengerResponse]] = None
    
    # Nested flight details if requested
    flight: Optional[FlightResponse] = None

    model_config = ConfigDict(from_attributes=True)




