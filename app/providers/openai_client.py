"""
Client pour l'API OpenAI.
Gère les requêtes chat et génération d'images (DALL-E 3).
"""

import httpx
from typing import List, Dict, Tuple
from fastapi import HTTPException, status
import logging

logger = logging.getLogger(__name__)


class OpenAIClient:
    """Client asynchrone pour l'API OpenAI."""

    BASE_URL = "https://api.openai.com/v1"

    def __init__(self, api_key: str):
        """
        Initialise le client OpenAI.

        Args:
            api_key: Clé API OpenAI
        """
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Clé API OpenAI manquante dans provider_keys",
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
            model: Nom du modèle OpenAI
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
                        detail="Clé API OpenAI invalide",
                    )

                if response.status_code != 200:
                    logger.error(f"OpenAI API Error: {response.text}")
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail=f"Erreur OpenAI: {response.text}",
                    )

                data = response.json()

                reply = data["choices"][0]["message"]["content"]
                prompt_tokens = data["usage"]["prompt_tokens"]
                completion_tokens = data["usage"]["completion_tokens"]

                return reply, prompt_tokens, completion_tokens

        except httpx.TimeoutException:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="Timeout lors de l'appel à OpenAI",
            )
        except httpx.RequestError as e:
            logger.exception(f"Erreur de connexion OpenAI: {e}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Erreur de connexion à OpenAI: {str(e)}",
            )

    async def image_generation(
        self, prompt: str, model: str = "dall-e-3", size: str = "1024x1024", timeout: int = 60
    ) -> str:
        """
        Génère une image via DALL-E 3.

        Args:
            prompt: Description de l'image
            model: Modèle (dall-e-3 ou dall-e-2)
            size: Taille de l'image
            timeout: Timeout en secondes

        Returns:
            URL de l'image générée

        Raises:
            HTTPException: En cas d'erreur API
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {"model": model, "prompt": prompt, "n": 1, "size": size}

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(
                    f"{self.BASE_URL}/images/generations", headers=headers, json=payload
                )

                if response.status_code == 401:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Clé API OpenAI invalide",
                    )

                if response.status_code != 200:
                    logger.error(f"OpenAI Image API Error: {response.text}")
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail=f"Erreur OpenAI Image: {response.text}",
                    )

                data = response.json()
                image_url = data["data"][0]["url"]

                return image_url

        except httpx.TimeoutException:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="Timeout lors de la génération d'image OpenAI",
            )
        except httpx.RequestError as e:
            logger.exception(f"Erreur de connexion OpenAI Images: {e}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Erreur de connexion à OpenAI Images: {str(e)}",
            )
