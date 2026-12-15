
"""
BetWise AI prediction endpoint.

Uses the trained BetWise ML models when available.
Falls back to the existing statistical baseline if ML prediction
is unavailable or the required feature data is incomplete.
"""

from __future__ import annotations

import logging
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
from app.models.reference import Competition, Country, Team
from app.services.ml_predictor import ml_predictor

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/predictions",
    tags=["predictions"],
)

BASELINE_VERSION = "baseline-v0.1"

ML_DESCRIPTION = (
    "Predictions generated using BetWise trained machine-learning models "
    "for match outcomes, goal totals, both teams to score, and expected goals. "
    "Model estimates are experimental and are not guaranteed forecasts."
)

BASELINE_DESCRIPTION = (
    "Experimental statistical baseline using historical last-5 team points. "
    "This is not a trained machine-learning prediction."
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

    return tuple(value / total for value in exponentials)


def baseline_prediction(features: dict):
    """Existing experimental statistical fallback."""

    hp5 = safe_number(features.get("home_points_5"), default=0.0)
    ap5 = safe_number(features.get("away_points_5"), default=0.0)

    home_strength = (hp5 / 15.0) + 0.15
    away_strength = ap5 / 15.0
    draw_strength = 0.28

    prob_home, prob_draw, prob_away = softmax3(
        home_strength,
        draw_strength,
        away_strength,
    )

    expected_home_goals = round(
        0.8 + (hp5 / 15.0) * 1.4,
        2,
    )

    expected_away_goals = round(
        0.7 + (ap5 / 15.0) * 1.3,
        2,
    )

    return {
        "model_version": BASELINE_VERSION,
        "model_description": BASELINE_DESCRIPTION,
        "prob_home": prob_home,
        "prob_draw": prob_draw,
        "prob_away": prob_away,
        "expected_home_goals": expected_home_goals,
        "expected_away_goals": expected_away_goals,
        "prob_over_25": None,
        "prob_under_25": None,
        "prob_btts_yes": None,
        "prob_btts_no": None,
        "prediction_source": "statistical_baseline",
    }


def ml_prediction(features: dict):
    """Generate predictions using the five trained ML models."""

    if not ml_predictor.loaded:
        raise RuntimeError("ML models have not been loaded.")

    result = ml_predictor.predict(features)
    predictions = result["predictions"]

    outcome = predictions["1x2"]
    over_25 = predictions["over_25"]
    btts = predictions["btts"]

    prob_home = safe_number(outcome.get("H"))
    prob_draw = safe_number(outcome.get("D"))
    prob_away = safe_number(outcome.get("A"))

    prob_over = safe_number(over_25.get("1"))
    prob_under = safe_number(over_25.get("0"))

    prob_btts_yes = safe_number(btts.get("1"))
    prob_btts_no = safe_number(btts.get("0"))

    required_probabilities = [
        prob_home,
        prob_draw,
        prob_away,
        prob_over,
        prob_under,
        prob_btts_yes,
        prob_btts_no,
    ]

    if any(value is None for value in required_probabilities):
        raise ValueError("ML model returned incomplete probabilities.")

    home_goals = safe_number(predictions["home_goals"])
    away_goals = safe_number(predictions["away_goals"])

    if home_goals is None or away_goals is None:
        raise ValueError("ML goal models returned invalid predictions.")

    return {
        "model_version": result["model_version"],
        "model_description": ML_DESCRIPTION,
        "prob_home": prob_home,
        "prob_draw": prob_draw,
        "prob_away": prob_away,
        "expected_home_goals": round(max(0.0, home_goals), 2),
        "expected_away_goals": round(max(0.0, away_goals), 2),
        "prob_over_25": prob_over,
        "prob_under_25": prob_under,
        "prob_btts_yes": prob_btts_yes,
        "prob_btts_no": prob_btts_no,
        "prediction_source": "trained_ml",
    }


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
            Competition.name.label("competition_name"),
            Country.name.label("country_name"),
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
        .outerjoin(
            Competition,
            Match.competition_id == Competition.id,
        )
        .outerjoin(
            Country,
            Competition.country_id == Country.id,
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
    features = dict(row.features or {})

    # Preserve the original historical statistics.
    hp5 = safe_number(features.get("home_points_5"), default=0.0)
    ap5 = safe_number(features.get("away_points_5"), default=0.0)

    hp10 = safe_number(features.get("home_points_10"))
    ap10 = safe_number(features.get("away_points_10"))

    # Add categorical features required by the trained models.
    features["competition"] = row.competition_name
    features["country"] = row.country_name

    # Try trained ML first. Use the existing baseline if ML cannot run.
    try:
        prediction = ml_prediction(features)

    except Exception:
        logger.exception(
            "ML prediction failed for match %s. Using statistical fallback.",
            match.id,
        )
        prediction = baseline_prediction(features)

    return PredictionOut(
        match_id=str(match.id),
        home_team=row.home_team_name,
        away_team=row.away_team_name,
        match_date=str(match.match_date),
        model_version=prediction["model_version"],
        model_description=prediction["model_description"],
        predicted_at=datetime.now(timezone.utc),
        data_as_of=str(match.match_date),
        prob_home=round(prediction["prob_home"], 4),
        prob_draw=round(prediction["prob_draw"], 4),
        prob_away=round(prediction["prob_away"], 4),
        expected_home_goals=prediction["expected_home_goals"],
        expected_away_goals=prediction["expected_away_goals"],
        prob_over_25=(
            round(prediction["prob_over_25"], 4)
            if prediction["prob_over_25"] is not None
            else None
        ),
        prob_under_25=(
            round(prediction["prob_under_25"], 4)
            if prediction["prob_under_25"] is not None
            else None
        ),
        prob_btts_yes=(
            round(prediction["prob_btts_yes"], 4)
            if prediction["prob_btts_yes"] is not None
            else None
        ),
        prob_btts_no=(
            round(prediction["prob_btts_no"], 4)
            if prediction["prob_btts_no"] is not None
            else None
        ),
        confidence_note=(
            "Experimental trained ML estimates. Model performance is limited "
            "and predictions are not guaranteed."
            if prediction["prediction_source"] == "trained_ml"
            else
            "Fallback statistical estimates only. Trained ML prediction "
            "was unavailable. Not reliable forecasts."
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
            "prediction_source": prediction["prediction_source"],
        },
    )
