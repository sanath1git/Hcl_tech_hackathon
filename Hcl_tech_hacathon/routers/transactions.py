from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Account, Transaction, User
from schemas import TransferRequest, TransactionResponse, TransactionHistoryResponse
from auth import get_current_user

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/transfer", response_model=TransactionResponse)
async def transfer_money(
    transfer_data: TransferRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Transfer money between accounts
    - Validates sender balance
    - Updates both sender and receiver balances
    - Logs transaction with ACID compliance
    - Prevents overdrafts
    """
    # Get sender account
    sender_account = db.query(Account).filter(
        Account.id == transfer_data.sender_account_id,
        Account.user_id == current_user.id
    ).first()

    if not sender_account:
        raise HTTPException(status_code=404, detail="Sender account not found or access denied")

    # Check if account is active
    if sender_account.status != "active":
        raise HTTPException(status_code=400, detail="Sender account is not active")

    # Validate sufficient balance
    if sender_account.balance < transfer_data.amount:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient balance. Available: ₹{sender_account.balance}, Required: ₹{transfer_data.amount}"
        )

    # Get receiver account by account number
    receiver_account = db.query(Account).filter(
        Account.account_number == transfer_data.receiver_account_number
    ).first()

    if not receiver_account:
        raise HTTPException(status_code=404, detail="Receiver account not found")

    if receiver_account.status != "active":
        raise HTTPException(status_code=400, detail="Receiver account is not active")

    # Prevent self-transfer
    if sender_account.id == receiver_account.id:
        raise HTTPException(status_code=400, detail="Cannot transfer to the same account")

    try:
        # Start transaction (ACID compliance via SQLAlchemy)
        # Update balances
        sender_account.balance -= transfer_data.amount
        receiver_account.balance += transfer_data.amount

        # Log transaction
        new_transaction = Transaction(
            transaction_type="transfer",
            amount=transfer_data.amount,
            sender_account_id=sender_account.id,
            receiver_account_id=receiver_account.id,
            status="completed",
            description=transfer_data.description or f"Transfer to {receiver_account.account_number}"
        )

        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)

        return new_transaction

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Transaction failed: {str(e)}")


@router.get("/account/{account_id}", response_model=TransactionHistoryResponse)
async def get_transaction_history(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get transaction history for a specific account
    - Shows all transactions (sent and received)
    - Only account owner can view
    """
    # Verify account belongs to current user
    account = db.query(Account).filter(
        Account.id == account_id,
        Account.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(status_code=404, detail="Account not found or access denied")

    # Get all transactions where this account is sender or receiver
    transactions = db.query(Transaction).filter(
        (Transaction.sender_account_id == account_id) |
        (Transaction.receiver_account_id == account_id)
    ).order_by(Transaction.created_at.desc()).all()

    return {
        "transactions": transactions,
        "total_transactions": len(transactions)
    }


@router.get("/user/me", response_model=TransactionHistoryResponse)
async def get_my_all_transactions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all transactions for all accounts of the current user
    """
    # Get all user's account IDs
    user_accounts = db.query(Account).filter(Account.user_id == current_user.id).all()
    account_ids = [acc.id for acc in user_accounts]

    if not account_ids:
        return {"transactions": [], "total_transactions": 0}

    # Get all transactions
    transactions = db.query(Transaction).filter(
        (Transaction.sender_account_id.in_(account_ids)) |
        (Transaction.receiver_account_id.in_(account_ids))
    ).order_by(Transaction.created_at.desc()).all()

    return {
        "transactions": transactions,
        "total_transactions": len(transactions)
    }

