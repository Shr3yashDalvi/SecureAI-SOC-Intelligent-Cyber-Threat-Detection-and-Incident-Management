# Phase 9 Dataset Strategy

The primary production-training source is the deterministic **SecureAI
Application-Security Dataset**, version `secureai-appsec-v1`. Each row is a
correlated feature snapshot using the exact 14-feature Phase 5 contract.
`bytes_transferred` is stored in bytes.

The generator splits 120 employees first with `random_state=104`, then creates
rows. The result is 90 training employees and 30 test employees with zero
overlap:

- training: 3,780 rows (1,620 normal, 2,160 attack)
- test: 1,260 rows (540 normal, 720 attack)
- unseen low-and-slow benchmark: 30 rows
- supervised total: 5,040 rows

The binary target is `0=NORMAL`, `1=ATTACK`. Scenario metadata is retained for
evaluation but never used as a model feature. Employee identifiers, labels,
scenario names, rule/risk outputs, and other target-leakage fields are excluded.

`ml/dataset/validate_dataset.py` checks required columns, types, binary/count
ranges, labels, timestamps, duplicate rows, scenario distributions, feature
distributions, employee isolation, and target leakage. Re-running generation
produces byte-identical outputs. The supervised dataset SHA-256 is
`49d514b9f01463ef23fd39ad07b5fc443f9782bf78c3904c98a3475632942ea4`.

The data is controlled and synthetic. It supports reproducible application
integration testing; it does not demonstrate real-world generalization.
