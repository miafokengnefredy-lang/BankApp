import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import socket
import threading
import json
from typing import Dict, Optional, Callable

class NetworkClient:
    def __init__(self):
        self.server_socket = None
        self.session_token = None
        self.username = None
        self.connected = False
        self.message_callbacks = []
    
    def connect_to_server(self, host: str, port: int) -> bool:
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.settimeout(5)
            self.server_socket.connect((host, port))
            self.server_socket.settimeout(None)
            self.connected = True
            return True
        except Exception as e:
            print(f"Erreur de connexion: {e}")
            return False
    
    def discover_server(self) -> Optional[tuple]:
        discovery_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        discovery_socket.settimeout(3)
        try:
            message = json.dumps({'type': 'DISCOVER_SERVER'})
            discovery_socket.sendto(message.encode(), ('<broadcast>', 5557))
            data, addr = discovery_socket.recvfrom(1024)
            response = json.loads(data.decode())
            if response.get('type') == 'SERVER_RESPONSE':
                return response['server_ip'], response['server_port']
        except:
            pass
        finally:
            discovery_socket.close()
        return None
    
    def authenticate(self, username: str, password: str) -> dict:
        message = {
            'type': 'auth_request',
            'data': {'username': username, 'password': password}
        }
        response = self.send_message(message)
        if response and response.get('success'):
            self.session_token = response.get('session_token')
            self.username = username
        return response
    
    def send_message(self, message: dict) -> Optional[dict]:
        if not self.connected or not self.server_socket:
            return {'success': False, 'message': 'Non connecté'}
        try:
            message['session_token'] = self.session_token
            data = json.dumps(message).encode()
            self.server_socket.send(data)
            
            # Pour logout, ne pas attendre de réponse
            if message.get('type') == 'logout':
                return {'success': True}
            
            response_data = self.server_socket.recv(8192)
            if not response_data:
                return {'success': False, 'message': 'Pas de réponse'}
            
            return json.loads(response_data.decode())
        except json.JSONDecodeError:
            return {'success': False, 'message': 'Réponse invalide'}
        except socket.timeout:
            return {'success': False, 'message': 'Timeout'}
        except Exception as e:
            print(f"Erreur envoi: {e}")
            return {'success': False, 'message': str(e)}
    
    def listen_for_messages(self):
        while self.connected:
            try:
                data = self.server_socket.recv(4096)
                if not data:
                    break
                message = json.loads(data.decode())
                for callback in self.message_callbacks:
                    callback(message)
            except:
                break
        self.connected = False
    
    def add_message_callback(self, callback: Callable):
        self.message_callbacks.append(callback)
    
    def disconnect(self):
        self.connected = False
        self.session_token = None
        self.username = None
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
            self.server_socket = None
