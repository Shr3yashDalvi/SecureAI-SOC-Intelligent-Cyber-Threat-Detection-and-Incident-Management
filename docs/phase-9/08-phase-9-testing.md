# Phase 9 Testing

Automated coverage includes:

- deterministic generation, required columns/ranges/labels, zero employee
  overlap, and target-leakage exclusion
- artifact loading, explicit feature order, RF probabilities, raw IF scores,
  stored normalization, and 0–100 output ranges
- SHAP factor names and contributions
- exact FULL formula, floors, risk bands, and PRE_ML unavailable-model fallback
- model-result, risk, alert, and incident idempotency
- protected ML API role enforcement
- EMP-104 account takeover through one alert and one incident
- low-and-slow properties without forcing a desired anomaly threshold

Held-out signal comparison:

- Rules only: F1 1.0000
- Random Forest only: F1 1.0000
- Isolation Forest only: F1 0.8258
- Rules + Behaviour: F1 0.5924
- RF + IF: F1 0.9993
- Full SecureAI SOC: F1 0.9838

The controlled synthetic data makes several scenarios deliberately distinct.
These results validate the software contract and reproducibility, not external
or real-world detection performance.

Low-and-slow benchmark results: 121–159 downloads over eight hours, maximum 6
downloads per 10 minutes, zero MASS_DOWNLOAD triggers, mean ML score 16.5167,
mean anomaly risk 100, mean behaviour score 42.2382, and mean FULL weighted
risk 37.1166.

Live PostgreSQL migration verification remains pending because the local
`secureai` password does not authenticate. Automated database tests use the
existing SQLite test configuration.
