import unittest
from unittest.mock import MagicMock
from sqlalchemy.orm import Session

from app.models.medical_profile import MedicalProfile
from app.schemas.medical_profile import MedicalProfileCreate
from app.crud import medical_profile as crud

class TestMedicalProfileCRUD(unittest.TestCase):
    def setUp(self):
        self.mock_db = MagicMock(spec=Session)

    def test_create_and_get_medical_profile(self):
        # Create profile data mock
        profile_data = MedicalProfileCreate(
            contact_name="Jane Doe",
            relationship="Spouse",
            mobile_number="+919876543210",
            blood_group="O+",
            allergies="Peanuts",
            medical_conditions="Asthma",
            current_medications="Inhaler",
            wheelchair_assistance=True
        )

        # Mock database query
        mock_profile = MedicalProfile(
            id=1,
            user_id=10,
            contact_name="Jane Doe",
            relationship="Spouse",
            mobile_number="+919876543210",
            blood_group="O+",
            allergies="Peanuts",
            medical_conditions="Asthma",
            current_medications="Inhaler",
            wheelchair_assistance=True
        )
        self.mock_db.query.return_value.filter.return_value.first.return_value = mock_profile

        # Test get_medical_profile
        res = crud.get_medical_profile(self.mock_db, user_id=10)
        self.assertIsNotNone(res)
        self.assertEqual(res.contact_name, "Jane Doe")
        self.assertEqual(res.blood_group, "O+")
        self.assertTrue(res.wheelchair_assistance)

    def test_delete_medical_profile(self):
        mock_profile = MedicalProfile(id=1, user_id=10)
        self.mock_db.query.return_value.filter.return_value.first.return_value = mock_profile
        
        deleted = crud.delete_medical_profile(self.mock_db, user_id=10)
        self.assertTrue(deleted)
        self.mock_db.delete.assert_called_once_with(mock_profile)

if __name__ == "__main__":
    unittest.main()
