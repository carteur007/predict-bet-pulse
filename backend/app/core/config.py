# backend/app/core/config.py
from pydantic import Field
from pydantic_settings import BaseSettings
from typing import List, Optional
import secrets


class Settings(BaseSettings):
    # Database
    DB_HOST: str = "db"
    DB_PORT: int = 5432
    DB_NAME: str = "predictbet"
    DB_USER: str = "root"
    DB_PASSWORD: str = "root%40007"
    # DATABASE_URL: str = "postgresql://root:root@007@db:5432/predictbet"

    @property
    def DATABASE_URL(self):
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # Email verification
    FRONTEND_URL: str = "http://localhost:3000"  # URL de votre frontend
    VERIFICATION_URL: str = "/api/auth/verify-email"  # Endpoint de vérification

    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_TIME_WINDOW: int = 60  # seconds

    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # Security
    SECRET_KEY: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Security settings
    PASSWORD_RESET_TIMEOUT: int = 3600  # 1 hour
    MAX_LOGIN_ATTEMPTS: int = 5
    ACCOUNT_LOCKOUT_TIME: int = 1800  # 30 minutes

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # MLflow
    MLFLOW_TRACKING_URI: str = "http://mlflow:5000"

    class Config:
        env_file = ".env"


settings = Settings()
