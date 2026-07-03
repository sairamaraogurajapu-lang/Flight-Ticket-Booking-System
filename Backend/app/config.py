import os
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "Flight Booking System API"
    ENV: str = "development"
    DATABASE_URL: str = "sqlite:///./flight_booking.db"
    SECRET_KEY: str = "your-super-secret-random-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    model_config = ConfigDict(
        # Look for .env file in the parent folder of 'app/' (which is 'Backend/')
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
