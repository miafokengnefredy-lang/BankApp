import json
import uuid
from datetime import datetime

class MessageProtocol:
    @staticmethod
    def create_message(msg_type, data, sender_id=None):
        return json.dumps({
            'message_id': str(uuid.uuid4()),
            'type': msg_type,
            'sender_id': sender_id,
            'timestamp': str(datetime.now()),
            'data': data
        })
    
    @staticmethod
    def parse_message(message):
        try:
            return json.loads(message)
        except json.JSONDecodeError:
            return None

# Types de messages
MSG_TYPES = {
    'AUTH_REQUEST': 'auth_request',
    'AUTH_RESPONSE': 'auth_response',
    'TRANSFER': 'transfer',
    'BALANCE_QUERY': 'balance_query',
    'TRANSACTION_HISTORY': 'transaction_history',
    'PEER_DISCOVERY': 'peer_discovery',
    'PEER_RESPONSE': 'peer_response',
    'BROADCAST': 'broadcast',
    'HEARTBEAT': 'heartbeat',
    'DIRECT_MSG': 'direct_msg',
    'ERROR': 'error'
}