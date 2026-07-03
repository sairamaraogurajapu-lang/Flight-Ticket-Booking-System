from typing import List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_admin, get_current_pilot, get_current_user
from app.models.user import User
from app.schemas.pilot import (
    PilotCreate, PilotUpdate, PilotResponse,
    FlightLogCreate, FlightLogResponse,
    EmergencyReportCreate, EmergencyReportResponse,
    FlightChecklistResponse, FlightChecklistUpdate,
    PilotNotificationResponse
)
from app.services.pilot_service import PilotService
from app.schemas.flight import FlightResponse

router = APIRouter(prefix="/pilot", tags=["Pilot Dashboard"])

# ----------------------------------------------------
# Pilot Profile CRUD (Admin or Self)
# ----------------------------------------------------

@router.post("", response_model=PilotResponse, status_code=status.HTTP_201_CREATED)
def create_pilot(
    pilot_in: PilotCreate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Create a new pilot profile and corresponding user login. (Admin Only)
    """
    return PilotService.create_pilot(db, pilot_in)

@router.get("", response_model=List[PilotResponse])
def get_all_pilots(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get all registered pilots. (Admin Only)
    """
    return PilotService.get_all_pilots(db)

@router.get("/me", response_model=PilotResponse)
def get_pilot_me(
    current_user: User = Depends(get_current_pilot),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get the pilot profile for the currently logged-in pilot.
    """
    return PilotService.get_pilot_by_email(db, current_user.email)

@router.get("/{pilot_id}", response_model=PilotResponse)
def get_pilot_by_id(
    pilot_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get a pilot profile by ID. (Admin or Pilot)
    """
    # Allow admin or the specific pilot
    db_pilot = PilotService.get_pilot(db, pilot_id)
    if current_user.role != "Admin" and current_user.email != db_pilot.email:
        raise HTTPException(status_code=403, detail="Not authorized to access this profile.")
    return db_pilot

@router.put("/{pilot_id}", response_model=PilotResponse)
def update_pilot(
    pilot_id: int,
    pilot_in: PilotUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update pilot profile. (Admin or Pilot themselves)
    """
    db_pilot = PilotService.get_pilot(db, pilot_id)
    if current_user.role != "Admin" and current_user.email != db_pilot.email:
        raise HTTPException(status_code=403, detail="Not authorized to modify this profile.")
    return PilotService.update_pilot(db, pilot_id, pilot_in)

@router.delete("/{pilot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pilot(
    pilot_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> None:
    """
    Delete pilot profile and corresponding user login. (Admin Only)
    """
    PilotService.delete_pilot(db, pilot_id)
    return None

# ----------------------------------------------------
# Flight Assignment APIs (Admin Only)
# ----------------------------------------------------

@router.post("/{pilot_id}/assign/{flight_id}", response_model=FlightResponse)
def assign_flight_to_pilot(
    pilot_id: int,
    flight_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Assign a flight to a pilot. (Admin Only)
    """
    # Import locally to avoid circular dependency, populate dynamic details
    from app.services.flight_service import populate_extra_attributes
    flight = PilotService.assign_flight(db, pilot_id, flight_id)
    return populate_extra_attributes(flight)

@router.post("/{pilot_id}/remove/{flight_id}", response_model=FlightResponse)
def remove_flight_from_pilot(
    pilot_id: int,
    flight_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
) -> Any:
    """
    Unassign a flight from a pilot. (Admin Only)
    """
    from app.services.flight_service import populate_extra_attributes
    flight = PilotService.remove_flight(db, pilot_id, flight_id)
    return populate_extra_attributes(flight)

# ----------------------------------------------------
# Pilot Flight Control APIs
# ----------------------------------------------------

@router.get("/{pilot_id}/flights", response_model=List[FlightResponse])
def get_pilot_assigned_flights(
    pilot_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get all flights assigned to a specific pilot.
    """
    db_pilot = PilotService.get_pilot(db, pilot_id)
    if current_user.role != "Admin" and current_user.email != db_pilot.email:
        raise HTTPException(status_code=403, detail="Not authorized to access flights for this pilot.")
    
    from app.services.flight_service import populate_extra_attributes_list
    flights = PilotService.get_assigned_flights(db, pilot_id)
    return populate_extra_attributes_list(flights)

@router.put("/{pilot_id}/flights/{flight_id}/status", response_model=FlightResponse)
def update_assigned_flight_status(
    pilot_id: int,
    flight_id: int,
    new_status: str,
    current_user: User = Depends(get_current_pilot),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update flight status (Pilot Only). Updates status in database and live flight tracker simulation.
    """
    db_pilot = PilotService.get_pilot(db, pilot_id)
    if current_user.email != db_pilot.email:
        raise HTTPException(status_code=403, detail="You can only update status for your own assigned flights.")
    
    from app.services.flight_service import populate_extra_attributes
    flight = PilotService.update_flight_status(db, pilot_id, flight_id, new_status)
    return populate_extra_attributes(flight)

# ----------------------------------------------------
# Flight Checklist APIs
# ----------------------------------------------------

@router.get("/flights/{flight_id}/checklist", response_model=FlightChecklistResponse)
def get_flight_checklist(
    flight_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve pre-flight checklist status.
    """
    return PilotService.get_flight_checklist(db, flight_id)

@router.put("/flights/{flight_id}/checklist", response_model=FlightChecklistResponse)
def update_flight_checklist(
    flight_id: int,
    checklist_in: FlightChecklistUpdate,
    current_user: User = Depends(get_current_pilot),
    db: Session = Depends(get_db)
) -> Any:
    """
    Save checklist checkbox answers. (Pilot Only)
    """
    return PilotService.update_flight_checklist(db, flight_id, checklist_in)

# ----------------------------------------------------
# Flight Log APIs
# ----------------------------------------------------

@router.post("/{pilot_id}/flights/{flight_id}/log", response_model=FlightLogResponse)
def submit_flight_log(
    pilot_id: int,
    flight_id: int,
    log_in: FlightLogCreate,
    current_user: User = Depends(get_current_pilot),
    db: Session = Depends(get_db)
) -> Any:
    """
    Submit flight log notes (Pre-flight, delays, landing, maintenance). (Pilot Only)
    """
    db_pilot = PilotService.get_pilot(db, pilot_id)
    if current_user.email != db_pilot.email:
        raise HTTPException(status_code=403, detail="You can only submit logs for your own flights.")
    return PilotService.submit_flight_log(db, pilot_id, flight_id, log_in)

@router.get("/flights/{flight_id}/logs", response_model=List[FlightLogResponse])
def get_flight_logs(
    flight_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve flight logs. (Admin or Pilot)
    """
    return PilotService.get_flight_logs(db, flight_id)

# ----------------------------------------------------
# Dashboard & Emergency Alert APIs
# ----------------------------------------------------

@router.get("/{pilot_id}/dashboard-summary")
def get_pilot_dashboard_summary(
    pilot_id: int,
    flight_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Returns pilot profile, today's flights, upcoming flights, weather details, and passengers summary.
    """
    db_pilot = PilotService.get_pilot(db, pilot_id)
    if current_user.role != "Admin" and current_user.email != db_pilot.email:
        raise HTTPException(status_code=403, detail="Not authorized to access summary for this pilot.")
    return PilotService.get_dashboard_summary(db, pilot_id, flight_id)

@router.post("/{pilot_id}/emergency", response_model=EmergencyReportResponse)
def report_emergency(
    pilot_id: int,
    report_in: EmergencyReportCreate,
    current_user: User = Depends(get_current_pilot),
    db: Session = Depends(get_db)
) -> Any:
    """
    Submit an Emergency Report (Medical, Engine, Weather, Security, etc.). Instantly notifies Admin.
    """
    db_pilot = PilotService.get_pilot(db, pilot_id)
    if current_user.email != db_pilot.email:
        raise HTTPException(status_code=403, detail="You can only report emergencies for yourself.")
    return PilotService.report_emergency(db, pilot_id, report_in)

@router.get("/{pilot_id}/notifications", response_model=List[PilotNotificationResponse])
def get_pilot_notifications(
    pilot_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve notifications for a pilot (assignment, emergency alerts, etc.).
    """
    db_pilot = PilotService.get_pilot(db, pilot_id)
    if current_user.role != "Admin" and current_user.email != db_pilot.email:
        raise HTTPException(status_code=403, detail="Not authorized to see notifications for this pilot.")
    return PilotService.get_pilot_notifications(db, pilot_id)

@router.post("/notifications/{notification_id}/read", response_model=PilotNotificationResponse)
def mark_notification_as_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    Mark a notification as read.
    """
    return PilotService.mark_notification_read(db, notification_id)
