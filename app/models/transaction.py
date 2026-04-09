import uuid
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DeviceType(str, Enum):
    mobile = "mobile"
    desktop = "desktop"
    tablet = "tablet"
    unknown = "unknown"


class PaymentMethod(str, Enum):
    card = "card"
    ach = "ach"
    wire = "wire"
    rtp = "rtp"
    p2p = "p2p"


class TransactionRequest(BaseModel):
    transaction_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    account_id: str
    session_id: Optional[str] = None

    amount: float = Field(..., gt=0)
    currency: str = Field(default="USD")
    payment_method: PaymentMethod

    payee_id: str
    payee_account_age_days: Optional[int] = None
    is_first_time_payee: bool = False

    device_type: DeviceType = DeviceType.unknown
    device_fingerprint: Optional[str] = None
    ip_address: Optional[str] = None
    ip_country: Optional[str] = None

    typing_speed_wpm: Optional[float] = None
    session_duration_seconds: Optional[float] = None
    is_vpn: bool = False
    is_tor: bool = False

    account_age_days: Optional[int] = None
    account_avg_tx_amount: Optional[float] = None
    tx_count_last_24h: Optional[int] = None
    tx_count_last_1h: Optional[int] = None

    initiator: str = Field(default="human")
    user_agent: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "account_id": "acc_123",
                "amount": 4500.00,
                "currency": "USD",
                "payment_method": "wire",
                "payee_id": "payee_456",
                "payee_account_age_days": 2,
                "is_first_time_payee": True,
                "device_type": "mobile",
                "ip_country": "US",
                "is_vpn": False,
                "account_age_days": 730,
                "account_avg_tx_amount": 350.0,
                "tx_count_last_24h": 1,
                "tx_count_last_1h": 1,
                "initiator": "human",
            }
        }


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class Decision(str, Enum):
    approve = "approve"
    step_up = "step_up"
    review = "review"
    block = "block"


class ValidationResponse(BaseModel):
    transaction_id: str
    risk_score: float = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    decision: Decision
    reason_codes: list[str]
    engine_scores: dict[str, float]
    latency_ms: float
    flagged_signals: list[str]
