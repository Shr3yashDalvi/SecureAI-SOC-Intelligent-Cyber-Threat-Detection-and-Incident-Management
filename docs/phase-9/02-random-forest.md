# Random Forest

`secureai-rf-v1` is a supervised binary `RandomForestClassifier` with 200 trees,
`class_weight="balanced"`, and `random_state=104`. It uses the 12 ordered
short-term application-security features in `RF_FEATURES`; identity and
outcome-derived fields are excluded.

Live inference calls `predict_proba` and defines:

```text
ML Attack Score = P(malicious class) × 100
```

The held-out synthetic test result is accuracy 1.0, precision 1.0, recall 1.0,
F1 1.0, false-positive rate 0.0, false-negative rate 0.0, and confusion matrix
`[[540, 0], [0, 720]]`.

These perfect values reflect deliberately distinct controlled synthetic
patterns. They are not claims of production accuracy or external-dataset
generalization. `LOW_AND_SLOW_EXFILTRATION` is excluded from supervised fitting
and retained as a separate unseen benchmark.
