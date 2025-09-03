from app.api.deps import get_admin_user, get_verified_user
from fastapi import APIRouter, Depends, Request, HTTPException, status, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from datetime import datetime, timedelta
from sqlalchemy import func, extract
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.security import verify_password, create_access_token, verify_token
from app.db.models import User, Match, Prediction, ValueBet, AuditLog
import logging

logger = logging.getLogger(__name__)


router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


# backend/app/api/endpoints/admin.py
@router.get("/admin/debug")
async def admin_debug(request: Request):
    return {"cookies": request.cookies, "headers": dict(request.headers)}


# Page de connexion à l'administration
@router.get("/admin/login", response_class=HTMLResponse)
async def admin_login(request: Request):
    return templates.TemplateResponse("admin/login.html", {"request": request})


# Traitement de la connexion
@router.post("/admin/login")
async def admin_login_post(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    # Vérifier les identifiants
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse(
            "admin/login.html",
            {"request": request, "error": "Email ou mot de passe incorrect"},
        )

    # Vérifier si l'utilisateur est administrateur
    if user.role != "admin":
        return templates.TemplateResponse(
            "admin/login.html",
            {"request": request, "error": "Accès réservé aux administrateurs"},
        )

    # Créer un token de session (simplifié pour la démo)
    access_token = create_access_token(data={"sub": user.email})

    # Rediriger vers le tableau de bord avec le token dans un cookie
    response = RedirectResponse(url="/admin", status_code=status.HTTP_302_FOUND)
    response.set_cookie(key="access_token", value=access_token, httponly=True)

    return response


# Page d'administration principale
@router.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    logger.info(f"Admin dashboard accessed by user: {current_user.email}")

    try:
        # Compter les utilisateurs, rôles, etc. pour le dashboard
        total_users = db.query(User).count()
        admin_users = db.query(User).filter(User.role == "admin").count()
        users_count = db.query(User).count()
        matches_count = db.query(Match).count()
        predictions_count = db.query(Prediction).count()
        value_bets_count = db.query(ValueBet).count()

        audit_logs = (
            db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(10).all()
        )

        return templates.TemplateResponse(
            "admin/dashboard.html",
            {
                "request": request,
                "user": current_user,
                "total_users": total_users,
                "admin_users": admin_users,
                "user": current_user,
                "users_count": users_count,
                "matches_count": matches_count,
                "predictions_count": predictions_count,
                "value_bets_count": value_bets_count,
                "audit_logs": audit_logs,
            },
        )
    except Exception as e:
        logger.error(f"Error rendering admin dashboard: {str(e)}")
        return HTMLResponse(content=f"Error: {str(e)}", status_code=500)


@router.get("/admin/users", response_class=HTMLResponse)
async def admin_users(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    users = db.query(User).all()
    # Calculer les statistiques pour les cartes
    total_users = len(users)
    active_users = len([u for u in users if u.is_active])
    verified_users = len([u for u in users if u.is_verified])
    admin_users = len([u for u in users if u.role == "admin"])

    return templates.TemplateResponse(
        "admin/users.html",
        {
            "request": request,
            "user": current_user,
            "users": users,
            "total_users": total_users,
            "active_users": active_users,
            "verified_users": verified_users,
            "admin_users": admin_users,
        },
    )


# Page de gestion des rôles
@router.get("/admin/roles", response_class=HTMLResponse)
async def admin_roles(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    # Récupérer les statistiques des utilisateurs
    total_users = db.query(User).count()
    admin_users = db.query(User).filter(User.role == "admin").count()
    active_users = db.query(User).filter(User.is_active == True).count()

    # Données factices pour les rôles (à remplacer par votre modèle de données réel)
    roles = [
        {
            "name": "admin",
            "description": "Administrateur",
            "user_count": admin_users,
            "permission_count": "Toutes",
            "is_active": True,
        },
        {
            "name": "user",
            "description": "Utilisateur standard",
            "user_count": total_users - admin_users,
            "permission_count": "Limitées",
            "is_active": True,
        },
    ]

    # Vérifier si l'utilisateur a les permissions d'administration
    if current_user.role != "admin":
        return templates.TemplateResponse(
            "error.html", {"request": request, "error": "Accès non autorisé"}
        )

    return templates.TemplateResponse(
        "admin/roles.html",
        {
            "request": request,
            "user": current_user,
            "roles": roles,
            "users_count": total_users,
        },
    )


@router.get("/admin/matches", response_class=HTMLResponse)
async def admin_matches(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    matches = db.query(Match).order_by(Match.time.desc()).limit(50).all()
    # Calculer les compteurs pour les cartes du dashboard
    # Calculer les statistiques pour les cartes
    total_matches = len(matches)
    value_bets_count = len([m for m in matches if m.value and m.value > 0.1])

    # Calculer les matches à venir et terminés
    now = datetime.now()
    upcoming_matches_count = len([m for m in matches if m.time and m.time > now])
    completed_matches_count = total_matches - upcoming_matches_count

    return templates.TemplateResponse(
        "admin/matches.html",
        {
            "request": request,
            "current_user": current_user,
            "matches": matches,
            "total_matches": total_matches,
            "value_bets_count": value_bets_count,
            "upcoming_matches_count": upcoming_matches_count,
            "completed_matches_count": completed_matches_count,
        },
    )


@router.get("/admin/predictions", response_class=HTMLResponse)
async def admin_predictions(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    predictions = (
        db.query(Prediction).order_by(Prediction.created_at.desc()).limit(50).all()
    )
    # Calculer la précision moyenne (exemple simplifié)
    total_accuracy = 0
    valid_predictions = 0

    for prediction in predictions:
        # Ici, vous devriez avoir une logique pour calculer la précision réelle
        # Pour l'instant, nous utilisons une valeur factice
        if hasattr(prediction, "confidence") and prediction.confidence:
            total_accuracy += prediction.confidence
            valid_predictions += 1

    average_accuracy = (
        total_accuracy / valid_predictions if valid_predictions > 0 else 0
    )

    # Compter les modèles actifs (exemple simplifié)
    active_models_count = (
        db.query(Prediction.prediction_model_version).distinct().count()
    )

    # Obtenir la dernière mise à jour
    last_prediction = (
        db.query(Prediction).order_by(Prediction.created_at.desc()).first()
    )
    last_update_time = (
        last_prediction.created_at.strftime("%d/%m/%Y %H:%M")
        if last_prediction
        else "N/A"
    )

    return templates.TemplateResponse(
        "admin/predictions.html",
        {
            "request": request,
            "user": current_user,
            "predictions": predictions,
            "average_accuracy": average_accuracy,
            "active_models_count": active_models_count,
            "last_update_time": last_update_time,
        },
    )


@router.get("/admin/audit", response_class=HTMLResponse)
async def admin_audit(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    audit_logs = (
        db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(100).all()
    )
    # Calculer les statistiques pour les cartes
    total_events = len(audit_logs)

    # Calculer les compteurs pour les cartes du dashboard
    # Événements d'aujourd'hui
    today = datetime.now().date()
    today_events_count = len(
        [log for log in audit_logs if log.created_at.date() == today]
    )

    # Compter les utilisateurs actifs (ayant eu une activité ce mois-ci)
    # Utilisateurs actifs (ayant eu une activité ce mois-ci)
    current_month = datetime.now().month
    current_year = datetime.now().year
    active_users = set()
    for log in audit_logs:
        if (
            log.created_at.month == current_month
            and log.created_at.year == current_year
        ):
            active_users.add(log.user_id)

    active_users_count = len(active_users)

    # Événements d'erreur
    error_events_count = len([log for log in audit_logs if log.status == "error"])

    return templates.TemplateResponse(
        "admin/audit.html",
        {
            "request": request,
            "user": current_user,
            "audit_logs": audit_logs,
            "total_events": total_events,
            "today_events_count": today_events_count,
            "active_users_count": active_users_count,
            "error_events_count": error_events_count,
        },
    )


# Déconnexion
@router.get("/admin/logout")
async def admin_logout():
    response = RedirectResponse(url="/admin/login")
    response.delete_cookie(key="access_token")
    return response
