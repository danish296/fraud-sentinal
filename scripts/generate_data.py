"""
Synthetic transaction dataset generator.
Produces realistic normal + fraud transactions for model training in Phase 2.
Run: python scripts/generate_data.py
Output: data/transactions.csv
"""

import os
import random
import sys
from dataclasses import asdict, dataclass

import pandas as pd
from faker import Faker

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

fake = Faker()
random.seed(42)

FRAUD_RATIO = 0.05
TOTAL = 20_000


@dataclass
class RawTransaction:
    transaction_id: str
    account_id: str
    amount: float
    payment_method: str
    payee_id: str
    payee_account_age_days: int
    is_first_time_payee: bool
    device_type: str
    ip_country: str
    is_vpn: bool
    is_tor: bool
    account_age_days: int
    account_avg_tx_amount: float
    tx_count_last_24h: int
    tx_count_last_1h: int
    initiator: str
    typing_speed_wpm: float
    session_duration_seconds: float
    is_fraud: bool


def _normal_tx() -> RawTransaction:
    avg = random.uniform(50, 2000)
    return RawTransaction(
        transaction_id=fake.uuid4(),
        account_id=fake.uuid4(),
        amount=round(random.uniform(avg * 0.5, avg * 1.5), 2),
        payment_method=random.choice(["card", "ach", "card", "card", "p2p"]),
        payee_id=fake.uuid4(),
        payee_account_age_days=random.randint(30, 3650),
        is_first_time_payee=random.random() < 0.1,
        device_type=random.choice(["mobile", "mobile", "desktop", "tablet"]),
        ip_country=random.choice(["US"] * 8 + ["CA", "GB"]),
        is_vpn=random.random() < 0.05,
        is_tor=False,
        account_age_days=random.randint(90, 3650),
        account_avg_tx_amount=round(avg, 2),
        tx_count_last_24h=random.randint(0, 5),
        tx_count_last_1h=random.randint(0, 2),
        initiator="human",
        typing_speed_wpm=round(random.gauss(60, 15), 1),
        session_duration_seconds=round(random.uniform(30, 600), 1),
        is_fraud=False,
    )


def _fraud_synthetic_identity() -> RawTransaction:
    return RawTransaction(
        transaction_id=fake.uuid4(),
        account_id=fake.uuid4(),
        amount=round(random.uniform(8000, 50000), 2),
        payment_method="wire",
        payee_id=fake.uuid4(),
        payee_account_age_days=random.randint(1, 6),
        is_first_time_payee=True,
        device_type="desktop",
        ip_country=random.choice(["NG", "RO", "PH", "VN"]),
        is_vpn=random.random() < 0.4,
        is_tor=random.random() < 0.2,
        account_age_days=random.randint(1, 20),
        account_avg_tx_amount=round(random.uniform(50, 200), 2),
        tx_count_last_24h=random.randint(0, 2),
        tx_count_last_1h=random.randint(0, 1),
        initiator="human",
        typing_speed_wpm=round(random.gauss(55, 10), 1),
        session_duration_seconds=round(random.uniform(60, 300), 1),
        is_fraud=True,
    )


def _fraud_ato() -> RawTransaction:
    avg = random.uniform(100, 500)
    return RawTransaction(
        transaction_id=fake.uuid4(),
        account_id=fake.uuid4(),
        amount=round(avg * random.uniform(8, 20), 2),
        payment_method=random.choice(["wire", "rtp"]),
        payee_id=fake.uuid4(),
        payee_account_age_days=random.randint(1, 14),
        is_first_time_payee=True,
        device_type="unknown",
        ip_country=random.choice(["CN", "RU", "BR", "UA"]),
        is_vpn=True,
        is_tor=random.random() < 0.3,
        account_age_days=random.randint(180, 1800),
        account_avg_tx_amount=round(avg, 2),
        tx_count_last_24h=random.randint(8, 20),
        tx_count_last_1h=random.randint(4, 10),
        initiator="human",
        typing_speed_wpm=round(random.gauss(65, 8), 1),
        session_duration_seconds=round(random.uniform(10, 90), 1),
        is_fraud=True,
    )


def _fraud_app() -> RawTransaction:
    avg = random.uniform(200, 1000)
    return RawTransaction(
        transaction_id=fake.uuid4(),
        account_id=fake.uuid4(),
        amount=round(random.uniform(2000, 30000), 2),
        payment_method=random.choice(["wire", "rtp", "p2p"]),
        payee_id=fake.uuid4(),
        payee_account_age_days=random.randint(1, 10),
        is_first_time_payee=True,
        device_type=random.choice(["mobile", "desktop"]),
        ip_country="US",
        is_vpn=random.random() < 0.1,
        is_tor=False,
        account_age_days=random.randint(180, 3000),
        account_avg_tx_amount=round(avg, 2),
        tx_count_last_24h=random.randint(1, 3),
        tx_count_last_1h=random.randint(1, 2),
        initiator="human",
        typing_speed_wpm=round(random.gauss(55, 12), 1),
        session_duration_seconds=round(random.uniform(120, 900), 1),
        is_fraud=True,
    )


def _fraud_agentic() -> RawTransaction:
    return RawTransaction(
        transaction_id=fake.uuid4(),
        account_id=fake.uuid4(),
        amount=round(random.uniform(100, 9900), 2),
        payment_method=random.choice(["ach", "rtp", "wire"]),
        payee_id=fake.uuid4(),
        payee_account_age_days=random.randint(1, 30),
        is_first_time_payee=random.random() < 0.7,
        device_type="unknown",
        ip_country=random.choice(["US", "CN", "RU"]),
        is_vpn=random.random() < 0.5,
        is_tor=random.random() < 0.15,
        account_age_days=random.randint(1, 365),
        account_avg_tx_amount=round(random.uniform(100, 500), 2),
        tx_count_last_24h=random.randint(15, 50),
        tx_count_last_1h=random.randint(5, 20),
        initiator=random.choice(["bot", "unknown", "ai_agent"]),
        typing_speed_wpm=round(random.uniform(200, 600), 1),
        session_duration_seconds=round(random.uniform(1, 15), 1),
        is_fraud=True,
    )


FRAUD_GENERATORS = [_fraud_synthetic_identity, _fraud_ato, _fraud_app, _fraud_agentic]


def generate(total: int = TOTAL) -> pd.DataFrame:
    n_fraud = int(total * FRAUD_RATIO)
    n_normal = total - n_fraud

    rows = []
    for _ in range(n_normal):
        rows.append(asdict(_normal_tx()))
    for i in range(n_fraud):
        gen = FRAUD_GENERATORS[i % len(FRAUD_GENERATORS)]
        rows.append(asdict(gen()))

    random.shuffle(rows)
    df = pd.DataFrame(rows)
    print(
        f"Generated {len(df):,} transactions - {df['is_fraud'].sum():,} fraud ({df['is_fraud'].mean()*100:.1f}%)"
    )
    return df


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate()
    out = "data/transactions.csv"
    df.to_csv(out, index=False)
    print(f"Saved to {out}")
    print(df[["amount", "payment_method", "is_fraud"]].groupby("is_fraud").describe())
