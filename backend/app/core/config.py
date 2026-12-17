from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # Database
    DATABASE_URL: str = "postgresql://packagetracker:packagetracker@db:5432/packagetracker"
    
    # JWT
    SECRET_KEY: str = Field(default="", validate_default=True)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # SMTP
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    
    # Application
    APP_NAME: str = "Package Tracker"
    FRONTEND_URL: str = "http://localhost:3000"
    
    # KeyDelivery
    KEYDELIVERY_API_KEY: str = ""
    KD100_APIKEY: str = ""
    KD100_SECRET: str = ""
    
    @field_validator("SECRET_KEY")
    @classmethod
    def secret_key_must_be_set(cls, value: str) -> str:
        if not value or value == "your-secret-key-here-change-in-production":
            raise ValueError(
                "SECRET_KEY is not set. Generate one with `openssl rand -hex 32` "
                "and put it in backend/.env"
            )
        return value
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()
