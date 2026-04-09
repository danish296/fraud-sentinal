from fastapi import FastAPI, HTTPException, Response

from app.core import orchestrator
from app.models.transaction import TransactionRequest, ValidationResponse

app = FastAPI(
    title="Fraud Sentinel API",
    description="Pre-transaction AI fraud validation middleware",
    version="0.1.0 - Phase 1 (rule-based baseline)",
)


@app.get("/")
def root():
    return {
        "name": "Fraud Sentinel API",
        "status": "ok",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.get("/health")
def health():
    return {"status": "ok", "phase": 1, "engine": "rule-based baseline"}


@app.post("/validate", response_model=ValidationResponse)
def validate_transaction(tx: TransactionRequest):
    """
    Validate a transaction before it executes.
    Returns a risk score (0-100), decision, and reason codes.
    Target latency: < 250ms.
    """
    try:
        return orchestrator.validate(tx)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/thresholds")
def get_thresholds():
    """Current decision thresholds. Will be bank-configurable in Phase 2."""
    return {
        "approve": "score 0-35",
        "step_up": "score 35-60",
        "review": "score 60-80",
        "block": "score 80-100",
    }
