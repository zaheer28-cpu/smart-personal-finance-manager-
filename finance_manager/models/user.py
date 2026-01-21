from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class User:
    """
    User model representing a registered user.
    """
    username: str
    password_hash: str
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row: dict) -> 'User':
        """
        Create a User instance from a database row (sqlite3.Row).
        """
        return cls(
            id=row['id'],
            username=row['username'],
            password_hash=row['password_hash'],
            created_at=row['created_at']
        )
