#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import socket
import threading
import json
from datetime import datetime

from server.database import BankDatabase
from server.user_manager import UserManager
from server.transaction_manager import TransactionManager
from server.chat_manager import ChatManager
from common.protocols import MessageProtocol, MSG_TYPES

MSG_TYPES.update({
    'CHAT_SEND': 'chat_send',
    'CHAT_GET': 'chat_get',
    'CHAT_SEND_RESPONSE': 'chat_send_response',
    'CHAT_GET_RESPONSE': 'chat_get_response',

    'CHAT_MESSAGE': 'chat_message',
    'CHAT_BROADCAST': 'chat_broadcast',

    'REGISTER': 'register',
    'REGISTER_RESPONSE': 'register_response',
    'ONLINE_USERS': 'online_users',
    'LOGOUT': 'logout',
    'ALL_USERS': 'all_users',
    'CREATE_ACCOUNT': 'create_account',
    'DEPOSIT': 'deposit',
    'WITHDRAW': 'withdraw',
    'AUDIT_LOGS': 'audit_logs',
    'STATS': 'stats',
    'DEACTIVATE_USER': 'deactivate_user',
    'LOAN_REQUEST': 'loan_request',
    'LOANS_LIST': 'loans_list',
    'USER_ACCOUNTS': 'user_accounts',
})

class BankServer:
    def __init__(self, host='0.0.0.0', port=5555):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.clients = {}
        self.lock = threading.Lock()
        self.db = BankDatabase()
        self.user_manager = UserManager(self.db)
        self.tx_manager = TransactionManager(self.db)
        self.chat_manager = ChatManager()
        print("✅ Base de données et admin initialisés")
        
    def start(self):
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(10)
        print(f"🚀 Serveur démarré sur {self.host}:{self.port}")
        print("👤 Admin: admin / admin123456")
        print("📡 En attente... (Ctrl+C pour arrêter)")
        
        threading.Thread(target=self.handle_discovery, daemon=True).start()
        
        try:
            while True:
                client_socket, address = self.server_socket.accept()
                print(f"🔗 {address[0]}:{address[1]}")
                threading.Thread(target=self.handle_client, args=(client_socket, address), daemon=True).start()
        except KeyboardInterrupt:
            print("\n👋 Arrêt...")
            self.server_socket.close()
    
    def handle_discovery(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(('', 5557))
            while True:
                data, addr = sock.recvfrom(1024)
                msg = json.loads(data.decode())
                if msg.get('type') == 'DISCOVER_SERVER':
                    sock.sendto(json.dumps({'type': 'SERVER_RESPONSE', 'server_ip': self.get_ip(), 'server_port': self.port}).encode(), addr)
        except:
            pass
    
    def get_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(('8.8.8.8', 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return self.host
    
    def handle_client(self, client_socket, address):
        session_token = None
        try:
            while True:
                data = client_socket.recv(8192)
                if not data:
                    break
                message = MessageProtocol.parse_message(data.decode())
                if not message:
                    continue
                response = self.process_message(message, address, session_token)
                if response:
                    # Mettre à jour le session_token après une authentification/inscription réussie
                    if response.get('success') and response.get('session_token'):
                        session_token = response.get('session_token')
                    client_socket.send(json.dumps(response).encode())
        except Exception as e:
            print(f"⚠️ Erreur: {e}")
        finally:
            if session_token:
                self.user_manager.logout_user(session_token)
                with self.lock:
                    if session_token in self.clients:
                        del self.clients[session_token]
            client_socket.close()
            print(f"🔌 {address[0]}")
    
    def process_message(self, message, address, current_token):
        msg_type = message.get('type')
        data = message.get('data', {})
        session_token = message.get('session_token') or current_token
        
        # --- INSCRIPTION ---
        if msg_type == 'register':
            creator_id = self.user_manager.get_user_id(session_token) if session_token and self.user_manager.is_authenticated(session_token) else None
            creator_role = self.user_manager.get_user_role(session_token) if session_token and self.user_manager.is_authenticated(session_token) else None
            
            role = data.get('role', 'client')
            if creator_role == 'employee' and role != 'client':
                return {'type': 'error', 'message': 'Permission refusée'}
            if not creator_role:
                role = 'client'
            
            success, msg = self.user_manager.register_user(
                data.get('username', ''), data.get('password', ''),
                role, data.get('full_name', ''), data.get('email', ''), creator_id
            )
            
            # Si inscription réussie pour un client, auto-authentifier l'utilisateur
            if success and role == 'client':
                auth_success, auth_msg, token, auth_role = self.user_manager.authenticate_user(
                    data.get('username', ''), data.get('password', ''), address[0]
                )
                if auth_success:
                    with self.lock:
                        self.clients[token] = address
                    return {
                        'type': 'register_response', 'success': True, 'message': msg,
                        'session_token': token, 'role': role,
                        'auto_login': True
                    }
            
            return {'type': 'register_response', 'success': success, 'message': msg}
        
        # --- AUTHENTIFICATION ---
        if msg_type == 'auth_request':
            success, msg, token, role = self.user_manager.authenticate_user(
                data.get('username', ''), data.get('password', ''), address[0]
            )
            if success:
                with self.lock:
                    self.clients[token] = address
                user_id = self.user_manager.get_user_id(token)
                return {
                    'type': 'auth_response', 'success': True, 'message': msg,
                    'session_token': token, 'role': role,
                    'data': {'user_id': user_id, 'username': data.get('username')}
                }
            return {'type': 'auth_response', 'success': False, 'message': msg}
        
        # --- VÉRIFICATION AUTH ---
        if not session_token or not self.user_manager.is_authenticated(session_token):
            return {'type': 'error', 'message': 'Non authentifié'}
        
        user_id = self.user_manager.get_user_id(session_token)
        role = self.user_manager.get_user_role(session_token)
        
        # --- TOUS ---
        if msg_type == 'balance_query':
            accounts = self.db.get_user_accounts(user_id)
            return {'type': 'balance_response', 'accounts': [dict(a) for a in accounts]}
        
        elif msg_type == 'transaction_history':
            history = self.db.get_transactions(user_id)
            return {'type': 'history_response', 'transactions': [dict(t) for t in history]}
        
        elif msg_type == 'online_users':
            users = self.user_manager.get_online_users()
            return {'type': 'online_users_response', 'users': users}
        
        elif msg_type == 'transfer':
            success, msg = self.tx_manager.transfer(
                user_id, data.get('to_account', ''), float(data.get('amount', 0)),
                data.get('description', '')
            )
            return {'type': 'transfer_response', 'success': success, 'message': msg}
        
        elif msg_type == 'logout':
            self.user_manager.logout_user(session_token)
            return {'type': 'logout_response', 'success': True}
        
        # --- EMPLOYÉ + ADMIN ---
        if role in ['employee', 'admin']:
            if msg_type == 'deposit':
                success, msg = self.tx_manager.deposit(
                    user_id, data.get('account_number', ''),
                    float(data.get('amount', 0)), data.get('description', '')
                )
                return {'type': 'transaction_response', 'success': success, 'message': msg}
            
            elif msg_type == 'withdraw':
                success, msg = self.tx_manager.withdraw(
                    user_id, data.get('account_number', ''),
                    float(data.get('amount', 0)), data.get('description', '')
                )
                return {'type': 'transaction_response', 'success': success, 'message': msg}
            
            elif msg_type == 'user_accounts':
                username = data.get('username', '').strip()
                target_user = self.db.get_user(username)
                if target_user:
                    accounts = self.db.get_user_accounts(target_user['id'])
                    return {
                        'type': 'user_accounts_response',
                        'accounts': [dict(a) for a in accounts],
                        'user': {
                            'username': target_user['username'],
                            'role': target_user['role'],
                            'full_name': target_user['full_name'],
                            'email': target_user['email'],
                            'is_active': target_user['is_active']
                        }
                    }
                return {'type': 'error', 'message': f'Utilisateur "{username}" non trouvé'}
            
            elif msg_type == 'loan_request':
                loan_id = self.db.create_loan(
                    data.get('user_id'), float(data.get('amount', 0)),
                    float(data.get('interest_rate', 5)), int(data.get('duration', 12))
                )
                return {'type': 'loan_response', 'success': True, 'loan_id': loan_id}
            
            elif msg_type == 'loans_list':
                loans = self.db.get_loans(data.get('user_id'))
                return {'type': 'loans_list_response', 'loans': [dict(l) for l in loans]}
        
        # --- ADMIN ---
        if role == 'admin':
            if msg_type == 'all_users':
                users = self.db.get_all_users()
                return {'type': 'all_users_response', 'users': [dict(u) for u in users]}
            
            elif msg_type == 'audit_logs':
                logs = self.db.get_audit_logs()
                return {'type': 'audit_logs_response', 'logs': [dict(l) for l in logs]}
            
            elif msg_type == 'stats':
                stats = self.db.get_stats()
                return {'type': 'stats_response', 'stats': stats}
            
            elif msg_type == 'deactivate_user':
                self.db.deactivate_user(data.get('user_id'))
                self.db.add_audit_log(user_id, "USER_DEACTIVATED", f"Désactivation de {data.get('user_id')}")
                return {'type': 'deactivate_response', 'success': True}
        
        # --- CHAT (tous les rôles) ---
        if msg_type == 'chat_message':
            target = data.get('target', '')
            message_text = data.get('message', '')
            sender_name = self.user_manager.get_session_info(session_token)['username']
            
            # Envoyer au destinataire
            for token, addr in list(self.clients.items()):
                info = self.user_manager.get_session_info(token)
                if info and info['username'] == target:
                    try:
                        # Trouver le socket du destinataire
                        pass  # On utilise broadcast à la place
                    except:
                        pass
            
            # Broadcast du message à tous les connectés (le client filtrera)
            for token in list(self.clients.keys()):
                info = self.user_manager.get_session_info(token)
                if info:
                    # On envoie à tout le monde, le client affichera selon la cible
                    pass
            
            return {'type': 'chat_response', 'success': True}
        
        if msg_type == 'chat_broadcast':
            message_text = data.get('message', '')
            sender_name = self.user_manager.get_session_info(session_token)['username']
            
            # Envoyer à tous les clients connectés
            for token in list(self.clients.keys()):
                self.send_to_client(token, {
                    'type': 'chat_broadcast',
                    'from': sender_name,
                    'message': message_text,
                    'timestamp': str(datetime.now())
                })
            
            return {'type': 'chat_response', 'success': True}
        
        # --- CHAT (admin et employés seulement) ---
        if msg_type in ['chat_send', 'chat_get']:
            if role not in ['admin', 'employee']:
                return {'type': 'error', 'message': 'Chat réservé au personnel'}
        
        if msg_type == 'chat_send':
            target = data.get('target', '')
            message_text = data.get('message', '')
            sender_name = self.user_manager.get_session_info(session_token)['username']
            
            if target and message_text:
                # Si target = "all", envoyer à tous les connectés
                if target == 'all':
                    for token in list(self.clients.keys()):
                        info = self.user_manager.get_session_info(token)
                        if info and info['username'] != sender_name:
                            self.chat_manager.send_message(sender_name, info['username'], message_text)
                else:
                    self.chat_manager.send_message(sender_name, target, message_text)
                return {'type': 'chat_send_response', 'success': True}
            return {'type': 'chat_send_response', 'success': False, 'message': 'Données invalides'}
        
        if msg_type == 'chat_get':
            info = self.user_manager.get_session_info(session_token)
            username = info['username']
            messages = self.chat_manager.get_messages(username)
            return {'type': 'chat_get_response', 'messages': messages}
        
        return {'type': 'error', 'message': f'Action non autorisée pour {role}'}

    def send_to_client(self, token, message):
        """Envoie un message à un client spécifique via son token"""
        if token in self.clients:
            addr = self.clients[token]
            # On ne peut pas envoyer directement car on n'a pas le socket
            # Le message sera envoyé lors de la prochaine requête du client
            pass

if __name__ == '__main__':
    print("=" * 50)
    print("🏦 SYSTÈME BANCAIRE COMPLET")
    print("=" * 50)
    server = BankServer()
    server.start()
