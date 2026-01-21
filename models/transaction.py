from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

@dataclass
class Transaction:
    """
    Transaction model representing a financial record.
    """
    user_id: int
    amount: float
    category: str
    type: str  # 'income' or 'expense'
    date: date
    description: Optional[str] = None
    receipt_path: Optional[str] = None
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row: dict) -> 'Transaction':
        """
        Create a Transaction instance from a database row.
        Handles date string to date object conversion.
        """
        # SQLite returns dates as strings, convert to date object
        date_obj = datetime.strptime(row['date'], '%Y-%m-%d').date() if isinstance(row['date'], str) else row['date']
        
        # Handle cases where receipt_path might not be in the row if we haven't migrated properly (though we have)
        receipt = row['receipt_path'] if 'receipt_path' in row.keys() else None

        return cls(
            id=row['id'],
            user_id=row['user_id'],
            amount=row['amount'],
            category=row['category'],
            type=row['type'],
            date=date_obj,
            description=row['description'],
            receipt_path=receipt,
            created_at=row['created_at']
        )
