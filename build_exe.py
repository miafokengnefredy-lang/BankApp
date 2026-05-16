#!/usr/bin/env python3
import sys
import os

# Ajouter le dossier parent au PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import socket
import threading
import json
from datetime import datetime

# Imports absolus
from server.database import BankDatabase
from server.user_manager import UserManager
from server.transaction_manager import TransactionManager
from common.protocols import MessageProtocol, MSG_TYPES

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
        self.transaction_manager = TransactionManager(self.db)
        print("✅ Base de données initialisée")
        
    def start(self):
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(10)
        print(f"🚀 Serveur bancaire démarré sur {self.host}:{self.port}")
        print("📡 En attente de connexions... (Ctrl+C pour arrêter)")
        
        discovery_thread = threading.Thread(target=self.handle_discovery, daemon=True)
        discovery_thread.start()
        
        try:
            while True:
                client_socket, address = self.server_socket.accept()
                print(f"🔗 Nouvelle connexion de {address[0]}:{address[1]}")
                thread = threading.Thread(target=self.handle_client, args=(client_socket, address), daemon=True)
                thread.start()
        except KeyboardInterrupt:
            print("\n👋 Arrêt du serveur...")
            self.server_socket.close()
    
    def handle_discovery(self):
        discovery_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            discovery_socket.bind(('', 5557))
            print("🔍 Service de découverte activé (UDP 5557)")
            while True:
                data, addr = discovery_socket.recvfrom(1024)
                message = json.loads(data.decode())
                if message.get('type') == 'DISCOVER_SERVER':
                    response = {'type': 'SERVER_RESPONSE', 'server_ip': self.host, 'server_port': self.port}
                    discovery_socket.sendto(json.dumps(response).encode(), addr)
        except Exception as e:
            print(f"⚠️ Service découverte désactivé: {e}")
    
    def handle_client(self, client_socket, address):
        try:
            while True:
                data = client_socket.recv(4096)
                if not data:
                    break
                message = MessageProtocol.parse_message(data.decode())
                if not message:
                    continue
                response = self.process_message(message, address, client_socket)
                if response:
                    client_socket.send(json.dumps(response).encode())
        except Exception as e:
            print(f"⚠️ Erreur client: {e}")
        finally:
            client_socket.close()
            print(f"🔌 Déconnexion de {address[0]}")
    
    def process_message(self, message, address, client_socket):
        msg_type = message.get('type')
        data = message.get('data', {})
        session_token = message.get('session_token')
        
        # Authentification
        if msg_type == MSG_TYPES['AUTH_REQUEST']:
            success, msg, token = self.user_manager.authenticate_user(
                data.get('username', ''), 
                data.get('password', ''),
                address[0]
            )
            if success:
                with self.lock:
                    self.clients[token] = (client_socket, address)
                return {
                    'type': MSG_TYPES['AUTH_RESPONSE'],
                    'success': True,
                    'message': msg,
                    'session_token': token
                }
            return {'type': MSG_TYPES['AUTH_RESPONSE'], 'success': False, 'message': msg}
        
        # Opérations nécessitant authentification
        if not session_token or not self.user_manager.is_authenticated(session_token):
            return {'type': MSG_TYPES['ERROR'], 'message': 'Non authentifié'}
        
        user_id = self.user_manager.get_user_id_from_session(session_token)
        
        # Transfert
        if msg_type == MSG_TYPES['TRANSFER']:
            success, msg = self.transaction_manager.transfer_money(
                user_id, data.get('recipient', ''), float(data.get('amount', 0))
            )
            balance = self.transaction_manager.get_balance(user_id) if success else None
            return {'type': 'TRANSFER_RESPONSE', 'success': success, 'message': msg, 'balance': balance}
        
        # Solde
        elif msg_type == MSG_TYPES['BALANCE_QUERY']:
            balance = self.transaction_manager.get_balance(user_id)
            return {'type': 'BALANCE_RESPONSE', 'balance': balance}
        
        # Historique
        elif msg_type == MSG_TYPES['TRANSACTION_HISTORY']:
            history = self.transaction_manager.get_transaction_history(user_id)
            return {'type': 'HISTORY_RESPONSE', 'transactions': [dict(row) for row in history]}
        
        return {'type': MSG_TYPES['ERROR'], 'message': f'Type inconnu: {msg_type}'}

if __name__ == '__main__':
    print("=" * 50)
    print("🏦 SYSTÈME BANCAIRE - SERVEUR")
    print("=" * 50)
    server = BankServer()
    server.start()