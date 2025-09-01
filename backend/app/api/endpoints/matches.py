from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.api.deps import get_verified_user
from app.db.models import User, Match, ValueBet
from app.api.endpoints.auth import get_current_user
from app.schemas.models import Match as MatchSchema, ValueBet as ValueBetSchema

router = APIRouter()


@router.get("/value-bets", response_model=List[MatchSchema])
async def get_value_bets(
    skip: int = 0,
    limit: int = 100,
    min_value: float = 0.1,
    sport: str = None,
    league: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_verified_user),
):
    """
    Retourne les value bets détectés avec pagination
    """
    query = db.query(Match).filter(Match.value >= min_value)
    if sport:
        query = query.filter(Match.sport == sport)
    if league:
        query = query.filter(Match.league == league)

    value_bets = query.order_by(Match.value.desc()).offset(skip).limit(limit).all()

    return value_bets


@router.get("/{match_id}", response_model=MatchSchema)
async def get_match_details(
    match_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_verified_user),
):
    """
    Détails d'un match spécifique
    """
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match non trouvé")
    return match


@router.get("/{match_id}/value-bets", response_model=List[ValueBetSchema])
async def get_match_value_bets(
    match_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_verified_user),
):
    value_bets = db.query(ValueBet).filter(ValueBet.match_id == match_id).all()
    return value_bets
