import pytest
import os
import sys
from finance_manager.database.db_manager import DatabaseManager
from finance_manager.services.auth_service import AuthService

# Use an in-memory database for testing
@pytest.fixture
def db_manager():
    manager = DatabaseManager(":memory:")
    manager.initialize_database()
    return manager

@pytest.fixture
def auth_service(db_manager):
    return AuthService(db_manager)

def test_register_user(auth_service):
    user = auth_service.register_user("testuser", "securepass")
    assert user.username == "testuser"
    assert user.id is not None
    assert user.password_hash != "securepass" # Should be hashed

def test_login_success(auth_service):
    auth_service.register_user("loginuser", "password123")
    user = auth_service.login_user("loginuser", "password123")
    assert user is not None
    assert user.username == "loginuser"

def test_login_failure(auth_service):
    auth_service.register_user("failuser", "password123")
    user = auth_service.login_user("failuser", "wrongpassword")
    assert user is None

def test_duplicate_registration(auth_service):
    auth_service.register_user("dupuser", "pass")
    with pytest.raises(ValueError):
        auth_service.register_user("dupuser", "pass")
