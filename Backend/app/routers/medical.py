from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Any

from app.dependencies import get_db, get_current_passenger
from app.models.user import User
from app.schemas.medical_profile import MedicalProfileCreate, MedicalProfileResponse
from app.crud import medical_profile as crud

router = APIRouter(prefix="/medical", tags=["Medical Emergency Profile"])

@router.get("", response_model=MedicalProfileResponse)
def get_my_medical_profile(
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve the current logged-in passenger's medical emergency profile.
    """
    db_profile = crud.get_medical_profile(db, user_id=current_user.id)
    if not db_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Emergency medical profile not found."
        )
    return db_profile

@router.post("", response_model=MedicalProfileResponse, status_code=status.HTTP_201_CREATED)
def create_my_medical_profile(
    profile_data: MedicalProfileCreate,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Create a new medical emergency profile for the current passenger.
    """
    # Check if profile already exists
    existing = crud.get_medical_profile(db, user_id=current_user.id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A medical profile already exists. Use PUT to update it."
        )
    return crud.create_medical_profile(db, profile=profile_data, user_id=current_user.id)

@router.put("", response_model=MedicalProfileResponse)
def update_my_medical_profile(
    profile_data: MedicalProfileCreate,
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Update the current passenger's medical emergency profile.
    """
    db_profile = crud.get_medical_profile(db, user_id=current_user.id)
    if not db_profile:
        # Create it dynamically if it doesn't exist
        return crud.create_medical_profile(db, profile=profile_data, user_id=current_user.id)
    return crud.update_medical_profile(db, user_id=current_user.id, updates=profile_data)

@router.delete("")
def delete_my_medical_profile(
    current_user: User = Depends(get_current_passenger),
    db: Session = Depends(get_db)
) -> Any:
    """
    Delete the current passenger's medical emergency profile.
    """
    deleted = crud.delete_medical_profile(db, user_id=current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Emergency medical profile not found."
        )
    return {"message": "Emergency medical profile deleted successfully."}
