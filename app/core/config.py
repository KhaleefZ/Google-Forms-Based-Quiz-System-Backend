from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Environment
    environment: str = "development"
    
    # MongoDB
    mongodb_uri: str
    database_name: str = "quiz_master"
    
    # Google OAuth
    google_client_id: str
    google_client_secret: str
    google_project_id: str
    
    # Google API Scopes
    google_forms_scope: str = "https://www.googleapis.com/auth/forms"
    google_gmail_scope: str = "https://www.googleapis.com/auth/gmail.send"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    # Security
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Email
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    
    # CORS
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()