# Cerveau d'Inférence IA

**Service backend FastAPI** agissant comme **proxy central d'inférence** pour des modèles d'IA de génération textuelle et visuelle (OpenAI, Mistral AI, Anthropic).

## Table des matières

- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Installation](#installation)
  - [Méthode 1: Installation locale](#méthode-1-installation-locale)
  - [Méthode 2: Docker](#méthode-2-docker)
- [Configuration](#configuration)
- [Utilisation](#utilisation)
  - [Endpoints disponibles](#endpoints-disponibles)
  - [Exemples de requêtes](#exemples-de-requêtes)
- [Tests](#tests)
- [Déploiement](#déploiement)
- [Structure du projet](#structure-du-projet)
- [Licence](#licence)

---

## Fonctionnalités

- **Proxy multi-fournisseurs** : Routage automatique vers OpenAI, Mistral AI ou Anthropic selon le modèle demandé
- **Génération textuelle** : Support de GPT-4o, Mistral Large, Claude 3.5 Sonnet, et plus
- **Génération d'images** : Détection automatique d'intention et redirection vers DALL-E 3
- **Authentification sécurisée** : Bearer token (clé API statique)
- **Métriques avancées** :
  - Calcul automatique des coûts (USD)
  - Mesure de latence
  - Estimation de l'empreinte carbone (kg CO₂)
- **API standardisée** : Format de réponse unifié pour tous les fournisseurs
- **Configuration dynamique** : Liste des modèles extensible via JSON
- **Documentation interactive** : Swagger UI et ReDoc intégrés

---

## Architecture

```
app/
├── main.py                    # Point d'entrée FastAPI
├── core/
│   ├── config.py              # Configuration centralisée
│   ├── security.py            # Authentification Bearer
│   └── error_handlers.py      # Gestion globale des erreurs
├── routes/
│   ├── chat.py                # Endpoint /chat/completions
│   └── models.py              # Endpoint /models
├── schemas/
│   ├── chat.py                # Schémas Pydantic pour chat
│   └── response.py            # Schémas pour les réponses
├── providers/
│   ├── openai_client.py       # Client OpenAI
│   ├── mistral_client.py      # Client Mistral AI
│   └── anthropic_client.py    # Client Anthropic
└── utils/
    ├── cost_estimator.py      # Calcul des coûts
    └── carbon_tracker.py      # Estimation carbone
```

---

## Installation

### Prérequis

- Python 3.11+
- pip

### Méthode 1: Installation locale

1. **Cloner le dépôt**

```bash
git clone https://github.com/votre-username/cerveau-inference-ia.git
cd cerveau-inference-ia
```

2. **Créer un environnement virtuel**

```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

3. **Installer les dépendances**

```bash
pip install -r requirements.txt
```

4. **Configurer les variables d'environnement**

```bash
cp .env.example .env
```

Éditez `.env` et configurez votre clé API du cerveau :

```env
BRAIN_API_KEY=votre-cle-secrete-unique
```

5. **Lancer le serveur**

```bash
uvicorn app.main:app --reload
```

Le service sera accessible sur : `http://localhost:8000`

---

### Méthode 2: Docker

1. **Construire l'image Docker**

```bash
docker-compose build
```

2. **Configurer la clé API**

Éditez `docker-compose.yml` ou créez un fichier `.env` :

```env
BRAIN_API_KEY=votre-cle-secrete-unique
```

3. **Lancer le conteneur**

```bash
docker-compose up -d
```

4. **Vérifier l'état**

```bash
docker-compose ps
docker-compose logs -f
```

---

## Configuration

### Variables d'environnement

| Variable                  | Description                                | Défaut                      |
| ------------------------- | ------------------------------------------ | --------------------------- |
| `BRAIN_API_KEY`           | Clé API pour authentifier les requêtes     | `your-secret-brain-api-key` |
| `APP_NAME`                | Nom de l'application                       | `Cerveau d'Inférence IA`    |
| `APP_VERSION`             | Version de l'API                           | `1.0.0`                     |
| `DEBUG`                   | Mode debug                                 | `False`                     |
| `HOST`                    | Adresse d'écoute                           | `0.0.0.0`                   |
| `PORT`                    | Port d'écoute                              | `8000`                      |
| `ALLOWED_ORIGINS`         | CORS - origines autorisées                 | `*`                         |
| `MODELS_CONFIG_PATH`      | Chemin vers le fichier de config modèles   | `models_config.json`        |
| `REQUEST_TIMEOUT`         | Timeout des requêtes (secondes)            | `60`                        |
| `CARBON_EMISSION_FACTOR`  | Facteur d'émission carbone (kg CO₂/kWh)    | `0.00034`                   |

### Configuration des modèles

Le fichier `models_config.json` contient la liste des modèles disponibles. Pour ajouter un nouveau modèle :

```json
{
  "models": [
    {
      "name": "nouveau-modele",
      "provider": "Fournisseur",
      "description": "Description du modèle",
      "tags": ["text", "fast"],
      "type": "text"
    }
  ]
}
```

**Important** : Assurez-vous que le modèle est également ajouté dans `app/routes/chat.py` dans `MODEL_PROVIDER_MAPPING`.

---

## Utilisation

### Documentation interactive

Une fois le serveur lancé, accédez à :

- **Swagger UI** : `http://localhost:8000/docs`
- **ReDoc** : `http://localhost:8000/redoc`

### Endpoints disponibles

| Méthode | Endpoint                     | Description                          | Auth requise |
| ------- | ---------------------------- | ------------------------------------ | ------------ |
| GET     | `/`                          | Statut de santé                      | Non          |
| GET     | `/health`                    | Vérification de santé                | Non          |
| GET     | `/api/v1/models`             | Liste des modèles disponibles        | Oui          |
| POST    | `/api/v1/chat/completions`   | Génération de texte/image            | Oui          |

---

### Exemples de requêtes

#### 1. Obtenir la liste des modèles

```bash
curl -X GET "http://localhost:8000/api/v1/models" \
  -H "Authorization: Bearer votre-cle-secrete-unique"
```

**Réponse** :

```json
{
  "models": [
    {
      "name": "GPT-4o",
      "provider": "OpenAI",
      "description": "Le dernier modèle phare d'OpenAI multi-modal.",
      "tags": ["text", "multimodal"],
      "type": "text"
    }
  ]
}
```

---

#### 2. Génération de texte (GPT-4o)

```bash
curl -X POST "http://localhost:8000/api/v1/chat/completions" \
  -H "Authorization: Bearer votre-cle-secrete-unique" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o",
    "prompt": "Explique la relativité générale en une phrase.",
    "history": [],
    "provider_keys": {
      "OPENAI_API_KEY": "sk-votre-cle-openai"
    }
  }'
```

**Réponse** :

```json
{
  "reply": "La relativité générale est une théorie de la gravitation développée par Einstein qui décrit la gravité comme une courbure de l'espace-temps causée par la masse et l'énergie.",
  "usage": {
    "prompt_tokens": 12,
    "completion_tokens": 38,
    "total_tokens": 50,
    "cost": 0.00041
  },
  "metrics": {
    "latency": 2.3,
    "carbon_footprint": 0.00002
  }
}
```

---

#### 3. Génération d'image (DALL-E 3)

```bash
curl -X POST "http://localhost:8000/api/v1/chat/completions" \
  -H "Authorization: Bearer votre-cle-secrete-unique" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o",
    "prompt": "Generate an image of a futuristic city at sunset",
    "provider_keys": {
      "OPENAI_API_KEY": "sk-votre-cle-openai"
    }
  }'
```

**Réponse** :

```json
{
  "reply": "Image générée avec succès: https://oaidalleapiprodscus.blob.core.windows.net/...",
  "usage": {
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "total_tokens": 0,
    "cost": 0.04
  },
  "metrics": {
    "latency": 8.5,
    "carbon_footprint": 0.001
  }
}
```

---

#### 4. Utilisation avec historique de conversation

```bash
curl -X POST "http://localhost:8000/api/v1/chat/completions" \
  -H "Authorization: Bearer votre-cle-secrete-unique" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "claude-3-5-sonnet-20241022",
    "prompt": "Continue l'\''histoire",
    "history": [
      {
        "role": "user",
        "content": "Raconte-moi une histoire de science-fiction"
      },
      {
        "role": "assistant",
        "content": "Il était une fois, dans une galaxie lointaine..."
      }
    ],
    "provider_keys": {
      "ANTHROPIC_API_KEY": "sk-ant-votre-cle-anthropic"
    }
  }'
```

---

## Tests

### Exécuter les tests

```bash
pytest
```

### Tests avec couverture

```bash
pytest --cov=app --cov-report=html
```

### Tests disponibles

- **Tests d'intégration** : Endpoints `/health`, `/models`, `/chat/completions`
- **Tests d'authentification** : Vérification des clés API
- **Tests de validation** : Modèles invalides, clés manquantes
- **Tests unitaires** : Calcul de coûts, empreinte carbone, détection d'intention image

---

## Déploiement

### Production avec Uvicorn

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Production avec Gunicorn + Uvicorn Workers

```bash
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

### Déploiement Docker en production

```bash
docker-compose -f docker-compose.yml up -d
```

---

## Structure du projet

```
cerveau-inference-ia/
│
├── app/                          # Code source principal
│   ├── __init__.py
│   ├── main.py                   # Application FastAPI
│   ├── core/                     # Configuration et sécurité
│   │   ├── config.py
│   │   ├── security.py
│   │   └── error_handlers.py
│   ├── routes/                   # Routes API
│   │   ├── chat.py
│   │   └── models.py
│   ├── schemas/                  # Schémas Pydantic
│   │   ├── chat.py
│   │   └── response.py
│   ├── providers/                # Clients fournisseurs IA
│   │   ├── openai_client.py
│   │   ├── mistral_client.py
│   │   └── anthropic_client.py
│   └── utils/                    # Utilitaires
│       ├── cost_estimator.py
│       └── carbon_tracker.py
│
├── tests/                        # Tests automatisés
│   ├── __init__.py
│   └── test_api.py
│
├── models_config.json            # Configuration des modèles
├── requirements.txt              # Dépendances Python
├── .env.example                  # Exemple de configuration
├── Dockerfile                    # Image Docker
├── docker-compose.yml            # Orchestration Docker
├── pytest.ini                    # Configuration pytest
└── README.md                     # Documentation
```

---

## Sécurité

- **Authentification Bearer** : Toutes les requêtes nécessitent une clé API valide
- **Validation stricte** : Schémas Pydantic pour valider les entrées
- **Gestion des erreurs** : Messages d'erreur standardisés sans fuite d'informations sensibles
- **Timeouts** : Protection contre les requêtes longues
- **CORS configurable** : Contrôle des origines autorisées

---

## Métriques et observabilité

Le service calcule automatiquement :

1. **Coût estimé** : Basé sur les tarifs publics des fournisseurs
2. **Latence** : Temps de réponse en secondes
3. **Empreinte carbone** : Estimation en kg CO₂ basée sur la consommation énergétique

---

## Contribuer

Les contributions sont les bienvenues ! Pour contribuer :

1. Forkez le projet
2. Créez une branche (`git checkout -b feature/amélioration`)
3. Commitez vos changements (`git commit -m 'Ajout d'une fonctionnalité'`)
4. Pushez vers la branche (`git push origin feature/amélioration`)
5. Ouvrez une Pull Request

---

## Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

---

## Support

Pour toute question ou problème :

- Ouvrez une issue sur GitHub
- Consultez la documentation interactive : `http://localhost:8000/docs`

---

**Développé avec FastAPI, Python et amour**
