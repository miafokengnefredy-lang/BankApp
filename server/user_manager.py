import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.encryption import SecurityManager
from server.database import BankDatabase
from datetime import datetime
import threading

class UserManager:
    def __init__(self, database: BankDatabase):
        self.db = database
        self.active_users = {}
        self.lock = threading.Lock()
        self.init_admin()
    
    def init_admin(self):
        """Crée l'admin par défaut s'il n'existe pas"""
        admin = self.db.get_user('admin')
        if not admin:
            pwd_hash, salt = SecurityManager.hash_password('admin123456')
            admin_id = self.db.create_user('admin', pwd_hash, salt, role='admin', full_name='Administrateur Système')
            # Donner 30 000 000 FCFA à l'admin
            import sqlite3
            conn = sqlite3.connect(self.db.db_path)
            conn.execute('UPDATE accounts SET balance = 30000000 WHERE user_id = ?', (admin_id,))
            conn.commit()
            conn.close()
            print("✅ Compte admin créé : admin / admin123456 (Solde: 30 000 000 FCFA)")
    
    def register_user(self, username, password, role='client', full_name='', email='', created_by=None):
        """Inscrit un utilisateur (employé peut créer des clients, admin peut créer des employés)"""
        if len(username) < 3:
            return False, "Nom d'utilisateur trop court (min 3)"
        if len(password) < 8:
            return False, "Mot de passe trop court (min 8)"
        if self.db.get_user(username):
            return False, "Nom d'utilisateur déjà pris"
        
        # Vérifier les permissions
        if role == 'employee' and created_by:
            creator = self.db.get_user_by_id(created_by)
            if not creator or creator['role'] != 'admin':
                return False, "Seul l'admin peut créer des employés"
        
        pwd_hash, salt = SecurityManager.hash_password(password)
        user_id = self.db.create_user(username, pwd_hash, salt, role, full_name, email, created_by)
        self.db.add_audit_log(created_by or user_id, "USER_CREATED", f"Création de {username} (rôle: {role})")
        return True, f"Utilisateur {username} créé avec succès"
    
    def authenticate_user(self, username, password, ip_address):
        """Authentifie un utilisateur"""
        user = self.db.get_user(username)
        if not user:
            return False, "Utilisateur non trouvé", None, None
        
        if SecurityManager.verify_password(password, user['password_hash'], user['salt']):
            session_token = SecurityManager.generate_session_token()
            self.db.create_session(session_token, user['id'], ip_address)
            
            with self.lock:
                self.active_users[session_token] = {
                    'user_id': user['id'],
                    'username': username,
                    'role': user['role'],
                    'ip_address': ip_address,
                    'connected_at': datetime.now()
                }
            
            self.db.add_audit_log(user['id'], "LOGIN", f"Connexion depuis {ip_address}", ip_address)
            return True, "Authentification réussie", session_token, user['role']
        return False, "Mot de passe incorrect", None, None
    
    def get_session_info(self, session_token):
        """Récupère les infos de session"""
        if session_token in self.active_users:
            return self.active_users[session_token]
        return None
    
    def logout_user(self, session_token):
        with self.lock:
            if session_token in self.active_users:
                user_data = self.active_users.pop(session_token)
                self.db.add_audit_log(user_data['user_id'], "LOGOUT", "Déconnexion")
                return True
        return False
    
    def is_authenticated(self, session_token):
        return session_token in self.active_users
    
    def get_user_id(self, session_token):
        info = self.get_session_info(session_token)
        return info['user_id'] if info else None
    
    def get_user_role(self, session_token):
        info = self.get_session_info(session_token)
        return info['role'] if info else None
    
    def get_online_users(self):
        with self.lock:
            return [{'username': d['username'], 'role': d['role']} for d in self.active_users.values()]
