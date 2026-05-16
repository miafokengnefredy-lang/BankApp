#!/bin/bash
# Script pour exécuter les tests

echo "🧪 Exécution des tests unitaires..."
echo "===================================="

# Vérifier que Python est installé
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 n'est pas installé"
    exit 1
fi

# Installer les dépendances si nécessaire
echo "📦 Vérification des dépendances..."
python3 -c "import cryptography" 2>/dev/null || pip3 install -r requirements.txt

# Exécuter les tests
echo "✅ Tests lancés..."
echo ""

python3 -m pytest tests/ -v --tb=short

# Alternative si pytest n'est pas disponible
if [ $? -ne 0 ]; then
    echo "🔄 Utilisation de unittest..."
    python3 -m unittest discover -s tests -p "test_*.py" -v
fi
