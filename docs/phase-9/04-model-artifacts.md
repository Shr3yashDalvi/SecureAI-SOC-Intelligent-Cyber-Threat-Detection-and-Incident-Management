# Model Artifacts and Runtime

Offline generation and training live under `ml/`; online inference lives under
`backend/app/ml/`.

Versioned artifacts:

- `random_forest.joblib` and `rf_metadata.json` (`secureai-rf-v1`)
- `isolation_forest.joblib` and `if_metadata.json` (`secureai-if-v1`)
- `evaluation.json`

Metadata records model type/version, creation time, ordered features, training
rows/employees, random state, scikit-learn version, hyperparameters, evaluation,
dataset version/hash, and Isolation Forest normalization parameters.

The process-wide model registry loads artifacts once, validates metadata and
feature order, and supplies inference services. Missing, corrupt, or
incompatible artifacts result in `ML_MODEL_UNAVAILABLE`; no zero score is
invented. The event pipeline then records `PRE_ML` fallback explicitly.

Joblib files are never exposed through the API. Read-only protected endpoints
expose status, model records, predictions, anomaly results, and explanations to
Admin, Security Analyst, and Auditor roles; Employee receives 403 and an
unauthenticated request receives 401.
