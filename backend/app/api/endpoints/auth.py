from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.db.session import get_db
from app.db.models import User
from app.schemas.models import User as UserSchema
from app.core.config import settings
from app.services.email_service import email_service
from app.core.security import create_verification_token, verify_verification_token
from app.api.deps import get_current_user
from app.core.security import verify_password, get_password_hash, create_access_token
from app.services.audit_service import audit_service

router = APIRouter()


@router.post("/register", response_model=UserSchema)
async def register_user(email: str, password: str, db: Session = Depends(get_db)):
    # Vérifier si l'utilisateur existe déjà
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cet utilisateur( " + email + " ) existe déjà",
        )

    # Créer un nouvel utilisateur
    hashed_password = get_password_hash(password)
    verification_token = create_verification_token({"sub": email})
    db_user = User(
        email=email,
        hashed_password=hashed_password,
        verification_token=verification_token,
        is_verified=False,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # Envoyer l'email de vérification
    email_service.send_verification_email(email, verification_token)

    return db_user


@router.post("/login")
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    client_ip = request.client.host
    user = db.query(User).filter(User.email == form_data.username).first()

    # Vérifier si le compte est verrouillé
    if user and user.locked_until and user.locked_until > datetime.utcnow():
        audit_service.log_security_event(
            db,
            "account_locked",
            f"Account locked until {user.locked_until}",
            user.id,
            client_ip,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account temporarily locked due to too many failed login attempts",
        )

    if not user or not verify_password(form_data.password, user.hashed_password):
        # Incrémenter le compteur de tentatives échouées
        if user:
            user.login_attempts += 1
            # Verrouiller le compte si trop de tentatives
            if user.login_attempts >= settings.MAX_LOGIN_ATTEMPTS:
                user.locked_until = datetime.utcnow() + timedelta(
                    seconds=settings.ACCOUNT_LOCKOUT_TIME
                )
                audit_service.log_security_event(
                    db,
                    "account_locked_auto",
                    "Account locked due to too many failed login attempts",
                    user.id,
                    client_ip,
                )

            db.commit()

        audit_service.log_security_event(
            db,
            "login_failed",
            f"Failed login attempt for email: {form_data.username}",
            user.id if user else None,
            client_ip,
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Réinitialiser le compteur de tentatives après une connexion réussie
    user.login_attempts = 0
    user.locked_until = None
    user.last_login = datetime.utcnow()
    db.commit()

    # Vérifier si l'email a été validé
    if not user.is_verified:
        # Pour l'instant on ne fait rien mais en production ce sera une exception
        """
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail non vérifié. Veuillez vérifier votre courrier électronique pour le lien de vérification..",
            headers={"WWW-Authenticate": "Bearer"},
        )
        """

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )

    audit_service.log_action(
        db,
        user.id,
        "login_success",
        f"User logged in successfully from IP: {client_ip}",
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserSchema)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/verify-email")
async def verify_email(token: str, db: Session = Depends(get_db)):
    email = verify_verification_token(token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Jeton de vérification invalide ou expiré",
        )

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Utilisateur introuvable"
        )

    if user.is_verified:
        return {"message": "Email déjà vérifié"}

    # Marquer l'email comme vérifié
    user.is_verified = True
    user.verification_token = None  # Supprimer le token après utilisation
    db.commit()

    return {"message": "E-mail vérifié avec succès"}


@router.post("/resend-verification")
async def resend_verification(email: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Utilisateur introuvable"
        )

    if user.is_verified:
        return {"message": "Email déjà vérifié"}

    # Générer un nouveau token
    verification_token = create_verification_token({"sub": user.email})
    user.verification_token = verification_token
    db.commit()

    # Renvoyer l'email de vérification
    email_service.send_verification_email(user.email, verification_token)

    return {"message": "E-mail de vérification envoyé"}
