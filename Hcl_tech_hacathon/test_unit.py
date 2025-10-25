"""
Unit Tests for Smart Bank API
Run with: pytest test_unit.py -v
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, get_db
from main import app
from models import User, Account, Transaction
from auth import get_password_hash, verify_password, create_access_token
import jwt
import config

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_smart_bank.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override dependency
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Test client
client = TestClient(app)

# Setup and teardown
@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop after"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# ==================== AUTHENTICATION TESTS ====================

class TestAuthentication:
    """Test authentication endpoints"""
    
    def test_register_user_success(self):
        """Test successful user registration"""
        response = client.post("/auth/register", json={
            "name": "Test User",
            "email": "test@example.com",
            "phone": "1234567890",
            "password": "password123"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["name"] == "Test User"
        assert data["role"] == "CUSTOMER"
        assert "id" in data
    
    def test_register_duplicate_email(self):
        """Test registration with duplicate email fails"""
        user_data = {
            "name": "Test User",
            "email": "test@example.com",
            "phone": "1234567890",
            "password": "password123"
        }
        # Register first time
        client.post("/auth/register", json=user_data)
        # Try to register again
        response = client.post("/auth/register", json=user_data)
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"]
    
    def test_register_with_admin_role(self):
        """Test registration with ADMIN role"""
        response = client.post("/auth/register", json={
            "name": "Admin User",
            "email": "admin@example.com",
            "phone": "9876543210",
            "password": "admin123",
            "role": "ADMIN"
        })
        assert response.status_code == 200
        assert response.json()["role"] == "ADMIN"
    
    def test_login_success(self):
        """Test successful login"""
        # Register user first
        client.post("/auth/register", json={
            "name": "Test User",
            "email": "test@example.com",
            "phone": "1234567890",
            "password": "password123"
        })
        # Login
        response = client.post("/auth/login", json={
            "email": "test@example.com",
            "password": "password123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_invalid_credentials(self):
        """Test login with wrong password"""
        # Register user
        client.post("/auth/register", json={
            "name": "Test User",
            "email": "test@example.com",
            "phone": "1234567890",
            "password": "password123"
        })
        # Try wrong password
        response = client.post("/auth/login", json={
            "email": "test@example.com",
            "password": "wrongpassword"
        })
        assert response.status_code == 401
    
    def test_get_current_user(self):
        """Test getting current user info with valid token"""
        # Register and login
        client.post("/auth/register", json={
            "name": "Test User",
            "email": "test@example.com",
            "phone": "1234567890",
            "password": "password123"
        })
        login_response = client.post("/auth/login", json={
            "email": "test@example.com",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        
        # Get current user
        response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
    
    def test_get_current_user_invalid_token(self):
        """Test getting current user with invalid token fails"""
        response = client.get("/auth/me", headers={"Authorization": "Bearer invalid_token"})
        assert response.status_code == 401


# ==================== ACCOUNT MANAGEMENT TESTS ====================

class TestAccounts:
    """Test account management endpoints"""
    
    def get_auth_token(self):
        """Helper to get auth token"""
        client.post("/auth/register", json={
            "name": "Test User",
            "email": "test@example.com",
            "phone": "1234567890",
            "password": "password123"
        })
        response = client.post("/auth/login", json={
            "email": "test@example.com",
            "password": "password123"
        })
        return response.json()["access_token"]
    
    def test_create_savings_account(self):
        """Test creating a savings account"""
        token = self.get_auth_token()
        response = client.post("/accounts/", 
            json={"account_type": "Savings", "initial_deposit": 5000},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["account_type"] == "Savings"
        assert data["balance"] == 5000
        assert data["status"] == "active"
        assert len(data["account_number"]) == 12
    
    def test_create_account_minimum_deposit(self):
        """Test account creation requires minimum deposit"""
        token = self.get_auth_token()
        response = client.post("/accounts/", 
            json={"account_type": "Savings", "initial_deposit": 100},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 422  # Validation error
    
    def test_create_account_invalid_type(self):
        """Test creating account with invalid type fails"""
        token = self.get_auth_token()
        response = client.post("/accounts/", 
            json={"account_type": "InvalidType", "initial_deposit": 5000},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 400
    
    def test_get_user_accounts(self):
        """Test getting all user accounts"""
        token = self.get_auth_token()
        # Create multiple accounts
        client.post("/accounts/", 
            json={"account_type": "Savings", "initial_deposit": 5000},
            headers={"Authorization": f"Bearer {token}"}
        )
        client.post("/accounts/", 
            json={"account_type": "Current", "initial_deposit": 10000},
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Get all accounts
        response = client.get("/accounts/user/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        data = response.json()
        assert data["total_accounts"] == 2
        assert data["total_balance"] == 15000
        assert len(data["accounts"]) == 2
    
    def test_get_account_by_id(self):
        """Test getting specific account details"""
        token = self.get_auth_token()
        create_response = client.post("/accounts/", 
            json={"account_type": "Savings", "initial_deposit": 5000},
            headers={"Authorization": f"Bearer {token}"}
        )
        account_id = create_response.json()["id"]
        
        response = client.get(f"/accounts/{account_id}", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["id"] == account_id
    
    def test_cannot_access_other_user_account(self):
        """Test user cannot access another user's account"""
        # Create first user and account
        token1 = self.get_auth_token()
        create_response = client.post("/accounts/", 
            json={"account_type": "Savings", "initial_deposit": 5000},
            headers={"Authorization": f"Bearer {token1}"}
        )
        account_id = create_response.json()["id"]
        
        # Create second user
        client.post("/auth/register", json={
            "name": "User 2",
            "email": "user2@example.com",
            "phone": "9999999999",
            "password": "password123"
        })
        login_response = client.post("/auth/login", json={
            "email": "user2@example.com",
            "password": "password123"
        })
        token2 = login_response.json()["access_token"]
        
        # Try to access first user's account
        response = client.get(f"/accounts/{account_id}", headers={"Authorization": f"Bearer {token2}"})
        assert response.status_code == 403


# ==================== TRANSACTION TESTS ====================

class TestTransactions:
    """Test transaction endpoints"""
    
    def setup_accounts(self):
        """Helper to create two accounts for testing transfers"""
        # Register and login
        client.post("/auth/register", json={
            "name": "Test User",
            "email": "test@example.com",
            "phone": "1234567890",
            "password": "password123"
        })
        response = client.post("/auth/login", json={
            "email": "test@example.com",
            "password": "password123"
        })
        token = response.json()["access_token"]
        
        # Create sender account
        sender_response = client.post("/accounts/", 
            json={"account_type": "Savings", "initial_deposit": 10000},
            headers={"Authorization": f"Bearer {token}"}
        )
        sender = sender_response.json()
        
        # Create receiver account
        receiver_response = client.post("/accounts/", 
            json={"account_type": "Current", "initial_deposit": 5000},
            headers={"Authorization": f"Bearer {token}"}
        )
        receiver = receiver_response.json()
        
        return token, sender, receiver
    
    def test_transfer_money_success(self):
        """Test successful money transfer"""
        token, sender, receiver = self.setup_accounts()
        
        response = client.post("/transactions/transfer",
            json={
                "sender_account_id": sender["id"],
                "receiver_account_number": receiver["account_number"],
                "amount": 2000,
                "description": "Test transfer"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["transaction_type"] == "transfer"
        assert data["amount"] == 2000
        assert data["status"] == "completed"
    
    def test_transfer_insufficient_balance(self):
        """Test transfer fails with insufficient balance"""
        token, sender, receiver = self.setup_accounts()
        
        response = client.post("/transactions/transfer",
            json={
                "sender_account_id": sender["id"],
                "receiver_account_number": receiver["account_number"],
                "amount": 50000,  # More than balance
                "description": "Large transfer"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 400
        assert "Insufficient balance" in response.json()["detail"]
    
    def test_transfer_to_invalid_account(self):
        """Test transfer to non-existent account fails"""
        token, sender, _ = self.setup_accounts()
        
        response = client.post("/transactions/transfer",
            json={
                "sender_account_id": sender["id"],
                "receiver_account_number": "999999999999",
                "amount": 1000,
                "description": "Invalid transfer"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 404
    
    def test_get_transaction_history(self):
        """Test getting transaction history"""
        token, sender, receiver = self.setup_accounts()
        
        # Make a transfer
        client.post("/transactions/transfer",
            json={
                "sender_account_id": sender["id"],
                "receiver_account_number": receiver["account_number"],
                "amount": 2000,
                "description": "Test transfer"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Get history
        response = client.get(f"/transactions/account/{sender['id']}", 
            headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        data = response.json()
        assert data["total_transactions"] >= 1
    
    def test_get_all_user_transactions(self):
        """Test getting all transactions for user"""
        token, sender, receiver = self.setup_accounts()
        
        # Make transfer
        client.post("/transactions/transfer",
            json={
                "sender_account_id": sender["id"],
                "receiver_account_number": receiver["account_number"],
                "amount": 2000,
                "description": "Test transfer"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        response = client.get("/transactions/user/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["total_transactions"] >= 1


# ==================== HELPER FUNCTION TESTS ====================

class TestHelperFunctions:
    """Test utility and helper functions"""
    
    def test_password_hashing(self):
        """Test password is properly hashed"""
        password = "testpassword123"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed) is True
        assert verify_password("wrongpassword", hashed) is False
    
    def test_jwt_token_creation(self):
        """Test JWT token creation and validation"""
        token = create_access_token(data={"sub": "test@example.com"})
        assert token is not None
        
        # Decode token
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
        assert payload["sub"] == "test@example.com"
        assert "exp" in payload


# ==================== ADMIN TESTS ====================

class TestAdminEndpoints:
    """Test admin-only endpoints"""
    
    def get_admin_token(self):
        """Helper to get admin auth token"""
        client.post("/auth/register", json={
            "name": "Admin User",
            "email": "admin@example.com",
            "phone": "1234567890",
            "password": "admin123",
            "role": "ADMIN"
        })
        response = client.post("/auth/login", json={
            "email": "admin@example.com",
            "password": "admin123"
        })
        return response.json()["access_token"]
    
    def test_admin_can_view_all_users(self):
        """Test admin can view all users"""
        token = self.get_admin_token()
        response = client.get("/admin/users", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_customer_cannot_access_admin_endpoints(self):
        """Test customer cannot access admin endpoints"""
        # Create customer
        client.post("/auth/register", json={
            "name": "Customer",
            "email": "customer@example.com",
            "phone": "9999999999",
            "password": "password123"
        })
        response = client.post("/auth/login", json={
            "email": "customer@example.com",
            "password": "password123"
        })
        token = response.json()["access_token"]
        
        # Try to access admin endpoint
        response = client.get("/admin/users", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 403
    
    def test_admin_can_change_user_role(self):
        """Test admin can change user roles"""
        admin_token = self.get_admin_token()
        
        # Create a customer
        client.post("/auth/register", json={
            "name": "Customer",
            "email": "customer@example.com",
            "phone": "9999999999",
            "password": "password123"
        })
        
        # Get customer ID
        users_response = client.get("/admin/users", headers={"Authorization": f"Bearer {admin_token}"})
        customer = [u for u in users_response.json() if u["email"] == "customer@example.com"][0]
        
        # Change role
        response = client.patch(f"/admin/users/{customer['id']}/role?new_role=AUDITOR",
            headers={"Authorization": f"Bearer {admin_token}"})
        assert response.status_code == 200
        assert "AUDITOR" in response.json()["message"]
    
    def test_admin_get_statistics(self):
        """Test admin can view system statistics"""
        token = self.get_admin_token()
        response = client.get("/admin/statistics", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        assert "accounts" in data
        assert "transactions" in data

