# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.api.endpoints import auth, matches, predictions, notifications
from app.api.websockets import manager
from app.db.session import engine
from app.db.models import Base
from app.core.config import settings
from app.middleware.security import SecurityMiddleware, RateLimitMiddleware
from app.core.exception_handlers import setup_exception_handlers
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi.staticfiles import StaticFiles
from app.api.endpoints import admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Créer les tables de la base de données au démarrage
    Base.metadata.create_all(bind=engine)
    yield
    # Nettoyer à l'arrêt
    await manager.disconnect()


app = FastAPI(
    title="Predict Bet Pulse API",
    description="API for sports betting predictions and value bet detection",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Instrumentation doit être fait APRÈS la création de l'app mais AVANT les middlewares
instrumentator = Instrumentator()
instrumentator.instrument(app)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware de sécurité
app.add_middleware(SecurityMiddleware)
app.add_middleware(
    RateLimitMiddleware,
    max_requests=settings.RATE_LIMIT_REQUESTS,
    time_window=settings.RATE_LIMIT_TIME_WINDOW,
)

# Gestionnaires d'exceptions
setup_exception_handlers(app)

# Exposer les métriques Prometheus
Instrumentator().expose(app)


# Inclure les routeurs
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(matches.router, prefix="/api/matches", tags=["matches"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["predictions"])
app.include_router(
    notifications.router, prefix="/api/notifications", tags=["notifications"]
)
# Ajoutez le routeur d'administration dans backend/app/main.py :
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(admin.router, tags=["admin"])


# Route WebSocket
app.add_websocket_route("/ws", manager.websocket_endpoint)


@app.get("/")
async def root():
    return {"message": "Predict Bet Pulse API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}


"""
@app.on_event("startup")
async def startup_event():
    setup_metrics(app)
"""
