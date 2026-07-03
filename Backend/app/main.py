from contextlib import asynccontextmanager
from datetime import date, timedelta
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base, SessionLocal
from app.routers import auth_router, users_router, flights_router, bookings_router, passengers_router, ai_router, packing_router, tracker_router, seats_router, medical_router, pilot_router, crew_router
from app.config import settings
from app.models.user import User
from app.models.flight import Flight
from app.models.booking import Booking
from app.models.packing_checklist import PackingChecklist
from app.models.medical_profile import MedicalProfile

from app.utils.security import get_password_hash

def seed_database():
    """
    Seeds the database with a default Admin, a default Passenger,
    and a few initial flights if the database is currently empty.
    """
    db = SessionLocal()
    try:
        # Check if seeding is already done
        admin_exists = db.query(User).filter(User.role == "Admin").first()
        if not admin_exists:
            print("Database is empty. Starting database seeding...")
            
            # 1. Seed Admin
            admin_user = User(
                full_name="System Administrator",
                email="admin@flight.com",
                password_hash=get_password_hash("adminpassword"),
                role="Admin"
            )
            db.add(admin_user)
            
            # 2. Seed Passenger
            passenger_user = User(
                full_name="John Doe",
                email="passenger@flight.com",
                password_hash=get_password_hash("passengerpassword"),
                role="Passenger"
            )
            db.add(passenger_user)
            
            # 3. Seed Flights
            today = date.today()
            flights = [
                Flight(
                    flight_number="AA-101",
                    origin_city="New York",
                    destination_city="London",
                    departure_date=today + timedelta(days=2),
                    departure_time="08:00",
                    arrival_time="20:00",
                    total_seats=150,
                    available_seats=150,
                    price=450.0,
                    status="Available"
                ),
                Flight(
                    flight_number="LH-204",
                    origin_city="Frankfurt",
                    destination_city="Paris",
                    departure_date=today + timedelta(days=3),
                    departure_time="14:30",
                    arrival_time="15:45",
                    total_seats=120,
                    available_seats=120,
                    price=150.0,
                    status="Available"
                ),
                Flight(
                    flight_number="EK-501",
                    origin_city="Dubai",
                    destination_city="Mumbai",
                    departure_date=today + timedelta(days=5),
                    departure_time="22:15",
                    arrival_time="03:00",
                    total_seats=300,
                    available_seats=300,
                    price=350.0,
                    status="Available"
                ),
                Flight(
                    flight_number="JL-006",
                    origin_city="Tokyo",
                    destination_city="Los Angeles",
                    departure_date=today + timedelta(days=7),
                    departure_time="17:10",
                    arrival_time="11:30",
                    total_seats=250,
                    available_seats=250,
                    price=800.0,
                    status="Available"
                ),
                Flight(
                    flight_number="SQ-308",
                    origin_city="Singapore",
                    destination_city="London",
                    departure_date=today + timedelta(days=10),
                    departure_time="09:00",
                    arrival_time="15:30",
                    total_seats=200,
                    available_seats=200,
                    price=650.0,
                    status="Available"
                )
            ]
            
            for flight in flights:
                db.add(flight)
                
            db.commit()
            print("Database seeding completed successfully.")
        else:
            print("Database already contains data. Seeding skipped.")
    except Exception as e:
        print(f"Error occurred during database seeding: {e}")
        db.rollback()
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup event: Create database tables
    Base.metadata.create_all(bind=engine)
    # Seed database with initial default entities
    seed_database()
    yield
    # Shutdown event logic can go here if needed

# Initialize FastAPI App
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend REST API for the Flight Booking System",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for React frontend (allows all origins in development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(flights_router, prefix="/api")
app.include_router(bookings_router, prefix="/api")
app.include_router(passengers_router, prefix="/api")
app.include_router(ai_router, prefix="/api")
app.include_router(packing_router, prefix="/api")
app.include_router(tracker_router, prefix="/api")
app.include_router(seats_router, prefix="/api")
app.include_router(medical_router, prefix="/api")
app.include_router(pilot_router, prefix="/api")
app.include_router(crew_router, prefix="/api")


@app.get("/health", tags=["Health"])
def health_check():
    """
    System health check. Returns service status and config details.
    """
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "environment": settings.ENV
    }
