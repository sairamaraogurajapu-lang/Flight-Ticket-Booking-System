import unittest
from datetime import date
from unittest.mock import MagicMock
from sqlalchemy.orm import Session

from app.models.flight import Flight
from app.models.booking import Booking
from app.services.tracker_service import TrackerService


class TestTrackerService(unittest.TestCase):
    def setUp(self):
        self.mock_db = MagicMock(spec=Session)

    def test_aircraft_and_pilot_helpers(self):
        pilot = TrackerService.get_flight_pilot(1)
        self.assertTrue(len(pilot) > 0)
        self.assertIn("Captain", pilot)

        aircraft = TrackerService.get_aircraft_type(1)
        self.assertTrue(len(aircraft) > 0)

    def test_unauthorized_or_not_found(self):
        # Setup mock db query chain
        self.mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Test lookups that don't match any flight or booking
        res = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="NON_EXISTENT")
        self.assertIsNone(res)


    def test_cancelled_flight_status(self):
        mock_flight = Flight(
            id=123,
            flight_number="AA-101",
            origin_city="Chicago",
            destination_city="Boston",
            departure_date=date(2026, 7, 5),
            departure_time="10:00",
            arrival_time="12:00",
            status="Cancelled"
        )
        # Mock database query resolution
        query_mock = self.mock_db.query.return_value
        filter_mock = query_mock.filter.return_value
        filter_mock.first.side_effect = [None, mock_flight] # First look for booking (None), then flight (mock_flight)
        
        res = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="AA-101")
        
        self.assertEqual(res["flight_number"], "AA-101")
        self.assertEqual(res["current_status"], "Cancelled")
        self.assertEqual(res["progress_percent"], 0.0)
        self.assertIn("cancelled", res["notifications"][0].lower())

    def test_multi_format_search(self):
        mock_flight = Flight(
            id=456,
            flight_number="EK-501",
            origin_city="Dubai",
            destination_city="Mumbai",
            departure_date=date(2026, 7, 5),
            departure_time="22:15",
            arrival_time="03:00",
            status="Available"
        )
        
        def mock_query_by_model(model):
            query_mock = MagicMock()
            if model == Booking:
                query_mock.filter.return_value.first.return_value = None
            elif model == Flight:
                query_mock.filter.return_value.first.return_value = mock_flight
            return query_mock
            
        self.mock_db.query.side_effect = mock_query_by_model


        res = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="EK-501")
        self.assertIsNotNone(res)
        self.assertEqual(res["flight_number"], "EK-501")

        res2 = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="Dubai to Mumbai")
        self.assertIsNotNone(res2)

        res3 = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="Dubai")
        self.assertIsNotNone(res3)

        # Test robust parsing formats
        res4 = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="flight from Dubai to Mumbai")
        self.assertIsNotNone(res4)

        res5 = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="Dubai to Mumbai flight")
        self.assertIsNotNone(res5)

        res6 = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="flight EK-501")
        self.assertIsNotNone(res6)

        res7 = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="Dubai -> Mumbai")
        self.assertIsNotNone(res7)

    def test_normalization_and_routing(self):
        filter_mock = MagicMock()
        query_mock = MagicMock()
        query_mock.filter.return_value = filter_mock
        self.mock_db.query.return_value = query_mock
        
        mock_flight = Flight(
            id=123,
            flight_number="AI-103",
            origin_city="Hyderabad",
            destination_city="Chennai",
            departure_date=date(2026, 7, 5),
            departure_time="09:15",
            arrival_time="11:15",
            status="Available"
        )
        filter_mock.first.return_value = mock_flight
        
        # Test "Hyd to Chennai" -> normalized to "Hyderabad" and "Chennai"
        res = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="Hyd to Chennai")
        self.assertIsNotNone(res)
        
        # Test "Vizag to Chennai" -> normalized to "Visakhapatnam" and "Chennai"
        res = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="Vizag to Chennai")
        self.assertIsNotNone(res)

        # Test arrow separator "Mumbai → Delhi"
        res = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="Mumbai → Delhi")
        self.assertIsNotNone(res)

        # Test extra spaces and case insensitivity: "  mumbai   to   DELHI  "
        res = TrackerService.get_tracking_info(self.mock_db, user_id=1, query="  mumbai   to   DELHI  ")
        self.assertIsNotNone(res)

if __name__ == "__main__":
    unittest.main()

