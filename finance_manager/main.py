from finance_manager.database.db_manager import DatabaseManager
from finance_manager.services.auth_service import AuthService
from finance_manager.services.transaction_service import TransactionService
from finance_manager.services.analytics_service import AnalyticsService
from finance_manager.ui.cli import CliApp
import os

def main():
    # Initialize Database
    db_manager = DatabaseManager()
    db_manager.initialize_database()
    
    # Initialize Services
    auth_service = AuthService(db_manager)
    transaction_service = TransactionService(db_manager)
    analytics_service = AnalyticsService(db_manager)
    
    # Start App
    app = CliApp(auth_service, transaction_service, analytics_service)
    app.start()

if __name__ == "__main__":
    main()
