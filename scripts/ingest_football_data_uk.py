#!/usr/bin/env python3
"""
BetWise AI — football-data.co.uk ingestion script
Converts raw CSVs into standardized processed datasets.
Does not invent data. Only maps fields that exist.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
from datetime import datetime
from typing import Optional

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "football_data"
PROCESSED_DIR = ROOT / "data" / "processed"
DOC_DIR = ROOT / "data" / "documentation"

# Mapping of division codes to competition names
DIVISION_MAP = {
    "E0": ("England", "Premier League"),
    "E1": ("England", "Championship"),
    "E2": ("England", "League One"),
    "E3": ("England", "League Two"),
    "D1": ("Germany", "Bundesliga"),
    "D2": ("Germany", "2. Bundesliga"),
    "SP1": ("Spain", "La Liga"),
    "SP2": ("Spain", "Segunda División"),
    "I1": ("Italy", "Serie A"),
    "I2": ("Italy", "Serie B"),
    "F1": ("France", "Ligue 1"),
    "F2": ("France", "Ligue 2"),
}


def make_id(*parts: str) -> str:
    raw = "|".join(str(p).strip().lower() for p in parts if p is not None)
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def parse_date(val) -> Optional[str]:
    if pd.isna(val):
        return None
    s = str(val).strip()
    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def load_all_csvs() -> pd.DataFrame:
    frames = []
    for csv_path in RAW_DIR.rglob("*.csv"):
        try:
            df = pd.read_csv(csv_path, encoding="utf-8", on_bad_lines="skip")
        except Exception:
            df = pd.read_csv(csv_path, encoding="latin-1", on_bad_lines="skip")
        df["_source_file"] = str(csv_path.relative_to(RAW_DIR))
        frames.append(df)
    if not frames:
        raise FileNotFoundError(f"No CSVs found under {RAW_DIR}")
    return pd.concat(frames, ignore_index=True, sort=False)


def build_matches(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in df.iterrows():
        div = str(r.get("Div", "")).strip()
        country, competition = DIVISION_MAP.get(div, ("Unknown", div or "Unknown"))
        date = parse_date(r.get("Date"))
        home = str(r.get("HomeTeam", "")).strip()
        away = str(r.get("AwayTeam", "")).strip()
        if not home or not away or not date:
            continue

        match_id = make_id(div, date, home, away)
        season_guess = date[:4]  # simple; later seasons will be refined

        row = {
            "match_id": match_id,
            "source": "football-data.co.uk",
            "source_file": r.get("_source_file"),
            "competition_code": div,
            "competition_name": competition,
            "country": country,
            "season": season_guess,
            "match_date": date,
            "kickoff_time": r.get("Time") if "Time" in r and pd.notna(r.get("Time")) else None,
            "home_team": home,
            "away_team": away,
            "home_score_ft": int(r["FTHG"]) if pd.notna(r.get("FTHG")) else None,
            "away_score_ft": int(r["FTAG"]) if pd.notna(r.get("FTAG")) else None,
            "result_ft": r.get("FTR"),
            "home_score_ht": int(r["HTHG"]) if pd.notna(r.get("HTHG")) else None,
            "away_score_ht": int(r["HTAG"]) if pd.notna(r.get("HTAG")) else None,
            "result_ht": r.get("HTR"),
            "referee": r.get("Referee") if pd.notna(r.get("Referee")) else None,
            "home_shots": int(r["HS"]) if pd.notna(r.get("HS")) else None,
            "away_shots": int(r["AS"]) if pd.notna(r.get("AS")) else None,
            "home_shots_on_target": int(r["HST"]) if pd.notna(r.get("HST")) else None,
            "away_shots_on_target": int(r["AST"]) if pd.notna(r.get("AST")) else None,
            "home_fouls": int(r["HF"]) if pd.notna(r.get("HF")) else None,
            "away_fouls": int(r["AF"]) if pd.notna(r.get("AF")) else None,
            "home_corners": int(r["HC"]) if pd.notna(r.get("HC")) else None,
            "away_corners": int(r["AC"]) if pd.notna(r.get("AC")) else None,
            "home_yellow": int(r["HY"]) if pd.notna(r.get("HY")) else None,
            "away_yellow": int(r["AY"]) if pd.notna(r.get("AY")) else None,
            "home_red": int(r["HR"]) if pd.notna(r.get("HR")) else None,
            "away_red": int(r["AR"]) if pd.notna(r.get("AR")) else None,
            # Odds (Bet365 if present)
            "odds_b365_home": float(r["B365H"]) if pd.notna(r.get("B365H")) else None,
            "odds_b365_draw": float(r["B365D"]) if pd.notna(r.get("B365D")) else None,
            "odds_b365_away": float(r["B365A"]) if pd.notna(r.get("B365A")) else None,
            "ingested_at": datetime.utcnow().isoformat() + "Z",
        }
        rows.append(row)
    return pd.DataFrame(rows)


def build_teams(matches: pd.DataFrame) -> pd.DataFrame:
    teams = set()
    for _, r in matches.iterrows():
        teams.add((r["home_team"], r["country"], r["competition_name"]))
        teams.add((r["away_team"], r["country"], r["competition_name"]))
    rows = []
    for name, country, competition in sorted(teams):
        rows.append({
            "team_id": make_id(country, name),
            "team_name": name,
            "country": country,
            "primary_competition": competition,
            "source": "football-data.co.uk",
        })
    return pd.DataFrame(rows)


def build_competitions(matches: pd.DataFrame) -> pd.DataFrame:
    comps = matches[["competition_code", "competition_name", "country"]].drop_duplicates()
    rows = []
    for _, r in comps.iterrows():
        rows.append({
            "competition_id": make_id(r["country"], r["competition_code"]),
            "competition_code": r["competition_code"],
            "competition_name": r["competition_name"],
            "country": r["country"],
            "source": "football-data.co.uk",
        })
    return pd.DataFrame(rows)


def main():
    print("Loading raw CSVs...")
    raw = load_all_csvs()
    print(f"Raw rows: {len(raw)}")

    print("Building matches...")
    matches = build_matches(raw)
    print(f"Clean matches: {len(matches)}")

    print("Building teams...")
    teams = build_teams(matches)
    print(f"Teams: {len(teams)}")

    print("Building competitions...")
    competitions = build_competitions(matches)
    print(f"Competitions: {len(competitions)}")

    # Write processed files
    out_matches = PROCESSED_DIR / "matches" / "matches.csv"
    out_teams = PROCESSED_DIR / "teams" / "teams.csv"
    out_comps = PROCESSED_DIR / "competitions" / "competitions.csv"

    out_matches.parent.mkdir(parents=True, exist_ok=True)
    out_teams.parent.mkdir(parents=True, exist_ok=True)
    out_comps.parent.mkdir(parents=True, exist_ok=True)

    matches.to_csv(out_matches, index=False)
    teams.to_csv(out_teams, index=False)
    competitions.to_csv(out_comps, index=False)

    print(f"\nWrote:\n  {out_matches}\n  {out_teams}\n  {out_comps}")

    # Quick quality summary
    print("\n=== Quality Snapshot ===")
    print(f"Date range: {matches['match_date'].min()} → {matches['match_date'].max()}")
    print(f"Matches with FT scores: {matches['home_score_ft'].notna().sum()}")
    print(f"Matches with shots data: {matches['home_shots'].notna().sum()}")
    print(f"Matches with Bet365 odds: {matches['odds_b365_home'].notna().sum()}")
    print("\nCompetitions:")
    print(matches.groupby(["country", "competition_name"]).size().to_string())


if __name__ == "__main__":
    main()
