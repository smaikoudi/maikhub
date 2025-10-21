"""
Configuration du Cerveau d'Inférence IA.
Gestion centralisée des variables d'environnement et paramètres.
"""

from pydantic_settings import BaseSettings
from pydantic import field_validator
from functools import lru_cache
from typing import List, Union
import os


class Settings(BaseSettings):
    """
    Paramètres globaux de l'application.
    Chargés depuis les variables d'environnement.
    """

    # Authentification API
    BRAIN_API_KEY: str = "your-secret-brain-api-key"

    # Configuration serveur
    APP_NAME: str = "Cerveau d'Inférence IA"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    ALLOWED_ORIGINS: Union[str, List[str]] = "*"

    # Chemins
    MODELS_CONFIG_PATH: str = "models_config.json"

    # Timeouts (secondes)
    REQUEST_TIMEOUT: int = 60

    # Métriques
    CARBON_EMISSION_FACTOR: float = 0.00034  # kg CO2 par requête (estimation)

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_origins(cls, v):
        """Parse ALLOWED_ORIGINS from string or list."""
        if isinstance(v, str):
            if v == "*":
                return ["*"]
            # Si c'est une chaîne séparée par des virgules
            return [origin.strip() for origin in v.split(",")]
        return v

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Retourne une instance singleton des paramètres.
    Cached pour éviter de relire le fichier .env à chaque appel.
    """
    return Settings()
