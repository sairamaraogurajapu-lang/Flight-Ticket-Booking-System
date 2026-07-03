from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship as orm_relationship
from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    booking_reference = Column(String, unique=True, index=True, nullable=False) # e.g. "PNR123"
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    flight_id = Column(Integer, ForeignKey("flights.id", ondelete="CASCADE"), nullable=False)
    passenger_name = Column(String, nullable=False)
    passenger_age = Column(Integer, nullable=False)
    passenger_gender = Column(String, nullable=False)
    passenger_phone = Column(String, nullable=False)
    seats_booked = Column(Integer, default=1, nullable=False)
    total_price = Column(Float, nullable=False)
    base_price = Column(Float, default=0.0, nullable=False) # Flight base price at checkout
    booked_price = Column(Float, default=0.0, nullable=False) # Final seat price at checkout
    booking_status = Column(String, default="Confirmed", nullable=False) # "Confirmed", "Cancelled"
    booked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    seat_number = Column(String, nullable=True)
    seat_type = Column(String, nullable=True)
    meal_name = Column(String, nullable=True)
    meal_price = Column(Float, default=0.0, nullable=True)
    meal_type = Column(String, nullable=True)
    medical_profile = Column(JSON, nullable=True)




    # Relationships
    user = orm_relationship("User", back_populates="bookings")
    flight = orm_relationship("Flight", back_populates="bookings")
    passengers = orm_relationship("BookingPassenger", back_populates="booking", cascade="all, delete-orphan")

    @property
    def user_email(self) -> str:
        return self.user.email if self.user else ""

class BookingPassenger(Base):
    __tablename__ = "booking_passengers"
    __table_args__ = {'extend_existing': True}

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False)
    
    passenger_name = Column(String, nullable=False)
    passenger_age = Column(Integer, nullable=False)
    passenger_gender = Column(String, nullable=False)
    relationship = Column(String, default="Self", nullable=False)
    document_number = Column(String, nullable=False) # Aadhaar/Passport
    phone = Column(String, nullable=True)
    
    seat_number = Column(String, nullable=True)
    seat_type = Column(String, nullable=True)
    meal_name = Column(String, nullable=True)
    meal_price = Column(Float, default=0.0, nullable=True)
    meal_type = Column(String, nullable=True)
    medical_profile = Column(JSON, nullable=True)

    # Relationships
    booking = orm_relationship("Booking", back_populates="passengers")



