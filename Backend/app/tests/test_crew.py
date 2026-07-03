import unittest
from datetime import date, datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.crew import Crew, FlightCrewAssignment, CrewNotification, CrewEmergencyLog
from app.models.flight import Flight
from app.models.user import User
from app.services.crew_service import CrewService

# Setup in-memory SQLite database for test isolated execution
class TestCrewService(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        Base.metadata.create_all(bind=self.engine)
        self.db = TestingSessionLocal()

        # Seed user and crew profile
        self.user = User(full_name="Cabin Crew Test", email="testcrew@flight.com", password_hash="123", role="Crew")
        self.db.add(self.user)
        self.db.commit()

        self.crew = Crew(
            user_id=self.user.id,
            crewName="Cabin Crew Test",
            employeeId="CREW-007",
            email="testcrew@flight.com",
            phone="123456",
            gender="Female",
            experience=5,
            languagesKnown="English, Spanish",
            baseAirport="JFK",
            emergencyContact="911",
            status="Available"
        )
        self.db.add(self.crew)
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
            status="Boarding"
        )
        self.db.add(self.flight)
        self.db.commit()

        # Assign crew member
        self.assignment = FlightCrewAssignment(
            flight_id=self.flight.id,
            crew_id=self.crew.id,
            position="Lead Cabin Crew"
        )
        self.db.add(self.assignment)
        self.db.commit()

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(bind=self.engine)

    def test_get_assigned_flights(self):
        flights = CrewService.get_assigned_flights(self.db, self.crew.id)
        self.assertEqual(len(flights), 1)
        self.assertEqual(flights[0]["flight_number"], "TA-101")
        self.assertEqual(flights[0]["position"], "Lead Cabin Crew")

    def test_get_dashboard_summary(self):
        summary = CrewService.get_dashboard_summary(self.db, self.crew.id)
        
        # Assertions
        self.assertEqual(summary["crew_profile"]["crewName"], "Cabin Crew Test")
        self.assertEqual(summary["today_flights"], 1)
        self.assertEqual(summary["completed_flights"], 0)
        self.assertEqual(summary["current_status"], "Boarding")

if __name__ == "__main__":
    unittest.main()
