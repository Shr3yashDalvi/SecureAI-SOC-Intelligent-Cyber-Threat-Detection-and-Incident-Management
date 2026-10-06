"""Deterministic employee-level split utilities."""

from __future__ import annotations

import numpy as np

from ml.config.features import RANDOM_STATE


def split_employees(
    employee_ids: list[str],
    *,
    train_fraction: float = 0.75,
    random_state: int = RANDOM_STATE,
) -> tuple[list[str], list[str]]:
    """Split identities before any rows are generated.

    This prevents the same employee baseline from leaking into both model
    development and held-out evaluation.
    """
    if not 0 < train_fraction < 1:
        raise ValueError("train_fraction must be between 0 and 1")
    unique = sorted(set(employee_ids))
    rng = np.random.default_rng(random_state)
    shuffled = list(rng.permutation(unique))
    cut = int(len(shuffled) * train_fraction)
    return sorted(shuffled[:cut]), sorted(shuffled[cut:])
