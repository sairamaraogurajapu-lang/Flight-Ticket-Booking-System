import re
from datetime import date, timedelta, datetime
from sqlalchemy.orm import Session
from app.models.flight import Flight

class AIService:
    @staticmethod
    def parse_query(query: str, db: Session):
        """
        Parses user natural language query into structured trip parameters:
        - origin_city (str)
        - destination_city (str)
        - travel_date (date)
        - preferred_time (str) - "morning", "afternoon", "evening", "night"
        - budget (float)
        """
        query_lower = query.lower()
        
        origin = None
        destination = None
        travel_date = None
        pref_time = None
        budget = None

        # 1. Extract budget
        # Handles: under 6000, max 500, below 25000, under ₹6000, under $300, under rs 4000
        budget_match = re.search(r'(?:under|below|max|maximum|budget|rs|inr|₹|\$)\s*(\d+(?:\.\d+)?)', query_lower)
        if budget_match:
            try:
                budget = float(budget_match.group(1))
            except ValueError:
                pass

        # 2. Extract preferred time of day
        if "morning" in query_lower:
            pref_time = "morning"
        elif "afternoon" in query_lower:
            pref_time = "afternoon"
        elif "evening" in query_lower:
            pref_time = "evening"
        elif "night" in query_lower or "midnight" in query_lower:
            pref_time = "night"

        # 3. Extract dates
        today_date = date.today()
        if "tomorrow" in query_lower:
            travel_date = today_date + timedelta(days=1)
        elif "day after tomorrow" in query_lower:
            travel_date = today_date + timedelta(days=2)
        elif "today" in query_lower:
            travel_date = today_date
        else:
            # Check for day names (e.g., "next monday", "on Friday")
            days_of_week = {
                "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
                "friday": 4, "saturday": 5, "sunday": 6
            }
            found_day = None
            for day_name, day_code in days_of_week.items():
                if day_name in query_lower:
                    found_day = day_code
                    break
            
            if found_day is not None:
                current_weekday = today_date.weekday()
                days_ahead = found_day - current_weekday
                if days_ahead <= 0: # Already passed this week or today, look next week
                    days_ahead += 7
                travel_date = today_date + timedelta(days=days_ahead)
            else:
                # Look for date format YYYY-MM-DD or DD-MM-YYYY
                date_match = re.search(r'(\d{4})[-/](\d{2})[-/](\d{2})', query_lower)
                if date_match:
                    try:
                        travel_date = date(int(date_match.group(1)), int(date_match.group(2)), int(date_match.group(3)))
                    except ValueError:
                        pass
                else:
                    date_match_reverse = re.search(r'(\d{2})[-/](\d{2})[-/](\d{4})', query_lower)
                    if date_match_reverse:
                        try:
                            travel_date = date(int(date_match_reverse.group(3)), int(date_match_reverse.group(2)), int(date_match_reverse.group(1)))
                        except ValueError:
                            pass

        # 4. Extract origin and destination
        # We query the database to obtain all distinct cities in the system.
        # This helps us perform precise matches regardless of typing variations.
        db_origins = db.query(Flight.origin_city).distinct().all()
        db_destinations = db.query(Flight.destination_city).distinct().all()
        
        cities = list(set([o[0] for o in db_origins] + [d[0] for d in db_destinations]))
        
        # Look for structures like "from [City] to [City]"
        from_to_match = re.search(r'from\s+([a-zA-Z\s\-\.]+?)\s+(?:to|towards|for)\s+([a-zA-Z\s\-\.]+?)(?:\s+|$|\d|under|tomorrow|today|evening|morning)', query_lower)
        
        if from_to_match:
            candidate_origin = from_to_match.group(1).strip()
            candidate_dest = from_to_match.group(2).strip()
            
            # Match candidates against known cities
            for city in cities:
                if city.lower() == candidate_origin:
                    origin = city
                if city.lower() == candidate_dest:
                    destination = city

        # Fallback: if from-to pattern not found, scan keywords for any known cities
        if not origin or not destination:
            found_cities = []
            for city in cities:
                # Find occurrences of city name as whole words
                if re.search(r'\b' + re.escape(city.lower()) + r'\b', query_lower):
                    found_cities.append(city)
            
            # Guess origin and destination based on sentence position or from/to keywords
            if len(found_cities) >= 2:
                # Check which one appears first or near "from"/"to"
                city_positions = {c: query_lower.find(c.lower()) for c in found_cities}
                sorted_by_pos = sorted(found_cities, key=lambda c: city_positions[c])
                
                # If "to [city]" is near one of them, designate it as destination
                to_index = query_lower.find("to ")
                if to_index != -1:
                    dists = {c: abs(city_positions[c] - to_index) for c in found_cities}
                    guessed_dest = min(found_cities, key=lambda c: dists[c])
                    destination = guessed_dest
                    
                    # Origin is the other one
                    other_cities = [c for c in found_cities if c != destination]
                    if other_cities:
                        origin = other_cities[0]
                else:
                    origin = sorted_by_pos[0]
                    destination = sorted_by_pos[1]
            elif len(found_cities) == 1:
                # If only one city is found, check if it's destination
                to_index = query_lower.find("to ")
                if to_index != -1 and query_lower.find(found_cities[0].lower()) > to_index:
                    destination = found_cities[0]
                else:
                    origin = found_cities[0]

        return {
            "origin_city": origin,
            "destination_city": destination,
            "travel_date": travel_date,
            "preferred_time": pref_time,
            "budget": budget
        }

    @staticmethod
    def get_recommendations(query: str, db: Session):
        """
        Parses query, filters active flights, scores and ranks them.
        Returns recommendations with match scores and explanations.
        """
        params = AIService.parse_query(query, db)
        origin = params["origin_city"]
        destination = params["destination_city"]
        travel_date = params["travel_date"]
        pref_time = params["preferred_time"]
        budget = params["budget"]

        # Base query for available flights
        flights_query = db.query(Flight).filter(Flight.status == "Available", Flight.available_seats > 0)
        
        # Strict route filter if both origin and destination are parsed
        if origin and destination:
            flights_query = flights_query.filter(
                Flight.origin_city.ilike(origin),
                Flight.destination_city.ilike(destination)
            )
        elif origin:
            flights_query = flights_query.filter(Flight.origin_city.ilike(origin))
        elif destination:
            flights_query = flights_query.filter(Flight.destination_city.ilike(destination))

        flights = flights_query.all()
        recommendations = []

        for flight in flights:
            score = 60 # Base score for matching routing
            explanations = []

            # 1. Date Scoring
            if travel_date:
                # If flight departure date matches requested date
                if flight.departure_date == travel_date:
                    score += 20
                    explanations.append(f"Departs exactly on your preferred date ({flight.departure_date.strftime('%d %b %Y')}).")
                else:
                    # Deduct score if date was specified but doesn't match
                    days_diff = abs((flight.departure_date - travel_date).days)
                    if days_diff <= 3:
                        score -= (days_diff * 5)
                        explanations.append(f"Departs {days_diff} days close to your target date.")
                    else:
                        score -= 30
                        explanations.append("Date falls outside your primary range.")
            
            # 2. Budget Scoring
            if budget:
                if flight.price <= budget:
                    score += 15
                    saved = budget - flight.price
                    if saved > 0:
                        explanations.append(f"Within budget! Saves you ₹{saved:.2f}.")
                    else:
                        explanations.append("Fits your budget constraint perfectly.")
                    
                    # Highlight extra cheap flights
                    if flight.price <= budget * 0.75:
                        score += 5
                        explanations.append("Exceptional bargain price.")
                else:
                    over_budget = flight.price - budget
                    score -= min(30, int((over_budget / budget) * 20))
                    explanations.append(f"Over budget by ₹{over_budget:.2f}.")
            
            # 3. Departure Time Scoring
            # Define time windows
            # morning: 05:00 - 12:00, afternoon: 12:00 - 17:00, evening: 17:00 - 21:00, night: 21:00 - 05:00
            try:
                dep_time = datetime.strptime(flight.departure_time, "%H:%M").time()
                flight_tod = None
                
                if dep_time >= datetime.strptime("05:00", "%H:%M").time() and dep_time < datetime.strptime("12:00", "%H:%M").time():
                    flight_tod = "morning"
                elif dep_time >= datetime.strptime("12:00", "%H:%M").time() and dep_time < datetime.strptime("17:00", "%H:%M").time():
                    flight_tod = "afternoon"
                elif dep_time >= datetime.strptime("17:00", "%H:%M").time() and dep_time < datetime.strptime("21:00", "%H:%M").time():
                    flight_tod = "evening"
                else:
                    flight_tod = "night"

                if pref_time:
                    if flight_tod == pref_time:
                        score += 15
                        explanations.append(f"Matches preferred {pref_time} departure ({flight.departure_time}).")
                    else:
                        score -= 5
            except Exception:
                pass

            # 4. Seats availability bonus
            if flight.available_seats <= 5:
                explanations.append(f"Urgent: Only {flight.available_seats} seats left!")
            elif flight.available_seats > 20:
                score += 5
                explanations.append("Excellent seat availability.")

            # Normalization of scores
            score = max(10, min(100, score))

            recommendations.append({
                "flight": flight,
                "score": score,
                "explanations": explanations
            })

        # Rank by score (descending)
        recommendations = sorted(recommendations, key=lambda x: x["score"], reverse=True)

        return {
            "parsed_criteria": {
                "origin_city": origin,
                "destination_city": destination,
                "travel_date": travel_date.strftime("%Y-%m-%d") if travel_date else None,
                "preferred_time": pref_time,
                "budget": budget
            },
            "recommendations": [
                {
                    "id": rec["flight"].id,
                    "flight_number": rec["flight"].flight_number,
                    "origin_city": rec["flight"].origin_city,
                    "destination_city": rec["flight"].destination_city,
                    "departure_date": rec["flight"].departure_date.strftime("%Y-%m-%d"),
                    "departure_time": rec["flight"].departure_time,
                    "arrival_time": rec["flight"].arrival_time,
                    "total_seats": rec["flight"].total_seats,
                    "available_seats": rec["flight"].available_seats,
                    "price": rec["flight"].price,
                    "status": rec["flight"].status,
                    "score": rec["score"],
                    "explanations": rec["explanations"]
                }
                for rec in recommendations[:5] # Return top 5 recommendations
            ]
        }
