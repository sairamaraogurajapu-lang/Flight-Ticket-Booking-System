from datetime import date, datetime, timedelta
from app.models.flight import Flight

# Configurable list of festival/holiday dates (Format: MM-DD)
FESTIVAL_DATES = {
    "01-01": "New Year's Day",
    "02-14": "Valentine's Day",
    "07-04": "Independence Day",
    "10-31": "Halloween",
    "11-26": "Thanksgiving Eve",
    "12-24": "Christmas Eve",
    "12-25": "Christmas Day",
    "12-31": "New Year's Eve"
}

class PricingService:
    @staticmethod
    def get_demand_level(flight: Flight) -> str:
        """
        Determines the demand level of a flight based on remaining seats capacity:
        - High: Remaining seats < 20% of total capacity
        - Medium: Remaining seats < 50% of total capacity
        - Low: Remaining seats >= 50% of total capacity
        """
        if flight.total_seats <= 0:
            return "Low"
        
        ratio = flight.available_seats / flight.total_seats
        if ratio < 0.20:
            return "High"
        elif ratio < 0.50:
            return "Medium"
        else:
            return "Low"

    @staticmethod
    def calculate_price(flight: Flight, booking_date: date = None) -> dict:
        """
        Calculates the dynamic current ticket price on the backend based on:
        - Weekend surcharge (+10% on Saturday/Sunday departure)
        - Festival/holiday surcharge (+15% for festival dates)
        - Demand level surcharge (High demand: +20%, Medium demand: +10%)
        - Early booking discount (>30 days: -15%, >14 days: -10%)
        - Last-minute surcharge (Same day: +25%, within 3 days: +15%)
        """
        if booking_date is None:
            booking_date = date.today()

        base_price = flight.price
        current_price = base_price
        modifiers = []

        # 1. Weekend surcharge (Saturday = 5, Sunday = 6)
        flight_weekday = flight.departure_date.weekday()
        if flight_weekday in [5, 6]:
            surcharge = base_price * 0.10
            current_price += surcharge
            modifiers.append({
                "label": "Weekend Surcharge (+10%)",
                "amount": surcharge,
                "type": "surcharge"
            })

        # 2. Festival / Holiday surcharge
        flight_md = flight.departure_date.strftime("%m-%d")
        if flight_md in FESTIVAL_DATES:
            holiday_name = FESTIVAL_DATES[flight_md]
            surcharge = base_price * 0.15
            current_price += surcharge
            modifiers.append({
                "label": f"Festival Surcharge ({holiday_name}) (+15%)",
                "amount": surcharge,
                "type": "surcharge"
            })

        # 3. High demand pricing
        demand_level = PricingService.get_demand_level(flight)
        if demand_level == "High":
            surcharge = base_price * 0.20
            current_price += surcharge
            modifiers.append({
                "label": "High Demand Surcharge (+20%)",
                "amount": surcharge,
                "type": "surcharge"
            })
        elif demand_level == "Medium":
            surcharge = base_price * 0.10
            current_price += surcharge
            modifiers.append({
                "label": "Medium Demand Surcharge (+10%)",
                "amount": surcharge,
                "type": "surcharge"
            })

        # 4. Advance / Last-minute booking windows
        days_advance = (flight.departure_date - booking_date).days

        if days_advance < 0:
            # Flight is in the past, no discounts/surcharges
            pass
        elif days_advance == 0:
            # Same day booking
            surcharge = base_price * 0.25
            current_price += surcharge
            modifiers.append({
                "label": "Last-Minute Surcharge (Same Day) (+25%)",
                "amount": surcharge,
                "type": "surcharge"
            })
        elif days_advance <= 3:
            # 1 to 3 days before departure
            surcharge = base_price * 0.15
            current_price += surcharge
            modifiers.append({
                "label": "Last-Minute Surcharge (Within 3 days) (+15%)",
                "amount": surcharge,
                "type": "surcharge"
            })
        elif days_advance > 30:
            # More than 30 days in advance
            discount = base_price * 0.15
            current_price -= discount
            modifiers.append({
                "label": "Early Bird Discount (>30 days) (-15%)",
                "amount": -discount,
                "type": "discount"
            })
        elif days_advance > 14:
            # More than 14 days in advance
            discount = base_price * 0.10
            current_price -= discount
            modifiers.append({
                "label": "Early Bird Discount (>14 days) (-10%)",
                "amount": -discount,
                "type": "discount"
            })

        # Ensure price never falls below 50% of the base price
        min_price = base_price * 0.50
        if current_price < min_price:
            diff = min_price - current_price
            current_price = min_price
            # Adjust the last discount or append adjustment
            modifiers.append({
                "label": "Minimum Price Floor Adjustment",
                "amount": diff,
                "type": "adjustment"
            })

        return {
            "base_price": base_price,
            "current_price": round(current_price, 2),
            "demand_level": demand_level,
            "modifiers": modifiers
        }
