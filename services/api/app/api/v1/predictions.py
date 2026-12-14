"""
Basic statistical prediction endpoint.
Uses a transparent Poisson-inspired baseline from recent form (no trained model yet).
Clearly labelled as model version baseline-v0.1.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.data_loader import get_store

router = APIRouter(prefix="/predictions", tags=["predictions"])

MODEL_VERSION = "baseline-v0.1"
MODEL_DESCRIPTION = (
    "Simple statistical baseline using last-5 average points and goal rates. "
    "Not a trained ML model. Probabilities are illustrative and will be replaced "
    "by calibrated Poisson / logistic / gradient-boosting models."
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


def _softmax3(h: float, d: float, a: float) -> tuple[float, float, float]:
    arr = np.array([h, d, a], dtype=float)
    arr = arr - arr.max()
    e = np.exp(arr)
    p = e / e.sum()
    return float(p[0]), float(p[1]), float(p[2])


@router.get("/{match_id}", response_model=PredictionOut)
def predict_match(match_id: str):
    store = get_store()
    match = store.get_match(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    # Use form features already attached
    hp5 = match.get("home_points_5") or 0
    ap5 = match.get("away_points_5") or 0
    # crude strength signals
    home_strength = (hp5 / 15.0) + 0.15  # home advantage bump
    away_strength = ap5 / 15.0
    draw_strength = 0.28  # base draw tendency

    ph, pd, pa = _softmax3(home_strength, draw_strength, away_strength)

    # Very rough expected goals from form points (placeholder until real model)
    xg_home = round(0.8 + (hp5 / 15.0) * 1.4, 2)
    xg_away = round(0.7 + (ap5 / 15.0) * 1.3, 2)

    return PredictionOut(
        match_id=match_id,
        home_team=match["home_team"],
        away_team=match["away_team"],
        match_date=str(match["match_date"]),
        model_version=MODEL_VERSION,
        model_description=MODEL_DESCRIPTION,
        predicted_at=datetime.now(timezone.utc),
        data_as_of=str(match["match_date"]),
        prob_home=round(ph, 4),
        prob_draw=round(pd, 4),
        prob_away=round(pa, 4),
        expected_home_goals=xg_home,
        expected_away_goals=xg_away,
        confidence_note="Low confidence — baseline statistical heuristic only. Not for decision making.",
        supporting_stats={
            "home_points_last_5": hp5,
            "away_points_last_5": ap5,
            "h2h_meetings": match.get("h2h_meetings"),
            "h2h_home_wins": match.get("h2h_home_wins"),
            "h2h_draws": match.get("h2h_draws"),
            "h2h_away_wins": match.get("h2h_away_wins"),
        },
    )
