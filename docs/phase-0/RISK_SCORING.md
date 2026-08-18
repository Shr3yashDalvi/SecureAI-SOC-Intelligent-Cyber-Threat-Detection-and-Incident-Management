# Risk Scoring

**Phase:** 0 — prototype design freeze. Weights are **not** universal cybersecurity standards.

---

## 1. Four input scores (0–100)

| Signal | Purpose | Version 1 notes |
| --- | --- | --- |
| **ML classification score** | Random Forest on labelled attack patterns | Conceptual outputs: score 0–100, predicted class, model version. **No accuracy number is claimed in Phase 0.** |
| **Anomaly risk score** | Isolation Forest unusualness vs normal | Isolation Forest does **not** naturally output an “attack probability.” Its raw anomaly score must later be normalized into a prototype anomaly-risk score between 0 and 100. |
| **Security rule score** | Deterministic cybersecurity rules | Example: brute-force window match can yield a high rule score. |
| **User behaviour score** | Deviation from that user’s baseline | Version 1 may use simple statistical / rule-based baselines (hours, devices, location, download count, typical resources), not a second complex ML model. |

Each contributing score used in the formula is on a 0–100 prototype scale after any required normalization.

---

## 2. Initial configurable prototype formula

```text
Final Risk Score =
(ML Classification Score × 0.35)
+
(Anomaly Risk Score × 0.25)
+
(Security Rule Score × 0.25)
+
(User Behaviour Score × 0.15)
```

These weights are **prototype design values**.

They must eventually be validated and adjusted using:

- test results;
- false-positive rate;
- false-negative rate;
- analyst feedback;
- dataset behaviour.

Do not present 0.35 / 0.25 / 0.25 / 0.15 as an industry standard.

---

## 3. Risk bands (initial)

```text
0–25   SAFE
26–50  LOW
51–75  MEDIUM
76–90  HIGH
91–100 CRITICAL
```

Band boundaries may later become configurable. Until then, use this table.

---

## 4. Official worked example

```text
ML Score        = 92
Anomaly Score   = 88
Rule Score      = 100
Behaviour Score = 85

92 × 0.35  = 32.20
88 × 0.25  = 22.00
100 × 0.25 = 25.00
85 × 0.15  = 12.75

Final Risk = 91.95 ≈ 92
Risk Level = CRITICAL
```

This example illustrates arithmetic and banding. It does **not** authorise hard-coding a CRITICAL result in application code. The demo scenario must earn its score from actual detection data in later phases.

---

## 5. Event → alert → incident policy (initial)

```text
SAFE / LOW
→ store event

MEDIUM
→ store + show as suspicious

HIGH
→ create alert

CRITICAL
→ create alert + incident
```

Exact thresholds may later become configurable.

Do **not** create an incident for every harmless event.

Full workflow, statuses and response-approval policy: `INCIDENT_WORKFLOW.md`.

---

## 6. What risk scoring is not

- Not a replacement for RBAC (unauthorised access can still be a deterministic rule).
- Not permission to lock accounts automatically from ML alone.
- Not a claim of calibrated probability of breach.
