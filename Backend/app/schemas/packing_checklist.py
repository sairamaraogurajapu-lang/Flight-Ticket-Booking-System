from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

class PackingItemSchema(BaseModel):
    id: int = Field(..., description="Unique ID within the checklist")
    name: str = Field(..., description="Name of the item")
    category: str = Field(..., description="Category: Documents, Clothes, Electronics, Health & Medicines, Travel Essentials, Destination-Specific Items")
    packed: bool = Field(False, description="Packed status")
    custom: bool = Field(False, description="Whether added by user")
    source: str = Field("standard", description="Source: standard, weather, purpose, destination")

class PackingChecklistCreate(BaseModel):
    booking_id: int = Field(..., description="ID of the booking")
    trip_duration: int = Field(..., ge=1, le=90, description="Trip duration in days")
    travel_purpose: str = Field(..., description="Travel purpose: Business, Vacation, Family Visit, Adventure, Honeymoon, etc.")

class PackingChecklistUpdate(BaseModel):
    items: List[PackingItemSchema] = Field(..., description="Full updated items list")

class PackingChecklistResponse(BaseModel):
    id: int
    booking_id: int
    user_id: int
    destination_city: str
    travel_date: str
    trip_duration: int
    travel_purpose: str
    weather_condition: str
    weather_temp: Optional[str] = None
    items: List[PackingItemSchema]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
