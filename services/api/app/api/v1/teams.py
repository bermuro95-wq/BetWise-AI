from typing import Optional

from fastapi import APIRouter, Query

from app.schemas.match import TeamOut
from app.services.data_loader import get_store

router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[TeamOut])
def list_teams(
    country: Optional[str] = Query(None),
    q: Optional[str] = Query(None, description="Search team name"),
):
    store = get_store()
    return [TeamOut(**t) for t in store.list_teams(country=country, q=q)]
