"""
Schémas Pydantic pour les réponses génériques.
"""

from pydantic import BaseModel, Field
from typing import List


class ModelInfo(BaseModel):
    """Informations sur un modèle disponible."""

    name: str = Field(..., description="Nom du modèle")
    provider: str = Field(..., description="Fournisseur (OpenAI, Mistral, Anthropic)")
    description: str = Field(..., description="Description du modèle")
    tags: List[str] = Field(..., description="Tags (ex: 'text', 'multimodal', 'image-generation')")
    type: str = Field(..., description="Type: 'text' ou 'image'")


class ModelsResponse(BaseModel):
    """Liste des modèles disponibles."""

    models: List[ModelInfo]

    class Config:
        json_schema_extra = {
            "example": {
                "models": [
                    {
                        "name": "GPT-4o",
                        "provider": "OpenAI",
                        "description": "Le dernier modèle phare d'OpenAI multi-modal.",
                        "tags": ["text", "multimodal"],
                        "type": "text",
                    },
                    {
                        "name": "DALL-E 3",
                        "provider": "OpenAI",
                        "description": "Modèle de génération d'image de haute qualité.",
                        "tags": ["image-generation"],
                        "type": "image",
                    },
                ]
            }
        }
