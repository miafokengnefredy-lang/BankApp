#!/bin/bash
# Script de démarrage du client bancaire pour Linux/Mac

echo "💻 Démarrage du client bancaire..."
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

# Démarrer le client
echo "✅ Client lancé"
echo ""

python3 client/main_client.py
