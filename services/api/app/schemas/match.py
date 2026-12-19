from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class MatchBase(BaseModel):
    match_id: str
    competition_name: str
    country: str
    match_date: date
    home_team: str
    away_team: str

    # Live/current score.
    home_score_current: Optional[int] = None
    away_score_current: Optional[int] = None

    # Official final score.
    home_score_ft: Optional[int] = None
    away_score_ft: Optional[int] = None
    result_ft: Optional[str] = None

    status: str = "finished"


class MatchListItem(MatchBase):
    kickoff_time: Optional[str] = None
    home_shots: Optional[int] = None
    away_shots: Optional[int] = None


class MatchDetail(MatchListItem):
    competition_code: Optional[str] = None
    season: Optional[str] = None
    referee: Optional[str] = None

    home_score_ht: Optional[int] = None
    away_score_ht: Optional[int] = None

    home_shots_on_target: Optional[int] = None
    away_shots_on_target: Optional[int] = None

    home_corners: Optional[int] = None
    away_corners: Optional[int] = None

    home_yellow: Optional[int] = None
    away_yellow: Optional[int] = None

    home_red: Optional[int] = None
    away_red: Optional[int] = None

    odds_b365_home: Optional[float] = None
    odds_b365_draw: Optional[float] = None
    odds_b365_away: Optional[float] = None

    home_points_5: Optional[float] = None
    away_points_5: Optional[float] = None
    home_points_10: Optional[float] = None
    away_points_10: Optional[float] = None

    h2h_meetings: Optional[int] = None
    h2h_home_wins: Optional[int] = None
    h2h_draws: Optional[int] = None
    h2h_away_wins: Optional[int] = None


class MatchListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[MatchListItem]


class CompetitionOut(BaseModel):
    competition_id: str
    competition_code: str
    competition_name: str
    country: str


class TeamOut(BaseModel):
    team_id: str
    team_name: str
    country: str
    primary_competition: str


class HealthResponse(BaseModel):
    status: str = "ok"
    app: str
    env: str
    matches_loaded: int
    teams_loaded: int
    competitions_loaded: int
    data_date_range: Optional[str] = None
    timestamp: datetime