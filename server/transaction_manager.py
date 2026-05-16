import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server.database import BankDatabase
import threading

class TransactionManager:
    def __init__(self, database: BankDatabase):
        self.db = database
        self.lock = threading.Lock()
    
    def transfer(self, from_user_id, to_account_number, amount, description=''):
        """Virement entre comptes"""
        if amount <= 0:
            return False, "Montant invalide"
        
        with self.lock:
            from_accounts = self.db.get_user_accounts(from_user_id)
            if not from_accounts:
                return False, "Aucun compte source"
            
            from_account = from_accounts[0]  # Compte principal
            if from_account['balance'] < amount:
                return False, "Solde insuffisant"
            
            to_account = self.db.get_account(to_account_number)
            if not to_account:
                return False, "Compte destinataire non trouvé"
            
            if from_account['id'] == to_account['id']:
                return False, "Même compte"
            
            self.db.update_balance(from_account['id'], -amount)
            self.db.update_balance(to_account['id'], amount)
            
            tx_id = self.db.create_transaction(
                from_account['id'], to_account['id'],
                from_user_id, to_account['user_id'],
                amount, 'TRANSFER', description, from_user_id
            )
            
            self.db.add_audit_log(from_user_id, "TRANSFER", f"Virement de {amount}€ vers {to_account_number}")
            return True, f"Virement de {amount}€ effectué"
    
    def deposit(self, employee_id, account_number, amount, description=''):
        """Dépôt par un employé"""
        if amount <= 0:
            return False, "Montant invalide"
        
        with self.lock:
            account = self.db.get_account(account_number)
            if not account:
                return False, "Compte non trouvé"
            
            self.db.update_balance(account['id'], amount)
            
            self.db.create_transaction(
                None, account['id'], employee_id, account['user_id'],
                amount, 'DEPOSIT', description, employee_id
            )
            
            self.db.add_audit_log(employee_id, "DEPOSIT", f"Dépôt de {amount}€ sur {account_number}")
            return True, f"Dépôt de {amount}€ effectué"
    
    def withdraw(self, employee_id, account_number, amount, description=''):
        """Retrait par un employé"""
        if amount <= 0:
            return False, "Montant invalide"
        
        with self.lock:
            account = self.db.get_account(account_number)
            if not account:
                return False, "Compte non trouvé"
            
            if account['balance'] < amount:
                return False, "Solde insuffisant"
            
            self.db.update_balance(account['id'], -amount)
            
            self.db.create_transaction(
                account['id'], None, account['user_id'], employee_id,
                amount, 'WITHDRAW', description, employee_id
            )
            
            self.db.add_audit_log(employee_id, "WITHDRAW", f"Retrait de {amount}€ de {account_number}")
            return True, f"Retrait de {amount}€ effectué"
    
    def get_balance(self, user_id):
        accounts = self.db.get_user_accounts(user_id)
        total = sum(a['balance'] for a in accounts)
        return total
    
    def get_transaction_history(self, user_id, limit=50):
        return self.db.get_transactions(user_id, limit)
