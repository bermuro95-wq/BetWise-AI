from fastapi import APIRouter

from app.schemas.match import CompetitionOut
from app.services.data_loader import get_store

router = APIRouter(prefix="/competitions", tags=["competitions"])


@router.get("", response_model=list[CompetitionOut])
def list_competitions():
    store = get_store()
    return [CompetitionOut(**c) for c in store.list_competitions()]
