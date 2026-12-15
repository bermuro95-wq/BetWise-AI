
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.reference import Country, Team, Competition
from app.models.match import CompetitionTeam
from app.schemas.match import TeamOut

router = APIRouter(
    prefix="/teams",
    tags=["teams"],
)


@router.get("", response_model=list[TeamOut])
async def list_teams(
    country: Optional[str] = Query(None),
    q: Optional[str] = Query(
        None,
        description="Search team name",
    ),
    db: AsyncSession = Depends(get_db),
):
    primary_competition = (
        select(Competition.name)
        .join(
            CompetitionTeam,
            CompetitionTeam.competition_id == Competition.id,
        )
        .where(CompetitionTeam.team_id == Team.id)
        .order_by(Competition.name)
        .limit(1)
        .correlate(Team)
        .scalar_subquery()
    )

    query = (
        select(
            Team.id.label("team_id"),
            Team.name.label("team_name"),
            Country.name.label("country"),
            primary_competition.label("primary_competition"),
        )
        .outerjoin(
            Country,
            Team.country_id == Country.id,
        )
        .order_by(Team.name)
    )

    if country:
        query = query.where(
            Country.name.ilike(f"%{country}%")
        )

    if q:
        query = query.where(
            Team.name.ilike(f"%{q}%")
        )

    result = await db.execute(query)
    rows = result.mappings().all()

    return [
        TeamOut(
            team_id=str(row["team_id"]),
            team_name=row["team_name"],
            country=row["country"] or "Unknown",
            primary_competition=(
                row["primary_competition"] or "Unassigned"
            ),
        )
        for row in rows
    ]
