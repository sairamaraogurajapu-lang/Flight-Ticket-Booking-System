import hashlib
from datetime import date
from typing import Dict, Any

class WeatherService:
    @staticmethod
    def get_city_weather(city: str, travel_date: date) -> Dict[str, Any]:
        """
        Generates realistic, deterministic mock weather forecast for a city and date.
        If a live API were available, we would call it here.
        """
        city_clean = city.strip().lower()
        
        # Create a deterministic seed based on city and date
        seed_str = f"{city_clean}-{travel_date.isoformat()}"
        seed_hash = int(hashlib.md5(seed_str.encode('utf-8')).hexdigest(), 16)
        
        # Decide base climate category based on city name
        # Monsoon prone cities
        if any(keyword in city_clean for keyword in ["mumbai", "chennai", "kolkata", "singapore", "bangkok"]):
            climates = ["Rain", "Cloudy", "Thunderstorm", "Rain"]
        # Fog prone cold/temperate cities
        elif any(keyword in city_clean for keyword in ["london", "delhi", "chicago", "paris", "frankfurt"]):
            climates = ["Cloudy", "Fog", "Rain", "Cloudy", "Sunny"]
        # Sunny/Dry cities
        elif any(keyword in city_clean for keyword in ["dubai", "cairo", "hyderabad", "phoenix", "sydney"]):
            climates = ["Sunny", "Sunny", "Cloudy", "Sunny"]
        else:
            climates = ["Sunny", "Cloudy", "Rain", "Cloudy"]
            
        # Select condition based on seed
        condition = climates[seed_hash % len(climates)]
        
        # Generate weather properties based on the condition
        if condition == "Sunny":
            temp = 25.0 + (seed_hash % 120) / 10.0 # 25 to 37 °C
            wind = 5.0 + (seed_hash % 100) / 10.0 # 5 to 15 km/h
            rain_prob = seed_hash % 5 # 0 to 4 %
            delay_risk = "Low"
            recommendation = "Weather is suitable for travel."
        elif condition == "Cloudy":
            temp = 16.0 + (seed_hash % 100) / 10.0 # 16 to 26 °C
            wind = 10.0 + (seed_hash % 150) / 10.0 # 10 to 25 km/h
            rain_prob = 10 + (seed_hash % 20) # 10 to 29 %
            delay_risk = "Low"
            recommendation = "Weather is suitable for travel."
        elif condition == "Rain":
            temp = 14.0 + (seed_hash % 80) / 10.0 # 14 to 22 °C
            wind = 15.0 + (seed_hash % 200) / 10.0 # 15 to 35 km/h
            rain_prob = 60 + (seed_hash % 30) # 60 to 89 %
            delay_risk = "Medium"
            recommendation = "Reach the airport early due to heavy rain."
        elif condition == "Thunderstorm":
            temp = 17.0 + (seed_hash % 60) / 10.0 # 17 to 23 °C
            wind = 30.0 + (seed_hash % 300) / 10.0 # 30 to 60 km/h
            rain_prob = 80 + (seed_hash % 20) # 80 to 99 %
            delay_risk = "High"
            recommendation = "Possible flight delay because of thunderstorms."
        else: # Fog
            temp = 4.0 + (seed_hash % 100) / 10.0 # 4 to 14 °C
            wind = 2.0 + (seed_hash % 80) / 10.0 # 2 to 10 km/h
            rain_prob = seed_hash % 15 # 0 to 14 %
            delay_risk = "Medium"
            recommendation = "Check flight status before departure."
            
        return {
            "city": city,
            "condition": condition,
            "temp": round(temp, 1),
            "wind_speed": round(wind, 1),
            "rain_probability": rain_prob,
            "delay_risk": delay_risk,
            "recommendation": recommendation
        }

    @staticmethod
    def get_flight_weather_alert(origin: str, destination: str, travel_date: date) -> Dict[str, Any]:
        """
        Determines the weather condition for both origin and destination,
        calculating overall flight delay risk and travel recommendation.
        """
        origin_w = WeatherService.get_city_weather(origin, travel_date)
        dest_w = WeatherService.get_city_weather(destination, travel_date)
        
        # Calculate overall delay risk as the max of origin and destination risks
        risk_levels = {"Low": 1, "Medium": 2, "High": 3}
        orig_val = risk_levels.get(origin_w["delay_risk"], 1)
        dest_val = risk_levels.get(dest_w["delay_risk"], 1)
        
        if orig_val >= dest_val:
            overall_risk = origin_w["delay_risk"]
            overall_recommendation = origin_w["recommendation"]
        else:
            overall_risk = dest_w["delay_risk"]
            overall_recommendation = dest_w["recommendation"]
            
        return {
            "origin_weather": origin_w,
            "destination_weather": dest_w,
            "weather_delay_risk": overall_risk,
            "weather_recommendation": overall_recommendation
        }
