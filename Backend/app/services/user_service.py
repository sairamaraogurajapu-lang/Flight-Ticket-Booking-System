from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.crud import user as user_crud
from app.schemas.user import UserCreate, LoginRequest
from app.models.user import User
from app.utils.security import verify_password

def register_user(db: Session, user_data: UserCreate) -> User:
    """
    Register a new user. Throws an error if the email is already in use.
    If registering as a Pilot, automatically seeds their profile.
    """
    db_user = user_crud.get_user_by_email(db, user_data.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists."
        )
    user = user_crud.create_user(db, user_data)
    
    if user.role == "Pilot":
        from app.models.pilot import Pilot
        # Check if Pilot profile exists
        existing_pilot = db.query(Pilot).filter(Pilot.email == user.email).first()
        if not existing_pilot:
            emp_id = f"EMP{1000 + user.id}"
            new_pilot = Pilot(
                user_id=user.id,
                pilotName=user.full_name,
                employeeId=emp_id,
                email=user.email,
                phone="N/A",
                licenseNumber="N/A",
                experience=0,
                airlineName="ShivShakthi Airlines",
                baseAirport="BOM",
                status="Available"
            )
            db.add(new_pilot)
            db.commit()
            
    if user.role == "Crew":
        from app.models.crew import Crew
        # Check if Crew profile exists
        existing_crew = db.query(Crew).filter(Crew.email == user.email).first()
        if not existing_crew:
            emp_id = f"CRW{1000 + user.id}"
            new_crew = Crew(
                user_id=user.id,
                crewName=user.full_name,
                employeeId=emp_id,
                email=user.email,
                phone="N/A",
                gender="Male",
                experience=0,
                languagesKnown="English",
                baseAirport="BOM",
                emergencyContact="N/A",
                status="Available"
            )
            db.add(new_crew)
            db.commit()
            
    return user

def authenticate_user(db: Session, login_data: LoginRequest) -> User:
    """
    Authenticate a user by email and password. Raises 401 on failure.
    """
    user = user_crud.get_user_by_email(db, login_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password."
        )
        
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password."
        )
        
    return user
