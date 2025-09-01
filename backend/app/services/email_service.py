# backend/app/services/email_service.py
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class EmailService:
    @staticmethod
    def send_verification_email(email: str, verification_token: str):
        # En mode développement, on logge juste l'email au lieu de l'envoyer
        verification_url = (
            f"http://localhost:8000/api/auth/verify-email?token={verification_token}"
        )
        logger.info(f"Un e-mail de vérification sera envoyé à: {email}")
        logger.info(f"Verification URL: {verification_url}")

        # En production, Nous intégrerions un vrai service d'email
        # Par exemple avec SendGrid, Mailgun, ou SMTP

        return True


email_service = EmailService()
