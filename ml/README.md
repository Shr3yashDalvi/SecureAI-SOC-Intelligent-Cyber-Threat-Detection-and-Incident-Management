# Machine Learning

This directory contains the Phase 9 offline dataset, training, evaluation, and
versioned model-artifact pipeline.

Implemented:

- deterministic employee-isolated SecureAI dataset generation and validation
- `RandomForestClassifier` supervised training
- normal-only `IsolationForest` anomaly training and stored normalization
- held-out model/signal comparison and low-and-slow benchmark
- joblib artifacts with JSON metadata under `ml/artifacts/`

**ML technology (frozen):** Python, pandas, NumPy, scikit-learn, Random Forest, Isolation Forest, SHAP, joblib, Jupyter Notebook.

SHAP runs in the FastAPI online inference layer. No notebook is required for
the reproducible pipeline.

Run from the repository root:

```powershell
backend\.venv\Scripts\python.exe -m ml.training.train_all
backend\.venv\Scripts\python.exe -m ml.dataset.validate_dataset
```

Raw/private external datasets still belong under ignored paths
(`ml/data/raw/`, `ml/artifacts/private/`).
