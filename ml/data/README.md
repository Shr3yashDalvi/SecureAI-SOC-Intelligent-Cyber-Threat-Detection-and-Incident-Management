# SecureAI Application-Security Dataset

Phase 9's primary dataset is deterministic synthetic data generated from the
same 14-feature contract as the live Phase 5 feature pipeline.

Run from the repository root:

```powershell
backend\.venv\Scripts\python.exe -m ml.dataset.generate_dataset
backend\.venv\Scripts\python.exe -m ml.dataset.validate_dataset
```

Employees are split before rows are generated. `secureai_train.csv` and
`secureai_test.csv` therefore have zero identity overlap.

`secureai_low_and_slow.csv` is a held-out unseen benchmark. It is not used to
fit the Random Forest and stays below the Phase 6 `100 downloads / 10 min`
MASS_DOWNLOAD threshold.

`bytes_transferred` is always bytes, matching live inference.
