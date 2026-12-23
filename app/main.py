
from fastapi import FastAPI
from app.api.reconciliation import router as reconciliation_router
from app.api.analytics import router as analytics_router
app = FastAPI(
    title="FinRecon",
    description="Payment Reconciliation Engine",
    version="1.0.0"
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "FinRecon"
    }


app.include_router(reconciliation_router)
app.include_router(analytics_router)