#!/bin/bash
# Script de démarrage du serveur bancaire pour Linux/Mac

echo "🏦 Démarrage du serveur bancaire..."
echo "=================================="

# Vérifier que Python est installé
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 n'est pas installé"
    exit 1
fi

# Vérifier que les dépendances sont installées
echo "📦 Vérification des dépendances..."
python3 -c "import cryptography" 2>/dev/null || {
    echo "⚠️  Installation des dépendances..."
    pip3 install -r requirements.txt
}

# Créer le dossier database s'il n'existe pas
mkdir -p database

# Démarrer le serveur
echo "✅ Serveur lancé sur 0.0.0.0:5555"
echo "📊 Press Ctrl+C pour arrêter"
echo ""

python3 server/main_server.py
