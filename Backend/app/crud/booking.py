from sqlalchemy.orm import Session
from app.models.booking import Booking, BookingPassenger
from app.schemas.booking import BookingCreate


def get_booking(db: Session, booking_id: int) -> Booking:
    """
    Retrieve a booking by its ID.
    """
    return db.query(Booking).filter(Booking.id == booking_id).first()

def get_booking_by_ref(db: Session, booking_reference: str) -> Booking:
    """
    Retrieve a booking by its unique alphanumeric reference.
    """
    return db.query(Booking).filter(Booking.booking_reference == booking_reference).first()

def get_bookings(db: Session, skip: int = 0, limit: int = 100) -> list[Booking]:
    """
    Retrieve all bookings (admin view) with optional pagination.
    """
    return db.query(Booking).offset(skip).limit(limit).all()

def get_user_bookings(db: Session, user_id: int) -> list[Booking]:
    """
    Retrieve bookings made by a specific user.
    """
    return db.query(Booking).filter(Booking.user_id == user_id).order_by(Booking.booked_at.desc()).all()

def create_booking(
    db: Session,
    booking: BookingCreate,
    user_id: int,
    total_price: float,
    booking_reference: str,
    base_price: float = 0.0,
    booked_price: float = 0.0
) -> Booking:
    """
    Create a new booking entry in the database.
    """
    db_booking = Booking(
        booking_reference=booking_reference,
        user_id=user_id,
        flight_id=booking.flight_id,
        passenger_name=booking.passenger_name,
        passenger_age=booking.passenger_age,
        passenger_gender=booking.passenger_gender,
        passenger_phone=booking.passenger_phone,
        seats_booked=booking.seats_booked,
        total_price=total_price,
        base_price=base_price,
        booked_price=booked_price,
        booking_status="Confirmed",
        seat_number=booking.seat_number,
        seat_type=booking.seat_type,
        meal_name=booking.meal_name,
        meal_price=booking.meal_price,
        meal_type=booking.meal_type,
        medical_profile=booking.medical_profile
    )


    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)

    # Populate passengers list
    if booking.passengers:
        for p in booking.passengers:
            db_p = BookingPassenger(
                booking_id=db_booking.id,
                passenger_name=p.passenger_name,
                passenger_age=p.passenger_age,
                passenger_gender=p.passenger_gender,
                relationship=p.relationship,
                document_number=p.document_number,
                phone=p.phone,
                seat_number=p.seat_number,
                seat_type=p.seat_type,
                meal_name=p.meal_name,
                meal_price=p.meal_price,
                meal_type=p.meal_type,
                medical_profile=p.medical_profile
            )
            db.add(db_p)
    else:
        # Fallback for individual booking: create one passenger record
        db_p = BookingPassenger(
            booking_id=db_booking.id,
            passenger_name=booking.passenger_name,
            passenger_age=booking.passenger_age,
            passenger_gender=booking.passenger_gender,
            relationship="Self",
            document_number="AADHAAR-N/A",
            phone=booking.passenger_phone,
            seat_number=booking.seat_number,
            seat_type=booking.seat_type,
            meal_name=booking.meal_name,
            meal_price=booking.meal_price,
            meal_type=booking.meal_type,
            medical_profile=booking.medical_profile
        )
        db.add(db_p)
    
    db.commit()
    db.refresh(db_booking)
    return db_booking



def update_booking_status(db: Session, booking_id: int, status: str) -> Booking:
    """
    Update the status of a booking (e.g. Confirmed, Cancelled).
    """
    db_booking = get_booking(db, booking_id)
    if not db_booking:
        return None
    db_booking.booking_status = status
    db.commit()
    db.refresh(db_booking)
    return db_booking
