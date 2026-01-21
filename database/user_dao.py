import sqlite3
from typing import Optional
from finance_manager.database.db_manager import DatabaseManager
from finance_manager.models.user import User

class UserDAO:
    """
    Data Access Object for User entities.
    Handles all database operations related to users.
    """
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def create_user(self, user: User) -> User:
        """
        Inserts a new user into the database.
        
        Args:
            user (User): The user object to create.
            
        Returns:
            User: The user object with the assigned ID.
            
        Raises:
            sqlite3.IntegrityError: If the username already exists.
        """
        query = "INSERT INTO users (username, password_hash) VALUES (?, ?)"
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (user.username, user.password_hash))
            user.id = cursor.lastrowid
            conn.commit()
            return user

    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Retrieves a user by their username.
        
        Args:
            username (str): The username to search for.
            
        Returns:
            Optional[User]: The found User object or None.
        """
        query = "SELECT * FROM users WHERE username = ?"
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (username,))
            row = cursor.fetchone()
            if row:
                return User.from_row(row)
            return None

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Retrieves a user by their ID.
        """
        query = "SELECT * FROM users WHERE id = ?"
        
        with self.db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (user_id,))
            row = cursor.fetchone()
            if row:
                return User.from_row(row)
            return None
