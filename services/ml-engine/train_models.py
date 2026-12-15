#!/usr/bin/env python3
"""
BetWise AI - Multi-task ML training pipeline.
Chronological train/validation/test evaluation.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier,
    HistGradientBoostingClassifier,
    RandomForestRegressor,
    HistGradientBoostingRegressor,
)
from sklearn.metrics import (
    accuracy_score,
    log_loss,
    mean_absolute_error,
    mean_squared_error,
)

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data/training/features/match_features_v1.csv"
MODEL_DIR = Path(__file__).resolve().parent / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

VERSION = "betwise-ml-v1"

TARGETS = {
    "1x2": "result_ft",
    "over_25": "target_over_25",
    "btts": "target_btts",
    "home_goals": "home_score_ft",
    "away_goals": "away_score_ft",
}

EXCLUDED = {
    "match_id",
    "match_date",
    "home_team",
    "away_team",
    "home_score_ft",
    "away_score_ft",
    "result_ft",
    "target_home_win",
    "target_draw",
    "target_away_win",
    "target_over_25",
    "target_btts",
}

CATEGORICAL = ["competition", "country"]


def load_data():
    df = pd.read_csv(DATA_PATH)
    df["match_date"] = pd.to_datetime(df["match_date"])

    df = df[
        df["result_ft"].isin(["H", "D", "A"])
        & df["home_score_ft"].notna()
        & df["away_score_ft"].notna()
    ].copy()

    df = df.sort_values(
        ["match_date", "match_id"]
    ).reset_index(drop=True)

    feature_cols = [
        c for c in df.columns
        if c not in EXCLUDED
        and (
            pd.api.types.is_numeric_dtype(df[c])
            or c in CATEGORICAL
        )
    ]

    numeric_cols = [
        c for c in feature_cols
        if c not in CATEGORICAL
    ]

    return df, feature_cols, numeric_cols


def make_preprocessor(numeric_cols):
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False,
        )),
    ])

    return ColumnTransformer([
        ("numeric", numeric_pipeline, numeric_cols),
        ("categorical", categorical_pipeline, CATEGORICAL),
    ])


def classification_models():
    return {
        "logistic_regression": LogisticRegression(
            max_iter=2000,
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=250,
            min_samples_leaf=5,
            random_state=42,
            n_jobs=-1,
        ),
        "hist_gradient_boosting": HistGradientBoostingClassifier(
            max_iter=150,
            learning_rate=0.08,
            max_leaf_nodes=15,
            l2_regularization=1.0,
            random_state=42,
        ),
    }


def regression_models():
    return {
        "random_forest": RandomForestRegressor(
            n_estimators=250,
            min_samples_leaf=5,
            random_state=42,
            n_jobs=-1,
        ),
        "hist_gradient_boosting": HistGradientBoostingRegressor(
            max_iter=150,
            learning_rate=0.08,
            max_leaf_nodes=15,
            l2_regularization=1.0,
            random_state=42,
        ),
    }


def classification_metrics(y_true, probabilities, classes):
    predictions = classes[np.argmax(probabilities, axis=1)]

    accuracy = accuracy_score(y_true, predictions)
    loss = log_loss(
        y_true,
        probabilities,
        labels=list(classes),
    )

    one_hot = np.column_stack([
        (y_true == label).astype(float)
        for label in classes
    ])

    brier = np.mean(
        np.sum((probabilities - one_hot) ** 2, axis=1)
    )

    return {
        "accuracy": round(float(accuracy), 5),
        "log_loss": round(float(loss), 5),
        "brier": round(float(brier), 5),
        "rows": int(len(y_true)),
    }


def regression_metrics(y_true, predictions):
    return {
        "mae": round(float(mean_absolute_error(
            y_true, predictions
        )), 5),
        "rmse": round(float(np.sqrt(mean_squared_error(
            y_true, predictions
        ))), 5),
        "rows": int(len(y_true)),
    }


def main():
    print("=" * 65)
    print("BETWISE AI - ML TRAINING")
    print("=" * 65)

    df, feature_cols, numeric_cols = load_data()

    train = df[df["match_date"].dt.year <= 2023]
    validation = df[df["match_date"].dt.year == 2024]
    test = df[df["match_date"].dt.year >= 2025]

    if min(len(train), len(validation), len(test)) == 0:
        raise ValueError("A chronological data split is empty.")

    print(f"\nTotal usable matches: {len(df)}")
    print(f"Features: {len(feature_cols)}")
    print(f"Training: {len(train)}")
    print(f"Validation: {len(validation)}")
    print(f"Final test: {len(test)}")

    print("\nDate ranges:")
    for name, part in [
        ("Train", train),
        ("Validation", validation),
        ("Test", test),
    ]:
        print(
            f"{name}: {part['match_date'].min().date()} "
            f"to {part['match_date'].max().date()}"
        )

    X_train = train[feature_cols]
    X_val = validation[feature_cols]
    X_test = test[feature_cols]

    final_results = {}

    tasks = {
        "1x2": "result_ft",
        "over_25": "target_over_25",
        "btts": "target_btts",
    }

    for task, target in tasks.items():
        print(f"\n{'=' * 55}")
        print(f"CLASSIFICATION: {task}")
        print("=" * 55)

        y_train = train[target].astype(str)
        y_val = validation[target].astype(str)
        y_test = test[target].astype(str)

        candidates = classification_models()
        best_name = None
        best_pipeline = None
        best_score = float("inf")

        for name, model in candidates.items():
            pipeline = Pipeline([
                ("preprocessor", make_preprocessor(numeric_cols)),
                ("model", model),
            ])

            pipeline.fit(X_train, y_train)

            classes = pipeline.named_steps["model"].classes_
            probabilities = pipeline.predict_proba(X_val)

            metrics = classification_metrics(
                y_val.to_numpy(),
                probabilities,
                classes,
            )

            print(f"\n{name}:")
            print(json.dumps(metrics, indent=2))

            if metrics["log_loss"] < best_score:
                best_score = metrics["log_loss"]
                best_name = name
                best_pipeline = pipeline

        print(f"\nSelected model: {best_name}")

        # Refit selected model on training + validation data.
        combined = pd.concat([train, validation])
        X_combined = combined[feature_cols]
        y_combined = combined[target].astype(str)

        best_pipeline.fit(X_combined, y_combined)

        classes = best_pipeline.named_steps["model"].classes_
        test_probabilities = best_pipeline.predict_proba(X_test)

        test_metrics = classification_metrics(
            y_test.to_numpy(),
            test_probabilities,
            classes,
        )

        print("\nFINAL UNSEEN TEST:")
        print(json.dumps(test_metrics, indent=2))

        model_path = MODEL_DIR / f"{VERSION}_{task}.joblib"

        joblib.dump({
            "pipeline": best_pipeline,
            "feature_cols": feature_cols,
            "classes": classes.tolist(),
            "task": task,
            "model_version": VERSION,
        }, model_path)

        final_results[task] = {
            "selected_model": best_name,
            "validation_log_loss": round(float(best_score), 5),
            "test_metrics": test_metrics,
            "model_path": str(model_path.relative_to(ROOT)),
            "classes": classes.tolist(),
        }

    regression_tasks = {
        "home_goals": "home_score_ft",
        "away_goals": "away_score_ft",
    }

    for task, target in regression_tasks.items():
        print(f"\n{'=' * 55}")
        print(f"REGRESSION: {task}")
        print("=" * 55)

        y_train = train[target].astype(float)
        y_val = validation[target].astype(float)
        y_test = test[target].astype(float)

        best_name = None
        best_pipeline = None
        best_score = float("inf")

        for name, model in regression_models().items():
            pipeline = Pipeline([
                ("preprocessor", make_preprocessor(numeric_cols)),
                ("model", model),
            ])

            pipeline.fit(X_train, y_train)
            predictions = pipeline.predict(X_val)

            metrics = regression_metrics(y_val, predictions)

            print(f"\n{name}:")
            print(json.dumps(metrics, indent=2))

            if metrics["mae"] < best_score:
                best_score = metrics["mae"]
                best_name = name
                best_pipeline = pipeline

        print(f"\nSelected model: {best_name}")

        combined = pd.concat([train, validation])
        best_pipeline.fit(
            combined[feature_cols],
            combined[target].astype(float),
        )

        predictions = best_pipeline.predict(X_test)
        test_metrics = regression_metrics(y_test, predictions)

        print("\nFINAL UNSEEN TEST:")
        print(json.dumps(test_metrics, indent=2))

        model_path = MODEL_DIR / f"{VERSION}_{task}.joblib"

        joblib.dump({
            "pipeline": best_pipeline,
            "feature_cols": feature_cols,
            "task": task,
            "model_version": VERSION,
        }, model_path)

        final_results[task] = {
            "selected_model": best_name,
            "validation_mae": round(float(best_score), 5),
            "test_metrics": test_metrics,
            "model_path": str(model_path.relative_to(ROOT)),
        }

    metadata = {
        "model_version": VERSION,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset_rows": len(df),
        "feature_count": len(feature_cols),
        "feature_cols": feature_cols,
        "split": {
            "train": [
                str(train["match_date"].min().date()),
                str(train["match_date"].max().date()),
            ],
            "validation": [
                str(validation["match_date"].min().date()),
                str(validation["match_date"].max().date()),
            ],
            "test": [
                str(test["match_date"].min().date()),
                str(test["match_date"].max().date()),
            ],
        },
        "results": final_results,
        "notes": (
            "Chronological evaluation. Test period was not used "
            "for model selection. Features exclude match outcomes "
            "and target columns."
        ),
    }

    metadata_path = MODEL_DIR / f"{VERSION}_metadata.json"

    with open(metadata_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=2)

    print("\n" + "=" * 65)
    print("TRAINING COMPLETE")
    print("=" * 65)
    print(f"Models saved in: {MODEL_DIR}")
    print(f"Metadata saved: {metadata_path}")
    print("\nFinal results:")
    print(json.dumps(final_results, indent=2))


if __name__ == "__main__":
    main()
