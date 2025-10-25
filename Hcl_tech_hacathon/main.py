from fastapi import FastAPI
from database import engine, Base
from routers import auth, accounts, transactions, admin, auditor

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Bank API",
    description="Banking API with Role-Based Access Control (RBAC)",
    version="2.0.0"
)

# Include all routers
app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(transactions.router)
app.include_router(admin.router)
app.include_router(auditor.router)

@app.get("/")
def root():
    return {"message": "Smart Bank API", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

