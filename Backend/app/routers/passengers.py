from fastapi import APIRouter

router = APIRouter(prefix="/passengers", tags=["Passengers"])

# NOTE: Passenger functionalities are natively implemented in:
# - auth.py (Registration, Login)
# - flights.py (Search, Filter, View Flight Details)
# - bookings.py (Book Flight, Cancel Booking, View Booking History, View Boarding Pass)
#
# This router remains as a placeholder for passenger-specific custom profile extensions.
