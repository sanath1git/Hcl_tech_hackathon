from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Role enum for validation
class UserRole(str, Enum):
    CUSTOMER = "CUSTOMER"
    ADMIN = "ADMIN"
    AUDITOR = "AUDITOR"

# User schemas
class UserRegister(BaseModel):
    name: str
    email: str
    phone: str
    password: str
    role: Optional[UserRole] = UserRole.CUSTOMER  # Default to CUSTOMER

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    role: str

    class Config:
        from_attributes = True


# Account schemas
class AccountCreate(BaseModel):
    account_type: str = Field(..., description="Account type: Savings, Current, or FD")
    initial_deposit: float = Field(..., ge=500, description="Initial deposit (minimum 500)")

class AccountResponse(BaseModel):
    id: int
    account_number: str
    account_type: str
    balance: float
    user_id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class AccountListResponse(BaseModel):
    accounts: List[AccountResponse]
    total_accounts: int
    total_balance: float


# Transaction schemas
class TransferRequest(BaseModel):
    sender_account_id: int = Field(..., description="Sender's account ID")
    receiver_account_number: str = Field(..., description="Receiver's account number")
    amount: float = Field(..., gt=0, description="Amount to transfer (must be positive)")
    description: Optional[str] = Field(None, description="Transaction description")

class TransactionResponse(BaseModel):
    id: int
    transaction_type: str
    amount: float
    sender_account_id: Optional[int]
    receiver_account_id: Optional[int]
    status: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class TransactionHistoryResponse(BaseModel):
    transactions: List[TransactionResponse]
    total_transactions: int


