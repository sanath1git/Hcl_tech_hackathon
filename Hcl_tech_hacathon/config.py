# Simple configuration - no external dependencies needed
SECRET_KEY = "your-secret-key-change-this-in-production-min-32-characters"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
# SQLite Configuration (no server required - works immediately)
DATABASE_URL = "sqlite:///./smart_bank.db"
# PostgreSQL Configuration (uncomment and setup PostgreSQL to use this)
# DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/smart_bank"

