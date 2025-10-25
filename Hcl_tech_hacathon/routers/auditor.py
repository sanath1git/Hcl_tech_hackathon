"""
Auditor Router - Read-only audit endpoints
Requires AUDITOR role for all endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from database import get_db
from models import User, Account, Transaction
from auth import get_auditor_user, get_admin_or_auditor
from typing import Optional

router = APIRouter(prefix="/auditor", tags=["Auditor Operations"])


@router.get("/transactions/all")
async def get_all_transactions(
    limit: Optional[int] = 100,
    auditor: User = Depends(get_auditor_user),
    db: Session = Depends(get_db)
):
    """
    Get all transactions in the system (AUDITOR only)
    Read-only access for compliance and audit purposes
    """
    transactions = db.query(Transaction).order_by(
        desc(Transaction.created_at)
    ).limit(limit).all()

    total_transactions = db.query(func.count(Transaction.id)).scalar()

    return {
        "transactions": transactions,
        "total_transactions": total_transactions,
        "showing": len(transactions)
    }


@router.get("/transactions/user/{user_id}")
async def get_user_transactions(
    user_id: int,
    auditor: User = Depends(get_auditor_user),
    db: Session = Depends(get_db)
):
    """
    Get all transactions for a specific user (AUDITOR only)
    """
    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Get user's account IDs
    user_accounts = db.query(Account).filter(Account.user_id == user_id).all()
    account_ids = [acc.id for acc in user_accounts]

    if not account_ids:
        return {
            "user_email": user.email,
            "transactions": [],
            "total_transactions": 0
        }

    # Get all transactions
    transactions = db.query(Transaction).filter(
        (Transaction.sender_account_id.in_(account_ids)) |
        (Transaction.receiver_account_id.in_(account_ids))
    ).order_by(desc(Transaction.created_at)).all()

    return {
        "user_email": user.email,
        "transactions": transactions,
        "total_transactions": len(transactions)
    }


@router.get("/accounts/suspicious")
async def get_suspicious_accounts(
    min_balance: float = 100000,
    auditor: User = Depends(get_admin_or_auditor),
    db: Session = Depends(get_db)
):
    """
    Get accounts with high balances for review (AUDITOR or ADMIN)
    Used for compliance monitoring
    """
    high_balance_accounts = db.query(Account).filter(
        Account.balance >= min_balance
    ).order_by(desc(Account.balance)).all()

    return {
        "threshold": min_balance,
        "accounts": high_balance_accounts,
        "count": len(high_balance_accounts)
    }


@router.get("/transactions/large")
async def get_large_transactions(
    min_amount: float = 50000,
    limit: int = 50,
    auditor: User = Depends(get_admin_or_auditor),
    db: Session = Depends(get_db)
):
    """
    Get large transactions for compliance review (AUDITOR or ADMIN)
    """
    large_transactions = db.query(Transaction).filter(
        Transaction.amount >= min_amount
    ).order_by(desc(Transaction.amount)).limit(limit).all()

    total_large = db.query(func.count(Transaction.id)).filter(
        Transaction.amount >= min_amount
    ).scalar()

    return {
        "threshold": min_amount,
        "transactions": large_transactions,
        "total_large_transactions": total_large,
        "showing": len(large_transactions)
    }


@router.get("/users/activity/{user_id}")
async def get_user_activity_report(
    user_id: int,
    auditor: User = Depends(get_admin_or_auditor),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive activity report for a user (AUDITOR or ADMIN)
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Get accounts
    accounts = db.query(Account).filter(Account.user_id == user_id).all()
    account_ids = [acc.id for acc in accounts]

    # Get transaction stats
    total_sent = db.query(func.sum(Transaction.amount)).filter(
        Transaction.sender_account_id.in_(account_ids),
        Transaction.status == "completed"
    ).scalar() or 0

    total_received = db.query(func.sum(Transaction.amount)).filter(
        Transaction.receiver_account_id.in_(account_ids),
        Transaction.status == "completed"
    ).scalar() or 0

    transaction_count = db.query(func.count(Transaction.id)).filter(
        (Transaction.sender_account_id.in_(account_ids)) |
        (Transaction.receiver_account_id.in_(account_ids))
    ).scalar()

    total_balance = sum(acc.balance for acc in accounts)

    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        },
        "accounts": {
            "total": len(accounts),
            "total_balance": total_balance,
            "account_list": [
                {
                    "account_number": acc.account_number,
                    "type": acc.account_type,
                    "balance": acc.balance,
                    "status": acc.status
                } for acc in accounts
            ]
        },
        "transaction_summary": {
            "total_transactions": transaction_count,
            "total_sent": total_sent,
            "total_received": total_received,
            "net_flow": total_received - total_sent
        }
    }


@router.get("/audit-log")
async def get_audit_log(
    limit: int = 100,
    auditor: User = Depends(get_admin_or_auditor),
    db: Session = Depends(get_db)
):
    """
    Get recent audit log of all transactions (AUDITOR or ADMIN)
    Comprehensive view for compliance
    """
    transactions = db.query(Transaction).order_by(
        desc(Transaction.created_at)
    ).limit(limit).all()

    # Enrich with account details
    audit_entries = []
    for txn in transactions:
        sender_acc = db.query(Account).filter(Account.id == txn.sender_account_id).first()
        receiver_acc = db.query(Account).filter(Account.id == txn.receiver_account_id).first()

        entry = {
            "transaction_id": txn.id,
            "timestamp": txn.created_at,
            "type": txn.transaction_type,
            "amount": txn.amount,
            "status": txn.status,
            "description": txn.description,
            "sender": {
                "account_number": sender_acc.account_number if sender_acc else None,
                "owner_id": sender_acc.user_id if sender_acc else None
            } if sender_acc else None,
            "receiver": {
                "account_number": receiver_acc.account_number if receiver_acc else None,
                "owner_id": receiver_acc.user_id if receiver_acc else None
            } if receiver_acc else None
        }
        audit_entries.append(entry)

    return {
        "audit_entries": audit_entries,
        "total_entries": len(audit_entries)
    }

