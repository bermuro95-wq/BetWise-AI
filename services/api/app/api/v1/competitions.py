
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.reference import Competition, Country
from app.schemas.match import CompetitionOut

router = APIRouter(
    prefix="/competitions",
    tags=["competitions"],
)


@router.get("", response_model=list[CompetitionOut])
async def list_competitions(
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(
            Competition.id.label("competition_id"),
            Competition.code.label("competition_code"),
            Competition.name.label("competition_name"),
            Country.name.label("country"),
        )
        .outerjoin(
            Country,
            Competition.country_id == Country.id,
        )
        .order_by(
            Country.name,
            Competition.name,
        )
    )

    result = await db.execute(query)
    rows = result.mappings().all()

    return [
        CompetitionOut(
            competition_id=str(row["competition_id"]),
            competition_code=row["competition_code"],
            competition_name=row["competition_name"],
            country=row["country"] or "Unknown",
        )
        for row in rows
    ]
