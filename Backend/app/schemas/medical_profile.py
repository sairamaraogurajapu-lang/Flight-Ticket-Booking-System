from pydantic import BaseModel, Field
from typing import Optional

class MedicalProfileBase(BaseModel):
    contact_name: Optional[str] = Field(None, max_length=100, description="Emergency contact full name")
    relationship: Optional[str] = Field(None, max_length=50, description="Relationship with passenger")
    mobile_number: Optional[str] = Field(None, max_length=20, description="Mobile number")
    alternate_phone: Optional[str] = Field(None, max_length=20, description="Alternate contact phone")
    blood_group: Optional[str] = Field(None, max_length=10, description="Blood group")
    allergies: Optional[str] = Field(None, max_length=500, description="List of food/drug allergies")
    medical_conditions: Optional[str] = Field(None, max_length=500, description="Existing chronic conditions")
    current_medications: Optional[str] = Field(None, max_length=500, description="Current daily medications")
    mobility_assistance: bool = False
    wheelchair_assistance: bool = False
    vision_assistance: bool = False
    hearing_assistance: bool = False
    oxygen_assistance: bool = False
    pregnant_passenger: bool = False
    senior_assistance: bool = False
    doctor_name: Optional[str] = Field(None, max_length=100, description="Personal physician name")
    hospital: Optional[str] = Field(None, max_length=150, description="Doctor hospital/clinic affiliation")
    doctor_contact: Optional[str] = Field(None, max_length=20, description="Physician contact phone number")

class MedicalProfileCreate(MedicalProfileBase):
    pass

class MedicalProfileResponse(MedicalProfileBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True
