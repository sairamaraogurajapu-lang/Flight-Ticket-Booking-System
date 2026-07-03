from datetime import date, datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.pilot import Pilot, FlightChecklist, FlightLog, EmergencyReport, PilotNotification
from app.models.flight import Flight
from app.models.user import User
from app.models.booking import Booking, BookingPassenger
from app.schemas.pilot import PilotCreate, PilotUpdate, FlightLogCreate, EmergencyReportCreate, FlightChecklistUpdate
from app.utils.security import get_password_hash
from app.services.weather_service import WeatherService

class PilotService:
    @staticmethod
    def create_pilot(db: Session, pilot_data: PilotCreate) -> Pilot:
        # Check if pilot already exists by employeeId or email
        existing_emp = db.query(Pilot).filter(Pilot.employeeId == pilot_data.employeeId).first()
        if existing_emp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Pilot with Employee ID {pilot_data.employeeId} already exists."
            )
        
        existing_email = db.query(Pilot).filter(Pilot.email == pilot_data.email).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Pilot with email {pilot_data.email} already exists."
            )

        # Create user for pilot login if user doesn't exist
        db_user = db.query(User).filter(User.email == pilot_data.email).first()
        if not db_user:
            db_user = User(
                full_name=pilot_data.pilotName,
                email=pilot_data.email,
                password_hash=get_password_hash(pilot_data.password or "pilotpassword"),
                role="Pilot"
            )
            db.add(db_user)
            db.commit()
            db.refresh(db_user)
        else:
            # Upgrade user role if they exist
            db_user.role = "Pilot"
            db.commit()

        # Create Pilot profile
        new_pilot = Pilot(
            user_id=db_user.id,
            pilotName=pilot_data.pilotName,
            employeeId=pilot_data.employeeId,
            email=pilot_data.email,
            phone=pilot_data.phone,
            licenseNumber=pilot_data.licenseNumber,
            experience=pilot_data.experience,
            airlineName=pilot_data.airlineName,
            baseAirport=pilot_data.baseAirport,
            status="Available",
            profilePhoto=pilot_data.profilePhoto
        )
        db.add(new_pilot)
        db.commit()
        db.refresh(new_pilot)
        return new_pilot

    @staticmethod
    def get_pilot(db: Session, pilot_id: int) -> Pilot:
        pilot = db.query(Pilot).filter(Pilot.id == pilot_id).first()
        if not pilot:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Pilot with ID {pilot_id} not found."
            )
        return pilot

    @staticmethod
    def get_pilot_by_email(db: Session, email: str) -> Pilot:
        pilot = db.query(Pilot).filter(Pilot.email == email).first()
        if not pilot:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Pilot profile with email {email} not found."
            )
        return pilot

    @staticmethod
    def get_all_pilots(db: Session) -> List[Pilot]:
        return db.query(Pilot).all()

    @staticmethod
    def update_pilot(db: Session, pilot_id: int, pilot_data: PilotUpdate) -> Pilot:
        pilot = PilotService.get_pilot(db, pilot_id)
        
        update_dict = pilot_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(pilot, key, value)
            
        db.commit()
        db.refresh(pilot)
        return pilot

    @staticmethod
    def delete_pilot(db: Session, pilot_id: int) -> bool:
        pilot = db.query(Pilot).filter(Pilot.id == pilot_id).first()
        if not pilot:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Pilot with ID {pilot_id} not found."
            )
        # Delete user if exists
        if pilot.user_id:
            user = db.query(User).filter(User.id == pilot.user_id).first()
            if user:
                db.delete(user)
        db.delete(pilot)
        db.commit()
        return True

    @staticmethod
    def assign_flight(db: Session, pilot_id: int, flight_id: int) -> Flight:
        pilot = PilotService.get_pilot(db, pilot_id)
        flight = db.query(Flight).filter(Flight.id == flight_id).first()
        if not flight:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Flight with ID {flight_id} not found."
            )
        
        flight.assigned_pilot_id = pilot.id
        pilot.status = "Assigned"
        
        # Add assignment notification
        notif = PilotNotification(
            pilot_id=pilot.id,
            title="Flight Assigned",
            message=f"You have been assigned to flight {flight.flight_number} from {flight.origin_city} to {flight.destination_city}.",
            type="Flight Assignment"
        )
        db.add(notif)
        db.commit()
        db.refresh(flight)
        return flight

    @staticmethod
    def remove_flight(db: Session, pilot_id: int, flight_id: int) -> Flight:
        pilot = PilotService.get_pilot(db, pilot_id)
        flight = db.query(Flight).filter(Flight.id == flight_id).first()
        if not flight:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Flight with ID {flight_id} not found."
            )
        
        if flight.assigned_pilot_id == pilot.id:
            flight.assigned_pilot_id = None
            
            # Update pilot status if no other flights are assigned
            active_flights = db.query(Flight).filter(Flight.assigned_pilot_id == pilot.id, Flight.status != "Arrived").count()
            if active_flights == 0:
                pilot.status = "Available"
                
            notif = PilotNotification(
                pilot_id=pilot.id,
                title="Flight Unassigned",
                message=f"You have been removed from flight {flight.flight_number}.",
                type="Flight Assignment"
            )
            db.add(notif)
            db.commit()
            
        db.refresh(flight)
        return flight

    @staticmethod
    def get_assigned_flights(db: Session, pilot_id: int) -> List[Flight]:
        pilot = PilotService.get_pilot(db, pilot_id)
        return pilot.assigned_flights

    @staticmethod
    def update_flight_status(db: Session, pilot_id: int, flight_id: int, new_status: str) -> Flight:
        pilot = PilotService.get_pilot(db, pilot_id)
        flight = db.query(Flight).filter(Flight.id == flight_id).first()
        if not flight:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Flight with ID {flight_id} not found."
            )
        
        if flight.assigned_pilot_id != pilot.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to update status for this flight."
            )
            
        flight.status = new_status
        
        # Keep pilot status in sync with flight
        if new_status in ["Boarding", "Gate Closed", "Taxiing", "Take Off"]:
            pilot.status = "Assigned"
        elif new_status == "Cruising":
            pilot.status = "Flying"
        elif new_status == "Landing":
            pilot.status = "Landing"
        elif new_status in ["Arrived", "Cancelled"]:
            # If flight is completed or cancelled, pilot becomes Available unless they have other flights
            pilot.status = "Available"
        elif new_status == "Delayed":
            pilot.status = "Assigned"
            
        # Update flight tracker simulation state if exists
        from app.services.tracker_service import SIMULATION_STATES, TrackerService
        sim_key = TrackerService.get_simulation_key(pilot.user_id, flight.flight_number)
        if sim_key in SIMULATION_STATES:
            # Sync simulated progress based on status
            progress_map = {
                "Scheduled": 0.0,
                "Boarding": 10.0,
                "Gate Closed": 20.0,
                "Taxiing": 30.0,
                "Take Off": 40.0,
                "Cruising": 60.0,
                "Landing": 85.0,
                "Arrived": 100.0,
                "Delayed": 30.0,
                "Cancelled": 0.0
            }
            SIMULATION_STATES[sim_key]["status"] = new_status
            if new_status in progress_map:
                SIMULATION_STATES[sim_key]["progress"] = progress_map[new_status]
            SIMULATION_STATES[sim_key]["notifications"].insert(
                0, f"Flight status updated to: {new_status}"
            )
            
        db.commit()
        db.refresh(flight)
        return flight

    @staticmethod
    def get_flight_checklist(db: Session, flight_id: int) -> FlightChecklist:
        checklist = db.query(FlightChecklist).filter(FlightChecklist.flight_id == flight_id).first()
        if not checklist:
            checklist = FlightChecklist(
                flight_id=flight_id,
                fuel_checked=False,
                engine_checked=False,
                weather_checked=False,
                navigation_ready=False,
                cabin_crew_ready=False,
                passenger_boarding_complete=False,
                doors_locked=False
            )
            db.add(checklist)
            db.commit()
            db.refresh(checklist)
        return checklist

    @staticmethod
    def update_flight_checklist(db: Session, flight_id: int, checklist_data: FlightChecklistUpdate) -> FlightChecklist:
        checklist = PilotService.get_flight_checklist(db, flight_id)
        
        update_dict = checklist_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            setattr(checklist, key, value)
            
        db.commit()
        db.refresh(checklist)
        return checklist

    @staticmethod
    def submit_flight_log(db: Session, pilot_id: int, flight_id: int, log_data: FlightLogCreate) -> FlightLog:
        pilot = PilotService.get_pilot(db, pilot_id)
        flight = db.query(Flight).filter(Flight.id == flight_id).first()
        if not flight:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Flight with ID {flight_id} not found."
            )
            
        # Check if log already exists, if so update it, else create new
        existing_log = db.query(FlightLog).filter(FlightLog.flight_id == flight_id, FlightLog.pilot_id == pilot.id).first()
        if existing_log:
            if log_data.pre_flight_notes is not None:
                existing_log.pre_flight_notes = log_data.pre_flight_notes
            if log_data.delay_reason is not None:
                existing_log.delay_reason = log_data.delay_reason
            if log_data.landing_notes is not None:
                existing_log.landing_notes = log_data.landing_notes
            if log_data.maintenance_notes is not None:
                existing_log.maintenance_notes = log_data.maintenance_notes
            db.commit()
            db.refresh(existing_log)
            return existing_log
            
        new_log = FlightLog(
            flight_id=flight_id,
            pilot_id=pilot.id,
            pre_flight_notes=log_data.pre_flight_notes,
            delay_reason=log_data.delay_reason,
            landing_notes=log_data.landing_notes,
            maintenance_notes=log_data.maintenance_notes
        )
        db.add(new_log)
        db.commit()
        db.refresh(new_log)
        return new_log

    @staticmethod
    def get_flight_logs(db: Session, flight_id: int) -> List[FlightLog]:
        return db.query(FlightLog).filter(FlightLog.flight_id == flight_id).all()

    @staticmethod
    def report_emergency(db: Session, pilot_id: int, report_data: EmergencyReportCreate) -> EmergencyReport:
        pilot = PilotService.get_pilot(db, pilot_id)
        
        new_report = EmergencyReport(
            pilot_id=pilot.id,
            flight_id=report_data.flight_id,
            report_type=report_data.report_type,
            description=report_data.description,
            resolved=False
        )
        db.add(new_report)
        
        # Create system/admin notification
        admin_notif = PilotNotification(
            pilot_id=None, # System wide / admin
            title=f"EMERGENCY ALERT: {report_data.report_type}",
            message=f"Pilot {pilot.pilotName} reported emergency on flight ID {report_data.flight_id or 'N/A'}: {report_data.description}",
            type="Emergency Alert"
        )
        db.add(admin_notif)
        
        # Create alert notification for pilot too
        pilot_notif = PilotNotification(
            pilot_id=pilot.id,
            title=f"Emergency Logged",
            message=f"Your report of type '{report_data.report_type}' has been sent to Operations Control.",
            type="Emergency Alert"
        )
        db.add(pilot_notif)
        
        # Trigger pilot status update if needed
        pilot.status = "Off Duty"
        
        db.commit()
        db.refresh(new_report)
        return new_report

    @staticmethod
    def get_pilot_notifications(db: Session, pilot_id: int) -> List[PilotNotification]:
        # Return notifications for this pilot + global notifications
        return db.query(PilotNotification).filter(
            (PilotNotification.pilot_id == pilot_id) | (PilotNotification.pilot_id == None)
        ).order_by(PilotNotification.created_at.desc()).all()

    @staticmethod
    def mark_notification_read(db: Session, notification_id: int) -> PilotNotification:
        notif = db.query(PilotNotification).filter(PilotNotification.id == notification_id).first()
        if notif:
            notif.read = True
            db.commit()
            db.refresh(notif)
        return notif

    @staticmethod
    def generate_dynamic_notifications(db: Session, pilot_id: int):
        pilot = db.query(Pilot).filter(Pilot.id == pilot_id).first()
        if not pilot:
            return
            
        flights = db.query(Flight).filter(Flight.assigned_pilot_id == pilot.id).all()
        for f in flights:
            # 1. Flight Assigned notification
            existing_assign = db.query(PilotNotification).filter(
                PilotNotification.pilot_id == pilot.id,
                PilotNotification.title == "Flight Assigned",
                PilotNotification.message.like(f"%{f.flight_number}%")
            ).first()
            if not existing_assign:
                notif = PilotNotification(
                    pilot_id=pilot.id,
                    title="Flight Assigned",
                    message=f"You have been assigned to flight {f.flight_number} from {f.origin_city} to {f.destination_city}.",
                    type="Flight Assignment",
                    read=False
                )
                db.add(notif)
                
            # 2. Boarding Started notification
            if f.status == "Boarding":
                existing_boarding = db.query(PilotNotification).filter(
                    PilotNotification.pilot_id == pilot.id,
                    PilotNotification.title == "Boarding Started",
                    PilotNotification.message.like(f"%{f.flight_number}%")
                ).first()
                if not existing_boarding:
                    notif = PilotNotification(
                        pilot_id=pilot.id,
                        title="Boarding Started",
                        message=f"Boarding has started for flight {f.flight_number}.",
                        type="Flight Operations",
                        read=False
                    )
                    db.add(notif)
                    
            # 3. Delay notification
            if f.status == "Delayed":
                existing_delay = db.query(PilotNotification).filter(
                    PilotNotification.pilot_id == pilot.id,
                    PilotNotification.title == "Delay Alert",
                    PilotNotification.message.like(f"%{f.flight_number}%")
                ).first()
                if not existing_delay:
                    notif = PilotNotification(
                        pilot_id=pilot.id,
                        title="Delay Alert",
                        message=f"Flight {f.flight_number} status is updated to Delayed due to operational constraints.",
                        type="Flight Operations",
                        read=False
                    )
                    db.add(notif)
                    
            # 4. Emergency notification
            has_emergencies = db.query(EmergencyReport).filter(EmergencyReport.flight_id == f.id).first()
            if has_emergencies:
                existing_emergency = db.query(PilotNotification).filter(
                    PilotNotification.pilot_id == pilot.id,
                    PilotNotification.title == "Emergency Alert",
                    PilotNotification.message.like(f"%{f.flight_number}%")
                ).first()
                if not existing_emergency:
                    notif = PilotNotification(
                        pilot_id=pilot.id,
                        title="Emergency Alert",
                        message=f"An emergency report of type '{has_emergencies.report_type}' was logged for flight {f.flight_number}.",
                        type="Emergency Alert",
                        read=False
                    )
                    db.add(notif)

            # 5. Weather Alert notification
            weather = WeatherService.get_flight_weather_alert(f.origin_city, f.destination_city, f.departure_date)
            if weather.get("weather_delay_risk") in ["High", "Medium"]:
                existing_weather = db.query(PilotNotification).filter(
                    PilotNotification.pilot_id == pilot.id,
                    PilotNotification.title == "Weather Alert",
                    PilotNotification.message.like(f"%{f.flight_number}%")
                ).first()
                if not existing_weather:
                    notif = PilotNotification(
                        pilot_id=pilot.id,
                        title="Weather Alert",
                        message=f"Weather alert for flight {f.flight_number}: {weather.get('weather_recommendation')}",
                        type="Weather Alert",
                        read=False
                    )
                    db.add(notif)

        db.commit()

    @staticmethod
    def get_dashboard_summary(db: Session, pilot_id: int, flight_id: Optional[int] = None) -> Dict[str, Any]:
        pilot = PilotService.get_pilot(db, pilot_id)
        
        # 1. Automatically generate dynamic notifications for pilot
        try:
            PilotService.generate_dynamic_notifications(db, pilot_id)
        except Exception as e:
            print(f"[PilotService] Error generating dynamic notifications: {e}")

        # Get assigned flights
        flights = db.query(Flight).filter(Flight.assigned_pilot_id == pilot.id).all()
        
        today = date.today()
        today_flights = []
        upcoming_flights = []
        completed_flights = []
        
        total_flying_hours = 0.0
        active_flight = None
        
        for f in flights:
            # Check completed
            if f.status in ["Arrived", "Completed"]:
                completed_flights.append(f)
                # Calculate total flight duration by subtracting departure time from arrival time
                try:
                    dep_h, dep_m = map(int, f.departure_time.split(':'))
                    arr_h, arr_m = map(int, f.arrival_time.split(':'))
                    diff = (arr_h * 60 + arr_m) - (dep_h * 60 + dep_m)
                    if diff < 0:
                        diff += 24 * 60
                    hours = diff / 60.0
                except Exception:
                    hours = 2.0
                total_flying_hours += hours
            
            # Check today
            if f.departure_date == today:
                today_flights.append(f)
                if f.status not in ["Arrived", "Completed", "Cancelled"]:
                    active_flight = f
            
            # Check upcoming
            elif f.departure_date > today:
                upcoming_flights.append(f)
                
        # Determine pilot status dynamically
        has_in_progress = any(f.status in ["Boarding", "Gate Closed", "Taxiing", "Take Off", "Cruising", "In Air", "Landing"] for f in flights)
        has_assigned = any(f.status in ["Assigned", "Scheduled", "Delayed"] for f in flights)
        
        if has_in_progress:
            pilot.status = "In Flight"
        elif has_assigned:
            pilot.status = "Assigned"
        else:
            pilot.status = "Available"
        
        db.commit()
        db.refresh(pilot)
                
        # Resolve current active flight (prioritize flight_id param)
        current_active = None
        if flight_id:
            current_active = db.query(Flight).filter(Flight.id == flight_id, Flight.assigned_pilot_id == pilot.id).first()
            
        if not current_active:
            current_active = active_flight or (today_flights[0] if today_flights else (flights[0] if flights else None))
        
        # Calculate passenger details for active flight
        passenger_summary = {
            "booked_seats": 0,
            "available_seats": 0,
            "children": 0,
            "senior_citizens": 0,
            "medical_assistance": 0,
            "wheelchair_requests": 0,
            "vip_passengers": 0
        }
        
        weather_alerts = {
            "departure_weather": "Sunny",
            "arrival_weather": "Sunny",
            "temperature": "25°C",
            "visibility": "10 km",
            "wind_speed": "12 km/h",
            "rain_probability": "10%",
            "weather_warning": "Low",
            "recommendation": "Weather conditions clear."
        }
        
        flight_progress = {
            "departure_airport": "N/A",
            "arrival_airport": "N/A",
            "current_status": "Off Duty",
            "altitude": 0,
            "speed": 0,
            "distance_remaining": 0,
            "estimated_arrival": "N/A",
            "progress_percent": 0.0
        }
        
        crew_info = {
            "captain": pilot.pilotName + " (Active)",
            "first_officer": "First Officer David Miller (Present)",
            "lead_cabin_crew": "Sarah Connor (Present)",
            "cabin_crew_members": ["Emily Stone (Present)", "John Watson (Present)", "Jessica Alba (Present)"]
        }
        
        if current_active:
            # 1. Weather Operations
            weather = WeatherService.get_flight_weather_alert(
                origin=current_active.origin_city,
                destination=current_active.destination_city,
                travel_date=current_active.departure_date
            )
            dest_w = weather.get("destination_weather", {}) or {}
            weather_alerts = {
                "departure_weather": weather.get("origin_weather", {}).get("condition", "Sunny"),
                "arrival_weather": dest_w.get("condition", "Sunny"),
                "temperature": f"{dest_w.get('temp', 25.0)}°C",
                "visibility": f"{dest_w.get('visibility', 10.0)} km",
                "wind_speed": f"{dest_w.get('wind_speed', 12.0)} km/h",
                "rain_probability": f"{dest_w.get('rain_probability', 10)}%",
                "weather_warning": weather.get("weather_delay_risk", "Low"),
                "recommendation": weather.get("weather_recommendation", "Weather conditions clear.")
            }
            
            # 2. Live Flight Operations Progress
            from app.services.tracker_service import TrackerService
            tracker_info = TrackerService.get_tracking_info(db, pilot.user_id, current_active.flight_number)
            
            altitude = 0
            speed = 0
            prog_percent = 0.0
            
            if tracker_info:
                prog_percent = tracker_info.get("progress_percent", 0.0)
                status_val = tracker_info.get("current_status", current_active.status)
                if status_val == "Cruising":
                    altitude = 35000
                    speed = 850
                elif status_val == "Landing":
                    altitude = 5000
                    speed = 300
                elif status_val in ["Take Off", "Taxiing"]:
                    altitude = 2000
                    speed = 250
            else:
                status_val = current_active.status
                
            flight_progress = {
                "departure_airport": current_active.origin_city,
                "arrival_airport": current_active.destination_city,
                "current_status": status_val,
                "altitude": altitude,
                "speed": speed,
                "distance_remaining": int(1200 * (1.0 - (prog_percent / 100.0))) if prog_percent < 100.0 else 0,
                "estimated_arrival": current_active.arrival_time,
                "progress_percent": prog_percent
            }
            
            # 3. Passenger Manifest calculations
            bookings = db.query(Booking).filter(
                Booking.flight_id == current_active.id,
                Booking.booking_status == "Confirmed"
            ).all()
            
            passenger_summary["booked_seats"] = sum(b.seats_booked for b in bookings)
            passenger_summary["available_seats"] = current_active.available_seats
            
            for b in bookings:
                if b.passenger_age < 12:
                    passenger_summary["children"] += 1
                elif b.passenger_age >= 60:
                    passenger_summary["senior_citizens"] += 1
                    
                med = b.medical_profile or {}
                if med:
                    if med.get("wheelchair_assistance") or med.get("wheelchair"):
                        passenger_summary["wheelchair_requests"] += 1
                    if med.get("mobility_assistance") or med.get("oxygen_assistance") or med.get("pregnant_passenger") or med.get("assistance_required"):
                        passenger_summary["medical_assistance"] += 1
                    if med.get("vip") or med.get("vip_passenger"):
                        passenger_summary["vip_passengers"] += 1
                
                for p in b.passengers:
                    if p.passenger_age < 12:
                        passenger_summary["children"] += 1
                    elif p.passenger_age >= 60:
                        passenger_summary["senior_citizens"] += 1
                        
                    med_p = p.medical_profile or {}
                    if med_p:
                        if med_p.get("wheelchair_assistance") or med_p.get("wheelchair"):
                            passenger_summary["wheelchair_requests"] += 1
                        if med_p.get("mobility_assistance") or med_p.get("oxygen_assistance") or med_p.get("pregnant_passenger") or med_p.get("assistance_required"):
                            passenger_summary["medical_assistance"] += 1
                        if med_p.get("vip") or med_p.get("vip_passenger"):
                            passenger_summary["vip_passengers"] += 1

            # 4. Crew Information
            from app.models.crew import FlightCrewAssignment, Crew
            crew_assignments = db.query(FlightCrewAssignment).filter(FlightCrewAssignment.flight_id == current_active.id).all()
            
            has_fo = False
            has_lead = False
            cabin_crew_members = []
            
            for ass in crew_assignments:
                member_name = ass.crew.crewName
                position_clean = ass.position.strip().lower()
                status_map = {
                    "Available": "Present",
                    "Assigned": "Active",
                    "On Flight": "On Flight",
                    "Off Duty": "Off Duty"
                }
                member_status = status_map.get(ass.crew.status, "Present")
                
                if "first officer" in position_clean or "co-pilot" in position_clean or "copilot" in position_clean:
                    first_officer = f"{member_name} ({member_status})"
                    has_fo = True
                elif "lead" in position_clean or "purser" in position_clean or "lfa" in position_clean:
                    lead_cabin_crew = f"{member_name} ({member_status})"
                    has_lead = True
                else:
                    cabin_crew_members.append(f"{member_name} ({member_status})")
                    
            if not has_fo:
                first_officer = "First Officer David Miller (Present)"
            if not has_lead:
                lead_cabin_crew = "Sarah Connor (Present)"
            if not cabin_crew_members:
                cabin_crew_members = ["Emily Stone (Present)", "John Watson (Present)", "Jessica Alba (Present)"]
                
            crew_info = {
                "captain": pilot.pilotName + " (Active)",
                "first_officer": first_officer,
                "lead_cabin_crew": lead_cabin_crew,
                "cabin_crew_members": cabin_crew_members
            }
                            
        # Fetch notifications
        notifications = PilotService.get_pilot_notifications(db, pilot.id)[:10]
        
        return {
            "pilot_profile": {
                "id": pilot.id,
                "photo": pilot.profilePhoto or "https://images.unsplash.com/photo-1544717297-fa95b6ee9643?w=150",
                "pilotName": pilot.pilotName,
                "employeeId": pilot.employeeId,
                "email": pilot.email,
                "phone": pilot.phone,
                "licenseNumber": pilot.licenseNumber,
                "experience": pilot.experience,
                "baseAirport": pilot.baseAirport,
                "status": pilot.status
            },
            "today_flights": len(today_flights),
            "upcoming_flights": len(upcoming_flights),
            "completed_flights": len(completed_flights),
            "total_flying_hours": round(total_flying_hours, 1),
            "flight_status": current_active.status if current_active else "Off Duty",
            "passenger_count": passenger_summary["booked_seats"],
            "passenger_summary": passenger_summary,
            "weather_alerts": weather_alerts,
            "flight_progress": flight_progress,
            "crew_info": crew_info,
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
