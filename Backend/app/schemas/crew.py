from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, ConfigDict

class CrewBase(BaseModel):
    crewName: str = Field(..., min_length=2, max_length=100)
    employeeId: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    phone: str = Field(..., min_length=3, max_length=20)
    gender: str = Field(..., min_length=2, max_length=20)
    experience: int = Field(0, ge=0)
    languagesKnown: str = Field(..., min_length=2, max_length=200)
    baseAirport: str = Field(..., min_length=2, max_length=100)
    emergencyContact: str = Field(..., min_length=2, max_length=100)
    profilePhoto: Optional[str] = None

class CrewCreate(BaseModel):
    crewName: str
    employeeId: str
    email: EmailStr
    phone: str
    gender: str
    experience: int
    languagesKnown: str
    baseAirport: str
    emergencyContact: str
    password: Optional[str] = Field("crewpassword")
    profilePhoto: Optional[str] = None

class CrewUpdate(BaseModel):
    crewName: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[str] = None
    experience: Optional[int] = None
    languagesKnown: Optional[str] = None
    baseAirport: Optional[str] = None
    emergencyContact: Optional[str] = None
    profilePhoto: Optional[str] = None

class CrewResponse(CrewBase):
    id: int
    user_id: int
    status: str

    model_config = ConfigDict(from_attributes=True)

class FlightCrewAssignmentResponse(BaseModel):
    flight_id: int
    crew_id: int
    position: str
    flight_number: str
    origin_city: str
    destination_city: str
    departure_date: str
    departure_time: str
    arrival_time: str
    aircraft_type: str = "Airbus A320neo"
    gate: str = "Gate A5"
    terminal: str = "Terminal 3"
    captain_name: str = "Captain Vikram Rathore"
    co_pilot_name: str = "First Officer David Miller"

    model_config = ConfigDict(from_attributes=True)

class CrewFlightChecklistResponse(BaseModel):
    id: int
    flight_id: int
    cabin_ready: bool
    safety_checked: bool
    doors_closed: bool
    passengers_boarded: bool
    seatbelts_verified: bool
    announcement_done: bool
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CrewFlightChecklistUpdate(BaseModel):
    cabin_ready: Optional[bool] = None
    safety_checked: Optional[bool] = None
    doors_closed: Optional[bool] = None
    passengers_boarded: Optional[bool] = None
    seatbelts_verified: Optional[bool] = None
    announcement_done: Optional[bool] = None

class CrewEmergencyLogCreate(BaseModel):
    flight_id: Optional[int] = None
    alert_type: str
    description: str

class CrewEmergencyLogResponse(BaseModel):
    id: int
    crew_id: int
    flight_id: Optional[int] = None
    alert_type: str
    description: str
    resolved: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CrewNotificationResponse(BaseModel):
    id: int
    crew_id: Optional[int] = None
    title: str
    message: str
    type: str
    read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
