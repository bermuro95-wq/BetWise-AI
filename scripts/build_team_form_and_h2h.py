#!/usr/bin/env python3
"""
BetWise AI — Build team form (last 5 / last 10) and head-to-head features.
Uses only information available before each match (chronological, no leakage).
"""

from __future__ import annotations

from pathlib import Path
from datetime import datetime
from collections import defaultdict
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MATCHES_PATH = ROOT / "data" / "processed" / "matches" / "matches.csv"
OUT_FORM = ROOT / "data" / "processed" / "statistics" / "team_form.csv"
OUT_H2H = ROOT / "data" / "processed" / "statistics" / "head_to_head.csv"
OUT_FEATURES = ROOT / "data" / "training" / "features" / "match_features_v1.csv"


def points(result: str, is_home: bool) -> int:
    if result == "D":
        return 1
    if is_home:
        return 3 if result == "H" else 0
    return 3 if result == "A" else 0


def goal_diff(row, is_home: bool) -> int:
    hg, ag = row["home_score_ft"], row["away_score_ft"]
    if pd.isna(hg) or pd.isna(ag):
        return 0
    return int(hg - ag) if is_home else int(ag - hg)


def build_form_and_features(matches: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    matches = matches.sort_values("match_date").reset_index(drop=True)
    matches["match_date"] = pd.to_datetime(matches["match_date"])

    # Per-team history lists of completed matches (chronological)
    history: dict[str, list[dict]] = defaultdict(list)

    form_rows = []
    feature_rows = []

    for idx, row in matches.iterrows():
        home = row["home_team"]
        away = row["away_team"]
        date = row["match_date"]
        mid = row["match_id"]

        def recent_stats(team: str, n: int) -> dict:
            hist = history[team]
            recent = hist[-n:] if hist else []
            if not recent:
                return {
                    f"played_{n}": 0,
                    f"wins_{n}": 0,
                    f"draws_{n}": 0,
                    f"losses_{n}": 0,
                    f"goals_for_{n}": 0,
                    f"goals_against_{n}": 0,
                    f"points_{n}": 0,
                    f"avg_points_{n}": None,
                    f"gd_{n}": 0,
                }
            wins = sum(1 for m in recent if m["pts"] == 3)
            draws = sum(1 for m in recent if m["pts"] == 1)
            losses = sum(1 for m in recent if m["pts"] == 0)
            gf = sum(m["gf"] for m in recent)
            ga = sum(m["ga"] for m in recent)
            pts = sum(m["pts"] for m in recent)
            return {
                f"played_{n}": len(recent),
                f"wins_{n}": wins,
                f"draws_{n}": draws,
                f"losses_{n}": losses,
                f"goals_for_{n}": gf,
                f"goals_against_{n}": ga,
                f"points_{n}": pts,
                f"avg_points_{n}": round(pts / len(recent), 3),
                f"gd_{n}": gf - ga,
            }

        h5 = recent_stats(home, 5)
        h10 = recent_stats(home, 10)
        a5 = recent_stats(away, 5)
        a10 = recent_stats(away, 10)

        # Home / Away specific form (last 5 home matches for home team, etc.)
        def venue_form(team: str, venue: str, n: int = 5) -> dict:
            hist = [m for m in history[team] if m["venue"] == venue][-n:]
            if not hist:
                return {f"{venue}_played_{n}": 0, f"{venue}_points_{n}": 0, f"{venue}_avg_pts_{n}": None}
            pts = sum(m["pts"] for m in hist)
            return {
                f"{venue}_played_{n}": len(hist),
                f"{venue}_points_{n}": pts,
                f"{venue}_avg_pts_{n}": round(pts / len(hist), 3),
            }

        home_home = venue_form(home, "H", 5)
        away_away = venue_form(away, "A", 5)

        # Head-to-head (previous meetings of these two teams, any venue)
        h2h_key = tuple(sorted([home, away]))
        # We compute H2H on the fly from history of both (slower but correct)
        prev_meetings = []
        for m in history[home]:
            if m["opponent"] == away:
                prev_meetings.append(m)
        # already chronological because history is append-only in order

        h2h_n = len(prev_meetings)
        h2h_home_wins = sum(1 for m in prev_meetings if m["pts"] == 3)
        h2h_draws = sum(1 for m in prev_meetings if m["pts"] == 1)
        h2h_away_wins = h2h_n - h2h_home_wins - h2h_draws  # from home team's perspective

        form_row = {
            "match_id": mid,
            "match_date": date.date().isoformat(),
            "home_team": home,
            "away_team": away,
            **{f"home_{k}": v for k, v in h5.items()},
            **{f"home_{k}": v for k, v in h10.items()},
            **{f"away_{k}": v for k, v in a5.items()},
            **{f"away_{k}": v for k, v in a10.items()},
            **{f"home_{k}": v for k, v in home_home.items()},
            **{f"away_{k}": v for k, v in away_away.items()},
            "h2h_meetings": h2h_n,
            "h2h_home_wins": h2h_home_wins,
            "h2h_draws": h2h_draws,
            "h2h_away_wins": h2h_away_wins,
        }
        form_rows.append(form_row)

        # Target (only for finished matches)
        result = row["result_ft"]
        feature_rows.append({
            **form_row,
            "competition": row["competition_name"],
            "country": row["country"],
            "home_score_ft": row["home_score_ft"],
            "away_score_ft": row["away_score_ft"],
            "result_ft": result,
            "target_home_win": 1 if result == "H" else 0,
            "target_draw": 1 if result == "D" else 0,
            "target_away_win": 1 if result == "A" else 0,
            "target_over_25": 1 if (pd.notna(row["home_score_ft"]) and pd.notna(row["away_score_ft"]) and (row["home_score_ft"] + row["away_score_ft"]) > 2.5) else 0,
            "target_btts": 1 if (pd.notna(row["home_score_ft"]) and pd.notna(row["away_score_ft"]) and row["home_score_ft"] > 0 and row["away_score_ft"] > 0) else 0,
        })

        # AFTER features are recorded, append this match to histories (no leakage)
        if pd.notna(row["home_score_ft"]) and pd.notna(row["away_score_ft"]):
            history[home].append({
                "date": date,
                "opponent": away,
                "venue": "H",
                "gf": int(row["home_score_ft"]),
                "ga": int(row["away_score_ft"]),
                "pts": points(result, True),
            })
            history[away].append({
                "date": date,
                "opponent": home,
                "venue": "A",
                "gf": int(row["away_score_ft"]),
                "ga": int(row["home_score_ft"]),
                "pts": points(result, False),
            })

    form_df = pd.DataFrame(form_rows)
    features_df = pd.DataFrame(feature_rows)
    return form_df, features_df


def main():
    print("Loading matches...")
    matches = pd.read_csv(MATCHES_PATH)
    print(f"Matches: {len(matches)}")

    print("Building form + H2H (chronological, no leakage)...")
    form_df, features_df = build_form_and_features(matches)

    OUT_FORM.parent.mkdir(parents=True, exist_ok=True)
    OUT_FEATURES.parent.mkdir(parents=True, exist_ok=True)

    form_df.to_csv(OUT_FORM, index=False)
    features_df.to_csv(OUT_FEATURES, index=False)

    # Also write a compact H2H summary (latest known for each pair)
    print(f"Wrote form features: {OUT_FORM} ({len(form_df)} rows)")
    print(f"Wrote ML feature matrix: {OUT_FEATURES} ({len(features_df)} rows)")

    # Quick sanity
    print("\nSample of form columns:")
    print(form_df[["match_date", "home_team", "away_team", "home_points_5", "away_points_5", "h2h_meetings"]].tail(5).to_string())
    print(f"\nMatches with at least 5 prior games for home team: {(form_df['home_played_5'] >= 5).sum()}")


if __name__ == "__main__":
    main()
