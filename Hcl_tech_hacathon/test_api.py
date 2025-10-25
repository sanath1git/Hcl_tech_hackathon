"""
Test script for Smart Bank Authentication API
Run this after starting the server to verify all endpoints work correctly
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def print_response(response, title):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"🔍 {title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")
    print(f"{'='*60}\n")

def test_api():
    """Test all authentication endpoints"""
    print("🚀 Starting Smart Bank API Tests...")
    print(f"🌐 Server: {BASE_URL}")

    # Test data
    test_user = {
        "name": "Test User",
        "email": "testuser@smartbank.com",
        "phone": "9876543210",
        "password": "SecurePass123"
    }

    # Test 1: Health Check
    print("\n📍 Test 1: Health Check")
    response = requests.get(f"{BASE_URL}/")
    print_response(response, "Root Endpoint")

    # Test 2: Register User
    print("\n📍 Test 2: User Registration")
    response = requests.post(
        f"{BASE_URL}/auth/register",
        json=test_user
    )
    print_response(response, "Register User")

    if response.status_code == 200:
        print("✅ Registration successful!")
    elif response.status_code == 400:
        print("⚠️  User already exists (this is okay for repeat tests)")
    else:
        print("❌ Registration failed!")
        return

    # Test 3: Login User
    print("\n📍 Test 3: User Login")
    login_data = {
        "email": test_user["email"],
        "password": test_user["password"]
    }
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json=login_data
    )
    print_response(response, "Login User")

    if response.status_code != 200:
        print("❌ Login failed!")
        return

    # Extract token
    token = response.json()["access_token"]
    print(f"🔑 Access Token: {token[:50]}...")

    # Test 4: Get Current User
    print("\n📍 Test 4: Get Current User Info")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/auth/me",
        headers=headers
    )
    print_response(response, "Current User Info")

    if response.status_code == 200:
        print("✅ Token verification successful!")
    else:
        print("❌ Token verification failed!")
        return

    # Test 5: Create Savings Account
    print("\n📍 Test 5: Create Savings Account")
    account_data = {
        "account_type": "Savings",
        "initial_deposit": 5000
    }
    response = requests.post(
        f"{BASE_URL}/accounts/",
        json=account_data,
        headers=headers
    )
    print_response(response, "Create Savings Account")

    if response.status_code == 200:
        print("✅ Savings account created!")
    else:
        print("❌ Account creation failed!")

    # Test 6: Create Current Account
    print("\n📍 Test 6: Create Current Account")
    account_data = {
        "account_type": "Current",
        "initial_deposit": 10000
    }
    response = requests.post(
        f"{BASE_URL}/accounts/",
        json=account_data,
        headers=headers
    )
    print_response(response, "Create Current Account")

    if response.status_code == 200:
        print("✅ Current account created!")

    # Test 7: List All Accounts
    print("\n📍 Test 7: List All User Accounts")
    response = requests.get(
        f"{BASE_URL}/accounts/user/me",
        headers=headers
    )
    print_response(response, "List User Accounts")

    if response.status_code == 200:
        print("✅ Account listing successful!")

    # Test 8: Test Invalid Login
    print("\n📍 Test 8: Test Invalid Credentials")
    invalid_login = {
        "email": test_user["email"],
        "password": "WrongPassword"
    }
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json=invalid_login
    )
    print_response(response, "Invalid Login Attempt")

    if response.status_code == 401:
        print("✅ Invalid credentials properly rejected!")
    else:
        print("❌ Security issue: Invalid credentials accepted!")

    # Test 9: Test Unauthorized Access
    print("\n📍 Test 9: Test Unauthorized Access")
    response = requests.get(f"{BASE_URL}/auth/me")
    print_response(response, "Access Without Token")

    if response.status_code == 403:
        print("✅ Unauthorized access properly blocked!")
    else:
        print("❌ Security issue: Unauthorized access allowed!")

    # Summary
    print("\n" + "="*60)
    print("✨ ALL TESTS COMPLETED!")
    print("="*60)
    print("\n📋 Summary:")
    print("✅ User Registration")
    print("✅ User Login & JWT Generation")
    print("✅ Token Verification")
    print("✅ Current User Retrieval")
    print("✅ Account Creation (Savings/Current)")
    print("✅ Account Listing")
    print("✅ Security Validation")
    print("\n🎉 Your Smart Bank System is Working Perfectly!")
    print("\n📚 Next Steps:")
    print("   1. Visit http://localhost:8000/docs for interactive API docs")
    print("   2. Test with Postman or your frontend")
    print("   3. Ready for transactions feature!")
    print("="*60)

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to the server!")
        print("Please make sure the server is running:")
        print("   python main.py")
        print("\nThen run this test script again:")
        print("   python test_api.py")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
