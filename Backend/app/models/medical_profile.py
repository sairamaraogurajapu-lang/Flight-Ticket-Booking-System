from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship as orm_relationship
from app.database import Base

class MedicalProfile(Base):
    __tablename__ = "medical_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Emergency Contact
    contact_name = Column(String, nullable=True)
    relationship = Column(String, nullable=True)
    mobile_number = Column(String, nullable=True)
    alternate_phone = Column(String, nullable=True)
    
    # Medical Information
    blood_group = Column(String, nullable=True)
    allergies = Column(String, nullable=True)
    medical_conditions = Column(String, nullable=True)
    current_medications = Column(String, nullable=True)
    
    # Assistance Flags
    mobility_assistance = Column(Boolean, default=False)
    wheelchair_assistance = Column(Boolean, default=False)
    vision_assistance = Column(Boolean, default=False)
    hearing_assistance = Column(Boolean, default=False)
    oxygen_assistance = Column(Boolean, default=False)
    pregnant_passenger = Column(Boolean, default=False)
    senior_assistance = Column(Boolean, default=False)
    
    # Doctor Details
    doctor_name = Column(String, nullable=True)
    hospital = Column(String, nullable=True)
    doctor_contact = Column(String, nullable=True)

    # Relationships
    user = orm_relationship("User", back_populates="medical_profile")

