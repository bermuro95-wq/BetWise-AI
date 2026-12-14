#!/usr/bin/env python3
"""
BetWise AI — Baseline model training (Logistic Regression for 1X2).
Uses chronological split only. Never fabricates results.
"""

from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, log_loss, brier_score_loss
from sklearn.pipeline import Pipeline
import joblib

ROOT = Path(__file__).resolve().parents[2]
FEATURES = ROOT / "data" / "training" / "features" / "match_features_v1.csv"
MODEL_DIR = Path(__file__).resolve().parent / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

FEATURE_COLS = [
    "home_points_5", "home_points_10", "home_goals_for_5", "home_goals_against_5",
    "away_points_5", "away_points_10", "away_goals_for_5", "away_goals_against_5",
    "home_home_points_5", "away_away_points_5",
    "h2h_meetings", "h2h_home_wins", "h2h_draws", "h2h_away_wins",
]


def load_data() -> pd.DataFrame:
    df = pd.read_csv(FEATURES)
    df["match_date"] = pd.to_datetime(df["match_date"])
    # Only finished matches with form history
    df = df[df["result_ft"].isin(["H", "D", "A"])].copy()
    df = df[df["home_played_5"] >= 3].copy()
    for c in FEATURE_COLS:
        if c not in df.columns:
            df[c] = 0
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return df.sort_values("match_date")


def evaluate(y_true, y_prob, labels=("H", "D", "A")):
    pred = [labels[i] for i in np.argmax(y_prob, axis=1)]
    acc = accuracy_score(y_true, pred)
    # one-hot for multi-class metrics
    y_oh = np.zeros_like(y_prob)
    label_to_idx = {l: i for i, l in enumerate(labels)}
    for i, yt in enumerate(y_true):
        y_oh[i, label_to_idx[yt]] = 1
    ll = log_loss(y_oh, y_prob)
    # Brier (mean squared error of probabilities)
    brier = np.mean(np.sum((y_prob - y_oh) ** 2, axis=1))
    return {"accuracy": round(acc, 4), "log_loss": round(ll, 4), "brier": round(brier, 4), "n": len(y_true)}


def main():
    print("Loading features...")
    df = load_data()
    print(f"Usable matches: {len(df)}")
    if len(df) < 500:
        print("Insufficient data for reliable training.")
        return

    # Chronological 80/20 split
    split_idx = int(len(df) * 0.8)
    train = df.iloc[:split_idx]
    test = df.iloc[split_idx:]
    print(f"Train: {len(train)} ({train['match_date'].min().date()} → {train['match_date'].max().date()})")
    print(f"Test:  {len(test)} ({test['match_date'].min().date()} → {test['match_date'].max().date()})")

    X_train = train[FEATURE_COLS].values
    y_train = train["result_ft"].values
    X_test = test[FEATURE_COLS].values
    y_test = test["result_ft"].values

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
    ])
    pipe.fit(X_train, y_train)

    proba_test = pipe.predict_proba(X_test)
    # Align columns to H, D, A
    classes = list(pipe.named_steps["clf"].classes_)
    order = [classes.index(c) for c in ["H", "D", "A"]]
    proba_ordered = proba_test[:, order]

    metrics = evaluate(y_test, proba_ordered)
    print("\n=== Test Metrics (chronological hold-out) ===")
    for k, v in metrics.items():
        print(f"  {k}: {v}")

    # Save model + metadata
    version = "logistic-v0.2"
    model_path = MODEL_DIR / f"{version}.joblib"
    joblib.dump({"pipeline": pipe, "feature_cols": FEATURE_COLS, "classes": ["H", "D", "A"]}, model_path)

    meta = {
        "model_version": version,
        "algorithm": "LogisticRegression (multinomial)",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "train_rows": len(train),
        "test_rows": len(test),
        "train_date_range": [str(train["match_date"].min().date()), str(train["match_date"].max().date())],
        "test_date_range": [str(test["match_date"].min().date()), str(test["match_date"].max().date())],
        "metrics": metrics,
        "feature_cols": FEATURE_COLS,
        "notes": "Chronological split. No future information used. Baseline model only.",
    }
    with open(MODEL_DIR / f"{version}.meta.json", "w") as f:
        json.dump(meta, f, indent=2)

    print(f"\nSaved model: {model_path}")
    print(f"Metadata: {MODEL_DIR / (version + '.meta.json')}")


if __name__ == "__main__":
    main()
