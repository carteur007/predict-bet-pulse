import re
from typing import Any
from pydantic import BaseModel, validator, Field
from datetime import datetime, date


class StrictBaseModel(BaseModel):
    class Config:
        extra = "forbid"  # Interdit les champs supplémentaires


def validate_email(email: str) -> str:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email):
        raise ValueError("Format email Invalide")
    return email


def validate_password(password: str) -> str:
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    if not re.search(r"[A-Z]", password):
        raise ValueError("Password must contain at least one uppercase letter")
    if not re.search(r"[a-z]", password):
        raise ValueError("Password must contain at least one lowercase letter")
    if not re.search(r"[0-9]", password):
        raise ValueError("Password must contain at least one digit")
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValueError("Password must contain at least one special character")
    return password


def validate_date_not_past(value: date) -> date:
    if value < date.today():
        raise ValueError("Date cannot be in the past")
    return value


def sanitize_input(input_str: str) -> str:
    """Sanitize user input to prevent XSS attacks"""
    if not input_str:
        return input_str

    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>"\'();&]', "", input_str)
    # Limit length to prevent DoS attacks
    return sanitized[:1000]
