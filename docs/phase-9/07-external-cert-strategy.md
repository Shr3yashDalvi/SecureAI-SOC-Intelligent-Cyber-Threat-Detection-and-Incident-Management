# External Dataset Strategy: CMU CERT r4.2

CMU CERT Insider Threat Dataset r4.2 is the preferred future external
behavioural-validation and anomaly-detection benchmark. It is not part of
Phase 9 production training and has not been downloaded or integrated.

CERT can support evaluation of login, user, device, file, and long-term
behaviour. It does not reliably provide every SecureAI application field,
including geographic novelty, project-specific admin/restricted-resource
attempts, and project-specific file classifications. Missing values must not be
fabricated and unrelated fields must not be mapped merely to match schemas.

Future adapter:

```text
CERT raw logs
→ CERT-specific preprocessing
→ CERT behavioural feature contract
→ Isolation Forest / behaviour benchmark
→ external evaluation report
```

CERT rows will not be concatenated with SecureAI rows or fed directly to the
production Random Forest. Any future benchmark must version its own adapter,
units, split method, leakage checks, and metrics.
