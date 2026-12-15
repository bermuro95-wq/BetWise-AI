from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ingestion import DataSource, IngestionRun
from app.models.match import CompetitionTeam, Match
from app.models.reference import Season
from app.models.external_ids import (
    ExternalTeamID,
    ExternalCompetitionID,
    ExternalMatchID,
)
from app.services.api_football import (
    APIFootballClient,
    APIFootballError,
)


API_SOURCE_NAME = "api-football"

ALLOWED_LEAGUES = {
    39: "Premier League",
    40: "Championship",
    78: "Bundesliga",
    140: "La Liga",
    61: "Ligue 1",
    135: "Serie A",
}

STATUS_MAP = {
    "NS": "scheduled",
    "TBD": "scheduled",
    "1H": "live",
    "HT": "live",
    "2H": "live",
    "ET": "live",
    "BT": "live",
    "P": "live",
    "LIVE": "live",
    "INT": "live",
    "FT": "finished",
    "AET": "finished",
    "PEN": "finished",
    "PST": "postponed",
    "SUSP": "postponed",
    "CANC": "cancelled",
    "ABD": "cancelled",
    "AWD": "cancelled",
    "WO": "cancelled",
}


def _parse_datetime(value: str) -> datetime:
    """Parse an API datetime and ensure it is timezone-aware."""
    parsed = datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed


def _optional_int(value: Any) -> int | None:
    """Convert a valid score to an integer; ignore missing or invalid values."""
    if value is None or isinstance(value, bool):
        return None

    try:
        result = int(value)
    except (TypeError, ValueError, OverflowError):
        return None

    if result < 0:
        return None

    return result


def _mapped_status(provider_status: str) -> str | None:
    """Translate API-Football status into BetWise match status."""
    return STATUS_MAP.get(provider_status.upper())


async def _ensure_competition_team(
    session: AsyncSession,
    competition_id,
    team_id,
    season_id,
) -> None:
    """Create a competition-team-season association if missing."""

    association_id = (
        competition_id,
        team_id,
        season_id,
    )

    existing = await session.get(
        CompetitionTeam,
        association_id,
    )

    if existing is None:
        session.add(
            CompetitionTeam(
                competition_id=competition_id,
                team_id=team_id,
                season_id=season_id,
            )
        )


async def ingest_fixtures_for_date(
    session: AsyncSession,
    target_date: date,
    league_id: int,
    season_year: int,
    timezone_name: str = "Africa/Addis_Ababa",
) -> dict[str, Any]:
    """
    Retrieve and ingest fixtures for one approved competition and date.

    Example:
        await ingest_fixtures_for_date(
            session=db,
            target_date=date(2026, 12, 16),
            league_id=39,
            season_year=2026,
        )

    The provider season 2026 maps to the BetWise season 2026/2027.
    """

    if league_id not in ALLOWED_LEAGUES:
        raise ValueError(
            f"League ID {league_id} is not in the approved "
            "BetWise competition list."
        )

    if season_year < 1900:
        raise ValueError("Invalid season year.")

    now = datetime.now(timezone.utc)

    source = await session.scalar(
        select(DataSource).where(
            DataSource.name == API_SOURCE_NAME,
            DataSource.is_active.is_(True),
        )
    )

    if source is None:
        raise ValueError(
            "Active api-football data source was not found."
        )

    run = IngestionRun(
        data_source_id=source.id,
        status="running",
        records_fetched=0,
        records_inserted=0,
        records_updated=0,
        metadata_json={
            "target_date": target_date.isoformat(),
            "league_id": league_id,
            "league_name": ALLOWED_LEAGUES[league_id],
            "provider_season": season_year,
            "timezone": timezone_name,
        },
    )

    session.add(run)
    await session.commit()
    await session.refresh(run)

    inserted = 0
    updated = 0
    skipped = 0
    fetched = 0
    errors: list[str] = []

    try:
        # --------------------------------------------------------
        # 1. Retrieve fixtures from API-Football.
        # --------------------------------------------------------

        client = APIFootballClient()

        fixtures = await client.get_fixtures(
            target_date=target_date,
            timezone=timezone_name,
            league_id=league_id,
            season=season_year,
        )

        fetched = len(fixtures)

        # --------------------------------------------------------
        # 2. Resolve the provider competition mapping.
        # --------------------------------------------------------

        competition_mapping = await session.scalar(
            select(ExternalCompetitionID).where(
                ExternalCompetitionID.data_source_id == source.id,
                ExternalCompetitionID.external_id == str(league_id),
            )
        )

        if competition_mapping is None:
            raise ValueError(
                f"No BetWise competition mapping exists "
                f"for API league {league_id}."
            )

        competition_id = competition_mapping.competition_id

        # --------------------------------------------------------
        # 3. Resolve the correct football season.
        # --------------------------------------------------------

        season_name = (
            f"{season_year}/{season_year + 1}"
        )

        season = await session.scalar(
            select(Season).where(
                Season.competition_id == competition_id,
                Season.name == season_name,
            )
        )

        if season is None:
            raise ValueError(
                f"BetWise season {season_name} was not found "
                f"for {ALLOWED_LEAGUES[league_id]}."
            )

        # --------------------------------------------------------
        # 4. Load existing external team mappings.
        # --------------------------------------------------------

        team_mapping_rows = (
            await session.execute(
                select(
                    ExternalTeamID.external_id,
                    ExternalTeamID.team_id,
                ).where(
                    ExternalTeamID.data_source_id == source.id
                )
            )
        ).all()

        team_ids = {
            external_id: team_id
            for external_id, team_id in team_mapping_rows
        }

        # --------------------------------------------------------
        # 5. Process each provider fixture.
        # --------------------------------------------------------

        for item in fixtures:
            fixture = item.get("fixture") or {}
            league = item.get("league") or {}
            teams = item.get("teams") or {}

            home = teams.get("home") or {}
            away = teams.get("away") or {}

            try:
                # Only accept the requested competition and season.
                if league.get("id") != league_id:
                    skipped += 1
                    continue

                if league.get("season") != season_year:
                    skipped += 1
                    continue

                provider_fixture_id = fixture.get("id")

                kickoff_value = fixture.get("date")

                home_external_id = home.get("id")
                away_external_id = away.get("id")

                if (
                    provider_fixture_id is None
                    or kickoff_value is None
                    or home_external_id is None
                    or away_external_id is None
                ):
                    skipped += 1
                    errors.append(
                        "Fixture missing ID, date, or team ID."
                    )
                    continue

                provider_fixture_id = str(
                    provider_fixture_id
                )

                home_external_id = str(home_external_id)
                away_external_id = str(away_external_id)

                home_team_id = team_ids.get(home_external_id)
                away_team_id = team_ids.get(away_external_id)

                # Never match teams by name as a fallback.
                if (
                    home_team_id is None
                    or away_team_id is None
                ):
                    skipped += 1
                    errors.append(
                        f"Fixture {provider_fixture_id}: "
                        "one or both teams are not mapped."
                    )
                    continue

                if home_team_id == away_team_id:
                    skipped += 1
                    errors.append(
                        f"Fixture {provider_fixture_id}: "
                        "home and away teams have the same ID."
                    )
                    continue

                kickoff_at = _parse_datetime(kickoff_value)
                match_date = kickoff_at.date()

                provider_status = (
                    (fixture.get("status") or {}).get("short")
                    or "NS"
                )

                match_status = _mapped_status(provider_status)

                if match_status is None:
                    skipped += 1
                    errors.append(
                        f"Fixture {provider_fixture_id}: "
                        f"unsupported provider status {provider_status}."
                    )
                    continue

                score = item.get("score") or {}

                halftime = score.get("halftime") or {}
                fulltime = score.get("fulltime") or {}

                # ------------------------------------------------
                # Find the match through its external provider ID.
                # ------------------------------------------------

                external_match = await session.scalar(
                    select(ExternalMatchID).where(
                        ExternalMatchID.data_source_id == source.id,
                        ExternalMatchID.external_id
                        == provider_fixture_id,
                    )
                )

                if external_match is None:
                    match = Match(
                        external_id=provider_fixture_id,
                        competition_id=competition_id,
                        season_id=season.id,
                        match_date=match_date,
                        kickoff_at=kickoff_at,
                        status=match_status or "scheduled",
                        home_team_id=home_team_id,
                        away_team_id=away_team_id,
                        data_source=API_SOURCE_NAME,
                    )

                    session.add(match)
                    await session.flush()

                    session.add(
                        ExternalMatchID(
                            data_source_id=source.id,
                            match_id=match.id,
                            external_id=provider_fixture_id,
                        )
                    )

                    inserted += 1

                else:
                    match = await session.get(
                        Match,
                        external_match.match_id,
                    )

                    if match is None:
                        skipped += 1
                        errors.append(
                            f"Fixture {provider_fixture_id}: "
                            "external mapping points to a missing match."
                        )
                        continue

                    if (
                        match.competition_id != competition_id
                        or match.home_team_id != home_team_id
                        or match.away_team_id != away_team_id
                    ):
                        skipped += 1
                        errors.append(
                            f"Fixture {provider_fixture_id}: "
                            "existing match identity conflicts with "
                            "the provider mapping. Manual review required."
                        )
                        continue

                    match.competition_id = competition_id
                    match.season_id = season.id
                    match.match_date = match_date
                    match.kickoff_at = kickoff_at
                    match.home_team_id = home_team_id
                    match.away_team_id = away_team_id
                    match.external_id = provider_fixture_id
                    match.data_source = API_SOURCE_NAME

                    if match_status is not None:
                        match.status = match_status

                    updated += 1

                # ------------------------------------------------
                # Update scores only when the provider supplies them.
                # ------------------------------------------------

                home_ht = _optional_int(halftime.get("home"))
                away_ht = _optional_int(halftime.get("away"))

                home_ft = _optional_int(fulltime.get("home"))
                away_ft = _optional_int(fulltime.get("away"))

                if home_ht is not None:
                    match.home_score_ht = home_ht

                if away_ht is not None:
                    match.away_score_ht = away_ht

                if home_ft is not None:
                    match.home_score_ft = home_ft

                if away_ft is not None:
                    match.away_score_ft = away_ft

                # ------------------------------------------------
                # Optional fixture details.
                # ------------------------------------------------

                venue = (
                    (fixture.get("venue") or {}).get("name")
                )

                referee = fixture.get("referee")

                if venue:
                    match.venue = venue[:150]

                if referee:
                    match.referee = referee[:100]

                match.source_updated_at = now
                match.updated_at = now

                # ------------------------------------------------
                # Maintain team participation for this season.
                # ------------------------------------------------

                await _ensure_competition_team(
                    session,
                    competition_id,
                    home_team_id,
                    season.id,
                )

                await _ensure_competition_team(
                    session,
                    competition_id,
                    away_team_id,
                    season.id,
                )

            except (KeyError, TypeError, ValueError) as exc:
                skipped += 1
                errors.append(
                    f"Fixture processing error: {exc}"
                )
                continue

        # --------------------------------------------------------
        # 6. Record ingestion results.
        # --------------------------------------------------------

        run.records_fetched = fetched
        run.records_inserted = inserted
        run.records_updated = updated
        run.finished_at = datetime.now(timezone.utc)

        run.status = (
            "partial" if skipped > 0 else "success"
        )

        run.metadata_json = {
            "target_date": target_date.isoformat(),
            "league_id": league_id,
            "league_name": ALLOWED_LEAGUES[league_id],
            "provider_season": season_year,
            "betwise_season": season_name,
            "timezone": timezone_name,
            "records_skipped": skipped,
            "errors": errors[:100],
        }

        run.error_message = (
            "; ".join(errors[:10])[:5000]
            if errors
            else None
        )

        await session.commit()

        return {
            "status": run.status,
            "ingestion_run_id": str(run.id),
            "competition": ALLOWED_LEAGUES[league_id],
            "target_date": target_date.isoformat(),
            "season": season_name,
            "records_fetched": fetched,
            "records_inserted": inserted,
            "records_updated": updated,
            "records_skipped": skipped,
            "errors": errors[:10],
        }

    except Exception as exc:
        await session.rollback()

        failed_run = await session.get(
            IngestionRun,
            run.id,
        )

        if failed_run is not None:
            failed_run.status = "failed"
            failed_run.finished_at = datetime.now(
                timezone.utc
            )
            failed_run.records_fetched = fetched
            failed_run.records_inserted = 0
            failed_run.records_updated = 0
            failed_run.error_message = str(exc)[:5000]

            await session.commit()

        return {
            "status": "failed",
            "ingestion_run_id": str(run.id),
            "competition": ALLOWED_LEAGUES[league_id],
            "target_date": target_date.isoformat(),
            "error": str(exc),
        }
