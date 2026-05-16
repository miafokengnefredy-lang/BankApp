#!/usr/bin/env python3
"""
Script pour corriger les imports relatifs dans le projet
"""
import os
import re
from pathlib import Path

def fix_imports_in_file(filepath):
    """Corrige les imports dans un fichier Python"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Remplacer les imports absolus par des relatifs
    replacements = {
        'from server.database import': 'from .database import',
        'from server.user_manager import': 'from .user_manager import',
        'from server.transaction_manager import': 'from .transaction_manager import',
        'from common.protocols import': 'from ..common.protocols import',
        'from common.encryption import': 'from ..common.encryption import',
        'from common.models import': 'from ..common.models import',
    }
    
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    if content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ {filepath} corrigé")
        return True
    return False

def main():
    base_dir = Path(__file__).parent
    
    # Fichiers à vérifier
    files_to_check = [
        'server/main_server.py',
        'server/user_manager.py',
        'server/transaction_manager.py',
        'client/network_client.py',
        'client/gui.py',
        'client/main_client.py',
    ]
    
    print("🔧 Correction des imports...")
    modified = False
    
    for file_path in files_to_check:
        full_path = base_dir / file_path
        if full_path.exists():
            if fix_imports_in_file(full_path):
                modified = True
    
    if modified:
        print("\n✅ Imports corrigés avec succès !")
    else:
        print("\nℹ️ Aucune modification nécessaire")

if __name__ == '__main__':
    main()