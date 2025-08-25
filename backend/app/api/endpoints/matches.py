from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.models import Match

router = APIRouter()


@router.get("/value-bets", response_model=List[Match])
async def get_value_bets(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    """
    Retourne les value bets détectés avec pagination
    """
    # Implémentation temporaire pour les tests
    return []


@router.get("/{match_id}", response_model=Match)
async def get_match_details(match_id: str, db: Session = Depends(get_db)):
    """
    Détails d'un match spécifique
    """
    # Implémentation temporaire pour les tests
    raise HTTPException(status_code=404, detail="Match non trouvé")
