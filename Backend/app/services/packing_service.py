from datetime import datetime, date, timedelta, time
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.packing_checklist import PackingChecklist
from app.models.booking import Booking
from app.models.flight import Flight
from app.services.weather_service import WeatherService
from app.crud import booking as booking_crud

class PackingService:
    @staticmethod
    def generate_checklist_items(
        destination_city: str,
        trip_duration: int,
        travel_purpose: str,
        weather_condition: str
    ) -> List[Dict[str, Any]]:
        """
        Generates a personalized list of packing items based on destination, 
        trip duration, travel purpose, and weather.
        """
        items = []
        item_id = 1

        def add_item(name: str, category: str, source: str):
            nonlocal item_id
            items.append({
                "id": item_id,
                "name": name,
                "category": category,
                "packed": False,
                "custom": False,
                "source": source
            })
            item_id += 1

        # 1. Documents (Standard)
        add_item("Flight Ticket & Boarding Pass (Digital/Print)", "Documents", "standard")
        add_item("Passport / National ID Card", "Documents", "standard")
        add_item("Driver's License / Photocopies of ID", "Documents", "standard")
        add_item("Hotel Booking Confirmations", "Documents", "standard")
        add_item("Credit/Debit Cards & Local Cash", "Documents", "standard")
        add_item("Travel Insurance Documents", "Documents", "standard")

        # 2. Clothes (Standard + Duration-based)
        socks_count = min(trip_duration + 1, 10)
        underwear_count = min(trip_duration + 1, 10)
        tshirts_count = min(trip_duration, 7)
        pajamas_count = max(1, min(trip_duration // 2, 3))

        add_item(f"Underwear ({underwear_count} pairs)", "Clothes", "standard")
        add_item(f"Socks ({socks_count} pairs)", "Clothes", "standard")
        add_item(f"T-shirts & Tops ({tshirts_count} pieces)", "Clothes", "standard")
        add_item(f"Pajamas / Sleepwear ({pajamas_count} sets)", "Clothes", "standard")
        add_item("Comfortable Walking Shoes", "Clothes", "standard")
        add_item("Jeans / Pants / Shorts", "Clothes", "standard")

        # 3. Electronics (Standard)
        add_item("Smartphone & Charger", "Electronics", "standard")
        add_item("Power Bank", "Electronics", "standard")
        add_item("Universal Travel Adapter", "Electronics", "standard")
        add_item("Headphones / Earbuds", "Electronics", "standard")

        # 4. Health & Medicines (Standard)
        add_item("Personal Prescription Medicines", "Health & Medicines", "standard")
        add_item("Basic First-Aid (Band-aids, Painkillers)", "Health & Medicines", "standard")
        add_item("Hand Sanitizer & Disinfectant Wipes", "Health & Medicines", "standard")

        # 5. Travel Essentials (Standard)
        add_item("Toothbrush & Toothpaste", "Travel Essentials", "standard")
        add_item("Deodorant & Cologne/Perfume", "Travel Essentials", "standard")
        add_item("Travel-size Toiletries (Shampoo, Body wash)", "Travel Essentials", "standard")
        add_item("Reusable Water Bottle", "Travel Essentials", "standard")
        add_item("Lip Balm / Moisturizer", "Travel Essentials", "standard")

        # 6. Weather-specific items (Integration with Weather)
        weather_clean = weather_condition.lower()
        if "rain" in weather_clean or "thunderstorm" in weather_clean:
            add_item("Umbrella (Windproof)", "Travel Essentials", "weather")
            add_item("Raincoat / Waterproof Jacket", "Clothes", "weather")
            add_item("Waterproof shoes / Shoe covers", "Clothes", "weather")
        elif "sunny" in weather_clean:
            add_item("Sunglasses (UV Protected)", "Travel Essentials", "weather")
            add_item("Sunscreen Lotion (SPF 50+)", "Travel Essentials", "weather")
            add_item("Wide-brim Hat or Cap", "Clothes", "weather")
            add_item("Lightweight, breathable clothing", "Clothes", "weather")
        elif "fog" in weather_clean or "cloudy" in weather_clean:
            add_item("Warm Jacket or Heavy Sweater", "Clothes", "weather")
            add_item("Scarf & Gloves", "Clothes", "weather")
            add_item("Cold cream / Skin hydration lotion", "Travel Essentials", "weather")

        # 7. Purpose-specific items
        purpose_clean = travel_purpose.lower()
        if "business" in purpose_clean:
            add_item("Business Suit / Blazer", "Clothes", "purpose")
            add_item("Formal shirts & Ironed trousers", "Clothes", "purpose")
            add_item("Business Cards & Holder", "Documents", "purpose")
            add_item("Work Laptop, Charger & HDMI cable", "Electronics", "purpose")
            add_item("Notebook & Executive Pen", "Travel Essentials", "purpose")
        elif "vacation" in purpose_clean or "leisure" in purpose_clean:
            add_item("Swimwear & Beach towel", "Clothes", "purpose")
            add_item("Sandals / Flip-flops", "Clothes", "purpose")
            add_item("Camera / Action Cam", "Electronics", "purpose")
            add_item("Travel Guidebook or Offline maps", "Documents", "purpose")
        elif "family" in purpose_clean:
            add_item("Gifts & Souvenirs for relatives", "Travel Essentials", "purpose")
            add_item("Family photographs / Keepsakes", "Documents", "purpose")
        elif "adventure" in purpose_clean or "trek" in purpose_clean:
            add_item("Trekking/Hiking boots (Sturdy)", "Clothes", "purpose")
            add_item("High-capacity Backpack / Daypack", "Travel Essentials", "purpose")
            add_item("Insect Repellent Spray", "Travel Essentials", "purpose")
            add_item("Flashlight / Headlamp & extra batteries", "Electronics", "purpose")
            add_item("Multi-tool kit", "Travel Essentials", "purpose")
        elif "honeymoon" in purpose_clean or "romantic" in purpose_clean:
            add_item("Elegant Evening Wear (For dinners)", "Clothes", "purpose")
            add_item("Signature Perfume / Cologne", "Travel Essentials", "purpose")
            add_item("Portable Tripod / Selfie stick", "Electronics", "purpose")
            add_item("Special Surprise Gift", "Travel Essentials", "purpose")

        # 8. Destination-specific items
        dest_clean = destination_city.lower()
        if "london" in dest_clean:
            add_item("Contactless Card / Oyster Card (for tube)", "Destination-Specific Items", "destination")
            add_item("UK Power Adapter (Type G)", "Destination-Specific Items", "destination")
        elif "paris" in dest_clean:
            add_item("French translation app / phrasebook", "Destination-Specific Items", "destination")
            add_item("Museum Pass (Pre-booked digital ticket)", "Destination-Specific Items", "destination")
        elif "dubai" in dest_clean:
            add_item("Modest clothing (for mosque & cultural visits)", "Destination-Specific Items", "destination")
            add_item("High SPF Sunscreen & hydration packs", "Destination-Specific Items", "destination")
        elif "tokyo" in dest_clean:
            add_item("PASMO / Suica card (loaded on phone)", "Destination-Specific Items", "destination")
            add_item("Slip-on shoes (easy removal at temples/restaurants)", "Destination-Specific Items", "destination")
            add_item("Japanese Yen Cash (highly cash-friendly city)", "Destination-Specific Items", "destination")
        elif "singapore" in dest_clean:
            add_item("EZ-Link transit card", "Destination-Specific Items", "destination")
            add_item("Light cotton outfits (extremely humid)", "Destination-Specific Items", "destination")
        elif any(k in dest_clean for k in ["mumbai", "delhi", "chennai", "kolkata", "hyderabad"]):
            add_item("Indian Rupee (INR) cash", "Destination-Specific Items", "destination")
            add_item("Modest clothing (covers shoulders/knees for temples)", "Destination-Specific Items", "destination")
            add_item("Hand sanitizer & Bottled mineral water tracker", "Destination-Specific Items", "destination")
        else:
            add_item("Local currency cash", "Destination-Specific Items", "destination")
            add_item("City Map & Tourist Guide booklet", "Destination-Specific Items", "destination")

        return items

    @staticmethod
    def get_checklist_by_booking(db: Session, booking_id: int, user_id: int) -> Optional[PackingChecklist]:
        """
        Retrieves a checklist for a given booking. Restricts access to owner or Admin.
        """
        checklist = db.query(PackingChecklist).filter(PackingChecklist.booking_id == booking_id).first()
        if checklist:
            if checklist.user_id != user_id:
                # Retrieve booking user role check
                booking = db.query(Booking).filter(Booking.id == booking_id).first()
                if not booking or booking.user_id != user_id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="You are not authorized to access this checklist."
                    )
        return checklist

    @staticmethod
    def create_or_get_checklist(
        db: Session,
        booking_id: int,
        user_id: int,
        trip_duration: int,
        travel_purpose: str
    ) -> PackingChecklist:
        """
        Creates a new checklist for a booking, or returns the existing one.
        Uses WeatherService to automatically fetch weather conditions at destination.
        """
        # Check if booking exists
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found."
            )
        
        # Security: owner validation
        if booking.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to create a checklist for this booking."
            )

        # Check if checklist already exists
        existing_checklist = db.query(PackingChecklist).filter(PackingChecklist.booking_id == booking_id).first()
        if existing_checklist:
            return existing_checklist

        # Fetch flight details
        flight = booking.flight
        if not flight:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Flight associated with booking not found."
            )

        # Fetch Weather condition
        weather = WeatherService.get_city_weather(flight.destination_city, flight.departure_date)
        weather_condition = weather.get("condition", "Sunny")
        weather_temp = f"{weather.get('temp', 25.0)}°C"

        # Generate items list
        items = PackingService.generate_checklist_items(
            destination_city=flight.destination_city,
            trip_duration=trip_duration,
            travel_purpose=travel_purpose,
            weather_condition=weather_condition
        )

        # Save to database
        db_checklist = PackingChecklist(
            booking_id=booking_id,
            user_id=user_id,
            destination_city=flight.destination_city,
            travel_date=flight.departure_date.isoformat(),
            trip_duration=trip_duration,
            travel_purpose=travel_purpose,
            weather_condition=weather_condition,
            weather_temp=weather_temp,
            items=items
        )

        try:
            db.add(db_checklist)
            db.commit()
            db.refresh(db_checklist)
            return db_checklist
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create checklist: {str(e)}"
            )

    @staticmethod
    def update_checklist_items(
        db: Session,
        checklist_id: int,
        user_id: int,
        items: List[Dict[str, Any]]
    ) -> PackingChecklist:
        """
        Updates the checklist items list (e.g. marking packed/unpacked).
        """
        checklist = db.query(PackingChecklist).filter(PackingChecklist.id == checklist_id).first()
        if not checklist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Checklist not found."
            )

        if checklist.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to update this checklist."
            )

        # Update items
        checklist.items = items
        checklist.updated_at = datetime.utcnow()
        
        try:
            db.add(checklist)
            db.commit()
            db.refresh(checklist)
            return checklist
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save checklist progress: {str(e)}"
            )

    @staticmethod
    def reset_checklist(db: Session, checklist_id: int, user_id: int) -> PackingChecklist:
        """
        Resets all items in the checklist to unpacked (packed=false).
        """
        checklist = db.query(PackingChecklist).filter(PackingChecklist.id == checklist_id).first()
        if not checklist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Checklist not found."
            )

        if checklist.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to reset this checklist."
            )

        # Reset item statuses
        updated_items = []
        for item in checklist.items:
            item_copy = dict(item)
            item_copy["packed"] = False
            updated_items.append(item_copy)

        checklist.items = updated_items
        checklist.updated_at = datetime.utcnow()

        try:
            db.add(checklist)
            db.commit()
            db.refresh(checklist)
            return checklist
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to reset checklist: {str(e)}"
            )

    @staticmethod
    def get_departure_reminders(db: Session, user_id: int) -> List[Dict[str, Any]]:
        """
        Calculates and returns flight packing reminders for all active confirmed bookings.
        - 2 days before departure (48h down to 24h)
        - 1 day before departure (24h down to 6h)
        - 6 hours before departure (6h down to 0h)
        """
        # Fetch confirmed bookings for the passenger
        bookings = db.query(Booking).filter(
            Booking.user_id == user_id,
            Booking.booking_status == "Confirmed"
        ).all()

        reminders = []
        now = datetime.now()  # Compare against current time

        for booking in bookings:
            flight = booking.flight
            if not flight or flight.status == "Cancelled":
                continue

            # Parse departure time (format: HH:MM)
            try:
                dep_time_parts = [int(p) for p in flight.departure_time.split(":")]
                dep_time = time(hour=dep_time_parts[0], minute=dep_time_parts[1])
            except Exception:
                dep_time = time(hour=12, minute=0)

            # Combine departure date and time
            departure_datetime = datetime.combine(flight.departure_date, dep_time)
            time_diff = departure_datetime - now
            hours_until_departure = time_diff.total_seconds() / 3600.0

            # Check if departure is in the future
            if 0 < hours_until_departure <= 48:
                checklist = db.query(PackingChecklist).filter(PackingChecklist.booking_id == booking.id).first()
                
                # Calculate completion stats if checklist exists
                completed = 0
                total = 0
                if checklist and checklist.items:
                    total = len(checklist.items)
                    completed = sum(1 for item in checklist.items if item.get("packed"))

                # Determine reminder type
                if 24 < hours_until_departure <= 48:
                    reminder_type = "2 days before departure"
                    msg = f"Your flight to {flight.destination_city} departs in 2 days. Don't forget to start packing!"
                elif 6 < hours_until_departure <= 24:
                    reminder_type = "1 day before departure"
                    msg = f"Your flight to {flight.destination_city} departs tomorrow! Double-check your travel documents and essentials."
                else: # 0 to 6 hours
                    reminder_type = "6 hours before departure"
                    msg = f"Your flight to {flight.destination_city} departs in less than 6 hours! Make sure everything is packed and you're ready to head to the airport."

                reminders.append({
                    "booking_id": booking.id,
                    "booking_reference": booking.booking_reference,
                    "flight_number": flight.flight_number,
                    "destination_city": flight.destination_city,
                    "departure_time": departure_datetime.isoformat(),
                    "hours_until_departure": round(hours_until_departure, 1),
                    "reminder_type": reminder_type,
                    "message": msg,
                    "checklist_exists": checklist is not None,
                    "items_packed": completed,
                    "total_items": total
                })

        return reminders
