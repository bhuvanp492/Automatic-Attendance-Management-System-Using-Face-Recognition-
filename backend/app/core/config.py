import os
from typing import List, Union
from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, validator

class Settings(BaseSettings):
    PROJECT_NAME: str = "Automatic Attendance Management System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    SECRET_KEY: str = "b8f3a9e1d7c5b3a1f9e7d5c3b1a9f7e5d3c1b9a7f5e3d1c9b7a5f3e1d7c5b3a1"
    AES_256_KEY: str = "4a8f9c2d1e0b5a3f7e9c2d1e0b5a3f7e4a8f9c2d1e0b5a3f7e9c2d1e0b5a3f7e"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    
    DATABASE_URL: str = "sqlite:///./attendance_system.db"
    
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]
    
    DEFAULT_RECOGNITION_THRESHOLD: float = 0.65
    DEFAULT_LIVENESS_EAR_THRESHOLD: float = 0.20
    DEFAULT_LIVENESS_MAR_THRESHOLD: float = 0.50

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
