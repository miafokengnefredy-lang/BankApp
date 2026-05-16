@echo off
REM Script de démarrage du client bancaire pour Windows

echo 💻 Démarrage du client bancaire...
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

REM Démarrer le client
echo ✅ Client lancé
echo.

python client/main_client.py
pause
