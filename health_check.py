#!/usr/bin/env python3
"""
Script de vérification du système bancaire
Vérifie que tout est correctement configuré et prêt à démarrer
"""

import sys
from pathlib import Path
import subprocess

# Couleurs pour le terminal
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def check(condition, message, details=""):
    """Vérifie une condition et affiche le résultat"""
    if condition:
        print(f"{Colors.GREEN}✅{Colors.END} {message}")
        if details:
            print(f"   {details}")
    else:
        print(f"{Colors.RED}❌{Colors.END} {message}")
        if details:
            print(f"   {details}")
    return condition

def main():
    print(f"\n{Colors.BLUE}🔍 Vérification du système bancaire{Colors.END}")
    print("=" * 70)
    
    all_ok = True
    
    # Vérifier Python
    print(f"\n{Colors.BLUE}📍 Vérification de l'environnement{Colors.END}")
    print("-" * 70)
    
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    all_ok &= check(
        sys.version_info >= (3, 8),
        "Version Python",
        f"Python {python_version} (minimum requis: 3.8)"
    )
    
    # Vérifier les fichiers essentiels
    print(f"\n{Colors.BLUE}📍 Vérification des fichiers{Colors.END}")
    print("-" * 70)
    
    essential_files = [
        'requirements.txt',
        'config.ini',
        'server/main_server.py',
        'server/database.py',
        'server/user_manager.py',
        'server/transaction_manager.py',
        'client/main_client.py',
        'client/gui.py',
        'client/network_client.py',
        'common/protocols.py',
        'common/encryption.py',
        'common/models.py',
        'common/config_manager.py',
    ]
    
    for file in essential_files:
        file_path = Path(file)
        all_ok &= check(
            file_path.exists(),
            f"Fichier: {file}",
            f"Taille: {file_path.stat().st_size} bytes" if file_path.exists() else "Manquant"
        )
    
    # Vérifier les dépendances Python
    print(f"\n{Colors.BLUE}📍 Vérification des dépendances Python{Colors.END}")
    print("-" * 70)
    
    required_modules = [
        ('cryptography', 'Cryptographie'),
        ('sqlite3', 'SQLite3'),
        ('tkinter', 'Tkinter (GUI)'),
        ('socket', 'Socket (réseau)'),
        ('json', 'JSON'),
        ('threading', 'Threading'),
    ]
    
    for module, name in required_modules:
        try:
            __import__(module)
            all_ok &= check(True, f"Module: {name}")
        except ImportError:
            all_ok &= check(False, f"Module: {name}", "Non installé")
    
    # Vérifier les scripts de démarrage
    print(f"\n{Colors.BLUE}📍 Vérification des scripts{Colors.END}")
    print("-" * 70)
    
    scripts = [
        'run_server.sh',
        'run_client.sh',
        'run_tests.sh',
        'init_demo.py',
    ]
    
    for script in scripts:
        script_path = Path(script)
        all_ok &= check(
            script_path.exists(),
            f"Script: {script}",
            "Exécutable" if script_path.exists() and script_path.stat().st_mode & 0o111 else ""
        )
    
    # Vérifier la base de données
    print(f"\n{Colors.BLUE}📍 Vérification de la base de données{Colors.END}")
    print("-" * 70)
    
    db_dir = Path('database')
    all_ok &= check(
        db_dir.exists(),
        "Dossier database",
        f"Existant et accessible"
    )
    
    # Vérifier les imports
    print(f"\n{Colors.BLUE}📍 Vérification des imports{Colors.END}")
    print("-" * 70)
    
    import_tests = [
        ('from server.database import BankDatabase', 'Base de données'),
        ('from server.user_manager import UserManager', 'Gestionnaire utilisateurs'),
        ('from server.transaction_manager import TransactionManager', 'Gestionnaire transactions'),
        ('from common.encryption import SecurityManager', 'Sécurité'),
        ('from common.config_manager import ConfigManager', 'Configuration'),
        ('from common.protocols import MessageProtocol', 'Protocoles'),
    ]
    
    for import_stmt, name in import_tests:
        try:
            exec(import_stmt)
            all_ok &= check(True, f"Import: {name}")
        except ImportError as e:
            all_ok &= check(False, f"Import: {name}", str(e))
    
    # Vérification finale
    print("\n" + "=" * 70)
    if all_ok:
        print(f"{Colors.GREEN}✅ Tous les contrôles sont passés!{Colors.END}")
        print("\n🚀 Vous pouvez démarrer le système avec:")
        print("   Serveur: ./run_server.sh")
        print("   Client: ./run_client.sh")
        print("   Tests: ./run_tests.sh")
        return 0
    else:
        print(f"{Colors.RED}❌ Certains problèmes ont été détectés{Colors.END}")
        print("\n📝 Actions recommandées:")
        print("   1. Installez les dépendances: pip install -r requirements.txt")
        print("   2. Vérifiez que tous les fichiers sont présents")
        print("   3. Exécutez ce script à nouveau")
        return 1

if __name__ == '__main__':
    sys.exit(main())
