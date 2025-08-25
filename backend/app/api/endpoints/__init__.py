from .matches import router as matches_router
from .predictions import router as predictions_router
from .notifications import router as notifications_router

__all__ = ["matches_router", "predictions_router", "notifications_router"]
