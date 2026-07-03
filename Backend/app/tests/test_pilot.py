import unittest
from datetime import date, datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.pilot import Pilot, PilotNotification, EmergencyReport
from app.models.flight import Flight
from app.models.user import User
from app.models.booking import Booking
from app.services.pilot_service import PilotService

# Setup in-memory SQLite database for test isolated execution
class TestPilotService(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        Base.metadata.create_all(bind=self.engine)
        self.db = TestingSessionLocal()

        # Seed users and pilot profile
        self.user = User(full_name="Captain Test", email="testpilot@flight.com", password_hash="123", role="Pilot")
        self.db.add(self.user)
        self.db.commit()

        self.pilot = Pilot(
            user_id=self.user.id,
            pilotName="Captain Test",
            employeeId="EMP-007",
            email="testpilot@flight.com",
            phone="123456",
            licenseNumber="LIC-007",
            experience=10,
            airlineName="Test Air",
            baseAirport="JFK",
            status="Available"
        )
        self.db.add(self.pilot)
        self.db.commit()

        # Seed flight
        self.flight = Flight(
            flight_number="TA-101",
            origin_city="JFK",
            destination_city="LAX",
            departure_date=date(2026, 7, 1),
            departure_time="10:00",
            arrival_time="13:00",
            total_seats=150,
            available_seats=148,
            price=299.9,
            status="Boarding",
            assigned_pilot_id=self.pilot.id
        )
        self.db.add(self.flight)
        self.db.commit()

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(bind=self.engine)

    def test_generate_dynamic_notifications(self):
        # Trigger notification generator
        PilotService.generate_dynamic_notifications(self.db, self.pilot.id)
        
        # Verify notifications exist in DB
        notifs = self.db.query(PilotNotification).filter(PilotNotification.pilot_id == self.pilot.id).all()
        self.assertTrue(len(notifs) >= 2) # Flight Assigned + Boarding Started
        
        titles = [n.title for n in notifs]
        self.assertIn("Flight Assigned", titles)
        self.assertIn("Boarding Started", titles)

    def test_get_dashboard_summary(self):
        # Set passenger bookings
        booking = Booking(
            booking_reference="PNR123",
            flight_id=self.flight.id,
            user_id=self.user.id,
            seats_booked=2,
            passenger_name="Jane Doe",
            passenger_age=32,
            passenger_gender="Female",
            passenger_phone="1234567890",
            total_price=599.8,
            booking_status="Confirmed",
            medical_profile={"wheelchair": True}
        )
        self.db.add(booking)
        self.db.commit()

        summary = PilotService.get_dashboard_summary(self.db, self.pilot.id, self.flight.id)
        
        # Assertions
        self.assertEqual(summary["pilot_profile"]["pilotName"], "Captain Test")
        self.assertEqual(summary["today_flights"], 1)
        self.assertEqual(summary["passenger_count"], 2)
        self.assertEqual(summary["passenger_summary"]["wheelchair_requests"], 1)
        self.assertIn("JFK", summary["flight_progress"]["departure_airport"])
        self.assertIn("LAX", summary["flight_progress"]["arrival_airport"])

if __name__ == "__main__":
    unittest.main()
