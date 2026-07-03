import unittest
from datetime import date, timedelta
from app.models.flight import Flight
from app.services.pricing_service import PricingService

class TestPricingService(unittest.TestCase):
    def setUp(self):
        # Base flight definition
        self.flight = Flight(
            flight_number="AA-100",
            origin_city="New York",
            destination_city="London",
            departure_date=date.today() + timedelta(days=10), # 10 days in advance (no early bird, no last minute)
            departure_time="10:00",
            arrival_time="22:00",
            total_seats=100,
            available_seats=90, # 90% seats available = Low demand
            price=100.0, # Base price 100.0
            status="Available"
        )

    def test_base_price_calculation(self):
        # Force departure weekday to Wednesday (weekday = 2, neither weekend nor holiday)
        self.flight.departure_date = date(2026, 7, 1) # Wednesday
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 6, 21)) # 10 days advance
        self.assertEqual(res["base_price"], 100.0)
        self.assertEqual(res["current_price"], 100.0)
        self.assertEqual(len(res["modifiers"]), 0)

    def test_weekend_surcharge(self):
        # Departure on Saturday (2026-07-04 is Saturday)
        self.flight.departure_date = date(2026, 7, 4)
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 6, 24)) # 10 days advance
        # Base: 100.0 + Weekend (+10% = 10) = 110.0
        # Note: 07-04 is also Independence Day holiday, which applies +15% festival surcharge
        # Total: 100 + 10 (weekend) + 15 (festival) = 125.0
        self.assertEqual(res["current_price"], 125.0)
        
        # Test just weekend (07-05 is Sunday, not a holiday)
        self.flight.departure_date = date(2026, 7, 5)
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 6, 25))
        self.assertEqual(res["current_price"], 110.0)

    def test_festival_surcharge(self):
        # Christmas day: Dec 25 (2026-12-25 is Friday, weekday 4 - no weekend)
        self.flight.departure_date = date(2026, 12, 25)
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 12, 15)) # 10 days advance
        # Base: 100 + Festival (+15% = 15.0) = 115.0
        self.assertEqual(res["current_price"], 115.0)

    def test_high_demand_surcharge(self):
        # Force Wednesday departure
        self.flight.departure_date = date(2026, 7, 1)
        # High demand: seats left = 15 (15% capacity, <20%)
        self.flight.available_seats = 15
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 6, 21))
        # Base: 100 + High demand (+20% = 20) = 120.0
        self.assertEqual(res["current_price"], 120.0)

        # Medium demand: seats left = 45 (45% capacity, <50%)
        self.flight.available_seats = 45
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 6, 21))
        # Base: 100 + Medium demand (+10% = 10) = 110.0
        self.assertEqual(res["current_price"], 110.0)

    def test_early_booking_discount(self):
        # Wednesday departure
        self.flight.departure_date = date(2026, 7, 1)
        
        # Early bird > 30 days (booking date: 2026-05-25, diff = 37 days)
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 5, 25))
        # Base: 100 - Early bird (-15% = 15) = 85.0
        self.assertEqual(res["current_price"], 85.0)

        # Early bird > 14 days (booking date: 2026-06-15, diff = 16 days)
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 6, 15))
        # Base: 100 - Early bird (-10% = 10) = 90.0
        self.assertEqual(res["current_price"], 90.0)

    def test_last_minute_surcharge(self):
        # Wednesday departure
        self.flight.departure_date = date(2026, 7, 1)
        
        # Same day booking (booking date: 2026-07-01)
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 7, 1))
        # Base: 100 + Last minute (+25% = 25) = 125.0
        self.assertEqual(res["current_price"], 125.0)

        # Within 3 days (booking date: 2026-06-29, diff = 2 days)
        res = PricingService.calculate_price(self.flight, booking_date=date(2026, 6, 29))
        # Base: 100 + Last minute (+15% = 15) = 115.0
        self.assertEqual(res["current_price"], 115.0)

if __name__ == "__main__":
    unittest.main()
