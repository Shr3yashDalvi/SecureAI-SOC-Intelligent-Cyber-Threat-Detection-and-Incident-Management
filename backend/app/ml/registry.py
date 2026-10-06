"""Process-wide model registry loaded once at FastAPI startup."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from app.core.config import get_settings
from app.ml.features import FEATURE_SCHEMA_VERSION, IF_FEATURES, RF_FEATURES

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class ModelRegistry:
    def __init__(self, artifact_dir: Path | None = None) -> None:
        configured = get_settings().ml_artifacts_dir
        self.artifact_dir = (
            Path(configured).expanduser().resolve()
            if configured
            else artifact_dir or PROJECT_ROOT / "ml" / "artifacts"
        )
        self.rf_bundle: dict[str, Any] | None = None
        self.if_bundle: dict[str, Any] | None = None
        self.rf_metadata: dict[str, Any] | None = None
        self.if_metadata: dict[str, Any] | None = None
        self.rf_error: str | None = None
        self.if_error: str | None = None
        self._shap_explainer: Any | None = None

    def load(self) -> None:
        self.rf_bundle = None
        self.if_bundle = None
        self.rf_metadata = None
        self.if_metadata = None
        self.rf_error = None
        self.if_error = None
        self._shap_explainer = None
        try:
            bundle = joblib.load(self.artifact_dir / "random_forest.joblib")
            metadata = json.loads(
                (self.artifact_dir / "rf_metadata.json").read_text(encoding="utf-8")
            )
            self._validate(
                bundle,
                metadata,
                expected_features=RF_FEATURES,
                expected_type="RandomForestClassifier",
            )
            self.rf_bundle = bundle
            self.rf_metadata = metadata
        except Exception as exc:  # artifact boundary: expose status, never fake zero
            self.rf_error = f"{type(exc).__name__}: {exc}"

        try:
            bundle = joblib.load(self.artifact_dir / "isolation_forest.joblib")
            metadata = json.loads(
                (self.artifact_dir / "if_metadata.json").read_text(encoding="utf-8")
            )
            self._validate(
                bundle,
                metadata,
                expected_features=IF_FEATURES,
                expected_type="IsolationForest",
            )
            if "normalization" not in bundle:
                raise ValueError("Isolation Forest normalization metadata missing")
            self.if_bundle = bundle
            self.if_metadata = metadata
        except Exception as exc:
            self.if_error = f"{type(exc).__name__}: {exc}"

    @staticmethod
    def _validate(
        bundle: dict[str, Any],
        metadata: dict[str, Any],
        *,
        expected_features: list[str],
        expected_type: str,
    ) -> None:
        if bundle.get("feature_order") != expected_features:
            raise ValueError("artifact feature order does not match live schema")
        if metadata.get("feature_order") != expected_features:
            raise ValueError("metadata feature order does not match live schema")
        if bundle.get("dataset_version") != FEATURE_SCHEMA_VERSION:
            raise ValueError("artifact feature schema version is incompatible")
        if metadata.get("model_type") != expected_type:
            raise ValueError("artifact model type is incompatible")
        if "model" not in bundle:
            raise ValueError("artifact contains no model")

    @property
    def random_forest_ready(self) -> bool:
        return self.rf_bundle is not None and self.rf_metadata is not None

    @property
    def isolation_forest_ready(self) -> bool:
        return self.if_bundle is not None and self.if_metadata is not None

    @property
    def full_ready(self) -> bool:
        return self.random_forest_ready and self.isolation_forest_ready

    def shap_explainer(self) -> Any:
        if not self.random_forest_ready:
            raise RuntimeError("Random Forest model unavailable")
        if self._shap_explainer is None:
            import shap

            assert self.rf_bundle is not None
            self._shap_explainer = shap.TreeExplainer(self.rf_bundle["model"])
        return self._shap_explainer

    def status(self) -> dict[str, Any]:
        rf_hyperparameters = (
            self.rf_metadata.get("hyperparameters", {}) if self.rf_metadata else {}
        )
        if_hyperparameters = (
            self.if_metadata.get("hyperparameters", {}) if self.if_metadata else {}
        )
        normalization = (
            self.if_metadata.get("normalization", {}) if self.if_metadata else {}
        )
        return {
            "calculation_mode": "FULL" if self.full_ready else "PRE_ML",
            "random_forest": {
                "status": "OK" if self.random_forest_ready else "ML_MODEL_UNAVAILABLE",
                "model_version": (
                    self.rf_metadata.get("model_version")
                    if self.rf_metadata
                    else None
                ),
                "model_type": (
                    self.rf_metadata.get("model_type") if self.rf_metadata else None
                ),
                "feature_count": len(self.rf_metadata.get("feature_order", []))
                if self.rf_metadata
                else None,
                "trees": rf_hyperparameters.get("n_estimators"),
                "error": self.rf_error,
            },
            "isolation_forest": {
                "status": (
                    "OK" if self.isolation_forest_ready else "ML_MODEL_UNAVAILABLE"
                ),
                "model_version": (
                    self.if_metadata.get("model_version")
                    if self.if_metadata
                    else None
                ),
                "model_type": (
                    self.if_metadata.get("model_type") if self.if_metadata else None
                ),
                "feature_count": len(self.if_metadata.get("feature_order", []))
                if self.if_metadata
                else None,
                "trees": if_hyperparameters.get("n_estimators"),
                "normalization": normalization.get("method"),
                "error": self.if_error,
            },
        }


@lru_cache
def get_model_registry() -> ModelRegistry:
    registry = ModelRegistry()
    registry.load()
    return registry
