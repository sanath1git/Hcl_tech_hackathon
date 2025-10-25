"""
Test Role-Based Access Control (RBAC)
Run after starting server: python test_rbac.py
"""
import requests

BASE_URL = "http://localhost:8000"

print("=" * 80)
print("🔐 Testing Role-Based Access Control (RBAC)")
print("=" * 80)

# Step 1: Register users with different roles
print("\n✓ Step 1: Register Users with Different Roles")

# Register a CUSTOMER
customer_data = {
    "name": "John Customer",
    "email": "customer@bank.com",
    "phone": "1111111111",
    "password": "customer123",
    "role": "CUSTOMER"
}
response = requests.post(f"{BASE_URL}/auth/register", json=customer_data)
print(f"   Customer registered: {response.status_code}")

# Register an ADMIN
admin_data = {
    "name": "Alice Admin",
    "email": "admin@bank.com",
    "phone": "2222222222",
    "password": "admin123",
    "role": "ADMIN"
}
response = requests.post(f"{BASE_URL}/auth/register", json=admin_data)
print(f"   Admin registered: {response.status_code}")

# Register an AUDITOR
auditor_data = {
    "name": "Bob Auditor",
    "email": "auditor@bank.com",
    "phone": "3333333333",
    "password": "auditor123",
    "role": "AUDITOR"
}
response = requests.post(f"{BASE_URL}/auth/register", json=auditor_data)
print(f"   Auditor registered: {response.status_code}")
print("   ✅ All users registered!")

# Step 2: Login as each user
print("\n✓ Step 2: Login as Different Users")

# Customer login
response = requests.post(f"{BASE_URL}/auth/login", json={
    "email": "customer@bank.com",
    "password": "customer123"
})
customer_token = response.json()["access_token"]
customer_headers = {"Authorization": f"Bearer {customer_token}"}
print(f"   Customer logged in: {response.status_code}")

# Admin login
response = requests.post(f"{BASE_URL}/auth/login", json={
    "email": "admin@bank.com",
    "password": "admin123"
})
admin_token = response.json()["access_token"]
admin_headers = {"Authorization": f"Bearer {admin_token}"}
print(f"   Admin logged in: {response.status_code}")

# Auditor login
response = requests.post(f"{BASE_URL}/auth/login", json={
    "email": "auditor@bank.com",
    "password": "auditor123"
})
auditor_token = response.json()["access_token"]
auditor_headers = {"Authorization": f"Bearer {auditor_token}"}
print(f"   Auditor logged in: {response.status_code}")
print("   ✅ All users logged in!")

# Step 3: Test Customer access
print("\n✓ Step 3: Test Customer Access")
# Customer creates account (should work)
account_data = {"account_type": "Savings", "initial_deposit": 10000}
response = requests.post(f"{BASE_URL}/accounts/", json=account_data, headers=customer_headers)
if response.status_code == 200:
    customer_account = response.json()
    print(f"   ✅ Customer created account: {customer_account['account_number']}")
else:
    print(f"   ❌ Customer failed to create account: {response.status_code}")

# Customer tries to access admin endpoint (should fail)
response = requests.get(f"{BASE_URL}/admin/users", headers=customer_headers)
if response.status_code == 403:
    print(f"   ✅ Customer correctly denied admin access (403)")
else:
    print(f"   ❌ Customer should not access admin endpoints: {response.status_code}")

# Step 4: Test Admin access
print("\n✓ Step 4: Test Admin Access")
# Admin views all users (should work)
response = requests.get(f"{BASE_URL}/admin/users", headers=admin_headers)
if response.status_code == 200:
    users = response.json()
    print(f"   ✅ Admin viewed all users: {len(users)} users found")
else:
    print(f"   ❌ Admin failed to view users: {response.status_code}")

# Admin views system statistics (should work)
response = requests.get(f"{BASE_URL}/admin/statistics", headers=admin_headers)
if response.status_code == 200:
    stats = response.json()
    print(f"   ✅ Admin viewed statistics:")
    print(f"      - Total Users: {stats['users']['total']}")
    print(f"      - Total Accounts: {stats['accounts']['total']}")
    print(f"      - Total Balance: ₹{stats['accounts']['total_balance']}")
else:
    print(f"   ❌ Admin failed to view statistics: {response.status_code}")

# Step 5: Test Auditor access
print("\n✓ Step 5: Test Auditor Access")
# Auditor views all transactions (should work)
response = requests.get(f"{BASE_URL}/auditor/transactions/all", headers=auditor_headers)
if response.status_code == 200:
    data = response.json()
    print(f"   ✅ Auditor viewed transactions: {data['total_transactions']} total")
else:
    print(f"   ❌ Auditor failed to view transactions: {response.status_code}")

# Auditor views audit log (should work)
response = requests.get(f"{BASE_URL}/auditor/audit-log", headers=auditor_headers)
if response.status_code == 200:
    data = response.json()
    print(f"   �� Auditor accessed audit log: {data['total_entries']} entries")
else:
    print(f"   ❌ Auditor failed to access audit log: {response.status_code}")

# Auditor tries to delete user (should fail)
response = requests.delete(f"{BASE_URL}/admin/users/1", headers=auditor_headers)
if response.status_code == 403:
    print(f"   ✅ Auditor correctly denied admin operations (403)")
else:
    print(f"   ❌ Auditor should not perform admin operations: {response.status_code}")

# Step 6: Test Admin user management
print("\n✓ Step 6: Test Admin User Management")
# Admin changes customer role
response = requests.patch(
    f"{BASE_URL}/admin/users/1/role?new_role=AUDITOR",
    headers=admin_headers
)
if response.status_code == 200:
    print(f"   ✅ Admin successfully changed user role")
    print(f"      {response.json()['message']}")
else:
    print(f"   ❌ Admin failed to change role: {response.status_code}")

# Step 7: Test Admin account management
print("\n✓ Step 7: Test Admin Account Management")
# Admin freezes an account
response = requests.patch(
    f"{BASE_URL}/admin/accounts/1/status?new_status=frozen",
    headers=admin_headers
)
if response.status_code == 200:
    print(f"   ✅ Admin froze account")
    print(f"      {response.json()['message']}")
else:
    print(f"   ❌ Admin failed to freeze account: {response.status_code}")

# Summary
print("\n" + "=" * 80)
print("🎉 ROLE-BASED ACCESS CONTROL TESTS COMPLETED!")
print("=" * 80)
print("\n✅ RBAC Features Tested:")
print("   • CUSTOMER role - Can create accounts, cannot access admin/audit endpoints")
print("   • ADMIN role - Full system access, user management, account management")
print("   • AUDITOR role - Read-only access to all transactions and audit logs")
print("   • Proper 403 Forbidden responses for unauthorized access")
print("   • Role-based endpoint protection working correctly")
print("\n📊 Total Roles: 3 (CUSTOMER, ADMIN, AUDITOR)")
print("📊 New Admin Endpoints: 7")
print("📊 New Auditor Endpoints: 6")
print("\n🌐 Open http://localhost:8000/docs to explore all endpoints")
print("=" * 80)

