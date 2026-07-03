from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class PackingChecklist(Base):
    __tablename__ = "packing_checklists"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False, unique=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    destination_city = Column(String, nullable=False)
    travel_date = Column(String, nullable=False)
    trip_duration = Column(Integer, nullable=False)
    travel_purpose = Column(String, nullable=False)
    weather_condition = Column(String, nullable=False)
    weather_temp = Column(String, nullable=True)
    
    # Store list of items as JSON: 
    # [{"id": 1, "name": "Passport", "category": "Documents", "packed": false, "custom": false, "source": "standard"}]
    items = Column(JSON, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    booking = relationship("Booking")
    user = relationship("User")
