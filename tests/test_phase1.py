"""
Phase 1 tests - run with: python tests/test_phase1.py
No pytest needed, pure stdlib unittest.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.core.orchestrator import validate
from app.models.transaction import Decision, RiskLevel, TransactionRequest


def make_tx(**kwargs) -> TransactionRequest:
    base = dict(
        account_id="acc_test",
        amount=100.0,
        payment_method="card",
        payee_id="payee_test",
        payee_account_age_days=365,
        is_first_time_payee=False,
        account_age_days=730,
        account_avg_tx_amount=120.0,
        tx_count_last_24h=1,
        tx_count_last_1h=1,
        initiator="human",
    )
    base.update(kwargs)
    return TransactionRequest(**base)


class TestBaseline(unittest.TestCase):
    def test_clean_transaction_approved(self):
        r = validate(make_tx())
        self.assertEqual(r.decision, Decision.approve)
        self.assertLess(r.risk_score, 35)

    def test_tor_blocks(self):
        r = validate(make_tx(is_tor=True))
        self.assertGreaterEqual(r.risk_score, 40)

    def test_high_amount_wire_flags(self):
        r = validate(make_tx(amount=15000, payment_method="wire"))
        self.assertGreaterEqual(r.risk_score, 25)

    def test_new_payee_adds_risk(self):
        r = validate(make_tx(is_first_time_payee=True, payee_account_age_days=2))
        self.assertGreaterEqual(r.risk_score, 40)

    def test_velocity_spike_flags(self):
        r = validate(make_tx(tx_count_last_1h=8, tx_count_last_24h=15))
        self.assertGreaterEqual(r.risk_score, 40)

    def test_bot_initiator_raises_score(self):
        r = validate(make_tx(initiator="bot"))
        self.assertGreaterEqual(r.risk_score, 35)

    def test_machine_typing_speed(self):
        r = validate(make_tx(typing_speed_wpm=400))
        self.assertGreaterEqual(r.risk_score, 15)

    def test_synthetic_identity_pattern(self):
        r = validate(
            make_tx(
                amount=25000,
                payment_method="wire",
                payee_account_age_days=2,
                is_first_time_payee=True,
                account_age_days=5,
                account_avg_tx_amount=100.0,
                is_tor=True,
            )
        )
        self.assertEqual(r.decision, Decision.block)
        self.assertEqual(r.risk_level, RiskLevel.critical)

    def test_ato_pattern(self):
        r = validate(
            make_tx(
                amount=8000,
                payment_method="wire",
                account_avg_tx_amount=200.0,
                tx_count_last_1h=6,
                tx_count_last_24h=12,
                is_vpn=True,
                is_first_time_payee=True,
                payee_account_age_days=3,
            )
        )
        self.assertGreaterEqual(r.risk_score, 60)

    def test_reason_codes_not_empty_on_risk(self):
        r = validate(make_tx(is_tor=True, amount=20000, payment_method="wire"))
        self.assertGreater(len(r.reason_codes), 0)

    def test_latency_under_250ms(self):
        r = validate(make_tx())
        self.assertLess(r.latency_ms, 250)

    def test_score_capped_at_100(self):
        r = validate(
            make_tx(
                amount=50000,
                payment_method="wire",
                is_tor=True,
                is_vpn=True,
                tx_count_last_1h=15,
                tx_count_last_24h=30,
                is_first_time_payee=True,
                payee_account_age_days=1,
                account_age_days=2,
                account_avg_tx_amount=50.0,
                initiator="bot",
                typing_speed_wpm=500,
            )
        )
        self.assertLessEqual(r.risk_score, 100.0)


if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestBaseline)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
