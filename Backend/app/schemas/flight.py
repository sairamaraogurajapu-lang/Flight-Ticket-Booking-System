from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class FlightBase(BaseModel):
    flight_number: str = Field(..., min_length=2, max_length=20, description="Flight number, e.g. AI-101")
    origin_city: str = Field(..., min_length=2, max_length=100, description="Source city")
    destination_city: str = Field(..., min_length=2, max_length=100, description="Destination city")
    departure_date: date = Field(..., description="Departure date (YYYY-MM-DD)")
    departure_time: str = Field(..., description="Departure time in 24-hr format (HH:MM)")
    arrival_time: str = Field(..., description="Arrival time in 24-hr format (HH:MM)")
    total_seats: int = Field(..., gt=0, description="Total seating capacity")
    price: float = Field(..., gt=0.0, description="Ticket price per seat")
    status: Optional[str] = Field("Available", description="Status: Available, Cancelled, Delayed")

class FlightCreate(FlightBase):
    pass

class FlightUpdate(BaseModel):
    flight_number: Optional[str] = Field(None, min_length=2, max_length=20)
    origin_city: Optional[str] = Field(None, min_length=2, max_length=100)
    destination_city: Optional[str] = Field(None, min_length=2, max_length=100)
    departure_date: Optional[date] = None
    departure_time: Optional[str] = None
    arrival_time: Optional[str] = None
    total_seats: Optional[int] = Field(None, gt=0)
    price: Optional[float] = Field(None, gt=0.0)
    status: Optional[str] = None

class FlightCrewAssignmentSimple(BaseModel):
    crew_id: int
    position: str

    model_config = ConfigDict(from_attributes=True)

class FlightResponse(FlightBase):
    id: int
    available_seats: int
    aircraft_type: str = "Airbus A320neo"
    duration: str = "2h 15m"
    baggage_allowance: str = "15 kg Check-in, 7 kg Cabin"
    terminal: str = "Terminal 3"
    gate: str = "Gate A5"
    refund_policy: str = "Refundable (Cancellation charges apply)"
    
    # Dynamic Pricing Info
    base_price: float = 0.0
    current_price: float = 0.0
    demand_level: str = "Low"
    modifiers: list = []

    # Weather Forecast Info
    origin_weather: Optional[dict] = None
    destination_weather: Optional[dict] = None
    weather_delay_risk: Optional[str] = "Low"
    weather_recommendation: Optional[str] = "Weather is suitable for travel."
    assigned_pilot_id: Optional[int] = None
    crew_assignments: list[FlightCrewAssignmentSimple] = []

    model_config = ConfigDict(from_attributes=True)
