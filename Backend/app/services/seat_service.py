import hashlib
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models.booking import Booking

class SeatService:
    @staticmethod
    def get_deterministic_status(seat_number: str, flight_id: int, db_booked_seats: List[str]) -> str:
        """
        Determines seat availability. Combines database bookings with 
        a deterministic hash fallback for realistic mock occupancy.
        """
        if seat_number in db_booked_seats:
            return "Booked"
            
        # Deterministic seed based on flight ID and seat number
        seed = f"{flight_id}-{seat_number}"
        hasher = int(hashlib.md5(seed.encode('utf-8')).hexdigest(), 16)
        
        # ~30% booked
        if hasher % 4 == 0:
            return "Booked"
        # ~7% blocked
        elif hasher % 15 == 0:
            return "Blocked"
            
        return "Available"

    @staticmethod
    def calculate_comfort_score(seat_class: str, seat_type: str, row: int) -> float:
        """
        Calculates a comfort score out of 10.
        """
        if seat_class == "Business":
            # Business class is highly comfortable
            return round(9.2 + (row % 8) / 10.0, 1)
        
        # Economy options
        base = 6.0
        if "Legroom" in seat_type:
            base = 8.5
        elif "Window" in seat_type:
            base = 7.5
        elif "Aisle" in seat_type:
            base = 7.2
            
        # Middle seat penalty
        if "Middle" in seat_type:
            base -= 0.5
            
        # Subtract slightly for back row
        if row >= 18:
            base -= 0.3
            
        return round(base, 1)

    @staticmethod
    def get_seat_layout(db: Session, flight_id: int, preference: Optional[str] = None) -> Dict[str, Any]:
        """
        Generates the full seat layout (Business + Economy), calculates dynamic pricing offsets, 
        and marks recommended seats based on passenger preferences.
        """
        # Fetch actual bookings from DB to map Booked status
        db_bookings = db.query(Booking).filter(
            Booking.flight_id == flight_id,
            Booking.booking_status == "Confirmed",
            Booking.seat_number.isnot(None)
        ).all()
        
        db_booked_seats = [b.seat_number for b in db_bookings]
        
        seats: List[Dict[str, Any]] = []
        
        # 1. Generate Business Class Seats (Rows 1-4, Letters A, B, C, D)
        for row in range(1, 5):
            for letter in ["A", "B", "C", "D"]:
                seat_num = f"{row}{letter}"
                seat_type = "Window" if letter in ["A", "D"] else "Aisle"
                status = SeatService.get_deterministic_status(seat_num, flight_id, db_booked_seats)
                
                seats.append({
                    "seat_number": seat_num,
                    "row": row,
                    "letter": letter,
                    "seat_class": "Business",
                    "seat_type": f"Business {seat_type}",
                    "price_offset": 3000.0,
                    "status": status,
                    "specs": {
                        "extra_legroom": True,
                        "window": letter in ["A", "D"],
                        "aisle": letter in ["B", "C"],
                        "power_outlet": True,
                        "usb_charging": True,
                        "reclining_seat": True
                    },
                    "comfort_score": SeatService.calculate_comfort_score("Business", seat_type, row),
                    "reasons": ["Premium Cabin", "Flat Bed seat", "Complimentary Dining", "Priority Exit"]
                })

        # 2. Generate Economy Class Seats (Rows 5-20, Letters A, B, C, D, E, F)
        for row in range(5, 21):
            is_exit_row = (row == 12)
            for letter in ["A", "B", "C", "D", "E", "F"]:
                seat_num = f"{row}{letter}"
                
                # Determine seat properties
                if letter in ["A", "F"]:
                    seat_type = "Window"
                    price_offset = 200.0
                elif letter in ["C", "D"]:
                    seat_type = "Aisle"
                    price_offset = 150.0
                else:
                    seat_type = "Middle"
                    price_offset = 0.0
                    
                if is_exit_row:
                    seat_type = "Extra Legroom"
                    price_offset = 600.0
                    
                status = SeatService.get_deterministic_status(seat_num, flight_id, db_booked_seats)
                
                specs = {
                    "extra_legroom": is_exit_row,
                    "window": letter in ["A", "F"],
                    "aisle": letter in ["C", "D"],
                    "power_outlet": is_exit_row or row <= 10,
                    "usb_charging": True,
                    "reclining_seat": not (row == 11) # Seat row in front of exit row usually doesn't recline
                }
                
                reasons = []
                if letter in ["A", "F"]: reasons.append("Window View")
                if letter in ["C", "D"]: reasons.append("Direct Aisle Access")
                if is_exit_row: reasons.append("Maximum Legroom")
                if specs["power_outlet"]: reasons.append("AC Power Outlet")
                if specs["reclining_seat"]: reasons.append("Fully Reclining")
                
                seats.append({
                    "seat_number": seat_num,
                    "row": row,
                    "letter": letter,
                    "seat_class": "Economy",
                    "seat_type": seat_type,
                    "price_offset": price_offset,
                    "status": status,
                    "specs": specs,
                    "comfort_score": SeatService.calculate_comfort_score("Economy", seat_type, row),
                    "reasons": reasons
                })

        # 3. Apply Recommendation Engine
        recommended_seats: List[str] = []
        if preference:
            available_seats = [s for s in seats if s["status"] == "Available"]
            scored_seats = []
            
            for s in available_seats:
                score = 0
                reasons_to_add = []
                
                # Rule-based scoring
                if preference == "Cheapest Seat":
                    if s["price_offset"] == 0:
                        score += 10
                        reasons_to_add.append("Lowest Fare (+$0)")
                elif preference == "Window Seat":
                    if s["specs"]["window"]:
                        score += 10
                        reasons_to_add.append("Window lover favorite")
                elif preference == "Aisle Seat":
                    if s["specs"]["aisle"]:
                        score += 10
                        reasons_to_add.append("Direct aisle access")
                elif preference == "Extra Legroom":
                    if s["specs"]["extra_legroom"] or s["seat_class"] == "Business":
                        score += 10
                        reasons_to_add.append("Extra knee space")
                elif preference == "Near Front":
                    if s["row"] <= 7:
                        score += (10 - s["row"]) # Higher score for lower row numbers
                        reasons_to_add.append("Near the front cabin")
                elif preference == "Near Exit":
                    if s["row"] == 12 or s["row"] == 1:
                        score += 10
                        reasons_to_add.append("Close to cabin exit doors")
                elif preference == "Quiet Area":
                    if s["row"] in [3, 4, 7, 8, 9]:
                        score += 8
                        reasons_to_add.append("Quiet zone (away from engines/toilets)")
                elif preference == "Avoid Engine Noise":
                    if s["row"] <= 8 or s["row"] >= 18:
                        score += 8
                        reasons_to_add.append("Shielded from loud engine wings")
                elif preference == "Near Washroom":
                    if s["row"] in [5, 6, 19, 20]:
                        score += 8
                        reasons_to_add.append("Close to lavatories")
                elif preference in ["Family Seating", "Couple Seating"]:
                    # Score adjacent seat clusters (excluding aisle separation)
                    row_seats = [other for other in available_seats if other["row"] == s["row"]]
                    adjacent_count = 0
                    for other in row_seats:
                        if other["seat_number"] != s["seat_number"]:
                            diff = abs(ord(other["letter"]) - ord(s["letter"]))
                            if diff == 1 and not (sorted([other["letter"], s["letter"]]) == ["C", "D"]):
                                adjacent_count += 1
                                
                    if adjacent_count >= (2 if preference == "Family Seating" else 1):
                        score += 15
                        reasons_to_add.append("Adjacent side-by-side seats available")


                if score > 0:
                    scored_seats.append((s, score, reasons_to_add))
            
            # Sort by score descending, then by comfort score descending
            scored_seats.sort(key=lambda x: (x[1], x[0]["comfort_score"]), reverse=True)
            
            # Select top 3 seats to mark as Recommended
            top_recs = scored_seats[:3]
            for s_tuple in top_recs:
                seat_ref = s_tuple[0]
                seat_ref["status"] = "Recommended"
                # Prepend the preference reason to reasons list
                seat_ref["reasons"] = s_tuple[2] + seat_ref["reasons"]
                recommended_seats.append(seat_ref["seat_number"])

        # 4. Count Occupancy Stats
        avail_count = sum(1 for s in seats if s["status"] in ["Available", "Recommended"])
        booked_count = sum(1 for s in seats if s["status"] == "Booked")
        rec_count = len(recommended_seats)
        
        return {
            "seats": seats,
            "occupancy": {
                "available": avail_count,
                "booked": booked_count,
                "recommended": rec_count
            },
            "recommended_seats": recommended_seats
        }
