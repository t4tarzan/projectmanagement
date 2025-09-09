import os
from pydantic import BaseSettings, AnyHttpUrl, EmailStr
from typing import List, Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Project Management App"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "t")
    
    # API
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))  # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    
    # CORS
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = [
        "http://localhost:3000",  # React frontend
        "http://localhost:8000",  # FastAPI backend
        "http://localhost:8501",  # Streamlit frontend
    ]
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./sql_app.db")
    TEST_DATABASE_URL: str = os.getenv("TEST_DATABASE_URL", "sqlite:///./test_sql_app.db")
    
    # Email
    SMTP_TLS: bool = os.getenv("SMTP_TLS", "True").lower() in ("true", "1", "t")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    EMAILS_FROM_EMAIL: EmailStr = os.getenv("EMAILS_FROM_EMAIL", "noreply@example.com")
    EMAILS_FROM_NAME: str = os.getenv("EMAILS_FROM_NAME", "Project Management App")
    
    # Admin
    FIRST_SUPERUSER_EMAIL: EmailStr = os.getenv("FIRST_SUPERUSER_EMAIL", "admin@example.com")
    FIRST_SUPERUSER_PASSWORD: str = os.getenv("FIRST_SUPERUSER_PASSWORD", "admin123")
    
    # Security
    SECURITY_BCRYPT_ROUNDS: int = int(os.getenv("SECURITY_BCRYPT_ROUNDS", "12"))
    
    # JWT
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    
    # Project
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "Project Management App")
    
    class Config:
        case_sensitive = True
        env_file = ".env"
        
# Initialize settings
settings = Settings()

# Update CORS origins if needed
if settings.BACKEND_CORS_ORIGINS:
    if isinstance(settings.BACKEND_CORS_ORIGINS, str):
        if not settings.BACKEND_CORS_ORIGINS.startswith("["):
            settings.BACKEND_CORS_ORIGINS = [origin.strip() for origin in settings.BACKEND_CORS_ORIGINS.split(",")]
        else:
            settings.BACKEND_CORS_ORIGINS = settings.BACKEND_CORS_ORIGINS

# For SQLite, make sure the connection string is in the correct format
if settings.DATABASE_URL.startswith("sqlite"):
    settings.DATABASE_URL = settings.DATABASE_URL.replace("postgresql", "sqlite")
    if "?" in settings.DATABASE_URL and "check_same_thread" not in settings.DATABASE_URL:
        settings.DATABASE_URL += "&check_same_thread=False"
    elif "?" not in settings.DATABASE_URL:
        settings.DATABASE_URL += "?check_same_thread=False"

# For test database
if settings.TEST_DATABASE_URL.startswith("sqlite"):
    settings.TEST_DATABASE_URL = settings.TEST_DATABASE_URL.replace("postgresql", "sqlite")
    if "?" in settings.TEST_DATABASE_URL and "check_same_thread" not in settings.TEST_DATABASE_URL:
        settings.TEST_DATABASE_URL += "&check_same_thread=False"
    elif "?" not in settings.TEST_DATABASE_URL:
        settings.TEST_DATABASE_URL += "?check_same_thread=False"
