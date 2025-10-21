# Guide de contribution

Merci de votre intérêt pour contribuer au Cerveau d'Inférence IA !

## Prérequis

- Python 3.11+
- Git
- Connaissance de FastAPI et Python asynchrone

## Configuration de l'environnement de développement

1. **Fork et clone du projet**

```bash
git clone https://github.com/votre-username/cerveau-inference-ia.git
cd cerveau-inference-ia
```

2. **Créer un environnement virtuel**

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. **Installer les dépendances**

```bash
pip install -r requirements.txt
```

4. **Configurer les variables d'environnement**

```bash
cp .env.example .env
# Éditez .env avec vos valeurs
```

## Structure du code

```
app/
├── main.py              # Point d'entrée FastAPI
├── core/                # Configuration et sécurité
├── routes/              # Endpoints API
├── schemas/             # Schémas Pydantic
├── providers/           # Clients fournisseurs IA
└── utils/               # Utilitaires
```

## Bonnes pratiques

### Style de code

- Suivre PEP 8
- Utiliser des type hints
- Documenter les fonctions avec des docstrings
- Noms de variables en français ou en anglais (cohérence)

### Tests

Tous les nouveaux endpoints doivent avoir des tests :

```bash
python -m pytest tests/ -v
```

### Commits

Format recommandé :

```
type(scope): description courte

Description détaillée si nécessaire
```

Types : `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

Exemples :
- `feat(providers): ajouter support pour Cohere`
- `fix(auth): corriger validation clé API`
- `docs(readme): mettre à jour instructions installation`

## Ajouter un nouveau fournisseur

1. **Créer le client**

Fichier : `app/providers/nouveau_provider_client.py`

```python
class NouveauProviderClient:
    def __init__(self, api_key: str):
        self.api_key = api_key

    async def chat_completion(...):
        # Implémentation
        pass
```

2. **Mettre à jour le mapping**

Fichier : `app/routes/chat.py`

```python
MODEL_PROVIDER_MAPPING = {
    "nouveau-modele": "nouveau_provider",
    # ...
}
```

3. **Ajouter les tarifs**

Fichier : `app/utils/cost_estimator.py`

```python
PRICING_TABLE = {
    "nouveau-modele": {"input": 1.00, "output": 3.00},
    # ...
}
```

4. **Ajouter les modèles**

Fichier : `models_config.json`

5. **Créer les tests**

Fichier : `tests/test_nouveau_provider.py`

## Processus de Pull Request

1. Créer une branche depuis `main`
   ```bash
   git checkout -b feature/ma-fonctionnalite
   ```

2. Faire vos modifications et commits

3. Exécuter les tests
   ```bash
   python -m pytest tests/ -v
   ```

4. Pousser vers votre fork
   ```bash
   git push origin feature/ma-fonctionnalite
   ```

5. Ouvrir une Pull Request vers `main`

## Questions ?

Ouvrez une issue sur GitHub pour toute question !
