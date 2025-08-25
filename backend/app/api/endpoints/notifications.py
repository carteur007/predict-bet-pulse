from fastapi import APIRouter

router = APIRouter()


@router.post("/settings")
async def update_notification_settings():
    """
    Gestion des préférences de notifications
    """
    # Implémentation temporaire pour les tests
    return {"message": "Settings updated"}
