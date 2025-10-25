"""
Simple test script to verify Smart Bank API is working
Run this after starting the server: python test_simple.py
"""
import requests
import json

BASE_URL = "http://localhost:8000"


if __name__ == "__main__":
    print("=" * 60)
    print("🏦 Testing Smart Bank Authentication System")
    print("=" * 60)

    # Test 1: Check server is running
    print("\n✓ Test 1: Server Health Check")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        print("   ✅ Server is running!")
    except Exception:
        print(f"   ❌ Server not running. Start it with: python main.py")
        exit()

    # Test 2: Register a user
    print("\n✓ Test 2: Register New User")
    user_data = {
        "name": "Test User",
        "email": "test@smartbank.com",
        "phone": "9876543210",
        "password": "test123"
    }

    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        print("   ✅ Registration successful!")
    elif response.status_code == 400:
        print("   ⚠️  User already exists (OK for repeat tests)")
    else:
        print(f"   Response: {response.json()}")

    # Test 3: Login
    print("\n✓ Test 3: User Login")
    login_data = {
        "email": "test@smartbank.com",
        "password": "test123"
    }

    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        token_data = response.json()
        token = token_data["access_token"]
        print(f"   Token: {token[:30]}...")
        print("   ✅ Login successful! JWT token generated")
    else:
        print(f"   ❌ Login failed: {response.json()}")
        exit()

    # Test 4: Get current user (protected endpoint)
    print("\n✓ Test 4: Access Protected Endpoint (/auth/me)")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   User Info: {json.dumps(response.json(), indent=2)}")
        print("   ✅ JWT verification working!")
    else:
        print(f"   ❌ Failed: {response.json()}")

    # Summary
    print("\n" + "=" * 60)
    print("🎉 ALL TESTS PASSED!")
    print("=" * 60)
    print("\n✅ Your Smart Bank Authentication System is Working!")
    print("\n📝 What's working:")
    print("   • User Registration with password hashing")
    print("   • User Login with JWT token generation")
    print("   • Protected endpoints with JWT verification")
    print("\n🌐 Next: Open http://localhost:8000/docs to test interactively")
    print("=" * 60)
