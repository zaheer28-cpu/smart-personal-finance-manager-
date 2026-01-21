import pytest
from datetime import date
from finance_manager.database.db_manager import DatabaseManager
from finance_manager.services.transaction_service import TransactionService

@pytest.fixture
def db_manager():
    manager = DatabaseManager(":memory:")
    manager.initialize_database()
    return manager

@pytest.fixture
def auth_service(db_manager):
    from finance_manager.services.auth_service import AuthService
    return AuthService(db_manager)

@pytest.fixture
def test_user(auth_service):
    return auth_service.register_user("testuser", "password")

@pytest.fixture
def transaction_service(db_manager):
    return TransactionService(db_manager)

def test_add_transaction_success(transaction_service, test_user):
    t = transaction_service.add_transaction(test_user.id, 100.50, "Food", "expense", "2023-10-01", "Lunch")
    assert t.id is not None
    assert t.amount == 100.50
    assert t.category == "Food"
    assert t.date == date(2023, 10, 1)

def test_add_transaction_invalid_date(transaction_service, test_user):
    with pytest.raises(ValueError, match="Invalid date"):
        transaction_service.add_transaction(test_user.id, 50, "Test", "expense", "invalid-date")

def test_add_transaction_negative_amount(transaction_service, test_user):
    with pytest.raises(ValueError, match="Amount must be positive"):
        transaction_service.add_transaction(test_user.id, -50, "Test", "expense", "2023-01-01")

def test_get_user_transactions(transaction_service, auth_service, test_user):
    transaction_service.add_transaction(test_user.id, 100, "A", "income", "2023-01-01")
    transaction_service.add_transaction(test_user.id, 200, "B", "expense", "2023-01-02")
    
    # Create another user
    other_user = auth_service.register_user("other", "pass")
    transaction_service.add_transaction(other_user.id, 500, "C", "income", "2023-01-01") 
    
    txs = transaction_service.get_user_transactions(test_user.id)
    assert len(txs) == 2
    assert txs[0].amount == 200 # Descending date order

def test_update_transaction(transaction_service, test_user):
    t = transaction_service.add_transaction(test_user.id, 100, "Old", "expense", "2023-01-01")
    updated = transaction_service.update_transaction(test_user.id, t.id, category="New", amount=150)
    
    assert updated is True
    txs = transaction_service.get_user_transactions(test_user.id)
    assert txs[0].category == "New"
    assert txs[0].amount == 150

def test_delete_transaction(transaction_service, test_user):
    t = transaction_service.add_transaction(test_user.id, 100, "Del", "expense", "2023-01-01")
    deleted = transaction_service.delete_transaction(test_user.id, t.id)
    assert deleted is True
    assert len(transaction_service.get_user_transactions(test_user.id)) == 0
