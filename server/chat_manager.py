import threading
from datetime import datetime
from collections import defaultdict

class ChatManager:
    def __init__(self):
        self.messages = defaultdict(list)
        self.lock = threading.Lock()
    
    def send_message(self, from_user, to_user, message):
        with self.lock:
            msg = {
                'from': from_user,
                'to': to_user,
                'message': message,
                'timestamp': str(datetime.now()),
                'delivered': False
            }
            self.messages[to_user].append(msg)
            return True
    
    def get_messages(self, username):
        """Récupère et marque comme livrés les messages"""
        with self.lock:
            msgs = self.messages.get(username, [])
            result = []
            for msg in msgs:
                if not msg['delivered']:
                    result.append(msg)
                    msg['delivered'] = True
            return result
    
    def clear_old_messages(self, username):
        with self.lock:
            if username in self.messages:
                self.messages[username] = [m for m in self.messages[username] if not m['delivered']]
