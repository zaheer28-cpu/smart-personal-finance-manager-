import sqlite3
from typing import List, Optional
from datetime import date
from finance_manager.database.db_manager import DatabaseManager
from finance_manager.models.transaction import Transaction

class TransactionDAO:
    """
    Data Access Object for Transaction entities.
    """
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def add_transaction(self, transaction: Transaction) -> Transaction:
        """
        Adds a new transaction to the database.
        """
        query = """
        INSERT INTO transactions (user_id, amount, category, type, date, description, receipt_path)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (
                transaction.user_id,
                transaction.amount,
                transaction.category,
                transaction.type,
                transaction.date.isoformat(), # Store as YYYY-MM-DD
                transaction.description,
                transaction.receipt_path
            ))
            transaction.id = cursor.lastrowid
            conn.commit()
            return transaction

    def get_transactions_by_user(self, user_id: int) -> List[Transaction]:
        """
        Retrieves all transactions for a specific user, ordered by date descending.
        """
        query = "SELECT * FROM transactions WHERE user_id = ? ORDER BY date DESC, id DESC"
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (user_id,))
            rows = cursor.fetchall()
            return [Transaction.from_row(row) for row in rows]

    def get_transaction_by_id(self, transaction_id: int, user_id: int) -> Optional[Transaction]:
        """
        Retrieves a specific transaction belonging to a user.
        Ensures users can only access their own transactions.
        """
        query = "SELECT * FROM transactions WHERE id = ? AND user_id = ?"
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (transaction_id, user_id))
            row = cursor.fetchone()
            if row:
                return Transaction.from_row(row)
            return None

    def update_transaction(self, transaction: Transaction) -> bool:
        """
        Updates an existing transaction.
        """
        query = """
        UPDATE transactions 
        SET amount = ?, category = ?, type = ?, date = ?, description = ?, receipt_path = ?
        WHERE id = ? AND user_id = ?
        """
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (
                transaction.amount,
                transaction.category,
                transaction.type,
                transaction.date.isoformat(),
                transaction.description,
                transaction.receipt_path,
                transaction.id,
                transaction.user_id
            ))
            conn.commit()
            return cursor.rowcount > 0

    def delete_transaction(self, transaction_id: int, user_id: int) -> bool:
        """
        Deletes a transaction.
        """
        query = "DELETE FROM transactions WHERE id = ? AND user_id = ?"
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (transaction_id, user_id))
            conn.commit()
            return cursor.rowcount > 0
