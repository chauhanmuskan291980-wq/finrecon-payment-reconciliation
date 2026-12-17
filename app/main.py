
from fastapi import FastAPI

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
