"""
In-memory data loader for MVP.
Loads processed CSVs once at startup. Replace with PostgreSQL queries later.
"""

from __future__ import annotations

from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Optional

import pandas as pd

from app.core.config import get_settings


class DataStore:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.matches: pd.DataFrame = pd.DataFrame()
        self.teams: pd.DataFrame = pd.DataFrame()
        self.competitions: pd.DataFrame = pd.DataFrame()
        self.form: pd.DataFrame = pd.DataFrame()
        self._loaded = False

    def load(self) -> None:
        s = self.settings
        if s.processed_matches.exists():
            self.matches = pd.read_csv(s.processed_matches)
            self.matches["match_date"] = pd.to_datetime(self.matches["match_date"]).dt.date
        if s.processed_teams.exists():
            self.teams = pd.read_csv(s.processed_teams)
        if s.processed_competitions.exists():
            self.competitions = pd.read_csv(s.processed_competitions)
        if s.team_form.exists():
            self.form = pd.read_csv(s.team_form)
            self.form["match_date"] = pd.to_datetime(self.form["match_date"]).dt.date
        self._loaded = True

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def list_matches(
        self,
        competition: Optional[str] = None,
        country: Optional[str] = None,
        team: Optional[str] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict], int]:
        df = self.matches.copy()
        if competition:
            df = df[df["competition_name"].str.lower() == competition.lower()]
        if country:
            df = df[df["country"].str.lower() == country.lower()]
        if team:
            t = team.lower()
            df = df[
                (df["home_team"].str.lower() == t) | (df["away_team"].str.lower() == t)
            ]
        if date_from:
            df = df[df["match_date"] >= date_from]
        if date_to:
            df = df[df["match_date"] <= date_to]

        total = len(df)
        df = df.sort_values("match_date", ascending=False)
        start = (page - 1) * page_size
        end = start + page_size
        page_df = df.iloc[start:end]

        items = []
        for _, r in page_df.iterrows():
            items.append({
                "match_id": r["match_id"],
                "competition_name": r["competition_name"],
                "country": r["country"],
                "match_date": r["match_date"],
                "kickoff_time": r.get("kickoff_time") if pd.notna(r.get("kickoff_time")) else None,
                "home_team": r["home_team"],
                "away_team": r["away_team"],
                "home_score_ft": int(r["home_score_ft"]) if pd.notna(r["home_score_ft"]) else None,
                "away_score_ft": int(r["away_score_ft"]) if pd.notna(r["away_score_ft"]) else None,
                "result_ft": r["result_ft"] if pd.notna(r["result_ft"]) else None,
                "home_shots": int(r["home_shots"]) if pd.notna(r.get("home_shots")) else None,
                "away_shots": int(r["away_shots"]) if pd.notna(r.get("away_shots")) else None,
                "status": "finished" if pd.notna(r["home_score_ft"]) else "scheduled",
            })
        return items, total

    def get_match(self, match_id: str) -> Optional[dict]:
        df = self.matches[self.matches["match_id"] == match_id]
        if df.empty:
            return None
        r = df.iloc[0]
        out = {
            "match_id": r["match_id"],
            "competition_code": r.get("competition_code"),
            "competition_name": r["competition_name"],
            "country": r["country"],
            "season": str(r.get("season")) if pd.notna(r.get("season")) else None,
            "match_date": r["match_date"],
            "kickoff_time": r.get("kickoff_time") if pd.notna(r.get("kickoff_time")) else None,
            "home_team": r["home_team"],
            "away_team": r["away_team"],
            "home_score_ft": int(r["home_score_ft"]) if pd.notna(r["home_score_ft"]) else None,
            "away_score_ft": int(r["away_score_ft"]) if pd.notna(r["away_score_ft"]) else None,
            "result_ft": r["result_ft"] if pd.notna(r["result_ft"]) else None,
            "home_score_ht": int(r["home_score_ht"]) if pd.notna(r.get("home_score_ht")) else None,
            "away_score_ht": int(r["away_score_ht"]) if pd.notna(r.get("away_score_ht")) else None,
            "referee": r.get("referee") if pd.notna(r.get("referee")) else None,
            "home_shots": int(r["home_shots"]) if pd.notna(r.get("home_shots")) else None,
            "away_shots": int(r["away_shots"]) if pd.notna(r.get("away_shots")) else None,
            "home_shots_on_target": int(r["home_shots_on_target"]) if pd.notna(r.get("home_shots_on_target")) else None,
            "away_shots_on_target": int(r["away_shots_on_target"]) if pd.notna(r.get("away_shots_on_target")) else None,
            "home_corners": int(r["home_corners"]) if pd.notna(r.get("home_corners")) else None,
            "away_corners": int(r["away_corners"]) if pd.notna(r.get("away_corners")) else None,
            "home_yellow": int(r["home_yellow"]) if pd.notna(r.get("home_yellow")) else None,
            "away_yellow": int(r["away_yellow"]) if pd.notna(r.get("away_yellow")) else None,
            "home_red": int(r["home_red"]) if pd.notna(r.get("home_red")) else None,
            "away_red": int(r["away_red"]) if pd.notna(r.get("away_red")) else None,
            "odds_b365_home": float(r["odds_b365_home"]) if pd.notna(r.get("odds_b365_home")) else None,
            "odds_b365_draw": float(r["odds_b365_draw"]) if pd.notna(r.get("odds_b365_draw")) else None,
            "odds_b365_away": float(r["odds_b365_away"]) if pd.notna(r.get("odds_b365_away")) else None,
            "status": "finished" if pd.notna(r["home_score_ft"]) else "scheduled",
        }
        # Attach form if available
        if not self.form.empty:
            fdf = self.form[self.form["match_id"] == match_id]
            if not fdf.empty:
                f = fdf.iloc[0]
                for col in ["home_points_5", "away_points_5", "home_points_10", "away_points_10",
                            "h2h_meetings", "h2h_home_wins", "h2h_draws", "h2h_away_wins"]:
                    val = f.get(col)
                    out[col] = float(val) if pd.notna(val) else None
        return out

    def list_competitions(self) -> list[dict]:
        return self.competitions.to_dict(orient="records")

    def list_teams(self, country: Optional[str] = None, q: Optional[str] = None) -> list[dict]:
        df = self.teams.copy()
        if country:
            df = df[df["country"].str.lower() == country.lower()]
        if q:
            df = df[df["team_name"].str.lower().str.contains(q.lower())]
        return df.to_dict(orient="records")

    def health_stats(self) -> dict:
        date_range = None
        if not self.matches.empty:
            mn = self.matches["match_date"].min()
            mx = self.matches["match_date"].max()
            date_range = f"{mn} → {mx}"
        return {
            "matches_loaded": len(self.matches),
            "teams_loaded": len(self.teams),
            "competitions_loaded": len(self.competitions),
            "data_date_range": date_range,
        }


_store: Optional[DataStore] = None


def get_store() -> DataStore:
    global _store
    if _store is None:
        _store = DataStore()
        _store.load()
    return _store
