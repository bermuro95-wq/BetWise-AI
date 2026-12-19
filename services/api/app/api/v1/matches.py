from datetime import date, datetime, timezone
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.db.session import get_db
from app.models.match import Match, MatchStatistic
from app.models.reference import Competition, Country, Season, Team
from app.schemas.match import (
    MatchDetail,
    MatchListItem,
    MatchListResponse,
)

router = APIRouter(prefix="/matches", tags=["matches"])


def build_query():
    home_team = aliased(Team)
    away_team = aliased(Team)

    query = (
        select(
            Match,
            Competition.name.label("competition_name"),
            Competition.code.label("competition_code"),
            Country.name.label("country_name"),
            Season.name.label("season_name"),
            home_team.name.label("home_team_name"),
            away_team.name.label("away_team_name"),
            MatchStatistic.home_shots,
            MatchStatistic.away_shots,
            MatchStatistic.home_shots_on_target,
            MatchStatistic.away_shots_on_target,
            MatchStatistic.home_corners,
            MatchStatistic.away_corners,
            MatchStatistic.home_yellow_cards,
            MatchStatistic.away_yellow_cards,
            MatchStatistic.home_red_cards,
            MatchStatistic.away_red_cards,
        )
        .outerjoin(Competition, Match.competition_id == Competition.id)
        .outerjoin(Country, Competition.country_id == Country.id)
        .outerjoin(Season, Match.season_id == Season.id)
        .join(home_team, Match.home_team_id == home_team.id)
        .join(away_team, Match.away_team_id == away_team.id)
        .outerjoin(MatchStatistic, Match.id == MatchStatistic.match_id)
    )

    return query, home_team, away_team


def build_match_data(row):
    match = row[0]
    result_ft = None

    if match.home_score_ft is not None and match.away_score_ft is not None:
        if match.home_score_ft > match.away_score_ft:
            result_ft = "H"
        elif match.home_score_ft < match.away_score_ft:
            result_ft = "A"
        else:
            result_ft = "D"

    return {
        "match_id": str(match.id),
        "competition_name": row.competition_name or "Unknown",
        "country": row.country_name or "Unknown",
        "match_date": match.match_date,
        "home_team": row.home_team_name or "Unknown",
        "away_team": row.away_team_name or "Unknown",

        "home_score_current": match.home_score_current,
        "away_score_current": match.away_score_current,

        "home_score_ft": match.home_score_ft,
        "away_score_ft": match.away_score_ft,
        "result_ft": result_ft,

        "status": match.status,
        "kickoff_time": (
            match.kickoff_at.isoformat() if match.kickoff_at else None
        ),

        "home_shots": row.home_shots,
        "away_shots": row.away_shots,

        "competition_code": row.competition_code,
        "season": row.season_name,
        "referee": match.referee,

        "home_score_ht": match.home_score_ht,
        "away_score_ht": match.away_score_ht,

        "home_shots_on_target": row.home_shots_on_target,
        "away_shots_on_target": row.away_shots_on_target,

        "home_corners": row.home_corners,
        "away_corners": row.away_corners,

        "home_yellow": row.home_yellow_cards,
        "away_yellow": row.away_yellow_cards,

        "home_red": row.home_red_cards,
        "away_red": row.away_red_cards,
    }


async def paginated_match_response(query, db, page, page_size):
    count_query = select(func.count()).select_from(
        query.order_by(None).subquery()
    )

    total = await db.scalar(count_query)

    result = await db.execute(
        query.offset((page - 1) * page_size).limit(page_size)
    )

    rows = result.all()

    return MatchListResponse(
        total=total or 0,
        page=page,
        page_size=page_size,
        items=[
            MatchListItem(**build_match_data(row))
            for row in rows
        ],
    )


@router.get("", response_model=MatchListResponse)
async def list_matches(
    competition: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    team: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query, home_team, away_team = build_query()

    if competition:
        query = query.where(
            Competition.name.ilike(f"%{competition}%")
        )

    if country:
        query = query.where(
            Country.name.ilike(f"%{country}%")
        )

    if team:
        query = query.where(
            or_(
                home_team.name.ilike(f"%{team}%"),
                away_team.name.ilike(f"%{team}%"),
            )
        )

    if date_from:
        query = query.where(Match.match_date >= date_from)

    if date_to:
        query = query.where(Match.match_date <= date_to)

    query = query.order_by(
        Match.match_date.desc(),
        Match.id,
    )

    return await paginated_match_response(
        query,
        db,
        page,
        page_size,
    )


@router.get("/upcoming", response_model=MatchListResponse)
async def list_upcoming_matches(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    query, _, _ = build_query()

    query = (
        query
        .where(
            Match.status == "scheduled",
            Match.kickoff_at.is_not(None),
            Match.kickoff_at > now,
        )
        .order_by(Match.kickoff_at.asc(), Match.id)
    )

    return await paginated_match_response(
        query,
        db,
        page,
        page_size,
    )


@router.get("/live", response_model=MatchListResponse)
async def list_live_matches(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query, _, _ = build_query()

    query = (
        query
        .where(Match.status == "live")
        .order_by(
            Match.kickoff_at.asc().nullslast(),
            Match.id,
        )
    )

    return await paginated_match_response(
        query,
        db,
        page,
        page_size,
    )


@router.get("/{match_id}", response_model=MatchDetail)
async def get_match(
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

    query, _, _ = build_query()
    query = query.where(Match.id == parsed_id)

    result = await db.execute(query)
    row = result.first()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Match not found",
        )

    return MatchDetail(**build_match_data(row))