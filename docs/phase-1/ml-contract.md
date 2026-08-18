# Machine Learning Contract

This file is an interface contract. It does not train models and does not publish accuracy, precision, recall or F1.

Inference is called from the FastAPI event pipeline. Training notebooks live under `ml/` in a later phase. Preprocessing at inference must match training.

---

## 1. Role in Version 1

| Model | Role | Risk input |
| --- | --- | --- |
| Random Forest | Supervised classification of labelled attack patterns | `ml_score` 0–100 |
| Isolation Forest | Unusualness versus learned normal | `normalized_anomaly_risk` 0–100 |
| SHAP | Explanation of Random Forest features for analysts | Display only; not a risk weight |

Isolation Forest does **not** naturally output an attack probability.

---

## 2. Application features

Sliding windows are computed from stored `security_events` for the subject `user_id` unless noted.

### failed_logins_5_min

| | |
| --- | --- |
| Type | integer |
| Range | 0–N |
| Source | Count of `LOGIN_FAILED` for user in last 5 minutes |
| Missing | 0 |

### failed_logins_30_min

| | |
| --- | --- |
| Type | integer |
| Range | 0–N |
| Source | Count of `LOGIN_FAILED` for user in last 30 minutes |
| Missing | 0 |

### login_hour

| | |
| --- | --- |
| Type | integer |
| Range | 0–23 |
| Source | Local hour of the event timestamp |
| Missing | Use 0 and set `login_hour_missing=true` in metadata; do not pretend it is midnight for explanations without the flag |

### is_off_hours

| | |
| --- | --- |
| Type | boolean / 0–1 |
| Range | 0 or 1 |
| Source | Compared with behaviour profile or `WORKING_HOUR_START` / `WORKING_HOUR_END` |
| Missing | 0 if hours cannot be evaluated, with flag |

### is_known_device

| | |
| --- | --- |
| Type | boolean / 0–1 |
| Range | 0 or 1 |
| Source | `device_id` in `user_devices` for that user |
| Missing | 0 (treated as unknown device) |

### is_new_location

| | |
| --- | --- |
| Type | boolean / 0–1 |
| Range | 0 or 1 |
| Source | `location` not in `usual_locations` |
| Missing | 0 if location is empty **and** user has no usual locations (first-seen); 1 if location empty but profile has usual locations |

### downloads_10_min

| | |
| --- | --- |
| Type | integer |
| Range | 0–N |
| Source | Count of `FILE_DOWNLOAD` for user in last 10 minutes |
| Missing | 0 |

### sensitive_downloads_10_min

| | |
| --- | --- |
| Type | integer |
| Range | 0–N |
| Source | Downloads where metadata classification is `CONFIDENTIAL` or `RESTRICTED` in last 10 minutes |
| Missing | 0 |

### admin_access_attempt

| | |
| --- | --- |
| Type | boolean / 0–1 |
| Range | 0 or 1 |
| Source | Current event is `ADMIN_ACCESS_ATTEMPT` or such an event exists in last 10 minutes for the user |
| Missing | 0 |

### restricted_access_attempt

| | |
| --- | --- |
| Type | boolean / 0–1 |
| Range | 0 or 1 |
| Source | `RESTRICTED_RESOURCE_ACCESS` on current or last 10 minutes |
| Missing | 0 |

### requests_5_min

| | |
| --- | --- |
| Type | integer |
| Range | 0–N |
| Source | Count of security events for the user in last 5 minutes |
| Missing | 0 |

### bytes_transferred

| | |
| --- | --- |
| Type | integer |
| Range | 0–N |
| Source | Sum of `metadata.bytes` on the user’s file events in last 10 minutes |
| Missing | 0 if bytes unknown |

Feature vectors must not include raw passwords or tokens.

Public datasets (UNSW-NB15, optional CICIDS2017) may inform training research. They must not be concatenated blindly or scored as if they were portal JSON. Mapping is a later ML-phase task.

---

## 3. Random Forest contract

When the model file is loaded:

```json
{
  "prediction": "ATTACK",
  "attack_probability": 0.92,
  "ml_score": 92,
  "model_version": "rf-v1",
  "status": "OK"
}
```

Definitions:

| Field | Meaning |
| --- | --- |
| `prediction` | Model class label, for example `ATTACK` or `BENIGN` |
| `attack_probability` | Example class probability from `predict_proba` for the attack class. **Not model accuracy.** The `0.92` value is an example, not a measured result. |
| `ml_score` | `round(attack_probability * 100)` clipped to 0–100 |
| `model_version` | Version string from `model_versions` |

If only a label is available without probability, `ml_score` is 100 for `ATTACK` and 0 for `BENIGN`, and `attack_probability` is null.

---

## 4. Isolation Forest contract

```json
{
  "is_anomaly": true,
  "raw_anomaly_score": -0.32,
  "normalized_anomaly_risk": 88,
  "model_version": "if-v1",
  "status": "OK"
}
```

Isolation Forest does **not** output attack probability. `raw_anomaly_score` is the library anomaly output (example only).

Normalization (conceptual):

1. Collect raw scores on a **validation/normal** sample after training.
2. More anomalous raw values map to **higher** risk.
3. Apply a monotone mapping (for example min–max on inverted scores) and clip to 0–100 → `normalized_anomaly_risk`.

Do not name `raw_anomaly_score` as `attack_probability`.

---

## 5. SHAP contract (not implemented in Phase 1)

Future analyst payload:

```json
{
  "model_version": "rf-v1",
  "top_factors": [
    {
      "feature": "failed_logins_5_min",
      "impact": "high"
    },
    {
      "feature": "downloads_10_min",
      "impact": "high"
    }
  ]
}
```

SHAP does not approve response actions and is not a risk-formula term.

---

## 6. Failure and status values

| `status` | Meaning |
| --- | --- |
| `OK` | Inference succeeded |
| `UNAVAILABLE` | Artifact missing or load failed |
| `ERROR` | Inference threw; event still stored |

When status is not `OK`, follow the ML failure policy in `risk-engine.md` and `error-handling.md`. Do not mark the event SAFE only because ML is missing.

---

## 7. Persistence

- `ml_predictions` stores Random Forest output and status.
- `anomaly_results` stores Isolation Forest raw + normalized scores.
- `model_versions` stores artifact identifiers.
- `model_metrics` stays empty until real evaluation exists. Do not insert invented accuracy rows.
