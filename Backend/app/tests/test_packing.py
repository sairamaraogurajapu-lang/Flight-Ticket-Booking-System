import unittest
from datetime import date
from app.services.packing_service import PackingService

class TestPackingService(unittest.TestCase):
    def test_checklist_generation_categories(self):
        # Generate packing list
        items = PackingService.generate_checklist_items(
            destination_city="London",
            trip_duration=5,
            travel_purpose="Business",
            weather_condition="Rain"
        )
        
        # Verify we got items
        self.assertTrue(len(items) > 0)
        
        # Verify that all 6 categories are present
        categories = {item["category"] for item in items}
        expected_categories = {
            "Documents",
            "Clothes",
            "Electronics",
            "Health & Medicines",
            "Travel Essentials",
            "Destination-Specific Items"
        }
        self.assertTrue(expected_categories.issubset(categories))

    def test_weather_appropriate_suggestions(self):
        # Test rain suggestions
        rain_items = PackingService.generate_checklist_items(
            destination_city="Paris",
            trip_duration=3,
            travel_purpose="Vacation",
            weather_condition="Rain"
        )
        rain_names = [item["name"].lower() for item in rain_items]
        self.assertTrue(any("umbrella" in n for n in rain_names))
        self.assertTrue(any("raincoat" in n for n in rain_names))

        # Test sunny suggestions
        sunny_items = PackingService.generate_checklist_items(
            destination_city="Dubai",
            trip_duration=3,
            travel_purpose="Vacation",
            weather_condition="Sunny"
        )
        sunny_names = [item["name"].lower() for item in sunny_items]
        self.assertTrue(any("sunscreen" in n for n in sunny_names))
        self.assertTrue(any("sunglasses" in n for n in sunny_names))

    def test_purpose_specific_suggestions(self):
        # Test Business purpose
        biz_items = PackingService.generate_checklist_items(
            destination_city="London",
            trip_duration=3,
            travel_purpose="Business",
            weather_condition="Sunny"
        )
        biz_names = [item["name"].lower() for item in biz_items]
        self.assertTrue(any("suit" in n or "blazer" in n for n in biz_names))
        self.assertTrue(any("laptop" in n for n in biz_names))
        self.assertTrue(any("business cards" in n for n in biz_names))

        # Test Adventure purpose
        adv_items = PackingService.generate_checklist_items(
            destination_city="Singapore",
            trip_duration=6,
            travel_purpose="Adventure",
            weather_condition="Cloudy"
        )
        adv_names = [item["name"].lower() for item in adv_items]
        self.assertTrue(any("hiking" in n or "boots" in n for n in adv_names))
        self.assertTrue(any("backpack" in n for n in adv_names))
        self.assertTrue(any("insect repellent" in n for n in adv_names))

    def test_destination_specific_suggestions(self):
        # Test Tokyo suggestions
        tokyo_items = PackingService.generate_checklist_items(
            destination_city="Tokyo",
            trip_duration=4,
            travel_purpose="Vacation",
            weather_condition="Sunny"
        )
        tokyo_names = [item["name"].lower() for item in tokyo_items]
        self.assertTrue(any("pasmo" in n or "suica" in n for n in tokyo_names))
        self.assertTrue(any("yen" in n for n in tokyo_names))

    def test_duration_based_quantities(self):
        # Short trip
        short_items = PackingService.generate_checklist_items(
            destination_city="Cairo",
            trip_duration=2,
            travel_purpose="Vacation",
            weather_condition="Sunny"
        )
        socks_short = [item["name"] for item in short_items if "Socks" in item["name"]][0]
        self.assertIn("3 pairs", socks_short)

        # Long trip
        long_items = PackingService.generate_checklist_items(
            destination_city="Cairo",
            trip_duration=8,
            travel_purpose="Vacation",
            weather_condition="Sunny"
        )
        socks_long = [item["name"] for item in long_items if "Socks" in item["name"]][0]
        self.assertIn("9 pairs", socks_long)

if __name__ == "__main__":
    unittest.main()
