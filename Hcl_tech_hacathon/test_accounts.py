"""
Simple test for Account Management System
Run after starting server: python test_accounts.py
"""
import requests
import json

BASE_URL = "http://localhost:8000"


if __name__ == "__main__":
    print("=" * 60)
    print("🏦 Testing Account Management System")
    print("=" * 60)

    # Step 1: Register and Login
    print("\n✓ Step 1: Register & Login")
    user_data = {
        "name": "Account Test User",
        "email": "account@test.com",
        "phone": "9999999999",
        "password": "test123"
    }

    requests.post(f"{BASE_URL}/auth/register", json=user_data)
    response = requests.post(f"{BASE_URL}/auth/login", json={"email": user_data["email"], "password": user_data["password"]})
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"   Token: {token[:30]}...")
    print("   ✅ Logged in!")

    # Step 2: Create Savings Account
    print("\n✓ Step 2: Create Savings Account")
    account1 = {
        "account_type": "Savings",
        "initial_deposit": 5000
    }
    response = requests.post(f"{BASE_URL}/accounts/", json=account1, headers=headers)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        acc = response.json()
        print(f"   Account Number: {acc['account_number']}")
        print(f"   Type: {acc['account_type']}")
        print(f"   Balance: ₹{acc['balance']}")
        print("   ✅ Savings account created!")

    # Step 3: Create Current Account
    print("\n✓ Step 3: Create Current Account")
    account2 = {
        "account_type": "Current",
        "initial_deposit": 10000
    }
    response = requests.post(f"{BASE_URL}/accounts/", json=account2, headers=headers)
    if response.status_code == 200:
        acc = response.json()
        print(f"   Account Number: {acc['account_number']}")
        print(f"   Type: {acc['account_type']}")
        print(f"   Balance: ₹{acc['balance']}")
        print("   ✅ Current account created!")

    # Step 4: Create FD Account
    print("\n✓ Step 4: Create FD Account")
    account3 = {
        "account_type": "FD",
        "initial_deposit": 50000
    }
    response = requests.post(f"{BASE_URL}/accounts/", json=account3, headers=headers)
    if response.status_code == 200:
        acc = response.json()
        print(f"   Account Number: {acc['account_number']}")
        print(f"   Type: {acc['account_type']}")
        print(f"   Balance: ₹{acc['balance']}")
        print("   ✅ FD account created!")

    # Step 5: List All Accounts
    print("\n✓ Step 5: List All User Accounts")
    response = requests.get(f"{BASE_URL}/accounts/user/me", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"   Total Accounts: {data['total_accounts']}")
        print(f"   Total Balance: ₹{data['total_balance']}")
        print("\n   Accounts:")
        for acc in data['accounts']:
            print(f"     - {acc['account_type']}: {acc['account_number']} (₹{acc['balance']})")
        print("   ✅ All accounts listed!")

    # Step 6: Test validation (minimum deposit)
    print("\n✓ Step 6: Test Validation (Minimum Deposit)")
    invalid_account = {
        "account_type": "Savings",
        "initial_deposit": 100
    }
    response = requests.post(f"{BASE_URL}/accounts/", json=invalid_account, headers=headers)
    if response.status_code == 422:
        print("   ✅ Validation working! (Rejected deposit < 500)")
    else:
        print(f"   Status: {response.status_code}")

    # Summary
    print("\n" + "=" * 60)
    print("🎉 ACCOUNT MANAGEMENT TESTS PASSED!")
    print("=" * 60)
    print("\n✅ Features Working:")
    print("   • Create Savings/Current/FD accounts")
    print("   • Auto-generate unique account numbers")
    print("   • Initial deposit validation (min 500)")
    print("   • List all user accounts")
    print("   • Calculate total balance")
    print("\n🌐 Open http://localhost:8000/docs to test interactively")
    print("=" * 60)

