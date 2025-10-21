"""
Gestionnaires globaux d'erreurs pour l'application.
Standardise le format des réponses d'erreur.
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging

logger = logging.getLogger(__name__)


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    Gère les exceptions HTTP standard.
    """
    logger.error(f"HTTP {exc.status_code}: {exc.detail} - Path: {request.url.path}")

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": get_error_title(exc.status_code),
            "message": str(exc.detail),
        },
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Gère les erreurs de validation Pydantic.
    """
    logger.error(f"Validation Error: {exc.errors()} - Path: {request.url.path}")

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "Requête invalide",
            "message": "Paramètres manquants ou invalides",
            "details": exc.errors(),
        },
    )


async def generic_exception_handler(request: Request, exc: Exception):
    """
    Gère toutes les exceptions non capturées.
    """
    logger.exception(f"Erreur interne non gérée: {exc} - Path: {request.url.path}")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Erreur interne du serveur",
            "message": "Une erreur inattendue s'est produite. Veuillez réessayer.",
        },
    )


def get_error_title(status_code: int) -> str:
    """
    Retourne un titre d'erreur en français selon le code HTTP.
    """
    error_titles = {
        400: "Requête invalide",
        401: "Non autorisé",
        403: "Accès refusé",
        404: "Ressource non trouvée",
        500: "Erreur interne du serveur",
        502: "Erreur du fournisseur",
        503: "Service indisponible",
    }

    return error_titles.get(status_code, f"Erreur {status_code}")
