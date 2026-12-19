
from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import select, and_, or_
from sqlalchemy.orm import aliased

from app.db.session import AsyncSessionLocal
from app.models.match import Match
from app.models.reference import Team, Competition, Country
from app.models.prediction import ModelVersion, Prediction
from app.services.ml_predictor import ml_predictor


LOCAL_TIMEZONE = ZoneInfo("Africa/Addis_Ababa")

MODEL_NAME = "BetWise AI"
MODEL_VERSION = "betwise-ml-v1"

MODEL_DESCRIPTION = (
    "BetWise AI football prediction model using five trained machine "
    "learning pipelines: 1X2, over 2.5 goals, BTTS, home goals, "
    "and away goals. Trained using chronological historical data."
)

MODEL_METRICS = {
    "evaluation_type": "chronological_unseen_test",
    "test_period": {
        "start": "2025-01-01",
        "end": "2026-05-24",
    },
    "test_rows": 3238,
    "feature_count": 48,
    "classification": {
        "1x2": {
            "algorithm": "logistic_regression",
            "accuracy": 0.4913526868437307,
            "log_loss": 1.021964397071425,
            "brier": 0.6120661651901729,
            "macro_f1": 0.37555066665000725,
            "draw_recall": 0.02078239608801956,
        },
        "over_25": {
            "algorithm": "logistic_regression",
            "accuracy": 0.5475602223594812,
            "brier": 0.2462765853922009,
        },
        "btts": {
            "algorithm": "logistic_regression",
            "accuracy": 0.5265596046942557,
            "brier": 0.2494504044817603,
        },
    },
    "regression": {
        "home_goals": {
            "algorithm": "random_forest",
            "mae": 0.9735975352454181,
            "rmse": 1.2041538309550652,
        },
        "away_goals": {
            "algorithm": "random_forest",
            "mae": 0.87162972309312,
            "rmse": 1.0917689754245752,
        },
    },
    "limitations": [
        "Historical test results do not guarantee future performance.",
        "The test period ends on 2026-05-24.",
        "Draw recall was low in the historical test.",
        "No betting profitability is measured.",
    ],
}


def stats(history, n):
    recent = history[-n:]
    played = len(recent)

    wins = sum(m["pts"] == 3 for m in recent)
    draws = sum(m["pts"] == 1 for m in recent)
    losses = sum(m["pts"] == 0 for m in recent)

    gf = sum(m["gf"] for m in recent)
    ga = sum(m["ga"] for m in recent)
    pts = sum(m["pts"] for m in recent)

    return {
        f"played_{n}": played,
        f"wins_{n}": wins,
        f"draws_{n}": draws,
        f"losses_{n}": losses,
        f"goals_for_{n}": gf,
        f"goals_against_{n}": ga,
        f"points_{n}": pts,
        f"avg_points_{n}": round(pts / played, 3) if played else None,
        f"gd_{n}": gf - ga,
    }


def build_features(history, home, away, competition, country):
    home_history = history[home]
    away_history = history[away]

    features = {}

    features.update({
        f"home_{key}": value
        for key, value in stats(home_history, 5).items()
    })

    features.update({
        f"home_{key}": value
        for key, value in stats(home_history, 10).items()
    })

    features.update({
        f"away_{key}": value
        for key, value in stats(away_history, 5).items()
    })

    features.update({
        f"away_{key}": value
        for key, value in stats(away_history, 10).items()
    })

    home_venue = [
        item for item in home_history if item["venue"] == "H"
    ][-5:]

    away_venue = [
        item for item in away_history if item["venue"] == "A"
    ][-5:]

    h2h = [
        item for item in home_history
        if item["opponent"] == away
    ]

    home_points = sum(item["pts"] for item in home_venue)
    away_points = sum(item["pts"] for item in away_venue)

    features.update({
        "home_H_played_5": len(home_venue),
        "home_H_points_5": home_points,
        "home_H_avg_pts_5": (
            round(home_points / len(home_venue), 3)
            if home_venue else None
        ),
        "away_A_played_5": len(away_venue),
        "away_A_points_5": away_points,
        "away_A_avg_pts_5": (
            round(away_points / len(away_venue), 3)
            if away_venue else None
        ),
        "h2h_meetings": len(h2h),
        "h2h_home_wins": sum(item["pts"] == 3 for item in h2h),
        "h2h_draws": sum(item["pts"] == 1 for item in h2h),
        "h2h_away_wins": sum(item["pts"] == 0 for item in h2h),
        "competition": competition,
        "country": country,
    })

    return features


async def get_model_version(session):
    result = await session.execute(
        select(ModelVersion).where(
            ModelVersion.name == MODEL_NAME,
            ModelVersion.version == MODEL_VERSION,
        )
    )

    model_version = result.scalar_one_or_none()

    if model_version is not None:
        print(
            f"Using existing model version: "
            f"{model_version.name} / {model_version.version}"
        )
        return model_version

    model_version = ModelVersion(
        name=MODEL_NAME,
        version=MODEL_VERSION,
        algorithm="logistic_regression+random_forest",
        description=MODEL_DESCRIPTION,
        metrics=MODEL_METRICS,
        is_active=True,
    )

    session.add(model_version)
    await session.flush()

    print(
        f"Created model version: "
        f"{model_version.name} / {model_version.version}"
    )

    return model_version


def safe_probability(probabilities, label):
    value = float(probabilities[label])
    return round(max(0.0, min(1.0, value)), 5)


def build_explanation(features, outcome, over, btts):
    return {
        "source": "trained_machine_learning_models",
        "model_version": MODEL_VERSION,
        "evaluation_type": "chronological_unseen_test",
        "probabilities": {
            "home_win": float(outcome["H"]),
            "draw": float(outcome["D"]),
            "away_win": float(outcome["A"]),
            "over_25": float(over["1"]),
            "under_25": float(over["0"]),
            "btts_yes": float(btts["1"]),
            "btts_no": float(btts["0"]),
        },
        "feature_coverage": {
            "home_last_5": int(features["home_played_5"]),
            "away_last_5": int(features["away_played_5"]),
            "home_venue_last_5": int(features["home_H_played_5"]),
            "away_venue_last_5": int(features["away_A_played_5"]),
            "h2h_meetings": int(features["h2h_meetings"]),
        },
        "limitations": [
            "Experimental model predictions.",
            "Historical performance does not guarantee future results.",
            "The 1X2 model had low draw recall in historical testing.",
            "No betting or gambling functionality.",
        ],
    }


async def generate_one_prediction(
    session,
    target,
    model_version,
):
    match = target[0]

    current_time = datetime.now(timezone.utc)

    if (
        match.kickoff_at is not None
        and match.kickoff_at <= current_time
    ):
        return {
            "action": "SKIPPED",
            "reason": "Fixture kickoff has already passed.",
            "home": target.home_name,
            "away": target.away_name,
        }

    home = target.home_name
    away = target.away_name

    history_conditions = [
        Match.match_date < match.match_date
    ]

    if match.kickoff_at is not None:
        history_conditions.append(
            and_(
                Match.match_date == match.match_date,
                Match.kickoff_at.is_not(None),
                Match.kickoff_at < match.kickoff_at,
            )
        )

    home_alias = aliased(Team)
    away_alias = aliased(Team)

    history_query = (
        select(
            Match,
            home_alias.name.label("home_name"),
            away_alias.name.label("away_name"),
        )
        .join(
            home_alias,
            Match.home_team_id == home_alias.id,
        )
        .join(
            away_alias,
            Match.away_team_id == away_alias.id,
        )
        .where(
            Match.status == "finished",
            Match.home_score_ft.is_not(None),
            Match.away_score_ft.is_not(None),
            or_(*history_conditions),
        )
        .order_by(
            Match.match_date,
            Match.kickoff_at,
        )
    )

    history_rows = (
        await session.execute(history_query)
    ).all()

    history = defaultdict(list)

    for item in history_rows:
        old = item[0]

        old_home = item.home_name
        old_away = item.away_name

        home_goals = int(old.home_score_ft)
        away_goals = int(old.away_score_ft)

        if home_goals > away_goals:
            home_points, away_points = 3, 0
        elif home_goals < away_goals:
            home_points, away_points = 0, 3
        else:
            home_points = away_points = 1

        history[old_home].append({
            "opponent": old_away,
            "venue": "H",
            "gf": home_goals,
            "ga": away_goals,
            "pts": home_points,
        })

        history[old_away].append({
            "opponent": old_home,
            "venue": "A",
            "gf": away_goals,
            "ga": home_goals,
            "pts": away_points,
        })

    features = build_features(
        history=history,
        home=home,
        away=away,
        competition=target.competition_name,
        country=target.country_name,
    )

    result = ml_predictor.predict(features)
    predictions = result["predictions"]

    outcome = predictions["1x2"]
    over = predictions["over_25"]
    btts = predictions["btts"]

    prob_home = safe_probability(outcome, "H")
    prob_draw = safe_probability(outcome, "D")
    prob_away = safe_probability(outcome, "A")

    probability_sum = prob_home + prob_draw + prob_away

    if probability_sum <= 0:
        raise ValueError(
            f"Invalid 1X2 probabilities for {home} vs {away}"
        )

    prob_home = round(prob_home / probability_sum, 5)
    prob_draw = round(prob_draw / probability_sum, 5)
    prob_away = round(1.0 - prob_home - prob_draw, 5)

    expected_home_goals = max(
        0.0, float(predictions["home_goals"])
    )
    expected_away_goals = max(
        0.0, float(predictions["away_goals"])
    )

    explanation = build_explanation(
        features,
        outcome,
        over,
        btts,
    )

    existing_result = await session.execute(
        select(Prediction).where(
            Prediction.match_id == match.id,
            Prediction.model_version_id == model_version.id,
        )
    )

    existing = existing_result.scalar_one_or_none()

    values = {
        "data_as_of": datetime.now(timezone.utc),
        "prob_home": prob_home,
        "prob_draw": prob_draw,
        "prob_away": prob_away,
        "prob_over_25": safe_probability(over, "1"),
        "prob_btts": safe_probability(btts, "1"),
        "expected_home_goals": round(expected_home_goals, 3),
        "expected_away_goals": round(expected_away_goals, 3),
        "explanation": explanation,
    }

    if existing is None:
        session.add(
            Prediction(
                match_id=match.id,
                model_version_id=model_version.id,
                **values,
            )
        )
        action = "SAVED"
    else:
        for key, value in values.items():
            setattr(existing, key, value)

        action = "UPDATED"

    return {
        "action": action,
        "home": home,
        "away": away,
        "competition": target.competition_name,
        "kickoff": match.kickoff_at,
        "prob_home": prob_home,
        "prob_draw": prob_draw,
        "prob_away": prob_away,
        "over": float(over["1"]),
        "under": float(over["0"]),
        "btts_yes": float(btts["1"]),
        "btts_no": float(btts["0"]),
        "expected_home_goals": expected_home_goals,
        "expected_away_goals": expected_away_goals,
        "home_history": features["home_played_5"],
        "away_history": features["away_played_5"],
        "h2h": features["h2h_meetings"],
    }


async def main():
    now_utc = datetime.now(timezone.utc)
    local_today = now_utc.astimezone(LOCAL_TIMEZONE).date()

    saved_count = 0
    updated_count = 0
    skipped_count = 0
    failed_count = 0

    try:
        ml_predictor.load()

        async with AsyncSessionLocal() as session:
            async with session.begin():

                model_version = await get_model_version(session)

                home_alias = aliased(Team)
                away_alias = aliased(Team)

                fixture_query = (
                    select(
                        Match,
                        home_alias.name.label("home_name"),
                        away_alias.name.label("away_name"),
                        Competition.name.label("competition_name"),
                        Country.name.label("country_name"),
                    )
                    .join(
                        home_alias,
                        Match.home_team_id == home_alias.id,
                    )
                    .join(
                        away_alias,
                        Match.away_team_id == away_alias.id,
                    )
                    .outerjoin(
                        Competition,
                        Match.competition_id == Competition.id,
                    )
                    .outerjoin(
                        Country,
                        Competition.country_id == Country.id,
                    )
                    .where(
                        Match.status == "scheduled",
                        Match.home_team_id.is_not(None),
                        Match.away_team_id.is_not(None),
                        or_(
                            Match.match_date > local_today,
                            and_(
                                Match.match_date == local_today,
                                Match.kickoff_at.is_not(None),
                                Match.kickoff_at > now_utc,
                            ),
                        ),
                    )
                    .order_by(Match.kickoff_at)
                )

                targets = (
                    await session.execute(fixture_query)
                ).all()

                print("\n" + "=" * 65)
                print("BETWISE AI - FIXTURE PREDICTION GENERATOR")
                print("=" * 65)
                print(f"Local date: {local_today}")
                print(f"UTC generation time: {now_utc}")
                print(f"Scheduled upcoming fixtures: {len(targets)}")
                print(f"Model: {MODEL_VERSION}")

                if not targets:
                    print("\nNo upcoming scheduled fixtures found.")

                for target in targets:
                    try:
                        # Each fixture receives its own savepoint.
                        # A failure rolls back only this fixture.
                        async with session.begin_nested():
                            result = await generate_one_prediction(
                                session=session,
                                target=target,
                                model_version=model_version,
                            )

                        action = result["action"]

                        if action == "SKIPPED":
                            skipped_count += 1
                            print(
                                f"\nSKIPPED: {result['home']} vs "
                                f"{result['away']}"
                            )
                            print(result["reason"])
                            continue

                        if action == "SAVED":
                            saved_count += 1
                        elif action == "UPDATED":
                            updated_count += 1

                        print("\n" + "-" * 65)
                        print(
                            f"{action}: {result['home']} vs "
                            f"{result['away']}"
                        )
                        print(
                            f"Competition: {result['competition']}"
                        )
                        print(
                            f"Kickoff UTC: {result['kickoff']}"
                        )
                        print(
                            f"1X2: H {result['prob_home']:.1%} | "
                            f"D {result['prob_draw']:.1%} | "
                            f"A {result['prob_away']:.1%}"
                        )
                        print(
                            f"Over 2.5: {result['over']:.1%} | "
                            f"Under 2.5: {result['under']:.1%}"
                        )
                        print(
                            f"BTTS Yes: {result['btts_yes']:.1%} | "
                            f"No: {result['btts_no']:.1%}"
                        )
                        print(
                            f"Expected goals: "
                            f"{result['expected_home_goals']:.2f} - "
                            f"{result['expected_away_goals']:.2f}"
                        )
                        print(
                            f"History: home {result['home_history']}/5, "
                            f"away {result['away_history']}/5, "
                            f"H2H {result['h2h']}"
                        )

                    except Exception as exc:
                        failed_count += 1
                        print("\n" + "!" * 65)
                        print(
                            f"FAILED: {target.home_name} vs "
                            f"{target.away_name}"
                        )
                        print(f"Error: {type(exc).__name__}: {exc}")
                        print(
                            "This fixture was rolled back. "
                            "Continuing with the next fixture."
                        )
                        print("!" * 65)

                print("\n" + "=" * 65)
                print("DATABASE PERSISTENCE SUMMARY")
                print("=" * 65)
                print(f"New predictions saved: {saved_count}")
                print(f"Existing predictions updated: {updated_count}")
                print(f"Fixtures skipped: {skipped_count}")
                print(f"Failed fixtures: {failed_count}")
                print(f"Prediction model: {MODEL_VERSION}")
                print(
                    "\nDisclaimer: Informational analytics only. "
                    "Experimental predictions are not guaranteed."
                )

    finally:
        ml_predictor.unload()


if __name__ == "__main__":
    asyncio.run(main())
