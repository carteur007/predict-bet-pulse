# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.api.endpoints import matches, predictions, notifications
from app.api.websockets import manager
from app.db.session import engine
from app.db.models import Base
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Créer les tables de la base de données au démarrage
    Base.metadata.create_all(bind=engine)
    yield
    # Nettoyer à l'arrêt
    await manager.disconnect_all()


app = FastAPI(
    title="Predict Bet Pulse API",
    description="API for sports betting predictions and value bet detection",
    version="1.0.0",
    lifespan=lifespan,
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routeurs
# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(matches.router, prefix="/api/matches", tags=["matches"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["predictions"])
app.include_router(
    notifications.router, prefix="/api/notifications", tags=["notifications"]
)

# Route WebSocket
app.add_websocket_route("/ws", manager.websocket_endpoint)


@app.get("/")
async def root():
    return {"message": "Predict Bet Pulse API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}
