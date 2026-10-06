"""Compact SHAP explanations for Random Forest predictions."""

from __future__ import annotations

from typing import Any

import numpy as np

from app.ml.schemas import ShapFactor


def explain_attack_prediction(
    *,
    explainer: Any,
    model: Any,
    matrix: np.ndarray,
    feature_names: list[str],
    feature_values: list[float],
    top_n: int = 5,
) -> list[ShapFactor]:
    """Return top prediction contributions, not causal claims."""
    shap_output = explainer.shap_values(matrix)
    attack_index = list(model.classes_).index(1)

    if isinstance(shap_output, list):
        contributions = np.asarray(shap_output[attack_index])[0]
    else:
        values = np.asarray(shap_output)
        if values.ndim == 3 and values.shape[-1] == len(model.classes_):
            contributions = values[0, :, attack_index]
        elif values.ndim == 3 and values.shape[0] == len(model.classes_):
            contributions = values[attack_index, 0, :]
        elif values.ndim == 2:
            contributions = values[0]
        else:
            raise ValueError(f"Unsupported SHAP output shape: {values.shape}")

    ranked = sorted(
        range(len(feature_names)),
        key=lambda index: abs(float(contributions[index])),
        reverse=True,
    )[:top_n]
    return [
        ShapFactor(
            feature=feature_names[index],
            value=float(feature_values[index]),
            contribution=float(contributions[index]),
            direction=(
                "increases_attack_prediction"
                if float(contributions[index]) >= 0
                else "decreases_attack_prediction"
            ),
        )
        for index in ranked
    ]
