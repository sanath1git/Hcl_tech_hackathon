"""
Smart Bank Database Viewer
Run this script to view all data in the database
"""
from database import SessionLocal
from models import User, Account, Transaction
from tabulate import tabulate

def view_database():
    db = SessionLocal()

    print("=" * 80)
    print("📊 SMART BANK DATABASE VIEWER")
    print("=" * 80)

    # View Users
    print("\n👥 USERS:")
    users = db.query(User).all()
    if users:
        user_data = []
        for user in users:
            user_data.append([
                user.id,
                user.name,
                user.email,
                user.phone,
                user.role
            ])
        print(tabulate(user_data, headers=["ID", "Name", "Email", "Phone", "Role"], tablefmt="grid"))
        print(f"\nTotal Users: {len(users)}")
    else:
        print("No users found in database.")

    # View Accounts
    print("\n💰 ACCOUNTS:")
    accounts = db.query(Account).all()
    if accounts:
        account_data = []
        for acc in accounts:
            account_data.append([
                acc.id,
                acc.account_number,
                acc.account_type,
                f"₹{acc.balance:,.2f}",
                acc.owner.name,
                acc.status
            ])
        print(tabulate(account_data, headers=["ID", "Account #", "Type", "Balance", "Owner", "Status"], tablefmt="grid"))
        print(f"\nTotal Accounts: {len(accounts)}")
    else:
        print("No accounts found in database.")

    # View Transactions
    print("\n📝 TRANSACTIONS:")
    transactions = db.query(Transaction).all()
    if transactions:
        txn_data = []
        for txn in transactions:
            txn_data.append([
                txn.id,
                txn.transaction_type,
                f"₹{txn.amount:,.2f}",
                txn.sender_account_id or "-",
                txn.receiver_account_id or "-",
                txn.status,
                txn.description or ""
            ])
        print(tabulate(txn_data, headers=["ID", "Type", "Amount", "From", "To", "Status", "Description"], tablefmt="grid"))
        print(f"\nTotal Transactions: {len(transactions)}")
    else:
        print("No transactions found in database.")

    print("\n" + "=" * 80)

    db.close()

if __name__ == "__main__":
    try:
        view_database()
    except Exception as e:
        print(f"Error viewing database: {e}")
        print("\nMake sure the database exists. Run 'python main.py' first to create it.")
