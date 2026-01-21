import pytest
from datetime import date
from finance_manager.database.db_manager import DatabaseManager
from finance_manager.services.transaction_service import TransactionService
from finance_manager.services.analytics_service import AnalyticsService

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
    return auth_service.register_user("analytic_user", "pass")

@pytest.fixture
def services(db_manager):
    return {
        'transaction': TransactionService(db_manager),
        'analytics': AnalyticsService(db_manager)
    }

def test_monthly_summary(services, test_user):
    ts = services['transaction']
    as_ = services['analytics']
    user_id = test_user.id
    
    ts.add_transaction(user_id, 1000, "Salary", "income", "2023-01-01")
    ts.add_transaction(user_id, 200, "Food", "expense", "2023-01-05")
    ts.add_transaction(user_id, 100, "Transport", "expense", "2023-01-10")
    
    summary = as_.get_monthly_summary(user_id)
    
    assert summary['income'] == 1000.0
    assert summary['expense'] == 300.0
    assert summary['savings'] == 700.0

def test_category_breakdown(services, test_user):
    ts = services['transaction']
    as_ = services['analytics']
    user_id = test_user.id
    
    ts.add_transaction(user_id, 50, "Food", "expense", "2023-01-01")
    ts.add_transaction(user_id, 50, "Food", "expense", "2023-01-02")
    ts.add_transaction(user_id, 30, "Transport", "expense", "2023-01-03")
    ts.add_transaction(user_id, 1000, "Salary", "income", "2023-01-01") # Should ignore income
    
    breakdown = as_.get_category_breakdown(user_id)
    
    assert breakdown['Food'] == 100.0
    assert breakdown['Transport'] == 30.0
    assert 'Salary' not in breakdown

def test_empty_data(services):
    as_ = services['analytics']
    summary = as_.get_monthly_summary(999)
    assert summary['income'] == 0.0
    assert summary['expense'] == 0.0
    
    breakdown = as_.get_category_breakdown(999)
    assert breakdown == {}
