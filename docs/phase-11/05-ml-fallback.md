# ML Fallback

Phase 9 artifacts are frozen. Phase 11 does not retrain.

When Random Forest or Isolation Forest artifacts are missing (point a test registry at an empty directory; do not delete real artifacts):

```text
status: ML_MODEL_UNAVAILABLE
ml_score: null (not 0)
anomaly_score: null (not 0)
calculation_mode: PRE_ML
```

The frontend shows **PRE-ML** / **Model unavailable** rather than a fake zero score (Phase 10 UI). Isolation Forest normalized risk is never labelled attack probability.
