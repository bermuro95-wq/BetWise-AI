
from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from app.core.config import get_settings


class BetWiseMLPredictor:
    """Loads and runs the five trained BetWise ML models."""

    MODEL_FILES = {
        "1x2": "betwise-ml-v1_1x2.joblib",
        "over_25": "betwise-ml-v1_over_25.joblib",
        "btts": "betwise-ml-v1_btts.joblib",
        "home_goals": "betwise-ml-v1_home_goals.joblib",
        "away_goals": "betwise-ml-v1_away_goals.joblib",
    }

    MODEL_VERSION = "betwise-ml-v1"

    def __init__(self, model_dir: Path):
        self.model_dir = Path(model_dir)
        self.models: dict[str, dict[str, Any]] = {}
        self.feature_cols: list[str] = []
        self.loaded = False

    def load(self) -> None:
        """Load all models and validate their feature schemas."""

        loaded_models = {}

        for task, filename in self.MODEL_FILES.items():
            path = self.model_dir / filename

            if not path.is_file():
                raise FileNotFoundError(
                    f"Required ML model not found: {path}"
                )

            artifact = joblib.load(path)

            if not isinstance(artifact, dict):
                raise ValueError(f"Invalid model artifact: {filename}")

            if artifact.get("model_version") != self.MODEL_VERSION:
                raise ValueError(
                    f"Unexpected model version in {filename}"
                )

            if "pipeline" not in artifact or "feature_cols" not in artifact:
                raise ValueError(
                    f"Incomplete model artifact: {filename}"
                )

            loaded_models[task] = artifact

        reference_features = loaded_models["1x2"]["feature_cols"]

        for task, artifact in loaded_models.items():
            if artifact["feature_cols"] != reference_features:
                raise ValueError(
                    f"Feature mismatch in {task} model"
                )

        self.models = loaded_models
        self.feature_cols = list(reference_features)
        self.loaded = True

        print(
            f"BetWise ML models loaded: "
            f"{len(self.models)} models, "
            f"{len(self.feature_cols)} features."
        )

    def unload(self) -> None:
        """Release loaded model references."""

        self.models.clear()
        self.feature_cols.clear()
        self.loaded = False

    def predict(self, features: dict[str, Any]) -> dict[str, Any]:
        """Generate predictions from all five trained models."""

        if not self.loaded:
            raise RuntimeError("BetWise ML models are not loaded.")

        missing = [
            column
            for column in self.feature_cols
            if column not in features
        ]

        if missing:
            raise ValueError(
                f"Missing required model features: {missing}"
            )

        input_data = pd.DataFrame(
            [[features[column] for column in self.feature_cols]],
            columns=self.feature_cols,
        )

        results = {}

        for task, artifact in self.models.items():
            pipeline = artifact["pipeline"]

            if task in ("1x2", "over_25", "btts"):
                probabilities = pipeline.predict_proba(input_data)[0]
                classes = list(artifact["classes"])

                results[task] = {
                    str(label): float(probability)
                    for label, probability in zip(
                        classes,
                        probabilities,
                    )
                }

            else:
                prediction = pipeline.predict(input_data)[0]
                results[task] = float(prediction)

        return {
            "model_version": self.MODEL_VERSION,
            "predictions": results,
        }


_settings = get_settings()

ml_predictor = BetWiseMLPredictor(
    model_dir=_settings.betwise_model_dir
)
