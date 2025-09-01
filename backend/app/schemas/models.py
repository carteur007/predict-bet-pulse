# backend/app/schemas/models.py

from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime
from typing import Optional, List


class User(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    is_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, protected_namespaces=())


class ValueBet(BaseModel):
    value: float
    confidence: float
    detected_at: datetime
    bet_type: str

    model_config = ConfigDict(from_attributes=True)


class Match(BaseModel):
    id: str
    sport: str
    league: str
    home_team: str
    away_team: str
    time: datetime
    odds_home_win: float
    odds_draw: float
    odds_away_win: float
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: str
    predicted_probability: float
    value: float
    confidence: float
    detected_at: datetime
    value_bet: Optional[ValueBet] = None

    model_config = ConfigDict(from_attributes=True)


class Prediction(BaseModel):
    id: int
    match_id: str
    prediction_model_version: str
    home_win_prob: float
    draw_prob: float
    away_win_prob: float
    confidence: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class NotificationSettings(BaseModel):
    id: int
    user_id: int
    enabled: bool
    min_value: float
    min_confidence: float
    sports: str
    leagues: Optional[str] = None
    notify_by_email: bool
    notify_by_push: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
