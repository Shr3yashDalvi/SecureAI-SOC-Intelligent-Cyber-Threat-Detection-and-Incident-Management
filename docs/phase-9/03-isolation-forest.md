# Isolation Forest

`secureai-if-v1` is an unsupervised anomaly-detection `IsolationForest` with
200 trees, contamination `0.05`, and `random_state=104`. It is fitted only on
the 1,620 normal training rows and uses all 14 Phase 5 features, including the
two eight-hour download features.

The raw `decision_function` output is retained separately and is never called
an attack probability. Anomaly risk is a 0–100 score in which higher means more
anomalous. Training-time 1st/99th percentiles of the inverted decision score are
stored in metadata and used for deterministic clipped robust min-max
normalization. Boundaries are not recomputed per request.

On the held-out dataset:

- normal mean anomaly risk: 29.9604
- attack mean anomaly risk: 81.3952
- observed test range: 0–100

The low-and-slow benchmark produced anomaly risk 100 in this trained version.
That is an observed result, not a hard-coded expectation or probability.
