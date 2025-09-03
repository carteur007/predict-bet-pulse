# backend/app/db/models.py
from sqlalchemy import (
    Column,
    String,
    DateTime,
    Float,
    Integer,
    Boolean,
    ForeignKey,
    Text,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import datetime

# Déclarer la base pour tous les modèles
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    verification_token = Column(
        String, unique=True, nullable=True
    )  # Token de vérification
    role = Column(String, default="user")  # Nouveau champ pour les rôles
    login_attempts = Column(
        Integer, default=0
    )  # Nouveau champ pour les tentatives de connexion
    locked_until = Column(
        DateTime, nullable=True
    )  # Nouveau champ pour le verrouillage de compte
    last_login = Column(DateTime, nullable=True)  # Nouveau champ pour le dernier login

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    # Relations
    notification_settings = relationship(
        "NotificationSettings", back_populates="user", uselist=False
    )
    predictions = relationship("Prediction", back_populates="user")

    # Optional: Add a default value for existing records
    def __init__(self, **kwargs):
        kwargs.setdefault("prediction_model_version", "v1.0")  # Set default version
        super().__init__(**kwargs)


class Match(Base):
    __tablename__ = "matches"

    id = Column(String, primary_key=True, index=True)
    sport = Column(String, index=True)
    league = Column(String, index=True)
    home_team = Column(String, index=True)
    away_team = Column(String, index=True)
    time = Column(DateTime)
    odds_home_win = Column(Float)
    odds_draw = Column(Float)
    odds_away_win = Column(Float)
    home_score = Column(Integer, nullable=True)
    away_score = Column(Integer, nullable=True)
    status = Column(
        String, default="scheduled"
    )  # scheduled, live, completed, cancelled
    predicted_probability = Column(Float)
    value = Column(Float)
    confidence = Column(Float)
    detected_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    # Relations
    predictions = relationship("Prediction", back_populates="match")
    value_bets = relationship("ValueBet", back_populates="match")


class ValueBet(Base):
    __tablename__ = "value_bets"

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(String, ForeignKey("matches.id"))
    bet_type = Column(String)  # home_win, draw, away_win
    value = Column(Float)
    confidence = Column(Float)
    detected_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    # Relations
    match = relationship("Match", back_populates="value_bets")


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(String, ForeignKey("matches.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    prediction_model_version = Column(String, nullable=True)
    home_win_prob = Column(Float)
    draw_prob = Column(Float)
    away_win_prob = Column(Float)
    confidence = Column(Float)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    # Relations
    match = relationship("Match", back_populates="predictions")
    user = relationship("User", back_populates="predictions")


class NotificationSettings(Base):
    __tablename__ = "notification_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    enabled = Column(Boolean, default=True)
    min_value = Column(Float, default=0.2)
    min_confidence = Column(Float, default=0.7)
    sports = Column(
        Text, default="football,basketball,tennis"
    )  # Liste séparée par des virgules
    leagues = Column(Text)  # Liste séparée par des virgules
    notify_by_email = Column(Boolean, default=True)
    notify_by_push = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    # Relations
    user = relationship("User", back_populates="notification_settings")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String)  # model_training, value_bet_detection, etc.
    details = Column(Text)
    status = Column(String)  # success, failure
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
