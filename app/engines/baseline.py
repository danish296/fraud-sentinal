"""
Rule-based baseline engine.
Phase 1: No ML - pure heuristics. Each rule fires a signal and adds to the score.
Phase 2 will replace/augment this with trained ML models per fraud type.
"""

from dataclasses import dataclass, field

from app.models.transaction import TransactionRequest


@dataclass
class EngineResult:
    score: float
    signals: list[str] = field(default_factory=list)
    reason_codes: list[str] = field(default_factory=list)


WIRE_HIGH_AMOUNT = 10_000
CARD_HIGH_AMOUNT = 5_000
VELOCITY_1H_THRESHOLD = 3
VELOCITY_24H_THRESHOLD = 10
PAYEE_AGE_DAYS_NEW = 7
AMOUNT_MULTIPLIER = 5


def _check_high_amount(tx: TransactionRequest) -> tuple[float, list[str], list[str]]:
    score, signals, reasons = 0.0, [], []
    limit = WIRE_HIGH_AMOUNT if tx.payment_method.value == "wire" else CARD_HIGH_AMOUNT
    if tx.amount > limit:
        score += 25
        signals.append(f"amount_exceeds_threshold:{tx.amount:.0f}")
        reasons.append(
            f"Transaction amount ${tx.amount:,.0f} exceeds high-risk threshold for {tx.payment_method.value}"
        )
    return score, signals, reasons


def _check_velocity(tx: TransactionRequest) -> tuple[float, list[str], list[str]]:
    score, signals, reasons = 0.0, [], []
    if tx.tx_count_last_1h and tx.tx_count_last_1h > VELOCITY_1H_THRESHOLD:
        score += 30
        signals.append(f"velocity_1h:{tx.tx_count_last_1h}")
        reasons.append(f"Unusual velocity: {tx.tx_count_last_1h} transactions in last hour")
    if tx.tx_count_last_24h and tx.tx_count_last_24h > VELOCITY_24H_THRESHOLD:
        score += 15
        signals.append(f"velocity_24h:{tx.tx_count_last_24h}")
        reasons.append(f"High daily volume: {tx.tx_count_last_24h} transactions today")
    return score, signals, reasons


def _check_new_payee(tx: TransactionRequest) -> tuple[float, list[str], list[str]]:
    score, signals, reasons = 0.0, [], []
    if tx.is_first_time_payee:
        score += 20
        signals.append("first_time_payee")
        reasons.append("First-ever payment to this payee")
    if tx.payee_account_age_days is not None and tx.payee_account_age_days < PAYEE_AGE_DAYS_NEW:
        score += 25
        signals.append(f"payee_account_age:{tx.payee_account_age_days}d")
        reasons.append(f"Receiving account is only {tx.payee_account_age_days} days old")
    return score, signals, reasons


def _check_amount_vs_history(tx: TransactionRequest) -> tuple[float, list[str], list[str]]:
    score, signals, reasons = 0.0, [], []
    if tx.account_avg_tx_amount and tx.account_avg_tx_amount > 0:
        ratio = tx.amount / tx.account_avg_tx_amount
        if ratio > AMOUNT_MULTIPLIER:
            score += 20
            signals.append(f"amount_ratio:{ratio:.1f}x_avg")
            reasons.append(f"Amount is {ratio:.1f}x this account's average transaction")
    return score, signals, reasons


def _check_network(tx: TransactionRequest) -> tuple[float, list[str], list[str]]:
    score, signals, reasons = 0.0, [], []
    if tx.is_tor:
        score += 40
        signals.append("tor_exit_node")
        reasons.append("Transaction initiated via Tor network")
    if tx.is_vpn:
        score += 15
        signals.append("vpn_detected")
        reasons.append("VPN detected on initiating connection")
    return score, signals, reasons


def _check_agentic(tx: TransactionRequest) -> tuple[float, list[str], list[str]]:
    score, signals, reasons = 0.0, [], []
    suspicious_agents = ["python-requests", "curl", "axios", "got", "httpx"]

    if tx.initiator in ("bot", "unknown"):
        score += 35
        signals.append(f"initiator_type:{tx.initiator}")
        reasons.append(
            f"Transaction initiator type is '{tx.initiator}' - not verified human or trusted agent"
        )

    if tx.user_agent:
        ua_lower = tx.user_agent.lower()
        for agent in suspicious_agents:
            if agent in ua_lower:
                score += 20
                signals.append(f"suspicious_user_agent:{agent}")
                reasons.append(f"User agent '{agent}' matches known bot/script pattern")
                break

    if tx.typing_speed_wpm is not None and tx.typing_speed_wpm > 150:
        score += 15
        signals.append(f"typing_speed:{tx.typing_speed_wpm:.0f}wpm")
        reasons.append(f"Typing speed {tx.typing_speed_wpm:.0f} wpm exceeds human range")

    return score, signals, reasons


def _check_new_account(tx: TransactionRequest) -> tuple[float, list[str], list[str]]:
    score, signals, reasons = 0.0, [], []
    if tx.account_age_days is not None and tx.account_age_days < 30:
        score += 20
        signals.append(f"new_account:{tx.account_age_days}d")
        reasons.append(f"Sender account is only {tx.account_age_days} days old")
    return score, signals, reasons


RULES = [
    ("high_amount", _check_high_amount),
    ("velocity", _check_velocity),
    ("new_payee", _check_new_payee),
    ("amount_vs_history", _check_amount_vs_history),
    ("network", _check_network),
    ("agentic_signals", _check_agentic),
    ("new_account", _check_new_account),
]


def run(tx: TransactionRequest) -> EngineResult:
    total_score = 0.0
    all_signals: list[str] = []
    all_reasons: list[str] = []

    for _, rule_fn in RULES:
        s, sigs, reasons = rule_fn(tx)
        total_score += s
        all_signals.extend(sigs)
        all_reasons.extend(reasons)

    final_score = min(total_score, 100.0)
    top_reasons = all_reasons[:3]

    return EngineResult(score=final_score, signals=all_signals, reason_codes=top_reasons)
