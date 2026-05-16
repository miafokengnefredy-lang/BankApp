#!/usr/bin/env python3
"""
Script d'initialisation et de test du système bancaire
Crée des utilisateurs de test et effectue quelques transactions
"""

import sys
from pathlib import Path
import sqlite3
import tempfile

# Ajouter le projet au chemin
sys.path.insert(0, str(Path(__file__).parent))

from server.database import BankDatabase
from server.user_manager import UserManager
from server.transaction_manager import TransactionManager
from common.encryption import SecurityManager


def init_demo_data():
    """Initialise les données de démonstration"""
    print("🏦 Initialisation du système bancaire de démonstration\n")
    print("=" * 60)
    
    # Créer la base de données
    print("📊 Création de la base de données...")
    db = BankDatabase('database/bank.db')
    user_manager = UserManager(db)
    transaction_manager = TransactionManager(db)
    
    # Créer les utilisateurs
    users_to_create = [
        ("alice", "alice_password_123"),
        ("bob", "bob_password_456"),
        ("charlie", "charlie_password_789"),
    ]
    
    print("\n👥 Création des utilisateurs:")
    for username, password in users_to_create:
        success, msg, user_id = user_manager.register_user(username, password)
        if success:
            print(f"   ✅ {username} inscrit avec succès")
            # Donner du solde initial
            db.update_balance(user_id, 1000)
        else:
            print(f"   ⚠️  {username} - {msg}")
    
    # Effectuer des transferts de test
    print("\n💸 Effectuation de transferts de test:")
    
    # Récupérer les utilisateurs
    alice = db.get_user("alice")
    bob = db.get_user("bob")
    
    # Alice transfère 200 à Bob
    success, msg = transaction_manager.transfer_money(alice['id'], "bob", 200)
    if success:
        print(f"   ✅ Alice a transféré 200€ à Bob")
    else:
        print(f"   ❌ Transfert échoué: {msg}")
    
    # Bob transfère 50 à Alice
    success, msg = transaction_manager.transfer_money(bob['id'], "alice", 50)
    if success:
        print(f"   ✅ Bob a transféré 50€ à Alice")
    else:
        print(f"   ❌ Transfert échoué: {msg}")
    
    # Afficher les soldes finaux
    print("\n💰 Soldes finaux:")
    for username in ["alice", "bob", "charlie"]:
        user = db.get_user(username)
        print(f"   {username}: {user['balance']}€")
    
    print("\n" + "=" * 60)
    print("✅ Initialisation terminée!")
    print("\nLe système est prêt à être utilisé!")
    print("\nUsernames et passwords de test:")
    print("   alice / alice_password_123")
    print("   bob / bob_password_456")
    print("   charlie / charlie_password_789")
    print("\nDémarrez le serveur avec: python server/main_server.py")
    print("Puis démarrez les clients avec: python client/main_client.py")


def reset_database():
    """Réinitialise la base de données"""
    import os
    db_path = 'database/bank.db'
    
    if os.path.exists(db_path):
        os.remove(db_path)
        print("✅ Base de données réinitialisée")
    else:
        print("ℹ️  Aucune base de données existante")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Initialisation du système bancaire')
    parser.add_argument('--reset', action='store_true', help='Réinitialiser la base de données')
    parser.add_argument('--demo', action='store_true', help='Charger les données de démonstration')
    
    args = parser.parse_args()
    
    if args.reset:
        reset_database()
    
    if args.demo or (not args.reset):
        init_demo_data()
