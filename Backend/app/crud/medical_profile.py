from sqlalchemy.orm import Session
from typing import Optional
from app.models.medical_profile import MedicalProfile
from app.schemas.medical_profile import MedicalProfileCreate

def get_medical_profile(db: Session, user_id: int) -> Optional[MedicalProfile]:
    """
    Retrieve the medical emergency profile for a user.
    """
    return db.query(MedicalProfile).filter(MedicalProfile.user_id == user_id).first()

def create_medical_profile(db: Session, profile: MedicalProfileCreate, user_id: int) -> MedicalProfile:
    """
    Create a new medical profile for the user.
    """
    db_profile = MedicalProfile(
        user_id=user_id,
        contact_name=profile.contact_name,
        relationship=profile.relationship,
        mobile_number=profile.mobile_number,
        alternate_phone=profile.alternate_phone,
        blood_group=profile.blood_group,
        allergies=profile.allergies,
        medical_conditions=profile.medical_conditions,
        current_medications=profile.current_medications,
        mobility_assistance=profile.mobility_assistance,
        wheelchair_assistance=profile.wheelchair_assistance,
        vision_assistance=profile.vision_assistance,
        hearing_assistance=profile.hearing_assistance,
        oxygen_assistance=profile.oxygen_assistance,
        pregnant_passenger=profile.pregnant_passenger,
        senior_assistance=profile.senior_assistance,
        doctor_name=profile.doctor_name,
        hospital=profile.hospital,
        doctor_contact=profile.doctor_contact
    )
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return db_profile

def update_medical_profile(db: Session, user_id: int, updates: MedicalProfileCreate) -> Optional[MedicalProfile]:
    """
    Update the user's existing medical profile.
    """
    db_profile = get_medical_profile(db, user_id)
    if not db_profile:
        return None
        
    for key, value in updates.model_dump(exclude_unset=True).items():
        setattr(db_profile, key, value)
        
    db.commit()
    db.refresh(db_profile)
    return db_profile

def delete_medical_profile(db: Session, user_id: int) -> bool:
    """
    Delete the user's medical profile.
    """
    db_profile = get_medical_profile(db, user_id)
    if not db_profile:
        return False
        
    db.delete(db_profile)
    db.commit()
    return True
