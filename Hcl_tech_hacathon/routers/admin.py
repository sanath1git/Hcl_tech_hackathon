"""
Admin Router - Admin-only endpoints for user and system management
Requires ADMIN role for all endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models import User, Account, Transaction
from schemas import UserResponse
from auth import get_admin_user, get_admin_or_auditor
from typing import List

router = APIRouter(prefix="/admin", tags=["Admin Operations"])


@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get all users in the system (ADMIN only)
    """
    users = db.query(User).all()
    return users


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get specific user details by ID (ADMIN only)
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Delete a user and all their accounts (ADMIN only)
    WARNING: This will also delete all associated accounts and transactions
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Prevent admin from deleting themselves
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")

    # Delete user (cascade will handle accounts and transactions)
    db.delete(user)
    db.commit()

    return {"message": f"User {user.email} deleted successfully"}


@router.patch("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    new_role: str,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update user role (ADMIN only)
    Allowed roles: CUSTOMER, ADMIN, AUDITOR
    """
    if new_role not in ["CUSTOMER", "ADMIN", "AUDITOR"]:
        raise HTTPException(status_code=400, detail="Invalid role. Must be CUSTOMER, ADMIN, or AUDITOR")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    old_role = user.role
    user.role = new_role
    db.commit()

    return {
        "message": f"User role updated from {old_role} to {new_role}",
        "user_id": user_id,
        "email": user.email,
        "new_role": new_role
    }


@router.get("/accounts/all")
async def get_all_accounts(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get all accounts in the system (ADMIN only)
    """
    accounts = db.query(Account).all()

    total_balance = sum(acc.balance for acc in accounts)

    return {
        "accounts": accounts,
        "total_accounts": len(accounts),
        "total_balance_in_system": total_balance
    }


@router.patch("/accounts/{account_id}/status")
async def update_account_status(
    account_id: int,
    new_status: str,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update account status (ADMIN only)
    Allowed statuses: active, frozen, closed
    """
    if new_status not in ["active", "frozen", "closed"]:
        raise HTTPException(status_code=400, detail="Invalid status. Must be active, frozen, or closed")

    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    old_status = account.status
    account.status = new_status
    db.commit()

    return {
        "message": f"Account status updated from {old_status} to {new_status}",
        "account_number": account.account_number,
        "new_status": new_status
    }


@router.get("/statistics")
async def get_system_statistics(
    admin: User = Depends(get_admin_or_auditor),
    db: Session = Depends(get_db)
):
    """
    Get system-wide statistics (ADMIN or AUDITOR)
    """
    total_users = db.query(func.count(User.id)).scalar()
    total_accounts = db.query(func.count(Account.id)).scalar()
    total_transactions = db.query(func.count(Transaction.id)).scalar()

    # Count by role
    customers = db.query(func.count(User.id)).filter(User.role == "CUSTOMER").scalar()
    admins = db.query(func.count(User.id)).filter(User.role == "ADMIN").scalar()
    auditors = db.query(func.count(User.id)).filter(User.role == "AUDITOR").scalar()

    # Account types
    savings = db.query(func.count(Account.id)).filter(Account.account_type == "Savings").scalar()
    current = db.query(func.count(Account.id)).filter(Account.account_type == "Current").scalar()
    fd = db.query(func.count(Account.id)).filter(Account.account_type == "FD").scalar()

    # Total balance
    total_balance = db.query(func.sum(Account.balance)).scalar() or 0

    # Transaction volume
    transaction_volume = db.query(func.sum(Transaction.amount)).filter(
        Transaction.status == "completed"
    ).scalar() or 0

    return {
        "users": {
            "total": total_users,
            "customers": customers,
            "admins": admins,
            "auditors": auditors
        },
        "accounts": {
            "total": total_accounts,
            "savings": savings,
            "current": current,
            "fd": fd,
            "total_balance": total_balance
        },
        "transactions": {
            "total": total_transactions,
            "total_volume": transaction_volume
        }
    }

