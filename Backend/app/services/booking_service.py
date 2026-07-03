from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.crud import booking as booking_crud
from app.crud import flight as flight_crud
from app.schemas.booking import BookingCreate
from app.models.booking import Booking
from app.utils.helpers import generate_booking_reference

def book_flight_for_user(db: Session, booking_data: BookingCreate, user_id: int) -> Booking:
    """
    Perform a flight booking. Checks seat availability, prevents overbooking,
    updates flight availability, and generates a unique booking reference.
    """
    # 1. Fetch flight
    flight = flight_crud.get_flight(db, booking_data.flight_id)
    if not flight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Flight with ID {booking_data.flight_id} not found."
        )
    
    # 2. Check flight status
    if flight.status != "Available":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot book flight: Flight status is currently '{flight.status}'."
        )
        
    # 3. Check seat availability
    if flight.available_seats < booking_data.seats_booked:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Not enough seats available. Requested: {booking_data.seats_booked}, Available: {flight.available_seats}."
        )
        
    # 4. Generate unique booking reference
    booking_reference = generate_booking_reference()
    # Ensure it's unique in the db
    attempts = 0
    while booking_crud.get_booking_by_ref(db, booking_reference) is not None:
        booking_reference = generate_booking_reference()
        attempts += 1
        if attempts > 100:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate a unique booking reference. Please try again."
            )
        
    # 5. Calculate total price using dynamic pricing service
    from app.services.pricing_service import PricingService
    pricing_info = PricingService.calculate_price(flight)
    seat_price = pricing_info["current_price"]
    base_price = pricing_info["base_price"]
    
    def get_seat_premium(seat_type: str) -> float:
        if not seat_type:
            return 0.0
        st = seat_type.lower()
        if "business" in st:
            return 3000.0
        elif "legroom" in st:
            return 600.0
        elif "window" in st:
            return 200.0
        elif "aisle" in st:
            return 150.0
        return 0.0

    total_price = 0.0
    if booking_data.passengers:
        for p in booking_data.passengers:
            p_seat_premium = get_seat_premium(p.seat_type)
            p_meal_cost = p.meal_price if p.meal_price else 0.0
            total_price += (seat_price + p_seat_premium + p_meal_cost)
    else:
        seat_premium = get_seat_premium(booking_data.seat_type)
        meal_cost = booking_data.meal_price if booking_data.meal_price else 0.0
        total_price = (seat_price + seat_premium + meal_cost) * booking_data.seats_booked

    # 6. Reduce available seats in flight
    flight.available_seats -= booking_data.seats_booked
    db.add(flight)
    
    # 7. Create booking entry
    try:
        db_booking = booking_crud.create_booking(
            db=db,
            booking=booking_data,
            user_id=user_id,
            total_price=total_price,
            booking_reference=booking_reference,
            base_price=base_price,
            booked_price=total_price / booking_data.seats_booked
        )



        return db_booking
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete booking: {str(e)}"
        )

def cancel_booking_for_user(db: Session, booking_id: int, user_id: int, user_role: str) -> Booking:
    """
    Cancel an existing booking, restoring seats to the flight's available inventory.
    """
    booking = booking_crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found."
        )
        
    # Security check: Passengers can cancel only their own bookings; Admins can cancel any
    if user_role != "Admin" and booking.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to cancel this booking."
        )
        
    if booking.booking_status == "Cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking is already cancelled."
        )
        
    # Return seats to flight
    flight = flight_crud.get_flight(db, booking.flight_id)
    if flight:
        flight.available_seats += booking.seats_booked
        db.add(flight)
        
    # Update booking status
    updated_booking = booking_crud.update_booking_status(db, booking_id, "Cancelled")
    return updated_booking

def get_boarding_pass(db: Session, booking_id: int, user_id: int, user_role: str) -> Booking:
    """
    Retrieve booking and flight details for a boarding pass view.
    """
    booking = booking_crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found."
        )
        
    # Security check: Passengers can view only their own bookings; Admins can view any
    if user_role != "Admin" and booking.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view this boarding pass."
        )
        
    return booking
