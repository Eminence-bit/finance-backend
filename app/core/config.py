"""
Application configuration and constants.
"""
from enum import Enum
from typing import Optional
from pydantic_settings import BaseSettings


class UserRole(str, Enum):
    """User role enumeration."""
    VIEWER = "viewer"
    ANALYST = "analyst"
    ADMIN = "admin"


class TransactionType(str, Enum):
    """Transaction type enumeration."""
    INCOME = "income"
    EXPENSE = "expense"


class Settings(BaseSettings):
    """Application settings."""
    app_name: str = "Finance Data Processing System"
    debug: bool = True
    database_url: str = "sqlite:///./finance_app.db"
    api_version: str = "v1"

    class Config:
        env_file = ".env"


settings = Settings()
