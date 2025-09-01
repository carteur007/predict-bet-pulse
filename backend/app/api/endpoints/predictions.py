from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.api.deps import get_verified_user
from app.db.models import Prediction, Match
from app.schemas.models import Prediction as PredictionSchema
from app.api.endpoints.auth import get_current_user
from app.db.models import User

router = APIRouter()


@router.get("/", response_model=List[PredictionSchema])
async def get_predictions(
    skip: int = 0,
    limit: int = 100,
    match_id: str = None,
    prediction_model_version: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_verified_user),
):
    query = db.query(Prediction)

    if match_id:
        query = query.filter(Prediction.match_id == match_id)
    if prediction_model_version:
        query = query.filter(
            Prediction.prediction_model_version == prediction_model_version
        )

    predictions = (
        query.order_by(Prediction.created_at.desc()).offset(skip).limit(limit).all()
    )
    return predictions


@router.get("/match/{match_id}", response_model=List[PredictionSchema])
async def get_predictions_for_match(
    match_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_verified_user),
):
    # Vérifier que le match existe
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match non trouvé")

    predictions = db.query(Prediction).filter(Prediction.match_id == match_id).all()
    return predictions
