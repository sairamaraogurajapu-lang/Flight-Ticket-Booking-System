from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class FlightCrewAssignment(Base):
    __tablename__ = "flight_crew_assignments"

    flight_id = Column(Integer, ForeignKey("flights.id", ondelete="CASCADE"), primary_key=True)
    crew_id = Column(Integer, ForeignKey("crews.id", ondelete="CASCADE"), primary_key=True)
    position = Column(String, default="Cabin Crew", nullable=False) # e.g. Lead Cabin Crew, Senior Cabin Crew, Flight Attendant

    # Relationships
    flight = relationship("Flight", back_populates="crew_assignments")
    crew = relationship("Crew", back_populates="flight_assignments")

class Crew(Base):
    __tablename__ = "crews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    crewName = Column(String, nullable=False)
    employeeId = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=False)
    gender = Column(String, nullable=False)
    experience = Column(Integer, default=0) # years
    languagesKnown = Column(String, nullable=False)
    baseAirport = Column(String, nullable=False)
    emergencyContact = Column(String, nullable=False)
    status = Column(String, default="Available") # Available, Assigned, On Flight, Off Duty
    profilePhoto = Column(String, nullable=True)

    # Relationships
    user = relationship("User", backref="crew_profile")
    flight_assignments = relationship("FlightCrewAssignment", back_populates="crew", cascade="all, delete-orphan")
    emergency_logs = relationship("CrewEmergencyLog", back_populates="crew", cascade="all, delete-orphan")
    notifications = relationship("CrewNotification", back_populates="crew", cascade="all, delete-orphan")

class CrewFlightChecklist(Base):
    __tablename__ = "crew_flight_checklists"

    id = Column(Integer, primary_key=True, index=True)
    flight_id = Column(Integer, ForeignKey("flights.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    cabin_ready = Column(Boolean, default=False)
    safety_checked = Column(Boolean, default=False)
    doors_closed = Column(Boolean, default=False)
    passengers_boarded = Column(Boolean, default=False)
    seatbelts_verified = Column(Boolean, default=False)
    announcement_done = Column(Boolean, default=False)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    flight = relationship("Flight", back_populates="crew_checklist")

class CrewEmergencyLog(Base):
    __tablename__ = "crew_emergency_logs"

    id = Column(Integer, primary_key=True, index=True)
    crew_id = Column(Integer, ForeignKey("crews.id", ondelete="CASCADE"), nullable=False)
    flight_id = Column(Integer, ForeignKey("flights.id", ondelete="CASCADE"), nullable=True)
    
    alert_type = Column(String, nullable=False) # Medical, Fire, Security, Disturbance, Technical, Contact Pilot
    description = Column(String, nullable=False)
    resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    crew = relationship("Crew", back_populates="emergency_logs")
    flight = relationship("Flight")

class CrewNotification(Base):
    __tablename__ = "crew_notifications"

    id = Column(Integer, primary_key=True, index=True)
    crew_id = Column(Integer, ForeignKey("crews.id", ondelete="CASCADE"), nullable=True) # null means global
    
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    type = Column(String, nullable=False) # Assignment, Gate Change, Delay, Weather, Medical, Global
    read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    crew = relationship("Crew", back_populates="notifications")
