import random
from datetime import datetime, date
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.flight import Flight
from app.services.weather_service import WeatherService

# In-memory dictionary to hold tracking simulation states.
# Key format: (user_id, query_string)
# Value format: Dict containing progress, status, last_updated timestamp, etc.
SIMULATION_STATES: Dict[str, Dict[str, Any]] = {}

class TrackerService:
    @staticmethod
    def get_simulation_key(user_id: int, query: str) -> str:
        return f"{user_id}:{query.strip().upper()}"

    @staticmethod
    def get_flight_pilot(flight_id: int) -> str:
        # Deterministic pilot names based on flight ID
        pilots = [
            "Captain Vikram Rathore",
            "Captain Rajesh Sharma",
            "Captain Sarah Jenkins",
            "Captain Michael Dubois",
            "Captain Emily Vance"
        ]
        return pilots[flight_id % len(pilots)]

    @staticmethod
    def get_aircraft_type(flight_id: int) -> str:
        # Deterministic aircraft types based on flight ID
        aircrafts = [
            "Airbus A320neo",
            "Boeing 737 MAX 8",
            "Airbus A350-900",
            "Boeing 777-300ER",
            "Airbus A321LR"
        ]
        return aircrafts[flight_id % len(aircrafts)]

    @staticmethod
    def normalize_city(city_name: str) -> str:
        CITY_ALIASES = {
            "HYD": "Hyderabad",
            "VIZAG": "Visakhapatnam",
            "BLR": "Bengaluru",
            "BOM": "Mumbai",
            "DEL": "Delhi",
            "MAA": "Chennai",
            "COK": "Kochi"
        }
        clean = city_name.strip().upper()
        return CITY_ALIASES.get(clean, city_name.strip())

    @staticmethod
    def get_tracking_info(db: Session, user_id: int, query: str) -> Dict[str, Any]:
        """
        Retrieves tracking information for a query (Flight Number or Booking ID/PNR).
        Simulates progress updates and status changes over time.
        """
        import re
        print(f"[Tracker] Incoming search query: {ascii(query)}")

        # Clean query by removing common filler prefixes/suffixes (e.g. "flight from", "booking ID")
        temp_query = query.strip()
        prefix_pattern = r'^(flight\s+from|flights\s+from|flight\s+number|flight\s+no|flight|flights|booking\s+id|booking\s+reference|booking\s+ref|booking|pnr|track)\s+'
        temp_query = re.sub(prefix_pattern, '', temp_query, flags=re.IGNORECASE).strip()
        
        suffix_pattern = r'\s+(flight|flights|booking)$'
        temp_query = re.sub(suffix_pattern, '', temp_query, flags=re.IGNORECASE).strip()

        # Replace multiple spaces with a single space
        temp_query = re.sub(r'\s+', ' ', temp_query)
        print(f"[Tracker] Normalized query: {ascii(temp_query)}")

        clean_query = temp_query.upper()

        # Handle AI / A1 flight number normalization
        alt_query = None
        if "AI-" in clean_query:
            alt_query = clean_query.replace("AI-", "A1-")
        elif "AI" in clean_query:
            alt_query = clean_query.replace("AI", "A1")
        elif "A1-" in clean_query:
            alt_query = clean_query.replace("A1-", "AI-")
        elif "A1" in clean_query:
            alt_query = clean_query.replace("A1", "AI")

        # 1. Resolve Booking/Flight database object
        booking = None
        flight = None

        # Try parsing route text using various separators e.g. "Mumbai to Delhi", "Mumbai -> Delhi", "Mumbai - Delhi", "Mumbai/Delhi"
        # Skip route splitting if the query looks like a flight number (e.g. AA-101) to avoid incorrect splitting on hyphens/spaces.
        is_flight_num = bool(re.match(r'^[A-Z0-9]{2,3}\s*[-]?\s*\d{1,4}$', temp_query, flags=re.IGNORECASE))
        route_parts = []
        if not is_flight_num:
            for sep in [r'\s+to\s+', r'\s*->\s*', r'\s*-\s*', r'\s*/\s*', r'\s*→\s*', r'\s*\u2192\s*']:
                parts = re.split(sep, temp_query, flags=re.IGNORECASE)
                if len(parts) == 2:
                    route_parts = [p.strip() for p in parts]
                    break

        if len(route_parts) == 2:
            origin_query = TrackerService.normalize_city(route_parts[0])
            dest_query = TrackerService.normalize_city(route_parts[1])
            print(f"[Tracker] Route search detected. Origin: '{origin_query}', Destination: '{dest_query}'")
            
            db_query = db.query(Flight).filter(
                Flight.origin_city.ilike(f"%{origin_query}%"),
                Flight.destination_city.ilike(f"%{dest_query}%")
            )
            print(f"[Tracker] SQL query executed for Route: {db_query}")
            flight = db_query.first()
            num_matches = 1 if flight is not None else 0
            print(f"[Tracker] Number of matching flights: {num_matches}")
            if flight:
                print(f"[Tracker] Returned flight: {flight.flight_number} ({flight.origin_city} -> {flight.destination_city})")
            else:
                print(f"[Tracker] No flight found matching route origin/destination: {origin_query} to {dest_query}")

        # Try finding by Booking Reference (PNR)
        if not flight:
            print(f"[Tracker] Searching by Booking PNR/ID...")
            booking_query = db.query(Booking).filter(
                (Booking.booking_reference.ilike(clean_query)) |
                (Booking.booking_reference.ilike(temp_query))
            )
            print(f"[Tracker] SQL query executed for Booking: {booking_query}")
            booking = booking_query.first()

            # Try finding by Booking ID (if query is digit)
            if not booking and clean_query.isdigit():
                booking = db.query(Booking).filter(Booking.id == int(clean_query)).first()
            elif not booking and temp_query.isdigit() and clean_query != temp_query.upper():
                booking = db.query(Booking).filter(Booking.id == int(temp_query)).first()

            if booking:
                # Check owner
                if booking.user_id != user_id:
                    from fastapi import HTTPException, status
                    print(f"[Tracker] Booking owner mismatch: Booking user {booking.user_id} vs current user {user_id}")
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="You are not authorized to track this booking."
                    )
                flight = booking.flight
                if flight:
                    print(f"[Tracker] Booking resolved to flight: {flight.flight_number}")
                else:
                    print(f"[Tracker] Booking found but has no associated flight.")

        # Try finding by Flight Number
        if not flight:
            print(f"[Tracker] Searching by Flight Number...")
            flight_num_query = db.query(Flight).filter(
                (Flight.flight_number.ilike(clean_query)) |
                (Flight.flight_number.ilike(temp_query)) |
                ((Flight.flight_number.ilike(alt_query)) if alt_query else False)
            )
            print(f"[Tracker] SQL query executed for Flight Number: {flight_num_query}")
            flight = flight_num_query.first()
            num_matches = 1 if flight is not None else 0
            print(f"[Tracker] Number of matching flights: {num_matches}")
            if flight:
                print(f"[Tracker] Returned flight: {flight.flight_number} ({flight.origin_city} -> {flight.destination_city})")
            else:
                print(f"[Tracker] No flight found matching Flight Number: {clean_query} / {ascii(temp_query)}")

        # Try finding by partial city name (matches origin or destination)
        if not flight:
            normalized_temp = TrackerService.normalize_city(temp_query)
            print(f"[Tracker] Searching by partial city name: '{clean_query}' or {ascii(temp_query)} (normalized: {ascii(normalized_temp)})...")
            
            city_query = db.query(Flight).filter(
                (Flight.origin_city.ilike(f"%{clean_query}%")) |
                (Flight.destination_city.ilike(f"%{clean_query}%")) |
                (Flight.origin_city.ilike(f"%{temp_query}%")) |
                (Flight.destination_city.ilike(f"%{temp_query}%")) |
                (Flight.origin_city.ilike(f"%{normalized_temp}%")) |
                (Flight.destination_city.ilike(f"%{normalized_temp}%"))
            )
            print(f"[Tracker] SQL query executed for city search: {city_query}")
            flight = city_query.first()
            num_matches = 1 if flight is not None else 0
            print(f"[Tracker] Number of matching flights: {num_matches}")
            if flight:
                print(f"[Tracker] Returned flight: {flight.flight_number} ({flight.origin_city} -> {flight.destination_city})")
            else:
                print(f"[Tracker] No flight found matching partial city name.")

        if not flight:
            print(f"[Tracker] Search failed. No flight or booking matches query: {ascii(query)}")
            return None

        # Unify simulation state under resolved flight number
        sim_key = TrackerService.get_simulation_key(user_id, flight.flight_number)



        # 2. Check if flight is Cancelled
        if flight.status == "Cancelled":
            return {
                "flight_number": flight.flight_number,
                "airline_name": "ShivShakthi Airlines",
                "origin_city": flight.origin_city,
                "destination_city": flight.destination_city,
                "departure_date": flight.departure_date.isoformat(),
                "departure_time": flight.departure_time,
                "arrival_time": flight.arrival_time,
                "current_status": "Cancelled",
                "gate": "N/A",
                "terminal": "N/A",
                "estimated_arrival": "N/A",
                "remaining_time": "N/A",
                "progress_percent": 0.0,
                "aircraft_type": TrackerService.get_aircraft_type(flight.id),
                "pilot_name": TrackerService.get_flight_pilot(flight.id),
                "weather_condition": "N/A",
                "weather_temp": "N/A",
                "estimated_delay": "N/A",
                "timeline": [
                    {"label": "Ticket Booked", "status": "completed"},
                    {"label": "Flight Cancelled", "status": "current", "detail": "Flight cancelled due to operational reasons"}
                ],
                "notifications": ["Flight has been cancelled. Please contact customer service."]
            }

        # 3. Handle tracking simulation state
        now = datetime.now()
        
        # Mapping of DB status to progress percentage
        progress_map = {
            "Scheduled": 0.0,
            "Boarding": 10.0,
            "Gate Closed": 20.0,
            "Taxiing": 30.0,
            "Take Off": 40.0,
            "Cruising": 60.0,
            "In Air": 60.0,
            "Landing": 85.0,
            "Arrived": 100.0,
            "Delayed": 30.0
        }
        
        initial_progress = 30.0
        initial_status = "In Air"
        
        if flight.status != "Available":
            initial_status = flight.status
            initial_progress = progress_map.get(flight.status, 30.0)
        
        if sim_key not in SIMULATION_STATES:
            # Fetch destination weather for integration
            weather = WeatherService.get_city_weather(flight.destination_city, flight.departure_date)
            
            # Seed initial simulation state (starts at 30% progress "In Air" for interactive testing)
            SIMULATION_STATES[sim_key] = {
                "flight_id": flight.id,
                "progress": initial_progress,
                "status": initial_status,
                "last_update": now,
                "gate": "Gate A5",
                "terminal": "Terminal 3",
                "estimated_delay": "5 mins" if flight.status == "Delayed" else "None",
                "weather_condition": weather.get("condition", "Sunny"),
                "weather_temp": f"{weather.get('temp', 26.0)}°C",
                "notifications": [
                    "Ticket verification completed.",
                    "Check-in successfully processed.",
                    f"Flight status updated: {initial_status}"
                ]
            }
        else:
            state = SIMULATION_STATES[sim_key]
            
            # If flight status in DB changed and differs from simulated state status, sync it!
            if flight.status != "Available" and state["status"] != flight.status:
                state["status"] = flight.status
                state["progress"] = progress_map.get(flight.status, state["progress"])
                state["last_update"] = now
                if f"Flight status updated: {flight.status}" not in state["notifications"]:
                    state["notifications"].insert(0, f"Flight status updated: {flight.status}")
            
            # Simulate progression
            last_update = state["last_update"]
            time_elapsed = (now - last_update).total_seconds()
            
            # Increment progress over time (e.g. 5% every 10 seconds of elapsed time)
            if time_elapsed >= 5.0 and state["progress"] < 100.0:
                steps = int(time_elapsed // 5.0)
                state["progress"] = min(100.0, state["progress"] + (4.0 * steps))
                state["last_update"] = now
                
                # Determine status and notifications based on progress only if DB is "Available"
                if flight.status == "Available":
                    prog = state["progress"]
                    if prog < 15.0:
                        state["status"] = "Boarding"
                    elif prog < 25.0:
                        state["status"] = "Departed"
                        if "Flight departed successfully." not in state["notifications"]:
                            state["notifications"].insert(0, "Flight departed successfully.")
                    elif prog < 80.0:
                        state["status"] = "In Air"
                        if prog >= 55.0 and "Gate changed to A12." not in state["notifications"]:
                            state["notifications"].insert(0, "Gate changed to A12.")
                            state["gate"] = "Gate A12" # simulate dynamic gate change notification!
                        if "Weather is clear." not in state["notifications"] and state["weather_condition"] in ["Sunny", "Cloudy"]:
                            state["notifications"].insert(0, "Weather is clear at destination.")
                    elif prog < 95.0:
                        state["status"] = "Landing"
                        if "Landing in 15 minutes." not in state["notifications"]:
                            state["notifications"].insert(0, "Landing in 15 minutes.")
                    else:
                        state["status"] = "Arrived"
                        if "Welcome to destination! Flight landed." not in state["notifications"]:
                            state["notifications"].insert(0, "Welcome to destination! Flight landed.")

        # Resolve state details
        state = SIMULATION_STATES[sim_key]
        progress_val = state["progress"]
        status_val = state["status"]
        
        # Calculate timeline entries dynamically
        timeline = [
            {"label": "Ticket Booked", "status": "completed", "detail": "Confirmed"},
            {"label": "Check-in Open", "status": "completed", "detail": "Completed online"},
            {"label": "Security Completed", "status": "completed", "detail": "Clear"},
            {"label": "Boarding Started", "status": "completed", "detail": "Gate Closed"}
        ]
        
        if progress_val < 15.0:
            timeline.append({"label": "Flight Departed", "status": "upcoming", "detail": "Waiting"})
            timeline.append({"label": "Flying", "status": "upcoming"})
            timeline.append({"label": "Arrived", "status": "upcoming"})
        elif progress_val < 25.0:
            timeline.append({"label": "Flight Departed", "status": "completed", "detail": "Taxied"})
            timeline.append({"label": "Flying", "status": "upcoming"})
            timeline.append({"label": "Arrived", "status": "upcoming"})
        elif progress_val < 80.0:
            timeline.append({"label": "Flight Departed", "status": "completed"})
            timeline.append({"label": "Flying", "status": "current", "detail": f"Cruising over midways ({int(progress_val)}% complete)"})
            timeline.append({"label": "Arrived", "status": "upcoming"})
        elif progress_val < 95.0:
            timeline.append({"label": "Flight Departed", "status": "completed"})
            timeline.append({"label": "Flying", "status": "completed"})
            timeline.append({"label": "Landing Approach", "status": "current", "detail": "Final descent"})
            timeline.append({"label": "Arrived", "status": "upcoming"})
        else:
            timeline.append({"label": "Flight Departed", "status": "completed"})
            timeline.append({"label": "Flying", "status": "completed"})
            timeline.append({"label": "Arrived", "status": "completed", "detail": "At Gate"})

        # Estimate remaining flight time (assume 2 hour flight duration for simulation)
        total_duration_minutes = 135  # 2h 15m
        remaining_minutes = max(0, int(total_duration_minutes * (1.0 - (progress_val / 100.0))))
        
        if remaining_minutes > 0:
            hours = remaining_minutes // 60
            mins = remaining_minutes % 60
            remaining_time_str = f"{hours}h {mins}m" if hours > 0 else f"{mins} mins"
        else:
            remaining_time_str = "0 mins"
            
        # Estimated Arrival Time calculation
        try:
            dep_hour, dep_min = map(int, flight.departure_time.split(":"))
            arrival_mins = (dep_hour * 60 + dep_min) + total_duration_minutes
            est_hour = (arrival_mins // 60) % 24
            est_min = arrival_mins % 60
            estimated_arrival_str = f"{est_hour:02d}:{est_min:02d}"
        except Exception:
            estimated_arrival_str = flight.arrival_time

        return {
            "flight_number": flight.flight_number,
            "airline_name": "ShivShakthi Airlines",
            "origin_city": flight.origin_city,
            "destination_city": flight.destination_city,
            "departure_date": flight.departure_date.isoformat(),
            "departure_time": flight.departure_time,
            "arrival_time": flight.arrival_time,
            "current_status": status_val,
            "gate": state["gate"],
            "terminal": state["terminal"],
            "estimated_arrival": estimated_arrival_str,
            "remaining_time": remaining_time_str,
            "progress_percent": round(progress_val, 1),
            "aircraft_type": TrackerService.get_aircraft_type(flight.id),
            "pilot_name": TrackerService.get_flight_pilot(flight.id),
            "weather_condition": state["weather_condition"],
            "weather_temp": state["weather_temp"],
            "estimated_delay": state["estimated_delay"],
            "timeline": timeline,
            "notifications": state["notifications"]
        }
