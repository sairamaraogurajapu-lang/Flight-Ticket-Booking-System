from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class Pilot(Base):
    __tablename__ = "pilots"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    pilotName = Column(String, nullable=False)
    employeeId = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=False)
    licenseNumber = Column(String, nullable=False)
    experience = Column(Integer, default=0) # in years
    airlineName = Column(String, nullable=False)
    baseAirport = Column(String, nullable=False)
    status = Column(String, default="Available") # Available, Assigned, Flying, Landing, Off Duty
    profilePhoto = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", backref="pilot_profile")
    assigned_flights = relationship("Flight", back_populates="assigned_pilot")
    flight_logs = relationship("FlightLog", back_populates="pilot", cascade="all, delete-orphan")
    emergency_reports = relationship("EmergencyReport", back_populates="pilot", cascade="all, delete-orphan")

class FlightChecklist(Base):
    __tablename__ = "flight_checklists"

    id = Column(Integer, primary_key=True, index=True)
    flight_id = Column(Integer, ForeignKey("flights.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    fuel_checked = Column(Boolean, default=False)
    engine_checked = Column(Boolean, default=False)
    weather_checked = Column(Boolean, default=False)
    navigation_ready = Column(Boolean, default=False)
    cabin_crew_ready = Column(Boolean, default=False)
    passenger_boarding_complete = Column(Boolean, default=False)
    doors_locked = Column(Boolean, default=False)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    flight = relationship("Flight", back_populates="checklist")

class FlightLog(Base):
    __tablename__ = "flight_logs"

    id = Column(Integer, primary_key=True, index=True)
    flight_id = Column(Integer, ForeignKey("flights.id", ondelete="CASCADE"), nullable=False)
    pilot_id = Column(Integer, ForeignKey("pilots.id", ondelete="CASCADE"), nullable=False)
    
    pre_flight_notes = Column(String, nullable=True)
    delay_reason = Column(String, nullable=True)
    landing_notes = Column(String, nullable=True)
    maintenance_notes = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    flight = relationship("Flight", backref="logs")
    pilot = relationship("Pilot", back_populates="flight_logs")

class EmergencyReport(Base):
    __tablename__ = "emergency_reports"

    id = Column(Integer, primary_key=True, index=True)
    flight_id = Column(Integer, ForeignKey("flights.id", ondelete="CASCADE"), nullable=True)
    pilot_id = Column(Integer, ForeignKey("pilots.id", ondelete="CASCADE"), nullable=False)
    
    report_type = Column(String, nullable=False) # Medical Emergency, Engine Issue, Bird Strike, Bad Weather, Security Issue, Technical Issue
    description = Column(String, nullable=False)
    resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    flight = relationship("Flight", backref="emergencies")
    pilot = relationship("Pilot", back_populates="emergency_reports")

class PilotNotification(Base):
    __tablename__ = "pilot_notifications"

    id = Column(Integer, primary_key=True, index=True)
    pilot_id = Column(Integer, ForeignKey("pilots.id", ondelete="CASCADE"), nullable=True) # null means global/all pilots
    
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    type = Column(String, nullable=False) # Flight Assignment, Weather Alert, Emergency Alert, Maintenance Reminder, Admin Message
    read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
