from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Dict, Any, List
from datetime import date, datetime
from app.models.crew import Crew, FlightCrewAssignment, CrewFlightChecklist, CrewEmergencyLog, CrewNotification
from app.models.flight import Flight
from app.models.user import User
from app.models.booking import Booking, BookingPassenger
from app.schemas.crew import CrewCreate, CrewUpdate, CrewFlightChecklistUpdate, CrewEmergencyLogCreate
from app.utils.security import get_password_hash
from app.services.weather_service import WeatherService
from app.models.pilot import Pilot

class CrewService:
    @staticmethod
    def get_crew(db: Session, crew_id: int) -> Crew:
        crew = db.query(Crew).filter(Crew.id == crew_id).first()
        if not crew:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Crew member with ID {crew_id} not found."
            )
        return crew

    @staticmethod
    def get_crew_by_email(db: Session, email: str) -> Crew:
        crew = db.query(Crew).filter(Crew.email == email).first()
        if not crew:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Crew member with email {email} not found."
            )
        return crew

    @staticmethod
    def get_all_crews(db: Session) -> List[Crew]:
        return db.query(Crew).all()

    @staticmethod
    def create_crew(db: Session, crew_data: CrewCreate) -> Crew:
        # Check if user already exists
        user = db.query(User).filter(User.email == crew_data.email).first()
        if user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User account with this email already exists."
            )
        
        # Create user account
        user = User(
            full_name=crew_data.crewName,
            email=crew_data.email,
            password_hash=get_password_hash(crew_data.password or "crewpassword"),
            role="Crew"
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # Create Crew profile
        crew = Crew(
            user_id=user.id,
            crewName=crew_data.crewName,
            employeeId=crew_data.employeeId,
            email=crew_data.email,
            phone=crew_data.phone,
            gender=crew_data.gender,
            experience=crew_data.experience,
            languagesKnown=crew_data.languagesKnown,
            baseAirport=crew_data.baseAirport,
            emergencyContact=crew_data.emergencyContact,
            status="Available",
            profilePhoto=crew_data.profilePhoto
        )
        db.add(crew)
        db.commit()
        db.refresh(crew)
        return crew

    @staticmethod
    def update_crew(db: Session, crew_id: int, crew_data: CrewUpdate) -> Crew:
        crew = CrewService.get_crew(db, crew_id)
        
        update_dict = crew_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(crew, key, value)
            
        db.commit()
        db.refresh(crew)
        return crew

    @staticmethod
    def delete_crew(db: Session, crew_id: int) -> bool:
        crew = db.query(Crew).filter(Crew.id == crew_id).first()
        if not crew:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Crew member with ID {crew_id} not found."
            )
        
        # Delete user if exists
        if crew.user_id:
            user = db.query(User).filter(User.id == crew.user_id).first()
            if user:
                db.delete(user)
        db.delete(crew)
        db.commit()
        return True

    @staticmethod
    def assign_crew(db: Session, flight_id: int, crew_id: int, position: str) -> FlightCrewAssignment:
        crew = CrewService.get_crew(db, crew_id)
        flight = db.query(Flight).filter(Flight.id == flight_id).first()
        if not flight:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Flight with ID {flight_id} not found."
            )
        
        # Check if already assigned
        existing = db.query(FlightCrewAssignment).filter(
            FlightCrewAssignment.flight_id == flight_id,
            FlightCrewAssignment.crew_id == crew_id
        ).first()
        
        if existing:
            existing.position = position
            db.commit()
            db.refresh(existing)
            return existing

        assignment = FlightCrewAssignment(
            flight_id=flight_id,
            crew_id=crew_id,
            position=position
        )
        db.add(assignment)
        
        crew.status = "Assigned"
        
        # Add assignment notification
        notif = CrewNotification(
            crew_id=crew.id,
            title="Flight Roster Assignment",
            message=f"You have been assigned as {position} on Flight {flight.flight_number} ({flight.origin_city} ➔ {flight.destination_city}).",
            type="Assignment"
        )
        db.add(notif)
        db.commit()
        return assignment

    @staticmethod
    def remove_crew(db: Session, flight_id: int, crew_id: int) -> bool:
        assignment = db.query(FlightCrewAssignment).filter(
            FlightCrewAssignment.flight_id == flight_id,
            FlightCrewAssignment.crew_id == crew_id
        ).first()
        
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Crew assignment not found for this flight."
            )
        
        db.delete(assignment)
        
        # Reset crew status if no other active assignments
        crew = CrewService.get_crew(db, crew_id)
        active_assignments = db.query(FlightCrewAssignment).filter(FlightCrewAssignment.crew_id == crew_id).all()
        if len(active_assignments) <= 1: # including the one we just deleted (session not committed yet)
            crew.status = "Available"
            
        db.commit()
        return True

    @staticmethod
    def get_assigned_flights(db: Session, crew_id: int) -> List[Dict[str, Any]]:
        crew = CrewService.get_crew(db, crew_id)
        assignments = db.query(FlightCrewAssignment).filter(FlightCrewAssignment.crew_id == crew.id).all()
        
        results = []
        for ass in assignments:
            f = ass.flight
            pilot_name = "TBD"
            if f.assigned_pilot_id:
                pilot = db.query(Pilot).filter(Pilot.id == f.assigned_pilot_id).first()
                if pilot:
                    pilot_name = pilot.pilotName
            
            results.append({
                "flight_id": f.id,
                "crew_id": crew.id,
                "position": ass.position,
                "flight_number": f.flight_number,
                "origin_city": f.origin_city,
                "destination_city": f.destination_city,
                "departure_date": f.departure_date.isoformat(),
                "departure_time": f.departure_time,
                "arrival_time": f.arrival_time,
                "aircraft_type": f.aircraft_type if hasattr(f, 'aircraft_type') else "Airbus A320neo",
                "gate": f.gate if hasattr(f, 'gate') else "Gate A5",
                "terminal": f.terminal if hasattr(f, 'terminal') else "Terminal 3",
                "captain_name": pilot_name,
                "co_pilot_name": "First Officer David Miller",
                "status": f.status
            })
        return results

    @staticmethod
    def get_flight_checklist(db: Session, flight_id: int) -> CrewFlightChecklist:
        checklist = db.query(CrewFlightChecklist).filter(CrewFlightChecklist.flight_id == flight_id).first()
        if not checklist:
            checklist = CrewFlightChecklist(
                flight_id=flight_id,
                cabin_ready=False,
                safety_checked=False,
                doors_closed=False,
                passengers_boarded=False,
                seatbelts_verified=False,
                announcement_done=False
            )
            db.add(checklist)
            db.commit()
            db.refresh(checklist)
        return checklist

    @staticmethod
    def update_flight_checklist(db: Session, flight_id: int, checklist_data: CrewFlightChecklistUpdate) -> CrewFlightChecklist:
        checklist = CrewService.get_flight_checklist(db, flight_id)
        
        update_dict = checklist_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(checklist, key, value)
            
        db.commit()
        db.refresh(checklist)
        return checklist

    @staticmethod
    def submit_emergency_log(db: Session, crew_id: int, emergency_data: CrewEmergencyLogCreate) -> CrewEmergencyLog:
        crew = CrewService.get_crew(db, crew_id)
        
        log = CrewEmergencyLog(
            crew_id=crew.id,
            flight_id=emergency_data.flight_id,
            alert_type=emergency_data.alert_type,
            description=emergency_data.description,
            resolved=False
        )
        db.add(log)
        
        # Add notifications for operators
        admin_notif = CrewNotification(
            crew_id=None,
            title=f"CABIN EMERGENCY: {emergency_data.alert_type}",
            message=f"Crew {crew.crewName} reported emergency on flight ID {emergency_data.flight_id or 'N/A'}: {emergency_data.description}",
            type="Medical"
        )
        db.add(admin_notif)
        
        # Update crew status to Off Duty or similar
        crew.status = "Off Duty"
        
        db.commit()
        db.refresh(log)
        return log

    @staticmethod
    def get_crew_notifications(db: Session, crew_id: int) -> List[CrewNotification]:
        return db.query(CrewNotification).filter(
            (CrewNotification.crew_id == crew_id) | (CrewNotification.crew_id == None)
        ).order_by(CrewNotification.created_at.desc()).all()

    @staticmethod
    def mark_notification_read(db: Session, notification_id: int) -> CrewNotification:
        notif = db.query(CrewNotification).filter(CrewNotification.id == notification_id).first()
        if notif:
            notif.read = True
            db.commit()
            db.refresh(notif)
        return notif

    @staticmethod
    def get_passenger_manifest(db: Session, flight_id: int) -> List[Dict[str, Any]]:
        bookings = db.query(Booking).filter(
            Booking.flight_id == flight_id,
            Booking.booking_status == "Confirmed"
        ).all()
        
        results = []
        for b in bookings:
            # Primary passenger
            med = b.medical_profile or {}
            med_notes = []
            assistance = []
            
            if med.get("allergies") or med.get("allergy"):
                med_notes.append(f"Allergies: {med.get('allergies', 'Yes')}")
            if med.get("diabetic") or med.get("diabetes"):
                med_notes.append("Diabetic")
            if med.get("wheelchair") or med.get("wheelchair_assistance"):
                assistance.append("Wheelchair Assistance")
            if med.get("oxygen_assistance"):
                assistance.append("Oxygen Assistance")
            if med.get("pregnant_passenger"):
                assistance.append("Pregnancy Care")
            if med.get("assistance_required"):
                assistance.append("Special Assistance")
                
            results.append({
                "id": f"P-{b.id}",
                "name": b.passenger_name,
                "seat_number": b.seat_number or "12B",
                "ticket_number": b.booking_reference,
                "meal_preference": b.meal_preference or "Standard",
                "medical_notes": ", ".join(med_notes) if med_notes else "None",
                "special_assistance": ", ".join(assistance) if assistance else "None",
                "family_group": b.booking_reference,
                "boarding_status": "Boarded" if b.id % 2 == 0 else "Not Boarded",
                "age": b.passenger_age,
                "gender": b.passenger_gender
            })
            
            # Additional passengers on this booking
            for p in b.passengers:
                p_med = p.medical_profile or {}
                p_med_notes = []
                p_assistance = []
                
                if p_med.get("allergies") or p_med.get("allergy"):
                    p_med_notes.append(f"Allergies: {p_med.get('allergies', 'Yes')}")
                if p_med.get("diabetic") or p_med.get("diabetes"):
                    p_med_notes.append("Diabetic")
                if p_med.get("wheelchair") or p_med.get("wheelchair_assistance"):
                    p_assistance.append("Wheelchair Assistance")
                if p_med.get("oxygen_assistance"):
                    p_assistance.append("Oxygen Assistance")
                if p_med.get("pregnant_passenger"):
                    p_assistance.append("Pregnancy Care")
                if p_med.get("assistance_required"):
                    p_assistance.append("Special Assistance")
                    
                results.append({
                    "id": f"P-{b.id}-{p.id}",
                    "name": p.passenger_name,
                    "seat_number": p.seat_number or "12C",
                    "ticket_number": b.booking_reference,
                    "meal_preference": p.meal_preference or "Standard",
                    "medical_notes": ", ".join(p_med_notes) if p_med_notes else "None",
                    "special_assistance": ", ".join(p_assistance) if p_assistance else "None",
                    "family_group": b.booking_reference,
                    "boarding_status": "Boarded" if p.id % 2 == 0 else "Not Boarded",
                    "age": p.passenger_age,
                    "gender": p.passenger_gender
                })
                
        return results

    @staticmethod
    def get_dashboard_summary(db: Session, crew_id: int) -> Dict[str, Any]:
        crew = CrewService.get_crew(db, crew_id)
        
        # Get assigned flights
        flights = CrewService.get_assigned_flights(db, crew.id)
        
        today = date.today().isoformat()
        today_flights_count = 0
        upcoming_flights_count = 0
        completed_flights_count = 0
        total_flying_hours = 0.0
        
        active_flight = None
        
        for f in flights:
            status_val = f["status"]
            # Spacing duration check
            try:
                dep_h, dep_m = map(int, f["departure_time"].split(':'))
                arr_h, arr_m = map(int, f["arrival_time"].split(':'))
                diff = (arr_h * 60 + arr_m) - (dep_h * 60 + dep_m)
                if diff < 0:
                    diff += 24 * 60
                hours = diff / 60.0
            except Exception:
                hours = 2.0
                
            if status_val in ["Arrived", "Completed"]:
                completed_flights_count += 1
                total_flying_hours += hours
            
            # Count today's flights regardless of status
            if f["departure_date"] == today:
                today_flights_count += 1
                if status_val not in ["Arrived", "Completed", "Cancelled"]:
                    active_flight = f
            elif f["departure_date"] > today:
                upcoming_flights_count += 1
                
        # Resolve current active status
        current_active = active_flight
        if not current_active:
            today_flights = [f for f in flights if f["departure_date"] == today]
            upcoming_flights = [f for f in flights if f["departure_date"] > today]
            if today_flights:
                current_active = today_flights[0]
            elif upcoming_flights:
                current_active = upcoming_flights[0]
            elif flights:
                current_active = flights[0]
                
        if crew.status == "Off Duty":
            current_status = "Off Duty"
        else:
            if current_active:
                if current_active["status"] == "Scheduled":
                    current_status = "Assigned"
                else:
                    current_status = current_active["status"]
            else:
                current_status = "Off Duty"
            
        # Keep crew status in database synchronized
        if crew.status != current_status:
            crew.status = current_status
            db.commit()
            
        # Meal and medical manifests for active flight
        meal_summary = {m: 0 for m in ["Vegetarian", "Vegan", "Jain", "Diabetic", "Low Sodium", "Child Meal", "Halal", "Kosher", "Standard"]}
        medical_alerts = {a: 0 for a in ["Wheelchair", "Oxygen", "Diabetes", "Allergy", "Elderly", "Infant", "Pregnancy"]}
        
        if active_flight:
            manifest = CrewService.get_passenger_manifest(db, active_flight["flight_id"])
            for p in manifest:
                # Meals count
                p_meal = p["meal_preference"].strip()
                if p_meal in meal_summary:
                    meal_summary[p_meal] += 1
                else:
                    meal_summary["Standard"] += 1
                    
                # Medical alerts count
                age = p["age"]
                med_notes = p["medical_notes"].lower()
                assistance = p["special_assistance"].lower()
                
                if "wheelchair" in assistance:
                    medical_alerts["Wheelchair"] += 1
                if "oxygen" in assistance:
                    medical_alerts["Oxygen"] += 1
                if "diabetic" in med_notes or "diabetes" in med_notes:
                    medical_alerts["Diabetes"] += 1
                if "allergy" in med_notes or "allergies" in med_notes:
                    medical_alerts["Allergy"] += 1
                if age >= 60:
                    medical_alerts["Elderly"] += 1
                if age < 2:
                    medical_alerts["Infant"] += 1
                if "pregnancy" in assistance or "pregnant" in assistance:
                    medical_alerts["Pregnancy"] += 1
 
        notifications = CrewService.get_crew_notifications(db, crew.id)[:10]
        
        return {
            "crew_profile": {
                "id": crew.id,
                "crewName": crew.crewName,
                "employeeId": crew.employeeId,
                "email": crew.email,
                "phone": crew.phone,
                "gender": crew.gender,
                "experience": crew.experience,
                "languagesKnown": crew.languagesKnown,
                "baseAirport": crew.baseAirport,
                "emergencyContact": crew.emergencyContact,
                "status": crew.status,
                "profilePhoto": crew.profilePhoto or "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=150"
            },
            "today_flights": today_flights_count,
            "upcoming_flights": upcoming_flights_count,
            "completed_flights": completed_flights_count,
            "total_flying_hours": round(total_flying_hours, 1),
            "current_status": crew.status,
            "meal_summary": meal_summary,
            "medical_alerts": medical_alerts,
            "notifications": [
                {
                    "id": n.id,
                    "title": n.title,
                    "message": n.message,
                    "type": n.type,
                    "read": n.read,
                    "created_at": n.created_at.isoformat()
                } for n in notifications
            ]
        }
