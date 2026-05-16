@echo off
REM Script pour exécuter les tests sur Windows

echo 🧪 Exécution des tests unitaires...
echo ====================================

REM Vérifier que Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé
    pause
    exit /b 1
)

REM Installer les dépendances si nécessaire
echo 📦 Vérification des dépendances...
python -c "import cryptography" >nul 2>&1
if errorlevel 1 (
    echo Installation des dépendances...
    pip install -r requirements.txt
)

REM Exécuter les tests
echo ✅ Tests lancés...
echo.

python -m unittest discover -s tests -p "test_*.py" -v

pause
