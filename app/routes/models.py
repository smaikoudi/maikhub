"""
Route pour la découverte des modèles disponibles.
Endpoint GET /models retourne la liste des modèles configurés.
"""

from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas.response import ModelsResponse, ModelInfo
from app.core.security import verify_api_key
from app.core.config import get_settings
import json
import logging
from pathlib import Path

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/models", response_model=ModelsResponse)
async def get_models(api_key: str = Depends(verify_api_key)):
    """
    Retourne la liste des modèles disponibles.

    Charge dynamiquement depuis models_config.json.

    Args:
        api_key: Clé API du cerveau (vérifiée par dépendance)

    Returns:
        ModelsResponse contenant la liste des modèles
    """
    settings = get_settings()

    config_path = Path(settings.MODELS_CONFIG_PATH)

    if not config_path.exists():
        logger.error(f"Fichier de configuration des modèles introuvable: {config_path}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Configuration des modèles introuvable",
        )

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        models = [ModelInfo(**model) for model in data.get("models", [])]

        return ModelsResponse(models=models)

    except json.JSONDecodeError as e:
        logger.exception(f"Erreur de parsing JSON: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur de lecture de la configuration des modèles",
        )
    except Exception as e:
        logger.exception(f"Erreur inattendue: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur interne: {str(e)}",
        )
