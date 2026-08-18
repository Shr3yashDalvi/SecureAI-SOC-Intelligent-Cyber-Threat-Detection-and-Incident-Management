# Risk Engine

The risk engine combines four Version 1 signals into one score and band. Weights below are **prototype design values**. They are not universal cybersecurity standards. They remain configurable and must be validated later using tests, false-positive rate, false-negative rate, analyst feedback and dataset behaviour.

---

## 1. Formula

All inputs are on a 0–100 scale after normalization.

```text
Final Risk =
(ML Score × 0.35)
+
(Anomaly Score × 0.25)
+
(Rule Score × 0.25)
+
(Behaviour Score × 0.15)
```

Configuration keys:

```text
RISK_WEIGHT_ML=0.35
RISK_WEIGHT_ANOMALY=0.25
RISK_WEIGHT_RULES=0.25
RISK_WEIGHT_BEHAVIOUR=0.15
```

Weights must sum to 1.00 in the default prototype. If an administrator changes them, persist the active set on `risk_assessments.weight_profile`.

---

## 2. Score normalization

### ML (Random Forest)

```text
ml_score = clip(attack_probability × 100, 0, 100)
```

`attack_probability` is a class probability example, **not** accuracy.

If probability is missing and the label is `ATTACK`, `ml_score = 100`. If `BENIGN`, `ml_score = 0`.

### Isolation Forest

Raw anomaly output is **not** attack probability.

Map validation-distribution raw scores with a monotone transform so more anomalous → higher risk, then clip to 0–100 = `normalized_anomaly_risk` (`anomaly_score` in the formula).

### Rules

Each matching rule adds its contribution (see `detection-rules.md`).

```text
Rule Score = min(total contributions, 100)
```

If no rule matches, Rule Score = 0.

### Behaviour

```text
Behaviour Score = min(sum of baseline-deviation contributions, 100)
```

Defined in `detection-rules.md`. Missing profile uses conservative global hours and first-seen handling.

---

## 3. Risk bands

```text
0–25    SAFE
26–50   LOW
51–75   MEDIUM
76–90   HIGH
91–100  CRITICAL
```

Configurable aliases (defaults match the table):

```text
MEDIUM_THRESHOLD=51
HIGH_THRESHOLD=76
CRITICAL_THRESHOLD=91
```

SAFE is anything below 26. LOW is 26 through 50.

Display score = `round(Final Risk)` using half-up rounding (91.95 → 92). Band uses the **display score** so the UI and policy agree.

---

## 4. Official arithmetic example

```text
ML = 92
Anomaly = 88
Rules = 100
Behaviour = 85

92 × 0.35  = 32.20
88 × 0.25  = 22.00
100 × 0.25 = 25.00
85 × 0.15  = 12.75

Final Risk = 91.95
Display Score = 92
Risk Level = CRITICAL
```

This example explains arithmetic. It does not authorise hard-coding CRITICAL in application code. The EMP-104 demo must earn its score from real pipeline outputs.

---

## 5. Alert and incident policy

```text
SAFE
    → store event

LOW
    → store event

MEDIUM
    → store event
    → mark suspicious (is_suspicious = true)

HIGH
    → create alert

CRITICAL
    → create alert + incident
```

Do not open an incident for every event.

---

## 6. Missing-signal policy (including ML failure)

Do **not** treat the event as SAFE because a model file is missing.

```text
Store event
    → run available rules
    → run behaviour checks
    → record ML status = UNAVAILABLE (and/or anomaly UNAVAILABLE)
    → calculate partial risk
    → create system warning
```

Partial risk:

1. Drop weights for unavailable signals.
2. Renormalize remaining weights to sum to 1.00.
3. Combine available 0–100 scores.
4. Store `risk_assessments.completeness = PARTIAL` and which signals were missing.

Do **not** substitute `ml_score = 0`, which would pull the result toward SAFE.

If **no** signal is available (should not happen if rules always run), keep the event stored, set `completeness = FAILED`, raise a system warning, and do not auto-close as SAFE.

System warning: `notifications` row with type `DETECTOR_UNAVAILABLE`, visible to `ADMIN` and `SECURITY_ANALYST`.

---

## 7. Database output

Each evaluated event gets one `risk_assessments` row:

```text
event_id
ml_score, anomaly_score, rule_score, behaviour_score
final_risk, display_score, risk_level
completeness
weight_profile
created_at
```

The risk engine never locks accounts, revokes sessions or blocks IPs.
