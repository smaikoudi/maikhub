"""
Schémas Pydantic pour les requêtes et réponses de chat.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List


class Message(BaseModel):
    """Représente un message dans l'historique de conversation."""

    role: str = Field(..., description="Rôle: 'user', 'assistant', ou 'system'")
    content: str = Field(..., description="Contenu du message")


class ChatRequest(BaseModel):
    """
    Requête de chat/completions.
    """

    model: str = Field(
        ...,
        description="Nom du modèle (ex: 'gpt-4o', 'mistral-large-latest', 'claude-3-5-sonnet-20241022')",
        examples=["gpt-4o"],
    )

    prompt: str = Field(
        ..., description="Texte du prompt principal", min_length=1, max_length=50000
    )

    history: Optional[List[Message]] = Field(
        default=[], description="Historique de conversation"
    )

    provider_keys: Dict[str, str] = Field(
        ...,
        description="Dictionnaire contenant les clés API des fournisseurs",
        examples=[
            {
                "OPENAI_API_KEY": "sk-...",
                "MISTRAL_API_KEY": "...",
                "ANTHROPIC_API_KEY": "...",
            }
        ],
    )

    # Paramètres optionnels
    temperature: Optional[float] = Field(
        default=0.7, ge=0.0, le=2.0, description="Température de génération"
    )

    max_tokens: Optional[int] = Field(
        default=1000, ge=1, le=100000, description="Nombre maximum de tokens à générer"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "model": "gpt-4o",
                "prompt": "Explique la relativité générale.",
                "history": [
                    {"role": "user", "content": "Bonjour"},
                    {"role": "assistant", "content": "Bonjour ! Comment puis-je vous aider ?"},
                ],
                "provider_keys": {
                    "OPENAI_API_KEY": "sk-...",
                    "MISTRAL_API_KEY": "...",
                    "ANTHROPIC_API_KEY": "...",
                },
            }
        }


class Usage(BaseModel):
    """Statistiques d'utilisation de tokens."""

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float = Field(..., description="Coût estimé en USD")


class Metrics(BaseModel):
    """Métriques de performance."""

    latency: float = Field(..., description="Latence en secondes")
    carbon_footprint: float = Field(..., description="Empreinte carbone estimée en kg CO2")


class ChatResponse(BaseModel):
    """
    Réponse standardisée de chat/completions.
    """

    reply: str = Field(..., description="Réponse générée par le modèle")
    usage: Usage
    metrics: Metrics

    class Config:
        json_schema_extra = {
            "example": {
                "reply": "La relativité générale est une théorie de la gravitation...",
                "usage": {
                    "prompt_tokens": 50,
                    "completion_tokens": 150,
                    "total_tokens": 200,
                    "cost": 0.0015,
                },
                "metrics": {"latency": 5.2, "carbon_footprint": 0.00034},
            }
        }


class ErrorResponse(BaseModel):
    """Schéma standardisé des erreurs."""

    error: str = Field(..., description="Titre de l'erreur")
    message: str = Field(..., description="Description détaillée de l'erreur")
