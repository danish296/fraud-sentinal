# Fraud Sentinel — Phase 1

Pre-transaction AI fraud validation middleware. SaaS API that sits between payment initiation and execution.

## Quickstart

```bash
pip install -r requirements.txt

# Generate synthetic dataset
python scripts/generate_data.py

# Run API
uvicorn app.main:app --reload

# Run tests
python tests/test_phase1.py
```

## API

### POST /validate
```json
{
  "account_id": "acc_123",
  "amount": 25000,
  "payment_method": "wire",
  "payee_id": "payee_456",
  "payee_account_age_days": 2,
  "is_first_time_payee": true,
  "is_tor": true,
  "account_age_days": 5,
  "account_avg_tx_amount": 100.0,
  "initiator": "human"
}
```

**Response:**
```json
{
  "transaction_id": "uuid",
  "risk_score": 95.0,
  "risk_level": "critical",
  "decision": "block",
  "reason_codes": [
    "Transaction amount $25,000 exceeds high-risk threshold for wire",
    "First-ever payment to this payee",
    "Receiving account is only 2 days old"
  ],
  "engine_scores": { "baseline": 95.0 },
  "latency_ms": 0.18,
  "flagged_signals": ["amount_exceeds_threshold:25000", "first_time_payee", ...]
}
```

## Decision thresholds

| Score | Decision |
|-------|----------|
| 0–35  | Approve  |
| 35–60 | Step-up auth |
| 60–80 | Flag for review |
| 80+   | Block    |

## Phase roadmap

- **Phase 1** (now): Rule-based baseline, synthetic data, FastAPI skeleton
- **Phase 2**: 5 parallel ML engines (XGBoost + graph + embeddings)
- **Phase 3**: SHAP explainability, analyst dashboard, feedback loop
- **Phase 4**: Domain adapter (e-commerce, insurance, HR), public demo

## Open-source boundary

| Component | Status |
|-----------|--------|
| Engine code, API, schema | MIT licensed |
| SHAP explainability layer | MIT licensed |
| Domain adapter | MIT licensed |
| Trained model weights | Private |
| Agent fingerprint logic | Private |
| Consortium signal graph | Private |
