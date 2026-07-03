from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Flight(Base):
    __tablename__ = "flights"

    id = Column(Integer, primary_key=True, index=True)
    flight_number = Column(String, unique=True, index=True, nullable=False)
    origin_city = Column(String, index=True, nullable=False)
    destination_city = Column(String, index=True, nullable=False)
    departure_date = Column(Date, index=True, nullable=False)  # Stored as Date, filterable
    departure_time = Column(String, nullable=False)             # Format: "HH:MM"
    arrival_time = Column(String, nullable=False)               # Format: "HH:MM"
    total_seats = Column(Integer, nullable=False)
    available_seats = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    status = Column(String, default="Available", nullable=False) # "Available", "Cancelled", "Delayed"
    assigned_pilot_id = Column(Integer, ForeignKey("pilots.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    bookings = relationship("Booking", back_populates="flight", cascade="all, delete-orphan")
    assigned_pilot = relationship("Pilot", back_populates="assigned_flights")
    checklist = relationship("FlightChecklist", uselist=False, back_populates="flight", cascade="all, delete-orphan")
    crew_assignments = relationship("FlightCrewAssignment", back_populates="flight", cascade="all, delete-orphan")
    crew_checklist = relationship("CrewFlightChecklist", uselist=False, back_populates="flight", cascade="all, delete-orphan")
