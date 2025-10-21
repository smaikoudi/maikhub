"""
Route pour les requêtes de chat/completions.
Point d'entrée principal du proxy d'inférence.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.chat import ChatRequest, ChatResponse, Usage, Metrics
from app.core.security import verify_api_key
from app.providers.openai_client import OpenAIClient
from app.providers.mistral_client import MistralClient
from app.providers.anthropic_client import AnthropicClient
from app.utils.cost_estimator import estimate_cost
from app.utils.carbon_tracker import estimate_carbon_footprint
from app.core.config import get_settings
import time
import logging
import re

router = APIRouter()
logger = logging.getLogger(__name__)


# Mappage modèle -> fournisseur
MODEL_PROVIDER_MAPPING = {
    # OpenAI
    "gpt-4o": "openai",
    "gpt-4o-mini": "openai",
    "gpt-4-turbo": "openai",
    "gpt-4": "openai",
    "gpt-3.5-turbo": "openai",
    # Mistral
    "mistral-large-latest": "mistral",
    "mistral-medium-latest": "mistral",
    "mistral-small-latest": "mistral",
    "open-mistral-7b": "mistral",
    "open-mixtral-8x7b": "mistral",
    # Anthropic
    "claude-3-5-sonnet-20241022": "anthropic",
    "claude-3-opus-20240229": "anthropic",
    "claude-3-sonnet-20240229": "anthropic",
    "claude-3-haiku-20240307": "anthropic",
}


def detect_image_generation_intent(prompt: str) -> bool:
    """
    Détecte si le prompt demande une génération d'image.

    Args:
        prompt: Le texte du prompt

    Returns:
        True si l'intention est de générer une image
    """
    image_keywords = [
        r"\bimage\b",
        r"\bphoto\b",
        r"\billustration\b",
        r"\bdessin\b",
        r"\bpicture\b",
        r"\bdraw\b",
        r"\bcreate.*image\b",
        r"\bgenerate.*image\b",
        r"\bvisualize\b",
        r"\bvisualiser\b",
    ]

    prompt_lower = prompt.lower()

    for pattern in image_keywords:
        if re.search(pattern, prompt_lower):
            return True

    return False


def get_provider(model: str) -> str:
    """
    Détermine le fournisseur à partir du nom du modèle.

    Args:
        model: Nom du modèle

    Returns:
        Nom du fournisseur ("openai", "mistral", "anthropic")

    Raises:
        HTTPException 400: Si le modèle n'est pas reconnu
    """
    model_key = model.lower().strip()

    provider = MODEL_PROVIDER_MAPPING.get(model_key)

    if not provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Modèle '{model}' non reconnu ou non supporté",
        )

    return provider


@router.post("/chat/completions", response_model=ChatResponse)
async def chat_completions(
    request: ChatRequest, api_key: str = Depends(verify_api_key)
):
    """
    Endpoint principal de chat/completions.

    Gère:
    - Routage automatique vers le bon fournisseur
    - Détection d'intention de génération d'image
    - Calcul des métriques (coût, latence, empreinte carbone)

    Args:
        request: Requête de chat
        api_key: Clé API du cerveau (vérifiée par dépendance)

    Returns:
        ChatResponse avec réponse, usage et métriques
    """
    settings = get_settings()
    start_time = time.time()

    # Détection d'intention image
    is_image_request = detect_image_generation_intent(request.prompt)

    if is_image_request:
        # Redirection vers DALL-E 3
        logger.info("Détection d'intention image -> redirection vers DALL-E 3")

        openai_key = request.provider_keys.get("OPENAI_API_KEY")
        if not openai_key:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Clé OPENAI_API_KEY requise pour la génération d'image",
            )

        client = OpenAIClient(api_key=openai_key)

        try:
            image_url = await client.image_generation(
                prompt=request.prompt, timeout=settings.REQUEST_TIMEOUT
            )

            latency = time.time() - start_time

            # Pour les images, on estime un coût fixe
            cost = 0.04  # Prix approximatif DALL-E 3 1024x1024

            return ChatResponse(
                reply=f"Image générée avec succès: {image_url}",
                usage=Usage(
                    prompt_tokens=0,
                    completion_tokens=0,
                    total_tokens=0,
                    cost=cost,
                ),
                metrics=Metrics(
                    latency=round(latency, 2),
                    carbon_footprint=0.001,  # Estimation
                ),
            )

        except HTTPException:
            raise
        except Exception as e:
            logger.exception(f"Erreur génération d'image: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erreur lors de la génération d'image: {str(e)}",
            )

    # Route normale : chat completion
    provider = get_provider(request.model)

    # Construire les messages
    messages = []

    # Ajouter l'historique
    for msg in request.history:
        messages.append({"role": msg.role, "content": msg.content})

    # Ajouter le prompt actuel
    messages.append({"role": "user", "content": request.prompt})

    # Appeler le bon fournisseur
    try:
        if provider == "openai":
            api_key_name = "OPENAI_API_KEY"
            provider_key = request.provider_keys.get(api_key_name)
            client = OpenAIClient(api_key=provider_key)

            reply, prompt_tokens, completion_tokens = await client.chat_completion(
                model=request.model,
                messages=messages,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                timeout=settings.REQUEST_TIMEOUT,
            )

        elif provider == "mistral":
            api_key_name = "MISTRAL_API_KEY"
            provider_key = request.provider_keys.get(api_key_name)
            client = MistralClient(api_key=provider_key)

            reply, prompt_tokens, completion_tokens = await client.chat_completion(
                model=request.model,
                messages=messages,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                timeout=settings.REQUEST_TIMEOUT,
            )

        elif provider == "anthropic":
            api_key_name = "ANTHROPIC_API_KEY"
            provider_key = request.provider_keys.get(api_key_name)
            client = AnthropicClient(api_key=provider_key)

            reply, prompt_tokens, completion_tokens = await client.chat_completion(
                model=request.model,
                messages=messages,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                timeout=settings.REQUEST_TIMEOUT,
            )

        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Fournisseur '{provider}' non implémenté",
            )

        # Calcul des métriques
        latency = time.time() - start_time
        total_tokens = prompt_tokens + completion_tokens

        cost = estimate_cost(request.model, prompt_tokens, completion_tokens)
        carbon = estimate_carbon_footprint(request.model, total_tokens)

        return ChatResponse(
            reply=reply,
            usage=Usage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                cost=cost,
            ),
            metrics=Metrics(
                latency=round(latency, 2), carbon_footprint=carbon
            ),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Erreur inattendue lors du chat completion: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur interne: {str(e)}",
        )
