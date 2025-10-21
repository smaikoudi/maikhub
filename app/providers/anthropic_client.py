"""
Client pour l'API Anthropic (Claude).
Gère les requêtes de chat completion.
"""

import httpx
from typing import List, Dict, Tuple
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class AnthropicClient:
    """Client asynchrone pour l'API Anthropic."""

    BASE_URL = "https://api.anthropic.com/v1"
    ANTHROPIC_VERSION = "2023-06-01"

    def __init__(self, api_key: str):
        """
        Initialise le client Anthropic.

        Args:
            api_key: Clé API Anthropic
        """
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Clé API Anthropic manquante dans provider_keys",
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
            model: Nom du modèle Anthropic (ex: claude-3-5-sonnet-20241022)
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
            "x-api-key": self.api_key,
            "anthropic-version": self.ANTHROPIC_VERSION,
            "Content-Type": "application/json",
        }

        # Anthropic nécessite un format légèrement différent
        # Séparer le system message si présent
        system_message = None
        filtered_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                filtered_messages.append(msg)

        payload = {
            "model": model,
            "messages": filtered_messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        if system_message:
            payload["system"] = system_message

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(
                    f"{self.BASE_URL}/messages", headers=headers, json=payload
                )

                if response.status_code == 401:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Clé API Anthropic invalide",
                    )

                if response.status_code != 200:
                    logger.error(f"Anthropic API Error: {response.text}")
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail=f"Erreur Anthropic: {response.text}",
                    )

                data = response.json()

                # Anthropic retourne le contenu dans un format différent
                reply = data["content"][0]["text"]
                prompt_tokens = data["usage"]["input_tokens"]
                completion_tokens = data["usage"]["output_tokens"]

                return reply, prompt_tokens, completion_tokens

        except httpx.TimeoutException:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="Timeout lors de l'appel à Anthropic",
            )
        except httpx.RequestError as e:
            logger.exception(f"Erreur de connexion Anthropic: {e}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Erreur de connexion à Anthropic: {str(e)}",
            )
