from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import time
import logging
import os

logger = logging.getLogger(__name__)


class SecurityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Logging des requêtes
        start_time = time.time()

        # Logging des informations de session
        logger.info(f"Request path: {request.url.path}")
        logger.info(f"Cookies: {request.cookies}")

        # Headers de sécurité
        response = await call_next(request)

        # Ajout des headers de sécurité
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000; includeSubDomains"
        )
        # Remplacer la ligne Content-Security-Policy par :
        if os.environ.get("ENVIRONMENT") == "development":
            # Désactiver CSP en développement pour faciliter le débogage
            response.headers["Content-Security-Policy"] = (
                "default-src * 'unsafe-inline' 'unsafe-eval';"
            )
        else:
            # Politique stricte en production
            response.headers["Content-Security-Policy"] = (
                "default-src 'self';"
                "style-src 'self' https://cdnjs.cloudflare.com; "
                "font-src 'self' https://cdnjs.cloudflare.com; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "img-src 'self' data:; "
            )
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=()"

        # Mesure du temps de traitement
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)

        # Logging
        logger.info(
            f"{request.method} {request.url.path} - {response.status_code} - {process_time:.2f}s"
        )

        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int = 100, time_window: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = {}

    async def dispatch(self, request: Request, call_next):
        # Récupérer l'IP du client
        client_ip = request.client.host

        # Vérifier le rate limiting
        current_time = time.time()
        if client_ip in self.requests:
            # Nettoyer les requêtes anciennes
            self.requests[client_ip] = [
                t
                for t in self.requests[client_ip]
                if current_time - t < self.time_window
            ]

            # Vérifier si la limite est dépassée
            if len(self.requests[client_ip]) >= self.max_requests:
                from fastapi import HTTPException

                raise HTTPException(status_code=429, detail="Too many requests")

            # Ajouter la requête actuelle
            self.requests[client_ip].append(current_time)
        else:
            self.requests[client_ip] = [current_time]

        return await call_next(request)
