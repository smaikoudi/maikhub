"""
Tests automatisés pour le Cerveau d'Inférence IA.
Utilise pytest et httpx.AsyncClient.
"""

import pytest
from httpx import AsyncClient
from app.main import app
from app.core.config import get_settings

settings = get_settings()


@pytest.mark.asyncio
async def test_health_check():
    """Test de l'endpoint de santé."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_root():
    """Test de l'endpoint racine."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


@pytest.mark.asyncio
async def test_get_models_without_auth():
    """Test de l'endpoint /models sans authentification."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/models")

    # Doit retourner 403 (Forbidden) car pas d'Authorization header
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_models_with_auth():
    """Test de l'endpoint /models avec authentification."""
    headers = {"Authorization": f"Bearer {settings.BRAIN_API_KEY}"}

    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/models", headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert len(data["models"]) > 0

    # Vérifier la structure d'un modèle
    model = data["models"][0]
    assert "name" in model
    assert "provider" in model
    assert "description" in model
    assert "tags" in model
    assert "type" in model


@pytest.mark.asyncio
async def test_chat_completions_without_auth():
    """Test de l'endpoint /chat/completions sans authentification."""
    payload = {
        "model": "gpt-4o",
        "prompt": "Hello",
        "provider_keys": {"OPENAI_API_KEY": "fake-key"},
    }

    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/api/v1/chat/completions", json=payload)

    # Doit retourner 403 (Forbidden)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_chat_completions_invalid_model():
    """Test avec un modèle invalide."""
    headers = {"Authorization": f"Bearer {settings.BRAIN_API_KEY}"}
    payload = {
        "model": "invalid-model-xyz",
        "prompt": "Hello",
        "provider_keys": {"OPENAI_API_KEY": "fake-key"},
    }

    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post(
            "/api/v1/chat/completions", json=payload, headers=headers
        )

    # Doit retourner 400 (Bad Request) pour modèle non reconnu
    assert response.status_code == 400
    data = response.json()
    assert "error" in data


@pytest.mark.asyncio
async def test_chat_completions_missing_provider_key():
    """Test avec clé de fournisseur manquante."""
    headers = {"Authorization": f"Bearer {settings.BRAIN_API_KEY}"}
    payload = {
        "model": "gpt-4o",
        "prompt": "Hello",
        "provider_keys": {},  # Clé OpenAI manquante
    }

    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post(
            "/api/v1/chat/completions", json=payload, headers=headers
        )

    # Doit retourner 403 (Forbidden) pour clé manquante
    assert response.status_code == 403
    data = response.json()
    assert "error" in data


@pytest.mark.asyncio
async def test_invalid_api_key():
    """Test avec une clé API invalide."""
    headers = {"Authorization": "Bearer invalid-key"}
    payload = {
        "model": "gpt-4o",
        "prompt": "Hello",
        "provider_keys": {"OPENAI_API_KEY": "fake-key"},
    }

    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post(
            "/api/v1/chat/completions", json=payload, headers=headers
        )

    # Doit retourner 401 (Unauthorized)
    assert response.status_code == 401
    data = response.json()
    assert "error" in data
    assert "invalide" in data["message"].lower()


# Tests unitaires des utilitaires


def test_cost_estimation():
    """Test du calcul de coûts."""
    from app.utils.cost_estimator import estimate_cost

    # Test pour GPT-4o
    cost = estimate_cost("gpt-4o", prompt_tokens=1000, completion_tokens=500)
    assert cost > 0
    assert isinstance(cost, float)

    # Test pour un modèle inconnu (doit utiliser tarif par défaut)
    cost_unknown = estimate_cost("unknown-model", prompt_tokens=1000, completion_tokens=500)
    assert cost_unknown > 0


def test_carbon_estimation():
    """Test du calcul d'empreinte carbone."""
    from app.utils.carbon_tracker import estimate_carbon_footprint

    # Test pour GPT-4o
    carbon = estimate_carbon_footprint("gpt-4o", total_tokens=1500)
    assert carbon > 0
    assert isinstance(carbon, float)

    # Test pour un modèle inconnu
    carbon_unknown = estimate_carbon_footprint("unknown-model", total_tokens=1500)
    assert carbon_unknown > 0


def test_image_intent_detection():
    """Test de la détection d'intention d'image."""
    from app.routes.chat import detect_image_generation_intent

    assert detect_image_generation_intent("Generate an image of a sunset") is True
    assert detect_image_generation_intent("Créer une illustration d'un chat") is True
    assert detect_image_generation_intent("Draw a picture of a house") is True
    assert detect_image_generation_intent("Explain quantum physics") is False
    assert detect_image_generation_intent("What is the capital of France?") is False


# Configuration pytest
@pytest.fixture
def anyio_backend():
    return "asyncio"
