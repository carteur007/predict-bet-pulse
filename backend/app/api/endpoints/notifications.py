from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_verified_user
from app.db.models import NotificationSettings, User
from app.schemas.models import NotificationSettings as NotificationSettingsSchema
from app.api.endpoints.auth import get_current_user

router = APIRouter()


@router.post("/settings", response_model=NotificationSettingsSchema)
async def update_notification_settings(
    settings: NotificationSettingsSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_verified_user),
):
    # Vérifier si des paramètres existent déjà pour cet utilisateur
    existing_settings = (
        db.query(NotificationSettings)
        .filter(NotificationSettings.user_id == current_user.id)
        .first()
    )

    if existing_settings:
        # Mettre à jour les paramètres existants
        for key, value in settings.dict(exclude_unset=True).items():
            setattr(existing_settings, key, value)
    else:
        # Créer de nouveaux paramètres
        new_settings = NotificationSettings(**settings.dict(), user_id=current_user.id)
        db.add(new_settings)

    db.commit()

    # Récupérer les paramètres mis à jour
    updated_settings = (
        db.query(NotificationSettings)
        .filter(NotificationSettings.user_id == current_user.id)
        .first()
    )

    return updated_settings


@router.get("/settings", response_model=NotificationSettingsSchema)
async def get_notification_settings(
    db: Session = Depends(get_db), current_user: User = Depends(get_verified_user)
):
    settings = (
        db.query(NotificationSettings)
        .filter(NotificationSettings.user_id == current_user.id)
        .first()
    )

    if not settings:
        # Créer des paramètres par défaut si aucun n'existe
        settings = NotificationSettings(
            user_id=current_user.id,
            enabled=True,
            min_value=0.2,
            min_confidence=0.7,
            sports="football,basketball,tennis",
            notify_by_email=True,
            notify_by_push=True,
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)

    return settings
