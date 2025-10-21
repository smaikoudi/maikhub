"""
Client pour l'API Mistral AI.
Gère les requêtes de chat completion.
"""

import httpx
from typing import List, Dict, Tuple
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class MistralClient:
    """Client asynchrone pour l'API Mistral AI."""

    BASE_URL = "https://api.mistral.ai/v1"

    def __init__(self, api_key: str):
        """
        Initialise le client Mistral.

        Args:
            api_key: Clé API Mistral
        """
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Clé API Mistral manquante dans provider_keys",
            )
        self.api_key = api_key

    async def chat_completion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 1000,
        timeout: int = 60,
    ) -> Tuple[str, int, int]:
        """
        Effectue une requête de chat completion.

        Args:
            model: Nom du modèle Mistral
            messages: Liste de messages formatés
            temperature: Température de génération
            max_tokens: Nombre max de tokens
            timeout: Timeout en secondes

        Returns:
            Tuple (réponse, prompt_tokens, completion_tokens)

        Raises:
            HTTPException: En cas d'erreur API
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(
                    f"{self.BASE_URL}/chat/completions", headers=headers, json=payload
                )

                if response.status_code == 401:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Clé API Mistral invalide",
                    )

                if response.status_code != 200:
                    logger.error(f"Mistral API Error: {response.text}")
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail=f"Erreur Mistral: {response.text}",
                    )

                data = response.json()

                reply = data["choices"][0]["message"]["content"]
                prompt_tokens = data["usage"]["prompt_tokens"]
                completion_tokens = data["usage"]["completion_tokens"]

                return reply, prompt_tokens, completion_tokens

        except httpx.TimeoutException:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="Timeout lors de l'appel à Mistral",
            )
        except httpx.RequestError as e:
            logger.exception(f"Erreur de connexion Mistral: {e}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Erreur de connexion à Mistral: {str(e)}",
            )
