import logging
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.models import AuditLog, User

logger = logging.getLogger(__name__)


class AuditService:
    @staticmethod
    def log_action(
        db: Session,
        user_id: int,
        action: str,
        details: str = None,
        status: str = "success",
    ):
        try:
            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                details=details,
                status=status,
                created_at=datetime.utcnow(),
            )
            db.add(audit_log)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to log audit action: {e}")
            db.rollback()

    @staticmethod
    def log_security_event(
        db: Session,
        action: str,
        details: str,
        user_id: int = None,
        ip_address: str = None,
    ):
        try:
            details_with_ip = details
            if ip_address:
                details_with_ip = f"{details} - IP: {ip_address}"

            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                details=details_with_ip,
                status="security",
                created_at=datetime.utcnow(),
            )
            db.add(audit_log)
            db.commit()
        except Exception as e:
            logger.error(f"Failed to log security event: {e}")
            db.rollback()


audit_service = AuditService()
