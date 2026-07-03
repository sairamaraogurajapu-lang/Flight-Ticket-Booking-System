from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any, List, Dict
from app.dependencies import get_db, get_current_user, get_current_admin, get_current_crew
from app.models.user import User
from app.schemas.crew import (
    CrewCreate, CrewUpdate, CrewResponse,
    CrewFlightChecklistResponse, CrewFlightChecklistUpdate,
    CrewEmergencyLogResponse, CrewEmergencyLogCreate,
    CrewNotificationResponse, FlightCrewAssignmentResponse
)
from app.services.crew_service import CrewService

router = APIRouter(prefix="/crew", tags=["Crew Dashboard"])

@router.post("", response_model=CrewResponse, status_code=status.HTTP_201_CREATED)
def register_crew(
    crew_data: CrewCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
) -> Any:
    """
    Admin registers a new crew member (creates both User and Crew records).
    """
    return CrewService.create_crew(db, crew_data)

@router.get("", response_model=List[CrewResponse])
def get_all_crews(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
) -> Any:
    """
    Admin fetches all registered crew members.
    """
    return CrewService.get_all_crews(db)

@router.get("/me", response_model=CrewResponse)
def get_crew_me(
    current_user: User = Depends(get_current_crew),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get the crew profile for the currently logged-in crew member.
    """
    return CrewService.get_crew_by_email(db, current_user.email)

@router.get("/{crew_id}", response_model=CrewResponse)
def get_crew_by_id(
    crew_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get crew member profile by ID (Admin or self only).
    """
    crew = CrewService.get_crew(db, crew_id)
    if current_user.role != "Admin" and current_user.email != crew.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only view your own profile."
        )
    return crew

@router.put("/{crew_id}", response_model=CrewResponse)
def update_crew(
    crew_id: int,
    crew_data: CrewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Update crew member profile by ID (Admin or self only).
    """
    crew = CrewService.get_crew(db, crew_id)
    if current_user.role != "Admin" and current_user.email != crew.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You can only edit your own profile."
        )
    return CrewService.update_crew(db, crew_id, crew_data)

@router.delete("/{crew_id}", status_code=status.HTTP_200_OK)
def delete_crew(
    crew_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
) -> Any:
    """
    Admin deletes a crew member profile and their user credentials.
    """
    CrewService.delete_crew(db, crew_id)
    return {"message": "Crew member deleted successfully."}

@router.post("/{crew_id}/assign/{flight_id}", response_model=Dict[str, Any])
def assign_crew_to_flight(
    crew_id: int,
    flight_id: int,
    position: str = "Cabin Crew",
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
) -> Any:
    """
    Admin assigns a crew member to a flight with a specific roster position.
    """
    assignment = CrewService.assign_crew(db, flight_id, crew_id, position)
    return {"message": "Crew member assigned to flight successfully.", "position": position}

@router.post("/{crew_id}/remove/{flight_id}", status_code=status.HTTP_200_OK)
def remove_crew_from_flight(
    crew_id: int,
    flight_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
) -> Any:
    """
    Admin removes a crew member from their flight roster.
    """
    CrewService.remove_crew(db, flight_id, crew_id)
    return {"message": "Crew assignment removed successfully."}

@router.get("/{crew_id}/flights", response_model=List[FlightCrewAssignmentResponse])
def get_crew_assigned_flights(
    crew_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get all assigned flight rosters for a crew member.
    """
    crew = CrewService.get_crew(db, crew_id)
    if current_user.role != "Admin" and current_user.email != crew.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )
    return CrewService.get_assigned_flights(db, crew_id)

@router.get("/flights/{flight_id}/checklist", response_model=CrewFlightChecklistResponse)
def get_crew_flight_checklist(
    flight_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get the cabin boarding checklist for a flight.
    """
    return CrewService.get_flight_checklist(db, flight_id)

@router.put("/flights/{flight_id}/checklist", response_model=CrewFlightChecklistResponse)
def update_crew_flight_checklist(
    flight_id: int,
    checklist_data: CrewFlightChecklistUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Update the cabin boarding checklist for a flight.
    """
    return CrewService.update_flight_checklist(db, flight_id, checklist_data)

@router.get("/flights/{flight_id}/manifest", response_model=List[Dict[str, Any]])
def get_passenger_manifest(
    flight_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get the passenger manifest details for cabin crew (meals, seats, medical alerts).
    """
    return CrewService.get_passenger_manifest(db, flight_id)

@router.post("/{crew_id}/emergency", response_model=CrewEmergencyLogResponse)
def declare_crew_emergency(
    crew_id: int,
    emergency_data: CrewEmergencyLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Crew logs an emergency alert from the cabin (e.g. fire, medical, disturbance).
    """
    crew = CrewService.get_crew(db, crew_id)
    if current_user.email != crew.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )
    return CrewService.submit_emergency_log(db, crew_id, emergency_data)

@router.get("/{crew_id}/dashboard-summary", response_model=Dict[str, Any])
def get_crew_dashboard_summary(
    crew_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get all overview metrics, meal counts, medical alerts, and notifications for the dashboard.
    """
    crew = CrewService.get_crew(db, crew_id)
    if current_user.email != crew.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )
    return CrewService.get_dashboard_summary(db, crew_id)

@router.get("/{crew_id}/notifications", response_model=List[CrewNotificationResponse])
def get_crew_notifications(
    crew_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Get all alert notifications for a crew member.
    """
    crew = CrewService.get_crew(db, crew_id)
    if current_user.email != crew.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )
    return CrewService.get_crew_notifications(db, crew_id)

@router.post("/notifications/{notification_id}/read", response_model=CrewNotificationResponse)
def mark_crew_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Mark an operational notification as read.
    """
    return CrewService.mark_notification_read(db, notification_id)
