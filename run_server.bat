@echo off
REM Script de démarrage du serveur bancaire pour Windows

echo 🏦 Démarrage du serveur bancaire...
echo ==================================

REM Vérifier que Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé
    echo Installez Python de https://www.python.org
    pause
    exit /b 1
)

REM Vérifier que les dépendances sont installées
echo 📦 Vérification des dépendances...
python -c "import cryptography" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Installation des dépendances...
    pip install -r requirements.txt
)

REM Créer le dossier database s'il n'existe pas
if not exist database mkdir database

REM Démarrer le serveur
echo ✅ Serveur lancé sur 0.0.0.0:5555
echo 📊 Press Ctrl+C pour arrêter
echo.

python server/main_server.py
pause
