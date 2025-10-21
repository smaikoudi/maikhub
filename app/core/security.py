"""
Gestion de la sécurité et de l'authentification.
Middleware et dépendances pour vérifier les clés API.
"""

from fastapi import Security, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.config import get_settings

security = HTTPBearer()


async def verify_api_key(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> str:
    """
    Vérifie que la clé API Bearer est valide.

    Args:
        credentials: Credentials HTTP extraits du header Authorization

    Returns:
        La clé API si valide

    Raises:
        HTTPException 401: Si la clé est absente ou invalide
    """
    settings = get_settings()

    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé API manquante. Utilisez Authorization: Bearer <API_KEY>",
        )

    api_key = credentials.credentials

    if api_key != settings.BRAIN_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé API invalide",
        )

    return api_key
