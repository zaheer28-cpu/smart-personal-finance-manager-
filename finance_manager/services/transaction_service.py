from datetime import date, datetime
from typing import List, Optional
from finance_manager.database.db_manager import DatabaseManager
from finance_manager.database.transaction_dao import TransactionDAO
from finance_manager.models.transaction import Transaction

class TransactionService:
    """
    Service layer for managing financial transactions.
    """
    
    VALID_TYPES = {'income', 'expense'}
    
    def __init__(self, db_manager: DatabaseManager):
        self.transaction_dao = TransactionDAO(db_manager)

    def add_transaction(self, user_id: int, amount: float, category: str, type: str, date_str: str, description: Optional[str] = None, receipt_path: Optional[str] = None) -> Transaction:
        """
        Create a new transaction.
        
        Args:
            user_id: The ID of the owner.
            amount: The monetary value.
            category: e.g., 'Food', 'Salary'.
            type: 'income' or 'expense'.
            date_str: Date string in 'YYYY-MM-DD' format.
            description: Optional details.
            receipt_path: Optional path to stored receipt file.
        
        Raises:
            ValueError: If inputs are invalid.
        """
        # Validate inputs
        if type not in self.VALID_TYPES:
            raise ValueError(f"Invalid type. Must be one of {self.VALID_TYPES}")
        
        if amount <= 0:
            raise ValueError("Amount must be positive.")
            
        if not category:
            raise ValueError("Category cannot be empty.")
            
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Invalid date format. Use YYYY-MM-DD.")

        transaction = Transaction(
            user_id=user_id,
            amount=amount,
            category=category,
            type=type,
            date=date_obj,
            description=description,
            receipt_path=receipt_path
        )
        
        return self.transaction_dao.add_transaction(transaction)

    def get_user_transactions(self, user_id: int) -> List[Transaction]:
        """Get all transactions for a user."""
        return self.transaction_dao.get_transactions_by_user(user_id)

    def delete_transaction(self, user_id: int, transaction_id: int) -> bool:
        """Delete a user's transaction."""
        return self.transaction_dao.delete_transaction(transaction_id, user_id)
        
    def update_transaction(self, user_id: int, transaction_id: int, amount: float = None, category: str = None, type: str = None, date_str: str = None, description: str = None) -> bool:
        """
        Update an existing transaction. Only updates provided fields.
        """
        current_transaction = self.transaction_dao.get_transaction_by_id(transaction_id, user_id)
        if not current_transaction:
            raise ValueError("Transaction not found.")
            
        # Update fields if provided
        if amount is not None:
            if amount <= 0: raise ValueError("Amount must be positive")
            current_transaction.amount = amount
            
        if category is not None:
            if not category: raise ValueError("Category cannot be empty")
            current_transaction.category = category
            
        if type is not None:
            if type not in self.VALID_TYPES: raise ValueError(f"Invalid type")
            current_transaction.type = type
            
        if date_str is not None:
             try:
                current_transaction.date = datetime.strptime(date_str, "%Y-%m-%d").date()
             except ValueError:
                raise ValueError("Invalid date format")
                
        if description is not None:
            current_transaction.description = description
            
        return self.transaction_dao.update_transaction(current_transaction)
