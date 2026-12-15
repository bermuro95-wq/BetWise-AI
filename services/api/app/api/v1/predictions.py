
"""
Experimental statistical prediction endpoint.

Uses historical team-form features stored in PostgreSQL.
This is a heuristic baseline, not a trained or validated ML model.
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.db.session import get_db
from app.models.match import Match, MatchTeamForm
from app.models.reference import Team

router = APIRouter(
    prefix="/predictions",
    tags=["predictions"],
)

MODEL_VERSION = "baseline-v0.1"

MODEL_DESCRIPTION = (
    "Experimental statistical baseline using historical last-5 team points. "
    "This is not a trained or validated machine-learning model. "
    "Probabilities are illustrative and must not be treated as reliable forecasts."
)


class PredictionOut(BaseModel):
    match_id: str
    home_team: str
    away_team: str
    match_date: str
    model_version: str
    model_description: str
    predicted_at: datetime
    data_as_of: str

    prob_home: float = Field(..., ge=0, le=1)
    prob_draw: float = Field(..., ge=0, le=1)
    prob_away: float = Field(..., ge=0, le=1)

    expected_home_goals: Optional[float] = None
    expected_away_goals: Optional[float] = None

    confidence_note: str
    supporting_stats: dict


def safe_number(value, default=None):
    """Convert a feature value to a finite float safely."""
    if value is None:
        return default

    try:
        number = float(value)
    except (TypeError, ValueError):
        return default

    if not math.isfinite(number):
        return default

    return number


def softmax3(
    home: float,
    draw: float,
    away: float,
) -> tuple[float, float, float]:
    """Convert three scores into probabilities."""
    values = [home, draw, away]
    maximum = max(values)

    exponentials = [
        math.exp(value - maximum)
        for value in values
    ]

    total = sum(exponentials)

    return tuple(
        value / total
        for value in exponentials
    )


@router.get("/{match_id}", response_model=PredictionOut)
async def predict_match(
    match_id: str,
    db: AsyncSession = Depends(get_db),
):
    try:
        parsed_id = UUID(match_id)
    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Match not found",
        )

    home_team = aliased(Team)
    away_team = aliased(Team)

    query = (
        select(
            Match,
            home_team.name.label("home_team_name"),
            away_team.name.label("away_team_name"),
            MatchTeamForm.features.label("features"),
        )
        .join(
            home_team,
            Match.home_team_id == home_team.id,
        )
        .join(
            away_team,
            Match.away_team_id == away_team.id,
        )
        .outerjoin(
            MatchTeamForm,
            Match.id == MatchTeamForm.match_id,
        )
        .where(Match.id == parsed_id)
    )

    result = await db.execute(query)
    row = result.first()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Match not found",
        )

    match = row[0]
    features = row.features or {}

    # Safely retrieve the historical form features.
    hp5 = safe_number(
        features.get("home_points_5"),
        default=0.0,
    )

    ap5 = safe_number(
        features.get("away_points_5"),
        default=0.0,
    )

    hp10 = safe_number(
        features.get("home_points_10"),
    )

    ap10 = safe_number(
        features.get("away_points_10"),
    )

    # Simple experimental strength signals.
    home_strength = (hp5 / 15.0) + 0.15
    away_strength = ap5 / 15.0
    draw_strength = 0.28

    prob_home, prob_draw, prob_away = softmax3(
        home_strength,
        draw_strength,
        away_strength,
    )

    # Illustrative goal estimates, not trained model outputs.
    expected_home_goals = round(
        0.8 + (hp5 / 15.0) * 1.4,
        2,
    )

    expected_away_goals = round(
        0.7 + (ap5 / 15.0) * 1.3,
        2,
    )

    return PredictionOut(
        match_id=str(match.id),
        home_team=row.home_team_name,
        away_team=row.away_team_name,
        match_date=str(match.match_date),
        model_version=MODEL_VERSION,
        model_description=MODEL_DESCRIPTION,
        predicted_at=datetime.now(timezone.utc),
        data_as_of=str(match.match_date),
        prob_home=round(prob_home, 4),
        prob_draw=round(prob_draw, 4),
        prob_away=round(prob_away, 4),
        expected_home_goals=expected_home_goals,
        expected_away_goals=expected_away_goals,
        confidence_note=(
            "Low confidence: experimental statistical baseline only. "
            "Not a trained or validated ML model. "
            "For research and demonstration, not betting decisions."
        ),
        supporting_stats={
            "home_points_last_5": hp5,
            "away_points_last_5": ap5,
            "home_points_last_10": hp10,
            "away_points_last_10": ap10,
            "h2h_meetings": safe_number(
                features.get("h2h_meetings")
            ),
            "h2h_home_wins": safe_number(
                features.get("h2h_home_wins")
            ),
            "h2h_draws": safe_number(
                features.get("h2h_draws")
            ),
            "h2h_away_wins": safe_number(
                features.get("h2h_away_wins")
            ),
        },
    )
