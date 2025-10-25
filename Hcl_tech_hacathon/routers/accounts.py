from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Account, User
from schemas import AccountCreate, AccountResponse, AccountListResponse
from auth import get_current_user

router = APIRouter(prefix="/accounts", tags=["Account Management"])

# Allowed account types
ALLOWED_ACCOUNT_TYPES = ["Savings", "Current", "FD"]

@router.post("/", response_model=AccountResponse)
async def create_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new bank account
    - Types: Savings, Current, FD
    - Auto-generates unique account number
    - Validates initial deposit (minimum 500)
    """
    # Validate account type
    if account_data.account_type not in ALLOWED_ACCOUNT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid account type. Allowed: {', '.join(ALLOWED_ACCOUNT_TYPES)}"
        )

    # Generate unique account number
    while True:
        account_number = Account.generate_account_number()
        existing = db.query(Account).filter(Account.account_number == account_number).first()
        if not existing:
            break

    # Create new account
    new_account = Account(
        account_number=account_number,
        account_type=account_data.account_type,
        balance=account_data.initial_deposit,
        user_id=current_user.id,
        status="active"
    )

    db.add(new_account)
    db.commit()
    db.refresh(new_account)

    return new_account


@router.get("/user/me", response_model=AccountListResponse)
async def get_my_accounts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all accounts for the current logged-in user
    - Returns list of all user's accounts
    - Shows total balance across all accounts
    """
    accounts = db.query(Account).filter(Account.user_id == current_user.id).all()

    total_balance = sum(account.balance for account in accounts)

    return {
        "accounts": accounts,
        "total_accounts": len(accounts),
        "total_balance": total_balance
    }


@router.get("/{account_id}", response_model=AccountResponse)
async def get_account_details(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get details of a specific account
    - Only account owner can view
    """
    account = db.query(Account).filter(Account.id == account_id).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Check if account belongs to current user
    if account.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    return account

