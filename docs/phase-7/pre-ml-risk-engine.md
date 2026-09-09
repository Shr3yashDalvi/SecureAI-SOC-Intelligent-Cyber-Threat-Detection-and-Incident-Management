# Phase 7 — PRE-ML Risk Engine

Available signals only:

```text
pre_ml_base_risk = (rule_score * 0.25 + behaviour_score * 0.15) / 0.40
```

`ml_score` and `anomaly_score` remain NULL. `calculation_mode = PRE_ML`.

Bands: SAFE 0–25, LOW 26–50, MEDIUM 51–75, HIGH 76–90, CRITICAL 91–100.
