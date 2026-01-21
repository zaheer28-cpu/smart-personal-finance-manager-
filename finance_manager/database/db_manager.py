import sqlite3
import logging
from typing import Optional
from contextlib import contextmanager

import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Use absolute path for DB to avoid CWD issues
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "finance_manager.db")

class DatabaseManager:
    """
    Manages SQLite database connections and schema initialization.
    """

    def __init__(self, db_name: str = DB_NAME):
        self.db_name = db_name
        self._conn = None
        
        # If using in-memory DB, we must keep the connection open
        if self.db_name == ":memory:":
            self._conn = sqlite3.connect(self.db_name)
            self._conn.execute("PRAGMA foreign_keys = ON;")
            self._conn.row_factory = sqlite3.Row

    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections.
        Ensures connections are closed properly (unless in-memory).
        """
        if self._conn:
            yield self._conn
            return

        conn = None
        try:
            conn = sqlite3.connect(self.db_name)
            # Enable foreign keys
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.row_factory = sqlite3.Row  # Access columns by name
            yield conn
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def initialize_database(self):
        """
        Creates the necessary tables if they do not exist.
        """
        schema_users = """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """

        schema_transactions = """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            type TEXT CHECK(type IN ('income', 'expense')) NOT NULL,
            date DATE NOT NULL,
            description TEXT,
            receipt_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """

        schema_budgets = """
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            limit_amount REAL NOT NULL,
            month_year TEXT NOT NULL, -- Format: YYYY-MM
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(user_id, category, month_year)
        );
        """

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(schema_users)
                cursor.execute(schema_transactions)
                cursor.execute(schema_budgets)
                
                # Migration: Add receipt_path if it doesn't exist
                try:
                    cursor.execute("ALTER TABLE transactions ADD COLUMN receipt_path TEXT")
                except sqlite3.OperationalError:
                    # Column likely already exists
                    pass
                    
                conn.commit()
                logger.info("Database schema initialized successfully.")
        except sqlite3.Error as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
