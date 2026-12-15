import json
import warnings
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    confusion_matrix,
    precision_recall_fscore_support,
    log_loss,
    mean_absolute_error,
    mean_squared_error,
)

warnings.filterwarnings("ignore", category=UserWarning)

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data/training/features/match_features_v1.csv"
MODEL_DIR = Path(__file__).resolve().parent / "models"
OUTPUT_DIR = Path(__file__).resolve().parent / "evaluation"

VERSION = "betwise-ml-v1"
METADATA_PATH = MODEL_DIR / f"{VERSION}_metadata.json"

TEST_START = "2025-01-01"
TEST_END = "2026-05-24"

TARGETS = {
    "1x2": "result_ft",
    "over_25": "target_over_25",
    "btts": "target_btts",
    "home_goals": "home_score_ft",
    "away_goals": "away_score_ft",
}


@lru_cache(maxsize=1)
def load_selected_algorithms():
    """
    Load the actual selected algorithms from training metadata.
    This avoids incorrectly reporting task names as algorithms.
    """
    if not METADATA_PATH.exists():
        raise FileNotFoundError(
            f"Model metadata not found: {METADATA_PATH}"
        )

    with open(METADATA_PATH, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    if metadata.get("model_version") != VERSION:
        raise ValueError(
            f"Metadata model version mismatch. "
            f"Expected {VERSION}, found {metadata.get('model_version')}"
        )

    results = metadata.get("results", {})
    algorithms = {}

    for task in TARGETS:
        task_metadata = results.get(task)

        if not isinstance(task_metadata, dict):
            raise ValueError(
                f"Missing training metadata for task: {task}"
            )

        algorithm = task_metadata.get("selected_model")

        if not algorithm:
            raise ValueError(
                f"Selected algorithm not found for task: {task}"
            )

        algorithms[task] = algorithm

    return algorithms


def get_algorithm(task):
    algorithms = load_selected_algorithms()

    if task not in algorithms:
        raise ValueError(
            f"No selected algorithm registered for task: {task}"
        )

    return algorithms[task]


def json_safe(value):
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}

    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]

    if isinstance(value, (np.integer,)):
        return int(value)

    if isinstance(value, (np.floating,)):
        return float(value)

    if isinstance(value, np.ndarray):
        return value.tolist()

    if isinstance(value, (np.bool_,)):
        return bool(value)

    return value


def load_test_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)
    df["match_date"] = pd.to_datetime(df["match_date"])

    df = df[
        (df["match_date"] >= TEST_START)
        & (df["match_date"] <= TEST_END)
    ].copy()

    required = [
        *TARGETS.values(),
        "competition",
        "match_date",
        "match_id",
    ]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing dataset columns: {missing}"
        )

    if df[required].isna().any().any():
        raise ValueError(
            "Missing values found in required test columns."
        )

    df = df.sort_values(
        ["match_date", "match_id"]
    ).reset_index(drop=True)

    if len(df) != 3238:
        raise ValueError(
            f"Expected 3238 test rows, found {len(df)}. "
            "Check the original chronological split."
        )

    return df


def load_artifact(task):
    path = MODEL_DIR / f"{VERSION}_{task}.joblib"

    if not path.exists():
        raise FileNotFoundError(
            f"Model not found: {path}"
        )

    artifact = joblib.load(path)

    if artifact.get("model_version") != VERSION:
        raise ValueError(
            f"Wrong model version: {path.name}"
        )

    if artifact.get("task") != task:
        raise ValueError(
            f"Wrong model task: {path.name}"
        )

    return artifact


def get_features(df, artifact):
    feature_cols = artifact["feature_cols"]

    missing = [
        col for col in feature_cols
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing model features: {missing}"
        )

    if len(feature_cols) != 48:
        raise ValueError(
            f"Expected 48 features, found {len(feature_cols)}"
        )

    return df[feature_cols]


def classification_report(task, df):
    artifact = load_artifact(task)
    pipeline = artifact["pipeline"]
    X = get_features(df, artifact)

    target_col = TARGETS[task]
    y_true = df[target_col].astype(str).to_numpy()

    classes = [
        str(c) for c in artifact["classes"]
    ]

    pipeline_classes = [
        str(c) for c in pipeline.classes_
    ]

    if classes != pipeline_classes:
        raise ValueError(
            f"Class order mismatch for {task}"
        )

    y_prob = pipeline.predict_proba(X)

    y_pred = np.array(classes)[
        np.argmax(y_prob, axis=1)
    ]

    if not np.isfinite(y_prob).all():
        raise ValueError(
            f"Invalid probabilities for {task}"
        )

    if not np.allclose(
        y_prob.sum(axis=1),
        1.0,
        atol=1e-5,
    ):
        raise ValueError(
            f"Probabilities do not sum to 1 for {task}"
        )

    if not set(y_true).issubset(set(classes)):
        raise ValueError(
            f"Unexpected target labels for {task}"
        )

    matrix = confusion_matrix(
        y_true,
        y_pred,
        labels=classes,
    )

    precision, recall, f1, support = (
        precision_recall_fscore_support(
            y_true,
            y_pred,
            labels=classes,
            zero_division=0,
        )
    )

    macro = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=classes,
        average="macro",
        zero_division=0,
    )

    weighted = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=classes,
        average="weighted",
        zero_division=0,
    )

    # Use the conventional binary Brier score for binary tasks.
    # Keep the multiclass Brier definition for 1X2.
    if task in ("over_25", "btts"):
        if "1" not in classes:
            raise ValueError(
                f"Positive class '1' not found for binary task: {task}"
            )

        brier = brier_score_loss(
            (y_true == "1").astype(int),
            y_prob[:, classes.index("1")],
        )
    else:
        one_hot = np.eye(len(classes))[
            [
                classes.index(label)
                for label in y_true
            ]
        ]

        brier = np.mean(
            np.sum(
                (one_hot - y_prob) ** 2,
                axis=1,
            )
        )

    metrics = {
        "model_version": VERSION,
        "task": task,
        "algorithm": get_algorithm(task),
        "rows": len(df),
        "classes": classes,
        "accuracy": accuracy_score(y_true, y_pred),
        "log_loss": log_loss(
            y_true,
            y_prob,
            labels=classes,
        ),
        "brier": float(brier),
        "macro_precision": macro[0],
        "macro_recall": macro[1],
        "macro_f1": macro[2],
        "weighted_precision": weighted[0],
        "weighted_recall": weighted[1],
        "weighted_f1": weighted[2],
        "confusion_matrix": matrix.tolist(),
        "per_class": {},
    }

    for i, label in enumerate(classes):
        metrics["per_class"][label] = {
            "precision": precision[i],
            "recall": recall[i],
            "f1": f1[i],
            "support": support[i],
        }

    # Reliability bins: binary positive class
    # or one-vs-rest per class.
    calibration_rows = []

    calibration_classes = (
        ["1"] if task in ("over_25", "btts")
        else classes
    )

    for label in calibration_classes:
        class_index = classes.index(label)
        probability = y_prob[:, class_index]
        actual = (y_true == label).astype(int)

        bin_edges = np.linspace(
            0.0,
            1.0,
            11,
        )

        for bin_index in range(10):
            lower = bin_edges[bin_index]
            upper = bin_edges[bin_index + 1]

            if bin_index == 9:
                mask = (
                    (probability >= lower)
                    & (probability <= upper)
                )
            else:
                mask = (
                    (probability >= lower)
                    & (probability < upper)
                )

            count = int(mask.sum())

            if count == 0:
                continue

            calibration_rows.append({
                "task": task,
                "class": label,
                "bin": bin_index,
                "lower_probability": lower,
                "upper_probability": upper,
                "mean_predicted_probability": float(
                    probability[mask].mean()
                ),
                "observed_frequency": float(
                    actual[mask].mean()
                ),
                "samples": count,
            })

    calibration_df = pd.DataFrame(
        calibration_rows
    )

    return (
        metrics,
        y_true,
        y_pred,
        calibration_df,
    )


def regression_report(task, df):
    artifact = load_artifact(task)
    pipeline = artifact["pipeline"]
    X = get_features(df, artifact)

    y_true = (
        df[TARGETS[task]]
        .astype(float)
        .to_numpy()
    )

    y_pred = pipeline.predict(X)

    if not np.isfinite(y_pred).all():
        raise ValueError(
            f"Invalid predictions for {task}"
        )

    residuals = y_true - y_pred

    return {
        "model_version": VERSION,
        "task": task,
        "algorithm": get_algorithm(task),
        "rows": len(df),
        "mae": mean_absolute_error(
            y_true,
            y_pred,
        ),
        "rmse": np.sqrt(
            mean_squared_error(
                y_true,
                y_pred,
            )
        ),
        "mean_actual": float(
            np.mean(y_true)
        ),
        "mean_predicted": float(
            np.mean(y_pred)
        ),
        "mean_error": float(
            np.mean(residuals)
        ),
        "within_1_goal": float(
            np.mean(
                np.abs(residuals) <= 1.0
            )
        ),
        "within_2_goals": float(
            np.mean(
                np.abs(residuals) <= 2.0
            )
        ),
    }, y_true, y_pred


def evaluate_by_competition(df):
    rows = []

    for competition, group in df.groupby(
        "competition"
    ):
        for task in ("1x2", "over_25", "btts"):
            artifact = load_artifact(task)

            X = get_features(
                group,
                artifact,
            )

            y_true = (
                group[TARGETS[task]]
                .astype(str)
                .to_numpy()
            )

            classes = [
                str(c) for c in artifact["classes"]
            ]

            probabilities = (
                artifact["pipeline"]
                .predict_proba(X)
            )

            predictions = np.array(classes)[
                np.argmax(
                    probabilities,
                    axis=1,
                )
            ]

            rows.append({
                "competition": competition,
                "task": task,
                "algorithm": get_algorithm(task),
                "matches": len(group),
                "accuracy": accuracy_score(
                    y_true,
                    predictions,
                ),
                "log_loss": log_loss(
                    y_true,
                    probabilities,
                    labels=classes,
                ),
            })

        for task in ("home_goals", "away_goals"):
            artifact = load_artifact(task)

            X = get_features(
                group,
                artifact,
            )

            y_true = (
                group[TARGETS[task]]
                .astype(float)
                .to_numpy()
            )

            predictions = (
                artifact["pipeline"]
                .predict(X)
            )

            rows.append({
                "competition": competition,
                "task": task,
                "algorithm": get_algorithm(task),
                "matches": len(group),
                "mae": mean_absolute_error(
                    y_true,
                    predictions,
                ),
                "rmse": np.sqrt(
                    mean_squared_error(
                        y_true,
                        predictions,
                    )
                ),
            })

    return pd.DataFrame(rows)


def main():
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Validate and load the real selected algorithms.
    algorithms = load_selected_algorithms()

    print("Selected model algorithms:")

    for task, algorithm in algorithms.items():
        print(f"  {task}: {algorithm}")

    print("\nLoading original test dataset...")

    df = load_test_data()

    print(f"Test matches: {len(df)}")

    print(
        f"Test period: "
        f"{df['match_date'].min().date()} to "
        f"{df['match_date'].max().date()}"
    )

    report = {
        "model_version": VERSION,
        "evaluation_type": "chronological_unseen_test",
        "test_period": {
            "start": TEST_START,
            "end": TEST_END,
        },
        "test_rows": len(df),
        "feature_count": 48,
        "competitions": sorted(
            df["competition"].unique().tolist()
        ),
        "classification": {},
        "regression": {},
        "limitations": [
            "Historical test results do not guarantee future performance.",
            "Test period ends on 2026-05-24.",
            "Calibration bins are descriptive and depend on sample size.",
            "No betting profitability is measured.",
        ],
    }

    calibration_frames = []

    for task in ("1x2", "over_25", "btts"):
        print(f"\nEvaluating {task}...")

        metrics, y_true, y_pred, calibration = (
            classification_report(
                task,
                df,
            )
        )

        report["classification"][task] = metrics

        calibration_frames.append(
            calibration
        )

        pd.DataFrame({
            "actual": y_true,
            "predicted": y_pred,
        }).to_csv(
            OUTPUT_DIR / f"{task}_predictions.csv",
            index=False,
        )

        print(
            f"Algorithm: {metrics['algorithm']} | "
            f"Accuracy: {metrics['accuracy']:.5f} | "
            f"Log loss: {metrics['log_loss']:.5f} | "
            f"Brier: {metrics['brier']:.5f} | "
            f"Macro F1: {metrics['macro_f1']:.5f}"
        )

    for task in ("home_goals", "away_goals"):
        print(f"\nEvaluating {task}...")

        metrics, y_true, y_pred = (
            regression_report(
                task,
                df,
            )
        )

        report["regression"][task] = metrics

        pd.DataFrame({
            "actual": y_true,
            "predicted": y_pred,
            "error": y_true - y_pred,
        }).to_csv(
            OUTPUT_DIR / f"{task}_predictions.csv",
            index=False,
        )

        print(
            f"Algorithm: {metrics['algorithm']} | "
            f"MAE: {metrics['mae']:.5f} | "
            f"RMSE: {metrics['rmse']:.5f}"
        )

    print("\nEvaluating competition performance...")

    competition_df = evaluate_by_competition(df)

    competition_df.to_csv(
        OUTPUT_DIR / "competition_metrics.csv",
        index=False,
    )

    calibration_df = pd.concat(
        calibration_frames,
        ignore_index=True,
    )

    calibration_df.to_csv(
        OUTPUT_DIR / "calibration_metrics.csv",
        index=False,
    )

    report["competition_count"] = int(
        df["competition"].nunique()
    )

    report = json_safe(report)

    report_path = (
        OUTPUT_DIR / "evaluation_report.json"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print("\n" + "=" * 55)
    print("EVALUATION COMPLETE")
    print("=" * 55)

    print(f"Test matches: {len(df)}")
    print(f"Model version: {VERSION}")
    print(f"Report: {report_path}")
    print(f"Output directory: {OUTPUT_DIR}")

    print("\nNo model artifacts were modified.")


if __name__ == "__main__":
    main()
