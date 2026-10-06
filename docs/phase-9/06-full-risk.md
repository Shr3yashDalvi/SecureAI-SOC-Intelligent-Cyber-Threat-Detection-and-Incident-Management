# Full Hybrid Risk

When both models are available, Phase 9 calculates:

```text
weighted_base_risk =
  0.35 × ML Attack Score
+ 0.25 × Anomaly Risk
+ 0.25 × Rule Score
+ 0.15 × Behaviour Score

final_risk = max(weighted_base_risk, highest_applicable_risk_floor)
```

All components are 0–100. Existing Phase 7 floors and bands remain
authoritative: SAFE 0–25, LOW 26–50, MEDIUM 51–75, HIGH 76–90, and CRITICAL
91–100.

FULL assessments retain component scores, weighted base, floor, final score,
band, calculation mode, and both model versions. If either required model is
unavailable, the system runs the existing PRE_ML calculation and exposes that
mode instead of substituting zero.

The existing Phase 8 policy is unchanged: SAFE/LOW/MEDIUM do not automatically
alert, HIGH creates an alert, and CRITICAL creates an alert plus incident.
Persistence is idempotent for the same event/model context.
