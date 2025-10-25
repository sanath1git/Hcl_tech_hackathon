"""
View Admin and Auditor Users
Run this script to see all admin and auditor accounts in the database
"""
from database import SessionLocal
from models import User
from tabulate import tabulate

def view_admin_and_auditor_users():
    db = SessionLocal()

    print("=" * 80)
    print("🔐 ADMIN & AUDITOR USERS IN DATABASE")
    print("=" * 80)

    # Get all admins
    print("\n👑 ADMIN USERS:")
    admins = db.query(User).filter(User.role == "ADMIN").all()
    if admins:
        admin_data = []
        for user in admins:
            admin_data.append([
                user.id,
                user.name,
                user.email,
                user.phone,
                user.role
            ])
        print(tabulate(admin_data, headers=["ID", "Name", "Email", "Phone", "Role"], tablefmt="grid"))
        print(f"\nTotal Admins: {len(admins)}")
    else:
        print("❌ No admin users found in database.")
        print("\n💡 To create an admin user, register with role='ADMIN':")
        print('   POST /auth/register')
        print('   {')
        print('     "name": "Admin User",')
        print('     "email": "admin@bank.com",')
        print('     "phone": "1234567890",')
        print('     "password": "admin123",')
        print('     "role": "ADMIN"')
        print('   }')

    # Get all auditors
    print("\n🔍 AUDITOR USERS:")
    auditors = db.query(User).filter(User.role == "AUDITOR").all()
    if auditors:
        auditor_data = []
        for user in auditors:
            auditor_data.append([
                user.id,
                user.name,
                user.email,
                user.phone,
                user.role
            ])
        print(tabulate(auditor_data, headers=["ID", "Name", "Email", "Phone", "Role"], tablefmt="grid"))
        print(f"\nTotal Auditors: {len(auditors)}")
    else:
        print("❌ No auditor users found in database.")
        print("\n💡 To create an auditor user, register with role='AUDITOR':")
        print('   POST /auth/register')
        print('   {')
        print('     "name": "Auditor User",')
        print('     "email": "auditor@bank.com",')
        print('     "phone": "9876543210",')
        print('     "password": "audit123",')
        print('     "role": "AUDITOR"')
        print('   }')

    # Get all customers for comparison
    print("\n👤 CUSTOMER USERS:")
    customers = db.query(User).filter(User.role == "CUSTOMER").all()
    print(f"Total Customers: {len(customers)}")

    # Summary
    print("\n" + "=" * 80)
    print("📊 USER ROLE SUMMARY")
    print("=" * 80)
    total_users = db.query(User).count()
    print(f"Total Users: {total_users}")
    print(f"  - Admins: {len(admins)}")
    print(f"  - Auditors: {len(auditors)}")
    print(f"  - Customers: {len(customers)}")
    print("=" * 80)

    db.close()

if __name__ == "__main__":
    try:
        view_admin_and_auditor_users()
    except Exception as e:
        print(f"Error: {e}")
        print("\nMake sure:")
        print("1. The database exists (run 'python main.py' first)")
        print("2. You have registered some users")
        print("3. Run 'pip install tabulate' if not installed")

