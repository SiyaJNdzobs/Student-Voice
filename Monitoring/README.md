# Monitoring & Maintenance (`Student-Voice`)

This directory stores operational monitoring logs that enforce `Proposed_Solution.pdf` governance rules:

1. **`handler_corrections_log.csv`:** De-identified record of every category/stage adjustment confirmed by Student Affairs handlers or SRCs. Retraining is triggered **only** after validation on held-out pilot cases and joint SRC/management review.
2. **`drift_audit_log.json`:** Snapshots the share of incoming queries falling below the `confidence < 0.65` human-review threshold and the distribution of campus `Low / Medium / High` Early-Warning tiers.
3. **`monitoring_utils.py`:** Helper functions called by `App/app.py` to log corrections and inspect model drift without retaining personal student identifiers (POPIA compliant).
