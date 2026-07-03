import unittest
from unittest.mock import MagicMock
from sqlalchemy.orm import Session

from app.services.seat_service import SeatService

class TestSeatService(unittest.TestCase):
    def setUp(self):
        self.mock_db = MagicMock(spec=Session)
        # Mock empty database bookings
        self.mock_db.query.return_value.filter.return_value.all.return_value = []

    def test_seat_layout_generation(self):
        res = SeatService.get_seat_layout(self.mock_db, flight_id=1)
        seats = res["seats"]
        
        # Rows 1-4 (4 rows * 4 seats = 16 Business seats)
        # Rows 5-20 (16 rows * 6 seats = 96 Economy seats)
        # Total seats = 112
        self.assertEqual(len(seats), 112)
        
        # Verify classes
        biz_seats = [s for s in seats if s["seat_class"] == "Business"]
        econ_seats = [s for s in seats if s["seat_class"] == "Economy"]
        self.assertEqual(len(biz_seats), 16)
        self.assertEqual(len(econ_seats), 96)

    def test_seat_pricing_offsets(self):
        res = SeatService.get_seat_layout(self.mock_db, flight_id=1)
        seats = res["seats"]
        
        # Spot check pricing offsets
        seat_1a = next(s for s in seats if s["seat_number"] == "1A")
        self.assertEqual(seat_1a["price_offset"], 3000.0) # Business

        seat_12a = next(s for s in seats if s["seat_number"] == "12A")
        self.assertEqual(seat_12a["price_offset"], 600.0) # Exit Row (Extra Legroom)

        seat_5a = next(s for s in seats if s["seat_number"] == "5A")
        self.assertEqual(seat_5a["price_offset"], 200.0) # Economy Window

        seat_5c = next(s for s in seats if s["seat_number"] == "5C")
        self.assertEqual(seat_5c["price_offset"], 150.0) # Economy Aisle

        seat_5b = next(s for s in seats if s["seat_number"] == "5B")
        self.assertEqual(seat_5b["price_offset"], 0.0) # Economy Middle

    def test_comfort_scores(self):
        score_biz = SeatService.calculate_comfort_score("Business", "Window", 1)
        score_exit = SeatService.calculate_comfort_score("Economy", "Extra Legroom", 12)
        score_middle = SeatService.calculate_comfort_score("Economy", "Middle", 5)
        
        self.assertTrue(score_biz > score_exit)
        self.assertTrue(score_exit > score_middle)

    def test_seat_recommendation_logic(self):
        # Window seat preference
        res = SeatService.get_seat_layout(self.mock_db, flight_id=1, preference="Window Seat")
        recs = res["recommended_seats"]
        
        # Verify recommended seats are indeed window seats
        self.assertTrue(len(recs) > 0)
        for s_num in recs:
            seat_obj = next(s for s in res["seats"] if s["seat_number"] == s_num)
            self.assertTrue(seat_obj["specs"]["window"])



        # Extra Legroom preference
        res_leg = SeatService.get_seat_layout(self.mock_db, flight_id=1, preference="Extra Legroom")
        recs_leg = res_leg["recommended_seats"]
        self.assertTrue(len(recs_leg) > 0)

if __name__ == "__main__":
    unittest.main()
