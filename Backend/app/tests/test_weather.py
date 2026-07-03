import unittest
from datetime import date
from app.services.weather_service import WeatherService

class TestWeatherService(unittest.TestCase):
    def test_city_weather_sunny(self):
        # Hyderabad is a hot/dry city base climate
        res = WeatherService.get_city_weather("Hyderabad", date(2026, 7, 1))
        self.assertEqual(res["city"], "Hyderabad")
        self.assertIn(res["condition"], ["Sunny", "Cloudy"])
        self.assertIn(res["delay_risk"], ["Low", "Medium", "High"])
        self.assertTrue(0 <= res["rain_probability"] <= 100)

    def test_flight_weather_alert_low_vs_high(self):
        # Check flight forecast between two cities
        alert = WeatherService.get_flight_weather_alert("London", "Mumbai", date(2026, 7, 10))
        self.assertIn("origin_weather", alert)
        self.assertIn("destination_weather", alert)
        self.assertIn(alert["weather_delay_risk"], ["Low", "Medium", "High"])
        self.assertTrue(len(alert["weather_recommendation"]) > 0)
        
        # Verify overall risk matches the higher risk of origin or destination
        orig_risk = alert["origin_weather"]["delay_risk"]
        dest_risk = alert["destination_weather"]["delay_risk"]
        risk_map = {"Low": 1, "Medium": 2, "High": 3}
        expected_risk = orig_risk if risk_map[orig_risk] >= risk_map[dest_risk] else dest_risk
        self.assertEqual(alert["weather_delay_risk"], expected_risk)

if __name__ == "__main__":
    unittest.main()
