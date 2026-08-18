# Dataset Strategy

**Phase:** 0 — research approach freeze. No training pipelines or accuracy claims.

Owner: **Shreyash** (ML / data). Integration of inference into FastAPI is coordinated with **Arya**.

---

## 1. Purpose of data in Version 1

Machine learning is one of four detection signals. It must help classify **labelled attack patterns** (Random Forest) and flag **unusual behaviour** (Isolation Forest). It must not be the sole trigger for destructive response.

Version 1 product events come from the **demo company portal**. Public IDS datasets are for research, feature ideas and possible pretraining experiments — not a drop-in replacement for portal logs.

---

## 2. Primary public dataset

```text
UNSW-NB15
```

Use for supervised research on labelled network/flow attack categories where relevant to learning methodology (preprocessing, class imbalance, evaluation discipline).

UNSW-NB15 is **not** identical to our application event schema (`LOGIN_FAILED`, `FILE_DOWNLOAD`, …). Features must be mapped or a separate model input designed. Blindly training on UNSW-NB15 and scoring raw portal JSON is not acceptable.

---

## 3. Optional additional dataset

```text
CICIDS2017
```

May be used for comparison or additional labelled attack variety. It is optional for Version 1.

---

## 4. Do not blindly concatenate public datasets

UNSW-NB15 and CICIDS2017 use **different schemas and distributions**.

Do **not** concatenate them into one table without an explicit later design that:

- documents feature alignment;
- handles label mismatch;
- avoids train/test leakage;
- reports which dataset a metric came from.

The exact ML pipeline is designed and implemented **after** Phase 0.

---

## 5. Custom synthetic application dataset (required for the demo)

Generate (later) a dataset that matches Version 1 events, including:

- login activity;
- failed-login sequences;
- devices;
- locations;
- file activity;
- restricted access;
- mass downloads;
- account-takeover demonstration (aligned with `DEMO_SCENARIO.md`).

This synthetic set is what makes the EMP-104 walkthrough possible without hard-coding a CRITICAL banner.

---

## 6. Models (frozen choices, not trained yet)

| Model | Role | Output to risk engine |
| --- | --- | --- |
| Random Forest | Supervised classification of known labelled patterns | ML classification score 0–100, class, model version |
| Isolation Forest | Unsupervised unusualness vs normal | Raw anomaly score **normalized** to anomaly risk 0–100. Not a native attack probability. |

SHAP is for explanation of the supervised model (and related analyst views), not a fourth risk weight.

joblib (or equivalent) will store artifacts in a later phase. Raw data stays out of Git (`ml/data/raw/`).

---

## 7. Evaluation discipline

When models exist:

- report metrics from actual evaluation;
- include false-positive / false-negative discussion for SOC use;
- store metrics under `model_metrics` conceptually;
- never invent accuracy in documentation or UI.

---

## 8. Version 1 vs future data

Out of Version 1 pipeline work: automatic production retraining, live threat-intelligence feeds, Kafka-based feature streams. See `FUTURE_SCOPE.md`.
