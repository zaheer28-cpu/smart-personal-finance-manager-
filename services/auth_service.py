from typing import Optional
import sqlite3
from finance_manager.database.db_manager import DatabaseManager
from finance_manager.database.user_dao import UserDAO
from finance_manager.models.user import User
from finance_manager.utils.security import hash_password, verify_password

class AuthService:
    """
    Service layer for User Authentication.
    Handles business logic for registration and login.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.user_dao = UserDAO(db_manager)

    def register_user(self, username: str, password: str) -> User:
        """
        Registers a new user.
        
        Args:
            username (str): Desired username.
            password (str): Plain text password.
            
        Returns:
            User: The created User object.
            
        Raises:
            ValueError: If the username already exists or input is invalid.
        """
        if not username or not password:
            raise ValueError("Username and password cannot be empty.")
            
        if self.user_dao.get_user_by_username(username):
            raise ValueError(f"Username '{username}' is already taken.")
            
        hashed_pw = hash_password(password)
        new_user = User(username=username, password_hash=hashed_pw)
        
        try:
            return self.user_dao.create_user(new_user)
        except sqlite3.IntegrityError:
             # Double check safety, though we checked above.
             raise ValueError("Username already exists.")

    def login_user(self, username: str, password: str) -> Optional[User]:
        """
        Authenticates a user.
        
        Args:
            username (str): The username.
            password (str): The plain text password.
            
        Returns:
            Optional[User]: The User object if authentication succeeds, else None.
        """
        user = self.user_dao.get_user_by_username(username)
        
        if not user:
            return None
            
        if verify_password(password, user.password_hash):
            return user
            
        return None
