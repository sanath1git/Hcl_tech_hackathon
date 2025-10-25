# SmartBank - Banking Backend API 🏦

**HCL Tech Hackathon 2025**

## 🎯 What We Built
Secure RESTful API for core banking operations:
- User authentication (JWT)
- Account management (Savings/Current/FD)
- Money transfers with validation
- Loan applications with EMI calculation
- Fraud detection (rule-based)
- Audit logging

---

## 🛠️ Tech Stack
- **Backend**: FastAPI + Python 3.9
- **Database**: SQLite + SQLAlchemy ORM
- **Auth**: JWT tokens + bcrypt hashing
- **Testing**: pytest, Postman

---

## 🚀 Quick Setup

### Prerequisites
- Python 3.7+
- SQLite (comes pre-installed with Python) (no separate setup needed)

### Installation
```bash
# Clone repo
git clone <your-repo>
cd smartbank-backend

# Setup environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# SQLite auto-creates smartbank.db
# The database file 'smartbank.db' will be automatically created when you run the app.

# Run application
uvicorn app.main:app --reload
```

**Server runs at**: `http://localhost:8000`  
**API Docs**: `http://localhost:8000/docs` (Swagger UI)

---

## 🔗 API Endpoints

### Authentication
```
POST /api/v1/auth/register  - Register user
POST /api/v1/auth/login     - Login (get JWT token)
GET  /api/v1/auth/me        - Get current user
```

### Accounts
```
POST /api/v1/accounts           - Create account
GET  /api/v1/accounts/{id}      - Get account details
GET  /api/v1/accounts/user/me   - List my accounts
```

### Transactions
```
POST /api/v1/transactions/transfer      - Transfer money
GET  /api/v1/transactions/account/{id}  - Transaction history
```

### Loans
```
GET  /api/v1/loans/calculate-emi  - Calculate EMI
POST /api/v1/loans/apply          - Apply for loan
GET  /api/v1/loans/{id}           - Loan details
```

### Admin (Admin role required)
```
PUT /api/v1/admin/loans/{id}/review        - Approve/reject loan
GET /api/v1/admin/transactions/flagged     - View flagged transactions
```

---

## 📋 Example Usage

### 1. Register User
```bash
POST /api/v1/auth/register

{
  "email": "john@example.com",
  "password": "SecurePass123!",
  "full_name": "John Doe",
  "phone": "9876543210"
}

Response: 201 Created
{
  "status": "success",
  "data": {
    "user_id": 1,
    "email": "john@example.com",
    "role": "CUSTOMER"
  }
}
```

### 2. Login
```bash
POST /api/v1/auth/login

{
  "email": "john@example.com",
  "password": "SecurePass123!"
}

Response: 200 OK
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

### 3. Create Account
```bash
POST /api/v1/accounts
Authorization: Bearer <token>

{
  "account_type": "SAVINGS",
  "initial_deposit": 5000
}
```

### 4. Transfer Money
```bash
POST /api/v1/transactions/transfer
Authorization: Bearer <token>

{
  "from_account": "ACC1234567890",
  "to_account": "ACC9876543210",
  "amount": 1000,
  "description": "Payment"
}
```

---

## 🔐 Security Features
- ✅ JWT-based authentication
- ✅ Password hashing (bcrypt)
- ✅ Role-based access control (Customer/Admin/Auditor)
- ✅ Input validation (Pydantic)
- ✅ SQL injection prevention (ORM)
- ✅ Transaction atomicity (ACID compliance)

---

## 🗄️ Database Schema

**Core Tables**:
- `users` - Authentication & profiles
- `accounts` - Bank accounts with balances
- `transactions` - Money transfers
- `loans` - Loan applications & EMI data
- `audit_logs` - Activity tracking

---

## 🧪 Testing
```bash
# Run tests
pytest

# With coverage
pytest --cov=app tests/
```

**Postman Collection**: Import `postman_collection.json` for testing all endpoints

---

## 📦 Dependencies
```txt
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
pydantic==2.5.0
pytest==7.4.3
```

---

## 👤 Developer
**Name**: Sanath Kumar

---

## 🏆 Key Features
1. Complete RESTful API (20+ endpoints)
2. Secure authentication & authorization
3. ACID-compliant transactions
4. EMI calculator with proper formula
5. Rule-based fraud detection
6. Comprehensive audit trail

---

**Last Updated**: October 25, 2025
