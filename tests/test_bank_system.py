"""
Tests unitaires pour le système bancaire
"""
import unittest
import tempfile
import os
import sqlite3
from pathlib import Path

# Importer les modules à tester
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from server.database import BankDatabase
from server.user_manager import UserManager
from server.transaction_manager import TransactionManager
from common.encryption import SecurityManager


class TestSecurityManager(unittest.TestCase):
    """Tests pour le gestionnaire de sécurité"""
    
    def test_hash_password(self):
        """Teste le hachage des mots de passe"""
        password = "test_password_123"
        key, salt = SecurityManager.hash_password(password)
        
        self.assertIsNotNone(key)
        self.assertIsNotNone(salt)
        self.assertEqual(len(salt), 32)
    
    def test_verify_password(self):
        """Teste la vérification des mots de passe"""
        password = "test_password_123"
        key, salt = SecurityManager.hash_password(password)
        
        # Vérifier le bon mot de passe
        self.assertTrue(SecurityManager.verify_password(password, key, salt))
        
        # Vérifier un mauvais mot de passe
        self.assertFalse(SecurityManager.verify_password("wrong_password", key, salt))
    
    def test_generate_session_token(self):
        """Teste la génération de tokens de session"""
        token1 = SecurityManager.generate_session_token()
        token2 = SecurityManager.generate_session_token()
        
        self.assertIsNotNone(token1)
        self.assertIsNotNone(token2)
        self.assertNotEqual(token1, token2)
        self.assertGreater(len(token1), 20)


class TestBankDatabase(unittest.TestCase):
    """Tests pour la base de données bancaire"""
    
    def setUp(self):
        """Crée une base de données temporaire pour les tests"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test_bank.db')
        self.db = BankDatabase(self.db_path)
    
    def tearDown(self):
        """Nettoie la base de données temporaire"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_create_user(self):
        """Teste la création d'utilisateurs"""
        password_hash, salt = SecurityManager.hash_password("test_password")
        user_id = self.db.create_user("testuser", password_hash, salt)
        
        self.assertIsNotNone(user_id)
        self.assertGreater(user_id, 0)
    
    def test_get_user(self):
        """Teste la récupération d'utilisateurs"""
        password_hash, salt = SecurityManager.hash_password("test_password")
        user_id = self.db.create_user("testuser", password_hash, salt)
        
        user = self.db.get_user("testuser")
        self.assertIsNotNone(user)
        self.assertEqual(user['username'], "testuser")
        self.assertEqual(user['id'], user_id)
    
    def test_duplicate_username(self):
        """Teste qu'on ne peut pas créer deux utilisateurs avec le même nom"""
        password_hash, salt = SecurityManager.hash_password("test_password")
        self.db.create_user("testuser", password_hash, salt)
        
        # Essayer de créer un deuxième avec le même nom
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.create_user("testuser", password_hash, salt)
    
    def test_update_balance(self):
        """Teste la mise à jour du solde"""
        password_hash, salt = SecurityManager.hash_password("test_password")
        user_id = self.db.create_user("testuser", password_hash, salt)
        
        # Ajouter 100
        self.db.update_balance(user_id, 100)
        user = self.db.get_user_by_id(user_id)
        self.assertEqual(user['balance'], 100)
        
        # Enlever 50
        self.db.update_balance(user_id, -50)
        user = self.db.get_user_by_id(user_id)
        self.assertEqual(user['balance'], 50)


class TestUserManager(unittest.TestCase):
    """Tests pour le gestionnaire d'utilisateurs"""
    
    def setUp(self):
        """Crée une base de données temporaire"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test_bank.db')
        self.db = BankDatabase(self.db_path)
        self.user_manager = UserManager(self.db)
    
    def tearDown(self):
        """Nettoie"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_register_user_success(self):
        """Teste l'enregistrement réussi d'un utilisateur"""
        success, msg, user_id = self.user_manager.register_user("testuser", "password123")
        
        self.assertTrue(success)
        self.assertIn("réussie", msg.lower())
        self.assertIsNotNone(user_id)
    
    def test_register_user_duplicate(self):
        """Teste qu'on ne peut pas enregistrer deux fois le même utilisateur"""
        self.user_manager.register_user("testuser", "password123")
        success, msg, user_id = self.user_manager.register_user("testuser", "password456")
        
        self.assertFalse(success)
        self.assertIn("déjà pris", msg.lower())
    
    def test_register_user_short_password(self):
        """Teste qu'on ne peut pas enregistrer avec un mot de passe trop court"""
        success, msg, user_id = self.user_manager.register_user("testuser", "short")
        
        self.assertFalse(success)
        self.assertIn("8", msg)
    
    def test_authenticate_user(self):
        """Teste l'authentification"""
        self.user_manager.register_user("testuser", "password123")
        
        success, msg, token = self.user_manager.authenticate_user("testuser", "password123", "127.0.0.1")
        
        self.assertTrue(success)
        self.assertIsNotNone(token)
        self.assertTrue(self.user_manager.is_authenticated(token))
    
    def test_authenticate_user_wrong_password(self):
        """Teste l'authentification avec mauvais mot de passe"""
        self.user_manager.register_user("testuser", "password123")
        
        success, msg, token = self.user_manager.authenticate_user("testuser", "wrongpassword", "127.0.0.1")
        
        self.assertFalse(success)
        self.assertIsNone(token)


class TestTransactionManager(unittest.TestCase):
    """Tests pour le gestionnaire de transactions"""
    
    def setUp(self):
        """Crée une base de données temporaire"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test_bank.db')
        self.db = BankDatabase(self.db_path)
        self.user_manager = UserManager(self.db)
        self.transaction_manager = TransactionManager(self.db)
        
        # Créer deux utilisateurs de test
        self.user_manager.register_user("user1", "password123")
        self.user_manager.register_user("user2", "password456")
        
        # Ajouter du solde (les utilisateurs commencent avec 100)
        user1 = self.db.get_user("user1")
        user2 = self.db.get_user("user2")
        self.db.update_balance(user1['id'], 900)  # 100 + 900 = 1000
        self.db.update_balance(user2['id'], 400)  # 100 + 400 = 500
        
        self.user1_id = user1['id']
        self.user2_id = user2['id']
    
    def tearDown(self):
        """Nettoie"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_transfer_money_success(self):
        """Teste un transfert réussi"""
        success, msg = self.transaction_manager.transfer_money(
            self.user1_id, "user2", 100
        )
        
        self.assertTrue(success)
        
        # Vérifier les soldes
        user1 = self.db.get_user_by_id(self.user1_id)
        user2 = self.db.get_user_by_id(self.user2_id)
        
        self.assertEqual(user1['balance'], 900)
        self.assertEqual(user2['balance'], 600)
    
    def test_transfer_insufficient_balance(self):
        """Teste un transfert avec solde insuffisant"""
        success, msg = self.transaction_manager.transfer_money(
            self.user1_id, "user2", 2000
        )
        
        self.assertFalse(success)
        self.assertIn("Solde insuffisant", msg)
    
    def test_transfer_to_self(self):
        """Teste qu'on ne peut pas transférer à soi-même"""
        success, msg = self.transaction_manager.transfer_money(
            self.user1_id, "user1", 100
        )
        
        self.assertFalse(success)
        self.assertIn("soi-même", msg)
    
    def test_transfer_negative_amount(self):
        """Teste qu'on ne peut pas transférer une somme négative"""
        success, msg = self.transaction_manager.transfer_money(
            self.user1_id, "user2", -100
        )
        
        self.assertFalse(success)
        self.assertIn("positif", msg)
    
    def test_get_balance(self):
        """Teste la récupération du solde"""
        balance = self.transaction_manager.get_balance(self.user1_id)
        self.assertEqual(balance, 1000)


if __name__ == '__main__':
    unittest.main()
