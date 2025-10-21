#!/bin/bash

# Script de démarrage rapide du Cerveau d'Inférence IA

echo "🚀 Démarrage du Cerveau d'Inférence IA..."
echo ""

# Vérifier que les dépendances sont installées
if ! python -c "import fastapi" 2>/dev/null; then
    echo "📦 Installation des dépendances..."
    pip install -r requirements.txt
fi

# Vérifier que le fichier .env existe
if [ ! -f .env ]; then
    echo "⚠️  Fichier .env non trouvé, copie depuis .env.example..."
    cp .env.example .env
    echo "⚙️  N'oubliez pas de configurer votre BRAIN_API_KEY dans .env"
fi

echo ""
echo "✅ Démarrage du serveur sur http://localhost:8000"
echo "📚 Documentation : http://localhost:8000/docs"
echo ""

# Démarrer le serveur
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
