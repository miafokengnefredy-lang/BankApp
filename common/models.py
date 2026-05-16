from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class User:
    id: int
    username: str
    password_hash: bytes
    balance: float
    created_at: datetime
    is_active: bool = True

@dataclass
class Transaction:
    id: Optional[int]
    from_user_id: int
    to_user_id: int
    amount: float
    type: str
    timestamp: datetime
    status: str

@dataclass
class Session:
    session_id: str
    user_id: int
    ip_address: str
    connected_at: datetime
    last_activity: datetime