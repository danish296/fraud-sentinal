"""
Decision orchestrator - Phase 1.
Runs the baseline engine, aggregates scores, applies policy thresholds.
Phase 2 will fan out to 5 parallel ML engines and aggregate their scores.
"""

import time

from app.engines import baseline
from app.models.transaction import Decision, RiskLevel, TransactionRequest, ValidationResponse


THRESHOLDS = {
    "approve": (0, 35),
    "step_up": (35, 60),
    "review": (60, 80),
    "block": (80, 100),
}


def _score_to_risk_level(score: float) -> RiskLevel:
    if score < 35:
        return RiskLevel.low
    if score < 60:
        return RiskLevel.medium
    if score < 80:
        return RiskLevel.high
    return RiskLevel.critical


def _score_to_decision(score: float) -> Decision:
    if score < 35:
        return Decision.approve
    if score < 60:
        return Decision.step_up
    if score < 80:
        return Decision.review
    return Decision.block


def validate(tx: TransactionRequest) -> ValidationResponse:
    t0 = time.perf_counter()
    result = baseline.run(tx)
    latency_ms = (time.perf_counter() - t0) * 1000

    return ValidationResponse(
        transaction_id=tx.transaction_id,
        risk_score=round(result.score, 2),
        risk_level=_score_to_risk_level(result.score),
        decision=_score_to_decision(result.score),
        reason_codes=result.reason_codes,
        engine_scores={"baseline": round(result.score, 2)},
        latency_ms=round(latency_ms, 2),
        flagged_signals=result.signals,
    )
