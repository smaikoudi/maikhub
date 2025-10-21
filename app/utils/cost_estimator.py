"""
Estimation des coûts par modèle et nombre de tokens.
Tarification basée sur les prix publics des fournisseurs (janvier 2025).
"""

from typing import Dict


# Tarifs par million de tokens (USD)
# Format: {"model_name": {"input": prix_input, "output": prix_output}}
PRICING_TABLE: Dict[str, Dict[str, float]] = {
    # OpenAI
    "gpt-4o": {"input": 2.50, "output": 10.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4-turbo": {"input": 10.00, "output": 30.00},
    "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
    # Mistral
    "mistral-large-latest": {"input": 2.00, "output": 6.00},
    "mistral-medium-latest": {"input": 2.70, "output": 8.10},
    "mistral-small-latest": {"input": 0.20, "output": 0.60},
    "open-mistral-7b": {"input": 0.25, "output": 0.25},
    "open-mixtral-8x7b": {"input": 0.70, "output": 0.70},
    # Anthropic
    "claude-3-5-sonnet-20241022": {"input": 3.00, "output": 15.00},
    "claude-3-opus-20240229": {"input": 15.00, "output": 75.00},
    "claude-3-sonnet-20240229": {"input": 3.00, "output": 15.00},
    "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
}


def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """
    Estime le coût d'une requête.

    Args:
        model: Nom du modèle utilisé
        prompt_tokens: Nombre de tokens d'entrée
        completion_tokens: Nombre de tokens de sortie

    Returns:
        Coût estimé en USD (float)
    """
    # Normaliser le nom du modèle (minuscules)
    model_key = model.lower().strip()

    # Chercher le modèle dans la table de tarifs
    pricing = PRICING_TABLE.get(model_key)

    if not pricing:
        # Tarif par défaut si modèle inconnu
        pricing = {"input": 1.00, "output": 3.00}

    # Calcul: (tokens / 1_000_000) * prix_par_million
    input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
    output_cost = (completion_tokens / 1_000_000) * pricing["output"]

    total_cost = input_cost + output_cost

    return round(total_cost, 6)


def get_pricing_info(model: str) -> Dict[str, float]:
    """
    Retourne les tarifs d'un modèle.

    Args:
        model: Nom du modèle

    Returns:
        Dict avec "input" et "output" (prix par million de tokens)
    """
    model_key = model.lower().strip()
    return PRICING_TABLE.get(model_key, {"input": 1.00, "output": 3.00})
