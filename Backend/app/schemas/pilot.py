from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, ConfigDict

class PilotBase(BaseModel):
    pilotName: str = Field(..., min_length=2, max_length=100)
    employeeId: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    phone: str = Field(..., min_length=3, max_length=20)
    licenseNumber: str = Field(..., min_length=2, max_length=50)
    experience: int = Field(0, ge=0)
    airlineName: str = Field(..., min_length=2, max_length=100)
    baseAirport: str = Field(..., min_length=2, max_length=100)
    profilePhoto: Optional[str] = None

class PilotCreate(PilotBase):
    password: Optional[str] = Field("pilotpassword", description="Login password for the pilot account")

class PilotUpdate(BaseModel):
    pilotName: Optional[str] = None
    phone: Optional[str] = None
    licenseNumber: Optional[str] = None
    experience: Optional[int] = None
    airlineName: Optional[str] = None
    baseAirport: Optional[str] = None
    status: Optional[str] = None # Available, Assigned, Flying, Landing, Off Duty
    profilePhoto: Optional[str] = None

class PilotResponse(PilotBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class FlightLogCreate(BaseModel):
    pre_flight_notes: Optional[str] = None
    delay_reason: Optional[str] = None
    landing_notes: Optional[str] = None
    maintenance_notes: Optional[str] = None

class FlightLogResponse(FlightLogCreate):
    id: int
    flight_id: int
    pilot_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class EmergencyReportCreate(BaseModel):
    flight_id: Optional[int] = None
    report_type: str # Medical Emergency, Engine Issue, Bird Strike, Bad Weather, Security Issue, Technical Issue
    description: str

class EmergencyReportResponse(EmergencyReportCreate):
    id: int
    pilot_id: int
    resolved: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class FlightChecklistResponse(BaseModel):
    flight_id: int
    fuel_checked: bool
    engine_checked: bool
    weather_checked: bool
    navigation_ready: bool
    cabin_crew_ready: bool
    passenger_boarding_complete: bool
    doors_locked: bool
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class FlightChecklistUpdate(BaseModel):
    fuel_checked: Optional[bool] = None
    engine_checked: Optional[bool] = None
    weather_checked: Optional[bool] = None
    navigation_ready: Optional[bool] = None
    cabin_crew_ready: Optional[bool] = None
    passenger_boarding_complete: Optional[bool] = None
    doors_locked: Optional[bool] = None

class PilotNotificationResponse(BaseModel):
    id: int
    pilot_id: Optional[int]
    title: str
    message: str
    type: str
    read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
