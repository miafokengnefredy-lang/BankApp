import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
from contextlib import contextmanager
import threading

class BankDatabase:
    def __init__(self, db_path='database/bank.db'):
        os.makedirs('database', exist_ok=True)
        self.db_path = db_path
        self.lock = threading.Lock()
        self.init_database()
    
    def init_database(self):
        with self.get_connection() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash BLOB NOT NULL,
                    salt BLOB NOT NULL,
                    role TEXT NOT NULL DEFAULT 'client',
                    balance REAL DEFAULT 0.0,
                    full_name TEXT DEFAULT '',
                    email TEXT DEFAULT '',
                    phone TEXT DEFAULT '',
                    address TEXT DEFAULT '',
                    created_by INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (created_by) REFERENCES users (id)
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    account_number TEXT UNIQUE NOT NULL,
                    account_type TEXT DEFAULT 'checking',
                    balance REAL DEFAULT 0.0,
                    interest_rate REAL DEFAULT 0.0,
                    opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    from_account_id INTEGER,
                    to_account_id INTEGER,
                    from_user_id INTEGER,
                    to_user_id INTEGER,
                    amount REAL NOT NULL,
                    type TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    performed_by INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'completed',
                    FOREIGN KEY (from_account_id) REFERENCES accounts (id),
                    FOREIGN KEY (to_account_id) REFERENCES accounts (id)
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    ip_address TEXT,
                    connected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    action TEXT NOT NULL,
                    details TEXT,
                    ip_address TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS loans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    interest_rate REAL NOT NULL,
                    duration_months INTEGER NOT NULL,
                    monthly_payment REAL NOT NULL,
                    remaining_balance REAL NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_by INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
    
    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    # --- USERS ---
    def create_user(self, username, password_hash, salt, role='client', full_name='', email='', created_by=None):
        with self.lock:
            with self.get_connection() as conn:
                cursor = conn.execute(
                    '''INSERT INTO users (username, password_hash, salt, role, full_name, email, created_by) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)''',
                    (username, password_hash, salt, role, full_name, email, created_by)
                )
                user_id = cursor.lastrowid
                # Créer un compte bancaire automatiquement pour tous les utilisateurs
                account_number = f"ACC{user_id:06d}"
                account_type = 'admin' if role == 'admin' else ('employee' if role == 'employee' else 'checking')
                conn.execute(
                    'INSERT INTO accounts (user_id, account_number, account_type) VALUES (?, ?, ?)',
                    (user_id, account_number, account_type)
                )
                return user_id
    
    def get_user(self, username):
        with self.get_connection() as conn:
            return conn.execute('SELECT * FROM users WHERE username = ? AND is_active = 1', (username,)).fetchone()
    
    def get_user_by_id(self, user_id):
        with self.get_connection() as conn:
            return conn.execute('SELECT * FROM users WHERE id = ? AND is_active = 1', (user_id,)).fetchone()
    
    def get_all_users(self):
        with self.get_connection() as conn:
            return conn.execute('SELECT id, username, role, full_name, balance, is_active, created_at FROM users').fetchall()
    
    def get_users_by_role(self, role):
        with self.get_connection() as conn:
            return conn.execute('SELECT * FROM users WHERE role = ? AND is_active = 1', (role,)).fetchall()
    
    def update_user(self, user_id, **kwargs):
        with self.lock:
            with self.get_connection() as conn:
                for key, value in kwargs.items():
                    conn.execute(f'UPDATE users SET {key} = ? WHERE id = ?', (value, user_id))
    
    def deactivate_user(self, user_id):
        with self.lock:
            with self.get_connection() as conn:
                conn.execute('UPDATE users SET is_active = 0 WHERE id = ?', (user_id,))
    
    # --- ACCOUNTS ---
    def get_account(self, account_number):
        with self.get_connection() as conn:
            return conn.execute('SELECT * FROM accounts WHERE account_number = ? AND is_active = 1', (account_number,)).fetchone()
    
    def get_user_accounts(self, user_id):
        with self.get_connection() as conn:
            return conn.execute('SELECT * FROM accounts WHERE user_id = ? AND is_active = 1', (user_id,)).fetchall()
    
    def create_account(self, user_id, account_type='savings', initial_balance=0.0):
        with self.lock:
            with self.get_connection() as conn:
                account_number = f"ACC{user_id}{account_type[:2].upper()}{os.urandom(3).hex().upper()}"
                cursor = conn.execute(
                    'INSERT INTO accounts (user_id, account_number, account_type, balance) VALUES (?, ?, ?, ?)',
                    (user_id, account_number, account_type, initial_balance)
                )
                return cursor.lastrowid, account_number
    
    def update_balance(self, account_id, amount):
        with self.lock:
            with self.get_connection() as conn:
                conn.execute('UPDATE accounts SET balance = balance + ? WHERE id = ?', (amount, account_id))
    
    # --- TRANSACTIONS ---
    def create_transaction(self, from_account_id, to_account_id, from_user_id, to_user_id, amount, tx_type, description='', performed_by=None):
        with self.lock:
            with self.get_connection() as conn:
                cursor = conn.execute(
                    '''INSERT INTO transactions (from_account_id, to_account_id, from_user_id, to_user_id, amount, type, description, performed_by) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                    (from_account_id, to_account_id, from_user_id, to_user_id, amount, tx_type, description, performed_by)
                )
                return cursor.lastrowid
    
    def get_transactions(self, user_id=None, limit=100):
        with self.get_connection() as conn:
            if user_id:
                return conn.execute(
                    '''SELECT t.*, fu.username as from_user, tu.username as to_user 
                    FROM transactions t 
                    LEFT JOIN users fu ON t.from_user_id = fu.id 
                    LEFT JOIN users tu ON t.to_user_id = tu.id 
                    WHERE t.from_user_id = ? OR t.to_user_id = ? 
                    ORDER BY t.timestamp DESC LIMIT ?''',
                    (user_id, user_id, limit)
                ).fetchall()
            else:
                return conn.execute(
                    '''SELECT t.*, fu.username as from_user, tu.username as to_user 
                    FROM transactions t 
                    LEFT JOIN users fu ON t.from_user_id = fu.id 
                    LEFT JOIN users tu ON t.to_user_id = tu.id 
                    ORDER BY t.timestamp DESC LIMIT ?''',
                    (limit,)
                ).fetchall()
    
    # --- SESSIONS ---
    def create_session(self, session_id, user_id, ip_address):
        with self.get_connection() as conn:
            conn.execute('INSERT OR REPLACE INTO sessions (session_id, user_id, ip_address) VALUES (?, ?, ?)',
                        (session_id, user_id, ip_address))
    
    # --- AUDIT ---
    def add_audit_log(self, user_id, action, details, ip_address=''):
        with self.get_connection() as conn:
            conn.execute('INSERT INTO audit_logs (user_id, action, details, ip_address) VALUES (?, ?, ?, ?)',
                        (user_id, action, details, ip_address))
    
    def get_audit_logs(self, limit=200):
        with self.get_connection() as conn:
            return conn.execute(
                '''SELECT a.*, u.username FROM audit_logs a 
                LEFT JOIN users u ON a.user_id = u.id 
                ORDER BY a.timestamp DESC LIMIT ?''', (limit,)
            ).fetchall()
    
    # --- LOANS ---
    def create_loan(self, user_id, amount, interest_rate, duration_months):
        monthly_rate = interest_rate / 12 / 100
        monthly_payment = amount * (monthly_rate * (1 + monthly_rate) ** duration_months) / ((1 + monthly_rate) ** duration_months - 1)
        
        with self.get_connection() as conn:
            cursor = conn.execute(
                '''INSERT INTO loans (user_id, amount, interest_rate, duration_months, monthly_payment, remaining_balance) 
                VALUES (?, ?, ?, ?, ?, ?)''',
                (user_id, amount, interest_rate, duration_months, monthly_payment, amount)
            )
            return cursor.lastrowid
    
    def get_loans(self, user_id=None):
        with self.get_connection() as conn:
            if user_id:
                return conn.execute('SELECT * FROM loans WHERE user_id = ?', (user_id,)).fetchall()
            return conn.execute('SELECT * FROM loans').fetchall()
    
    # --- STATISTICS ---
    def get_stats(self):
        with self.get_connection() as conn:
            total_users = conn.execute('SELECT COUNT(*) FROM users WHERE is_active = 1').fetchone()[0]
            total_balance = conn.execute('SELECT SUM(balance) FROM accounts WHERE is_active = 1').fetchone()[0] or 0
            total_transactions = conn.execute('SELECT COUNT(*) FROM transactions').fetchone()[0]
            return {
                'total_users': total_users,
                'total_balance': total_balance,
                'total_transactions': total_transactions
            }
