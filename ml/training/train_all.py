"""Reproducible one-command Phase 9 dataset/model build."""

from __future__ import annotations

import json

from ml.dataset.generate_dataset import generate
from ml.dataset.validate_dataset import validate_dataset
from ml.training.evaluate_models import evaluate
from ml.training.train_isolation_forest import train as train_if
from ml.training.train_random_forest import train as train_rf


def train_all() -> dict[str, object]:
    result = {
        "generation": generate(),
        "validation": validate_dataset(),
        "random_forest": train_rf(),
        "isolation_forest": train_if(),
        "evaluation": evaluate(),
    }
    return result


if __name__ == "__main__":
    print(json.dumps(train_all(), indent=2))
