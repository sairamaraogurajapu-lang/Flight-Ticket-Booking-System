from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.flights import router as flights_router
from app.routers.bookings import router as bookings_router
from app.routers.passengers import router as passengers_router
from app.routers.ai import router as ai_router
from app.routers.packing import router as packing_router
from app.routers.tracker import router as tracker_router
from app.routers.seats import router as seats_router
from app.routers.medical import router as medical_router
from app.routers.pilot import router as pilot_router
from app.routers.crew import router as crew_router

__all__ = [
    "auth_router", "users_router", "flights_router", "bookings_router", 
    "passengers_router", "ai_router", "packing_router", "tracker_router",
    "seats_router", "medical_router", "pilot_router", "crew_router"
]




