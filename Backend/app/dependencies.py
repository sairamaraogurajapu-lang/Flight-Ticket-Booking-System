from typing import Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.utils.jwt import decode_access_token
from app.crud.user import get_user_by_email
from app.models.user import User

# OAuth2PasswordBearer extracts the Bearer token from the Authorization header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def get_db() -> Generator:
    """
    Dependency injection helper to yield a database session and close it afterwards.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """
    Validate the access token and return the current user model.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
        
    email: str = payload.get("sub")
    if email is None:
        raise credentials_exception
        
    user = get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception
        
    return user

def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Validate that the current user has the Admin role.
    """
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Admin privileges required"
        )
    return current_user

def get_current_passenger(current_user: User = Depends(get_current_user)) -> User:
    """
    Validate that the current user is a Passenger (or Admin / Pilot acting on behalf of a passenger).
    """
    if current_user.role not in ["Passenger", "Admin", "Pilot"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Passenger privileges required"
        )
    return current_user

def get_current_pilot(current_user: User = Depends(get_current_user)) -> User:
    """
    Validate that the current user has the Pilot role.
    """
    if current_user.role != "Pilot":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Pilot privileges required"
        )
    return current_user

def get_current_crew(current_user: User = Depends(get_current_user)) -> User:
    """
    Validate that the current user has the Crew role.
    """
    if current_user.role != "Crew":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: Crew privileges required"
        )
    return current_user
