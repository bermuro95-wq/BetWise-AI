
from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.db.session import get_db
from app.models.match import Match
from app.models.prediction import ModelVersion, Prediction
from app.models.reference import Team

router = APIRouter(prefix="/predictions", tags=["predictions"])

ML_DESCRIPTION = (
    "BetWise AI betwise-ml-v1 trained machine-learning estimates "
    "for match outcomes, goal totals, both teams to score, and expected goals. "
    "Experimental estimates; not guaranteed forecasts."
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

    prob_over_25: Optional[float] = Field(None, ge=0, le=1)
    prob_under_25: Optional[float] = Field(None, ge=0, le=1)
    prob_btts_yes: Optional[float] = Field(None, ge=0, le=1)
    prob_btts_no: Optional[float] = Field(None, ge=0, le=1)

    confidence_note: str
    supporting_stats: dict


def number(value, default=None):
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


@router.get("/{match_id}", response_model=PredictionOut)
async def predict_match(
    match_id: str,
    db: AsyncSession = Depends(get_db),
):
    try:
        parsed_id = UUID(match_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Match not found")

    home_team = aliased(Team)
    away_team = aliased(Team)

    match_query = (
        select(
            Match,
            home_team.name.label("home_team_name"),
            away_team.name.label("away_team_name"),
        )
        .join(home_team, Match.home_team_id == home_team.id)
        .join(away_team, Match.away_team_id == away_team.id)
        .where(Match.id == parsed_id)
    )

    match_result = await db.execute(match_query)
    match_row = match_result.first()

    if match_row is None:
        raise HTTPException(status_code=404, detail="Match not found")

    match = match_row[0]

    prediction_query = (
        select(Prediction, ModelVersion)
        .join(
            ModelVersion,
            Prediction.model_version_id == ModelVersion.id,
        )
        .where(Prediction.match_id == parsed_id)
        .order_by(
            ModelVersion.is_active.desc(),
            Prediction.predicted_at.desc(),
        )
        .limit(1)
    )

    prediction_result = await db.execute(prediction_query)
    prediction_row = prediction_result.first()

    if prediction_row is None:
        raise HTTPException(
            status_code=404,
            detail="No saved AI prediction is available for this match yet.",
        )

    saved, model = prediction_row
    explanation = saved.explanation or {}
    coverage = explanation.get("feature_coverage", {})

    prob_home = number(saved.prob_home)
    prob_draw = number(saved.prob_draw)
    prob_away = number(saved.prob_away)

    if any(value is None for value in (prob_home, prob_draw, prob_away)):
        raise HTTPException(
            status_code=500,
            detail="Saved prediction has incomplete outcome probabilities.",
        )

    over_25 = number(saved.prob_over_25)
    btts_yes = number(saved.prob_btts)

    description = model.description or ML_DESCRIPTION

    return PredictionOut(
        match_id=str(match.id),
        home_team=match_row.home_team_name,
        away_team=match_row.away_team_name,
        match_date=str(match.match_date),
        model_version=model.version,
        model_description=description,
        predicted_at=saved.predicted_at,
        data_as_of=saved.data_as_of.isoformat(),
        prob_home=round(prob_home, 4),
        prob_draw=round(prob_draw, 4),
        prob_away=round(prob_away, 4),
        expected_home_goals=number(saved.expected_home_goals),
        expected_away_goals=number(saved.expected_away_goals),
        prob_over_25=round(over_25, 4) if over_25 is not None else None,
        prob_under_25=round(1.0 - over_25, 4) if over_25 is not None else None,
        prob_btts_yes=round(btts_yes, 4) if btts_yes is not None else None,
        prob_btts_no=round(1.0 - btts_yes, 4) if btts_yes is not None else None,
        confidence_note=(
            "Saved experimental machine-learning estimates from "
            "BetWise AI. Historical evaluation is limited; "
            "predictions are not guaranteed."
        ),
        supporting_stats={
            "prediction_source": explanation.get(
                "source", "saved_machine_learning_prediction"
            ),
            "evaluation_type": explanation.get("evaluation_type"),
            "home_last_5_matches": coverage.get("home_last_5"),
            "away_last_5_matches": coverage.get("away_last_5"),
            "home_venue_matches": coverage.get("home_venue_last_5"),
            "away_venue_matches": coverage.get("away_venue_last_5"),
            "h2h_meetings": coverage.get("h2h_meetings"),
            "limitations": explanation.get("limitations", []),
        },
    )
