"""
Estimation de l'empreinte carbone des requêtes d'inférence.
Calcul basé sur la consommation énergétique estimée.
"""

from typing import Dict


# Estimation de la consommation énergétique par requête (kWh)
# Basé sur des études publiques et moyennes du secteur
ENERGY_CONSUMPTION: Dict[str, float] = {
    # OpenAI (estimation kWh par 1000 tokens)
    "gpt-4o": 0.0008,
    "gpt-4o-mini": 0.0002,
    "gpt-4-turbo": 0.0010,
    "gpt-3.5-turbo": 0.0003,
    # Mistral
    "mistral-large-latest": 0.0007,
    "mistral-medium-latest": 0.0005,
    "mistral-small-latest": 0.0002,
    "open-mistral-7b": 0.0001,
    "open-mixtral-8x7b": 0.0004,
    # Anthropic
    "claude-3-5-sonnet-20241022": 0.0008,
    "claude-3-opus-20240229": 0.0012,
    "claude-3-sonnet-20240229": 0.0007,
    "claude-3-haiku-20240307": 0.0002,
}

# Facteur d'émission carbone moyen (kg CO2 par kWh)
# Moyenne mondiale du mix énergétique
CARBON_INTENSITY = 0.475  # kg CO2/kWh


def estimate_carbon_footprint(model: str, total_tokens: int) -> float:
    """
    Estime l'empreinte carbone d'une requête.

    Args:
        model: Nom du modèle utilisé
        total_tokens: Nombre total de tokens (input + output)

    Returns:
        Empreinte carbone en kg CO2

    Formule:
        Énergie (kWh) = (total_tokens / 1000) * énergie_par_1k_tokens
        CO2 (kg) = Énergie (kWh) * facteur_d'intensité_carbone
    """
    model_key = model.lower().strip()

    # Consommation énergétique par 1000 tokens
    energy_per_1k = ENERGY_CONSUMPTION.get(model_key, 0.0005)

    # Calcul de l'énergie totale consommée
    energy_kwh = (total_tokens / 1000) * energy_per_1k

    # Calcul de l'empreinte carbone
    carbon_kg = energy_kwh * CARBON_INTENSITY

    return round(carbon_kg, 6)


def get_energy_info(model: str) -> float:
    """
    Retourne la consommation énergétique estimée par 1000 tokens.

    Args:
        model: Nom du modèle

    Returns:
        Consommation en kWh par 1000 tokens
    """
    model_key = model.lower().strip()
    return ENERGY_CONSUMPTION.get(model_key, 0.0005)
