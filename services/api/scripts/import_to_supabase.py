
import asyncio
import uuid
from pathlib import Path

import pandas as pd
from sqlalchemy.dialects.postgresql import insert

from app.db.session import AsyncSessionLocal
from app.models.reference import Country, Competition, Season, Team
from app.models.match import (
    CompetitionTeam,
    Match,
    MatchStatistic,
    MatchTeamForm,
)
from app.models.odds import MatchOdds


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

MATCHES_FILE = DATA_DIR / "matches" / "matches.csv"
TEAMS_FILE = DATA_DIR / "teams" / "teams.csv"
COMPETITIONS_FILE = DATA_DIR / "competitions" / "competitions.csv"
TEAM_FORM_FILE = DATA_DIR / "statistics" / "team_form.csv"

NAMESPACE = uuid.UUID("7b9b8e50-6d15-4b4e-9e42-123456789abc")

COUNTRY_CODES = {
    "England": "ENG",
    "France": "FRA",
    "Germany": "DEU",
    "Italy": "ITA",
    "Spain": "ESP",
}


def stable_id(value):
    return uuid.uuid5(NAMESPACE, str(value))


def missing(value):
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def clean(value):
    if missing(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if hasattr(value, "item"):
        value = value.item()
    return value


def number(value):
    if missing(value):
        return None
    return float(value)


def integer(value):
    if missing(value):
        return None
    return int(value)


def date_value(value):
    if missing(value):
        return None
    return pd.to_datetime(value).date()


async def insert_rows(session, model, rows, batch_size=500):
    if not rows:
        return

    for start in range(0, len(rows), batch_size):
        batch = rows[start:start + batch_size]

        statement = (
            insert(model)
            .values(batch)
            .on_conflict_do_nothing()
        )

        await session.execute(statement)


# ---------------------------------------------------------
# LOAD DATASETS
# ---------------------------------------------------------

def load_datasets():
    for path in [
        MATCHES_FILE,
        TEAMS_FILE,
        COMPETITIONS_FILE,
        TEAM_FORM_FILE,
    ]:
        if not path.exists():
            raise FileNotFoundError(f"Dataset not found: {path}")

    matches = pd.read_csv(MATCHES_FILE)
    teams = pd.read_csv(TEAMS_FILE)
    competitions = pd.read_csv(COMPETITIONS_FILE)
    forms = pd.read_csv(TEAM_FORM_FILE)

    print("Datasets loaded:")
    print("Matches:", len(matches))
    print("Teams CSV rows:", len(teams))
    print("Competitions:", len(competitions))
    print("Team-form rows:", len(forms))

    if matches["match_id"].duplicated().any():
        raise ValueError("Duplicate match IDs found.")

    if forms["match_id"].duplicated().any():
        raise ValueError("Duplicate team-form match IDs found.")

    if set(matches["match_id"]) != set(forms["match_id"]):
        raise ValueError("Match and team-form IDs do not match.")

    return matches, teams, competitions, forms


# ---------------------------------------------------------
# PREPARE DATABASE RECORDS
# ---------------------------------------------------------

def prepare_records(matches, teams, competitions, forms):

    country_rows = {}
    country_ids = {}

    # Countries
    country_names = set(teams["country"].dropna())
    country_names.update(competitions["country"].dropna())

    for name in sorted(country_names):
        code = COUNTRY_CODES.get(str(name))

        if not code:
            raise ValueError(f"Unknown country: {name}")

        country_id = stable_id(f"country:{code}")
        country_ids[str(name)] = country_id

        country_rows[code] = {
            "id": country_id,
            "code": code,
            "name": str(name),
        }

    # Competitions
    competition_ids = {}
    competition_rows = []

    for row in competitions.to_dict("records"):
        code = str(row["competition_code"])
        competition_id = stable_id(f"competition:{code}")

        competition_ids[code] = competition_id

        competition_rows.append({
            "id": competition_id,
            "external_id": str(row["competition_id"]),
            "code": code,
            "name": str(row["competition_name"]),
            "country_id": country_ids[str(row["country"])],
            "data_source": clean(row.get("source")),
        })

    # Teams: deduplicate the 11 repeated CSV IDs
    unique_teams = teams.drop_duplicates(
        subset=["team_id"],
        keep="first",
    )

    team_ids = {}
    team_rows = []

    for row in unique_teams.to_dict("records"):
        external_id = str(row["team_id"])
        name = str(row["team_name"])

        team_id = stable_id(f"team:{external_id}")
        team_ids[name] = team_id

        team_rows.append({
            "id": team_id,
            "external_id": external_id,
            "name": name,
            "country_id": country_ids[str(row["country"])],
            "data_source": clean(row.get("source")),
        })

    # Seasons
    season_ids = {}
    season_ranges = {}

    for row in matches.to_dict("records"):
        competition_code = str(row["competition_code"])
        season_name = str(row["season"])

        key = (competition_code, season_name)

        season_ids[key] = stable_id(
            f"season:{competition_code}:{season_name}"
        )

        match_date = date_value(row["match_date"])

        if key not in season_ranges:
            season_ranges[key] = [match_date, match_date]
        else:
            season_ranges[key][0] = min(
                season_ranges[key][0], match_date
            )
            season_ranges[key][1] = max(
                season_ranges[key][1], match_date
            )

    season_rows = []

    for key, season_id in season_ids.items():
        competition_code, season_name = key
        start_date, end_date = season_ranges[key]

        season_rows.append({
            "id": season_id,
            "competition_id": competition_ids[competition_code],
            "name": season_name,
            "start_date": start_date,
            "end_date": end_date,
            "is_current": False,
        })

    # Matches, competition participation, statistics and odds
    match_rows = []
    participation_rows = {}
    statistic_rows = []
    odds_rows = []
    match_ids = {}

    for row in matches.to_dict("records"):
        external_id = str(row["match_id"])
        competition_code = str(row["competition_code"])
        season_name = str(row["season"])

        home_name = str(row["home_team"])
        away_name = str(row["away_team"])

        if home_name not in team_ids or away_name not in team_ids:
            raise ValueError(
                f"Unknown team in match {external_id}: "
                f"{home_name} / {away_name}"
            )

        match_id = stable_id(f"match:{external_id}")
        match_ids[external_id] = match_id

        home_team_id = team_ids[home_name]
        away_team_id = team_ids[away_name]

        competition_id = competition_ids[competition_code]
        season_id = season_ids[(competition_code, season_name)]

        home_score = integer(row.get("home_score_ft"))
        away_score = integer(row.get("away_score_ft"))

        status = (
            "finished"
            if home_score is not None and away_score is not None
            else "scheduled"
        )

        match_rows.append({
            "id": match_id,
            "external_id": external_id,
            "competition_id": competition_id,
            "season_id": season_id,
            "match_date": date_value(row["match_date"]),
            "status": status,
            "home_team_id": home_team_id,
            "away_team_id": away_team_id,
            "home_score_ft": home_score,
            "away_score_ft": away_score,
            "home_score_ht": integer(row.get("home_score_ht")),
            "away_score_ht": integer(row.get("away_score_ht")),
            "referee": clean(row.get("referee")),
            "data_source": clean(row.get("source")),
        })

        for team_id in [home_team_id, away_team_id]:
            key = (competition_id, team_id, season_id)

            participation_rows[key] = {
                "competition_id": competition_id,
                "team_id": team_id,
                "season_id": season_id,
            }

        # Match statistics
        stat_mapping = {
            "home_shots": "home_shots",
            "away_shots": "away_shots",
            "home_shots_on_target": "home_shots_on_target",
            "away_shots_on_target": "away_shots_on_target",
            "home_corners": "home_corners",
            "away_corners": "away_corners",
            "home_fouls": "home_fouls",
            "away_fouls": "away_fouls",
            "home_yellow": "home_yellow_cards",
            "away_yellow": "away_yellow_cards",
            "home_red": "home_red_cards",
            "away_red": "away_red_cards",
        }

        statistic = {"match_id": match_id}
        has_statistics = False

        for csv_column, db_column in stat_mapping.items():
            value = integer(row.get(csv_column))
            statistic[db_column] = value

            if value is not None:
                has_statistics = True

        if has_statistics:
            statistic_rows.append(statistic)

        # Historical bookmaker odds
        odds = {
            "match_id": match_id,
            "source": "football-data.co.uk",
            "home_odds": number(row.get("odds_b365_home")),
            "draw_odds": number(row.get("odds_b365_draw")),
            "away_odds": number(row.get("odds_b365_away")),
        }

        if any(
            odds[key] is not None
            for key in ["home_odds", "draw_odds", "away_odds"]
        ):
            odds_rows.append(odds)

    # Team form: preserve every original CSV column in JSONB
    form_rows = []

    for row in forms.to_dict("records"):
        external_id = str(row["match_id"])

        features = {
            key: clean(value)
            for key, value in row.items()
            if key != "match_id"
        }

        form_rows.append({
            "match_id": match_ids[external_id],
            "features": features,
        })

    return {
        "countries": list(country_rows.values()),
        "competitions": competition_rows,
        "teams": team_rows,
        "seasons": season_rows,
        "competition_teams": list(participation_rows.values()),
        "matches": match_rows,
        "match_statistics": statistic_rows,
        "match_team_form": form_rows,
        "match_odds": odds_rows,
    }


# ---------------------------------------------------------
# IMPORT INTO SUPABASE
# ---------------------------------------------------------

async def main():
    matches, teams, competitions, forms = load_datasets()

    records = prepare_records(
        matches,
        teams,
        competitions,
        forms,
    )

    print("\nPrepared records:")
    for table, rows in records.items():
        print(f"{table}: {len(rows)}")

    print("\nStarting Supabase import...")

    async with AsyncSessionLocal() as session:
        async with session.begin():

            await insert_rows(session, Country, records["countries"])
            await insert_rows(session, Competition, records["competitions"])
            await insert_rows(session, Team, records["teams"])
            await insert_rows(session, Season, records["seasons"])

            await insert_rows(
                session,
                CompetitionTeam,
                records["competition_teams"],
            )

            await insert_rows(session, Match, records["matches"])

            await insert_rows(
                session,
                MatchStatistic,
                records["match_statistics"],
            )

            await insert_rows(
                session,
                MatchTeamForm,
                records["match_team_form"],
            )

            await insert_rows(
                session,
                MatchOdds,
                records["match_odds"],
            )

    print("\nImport transaction completed successfully.")
    print("Supabase data import finished.")


if __name__ == "__main__":
    asyncio.run(main())
