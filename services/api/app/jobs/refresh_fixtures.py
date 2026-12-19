from __future__ import annotations

import asyncio
import json
from datetime import datetime
from zoneinfo import ZoneInfo

from app.db.session import AsyncSessionLocal
from app.services.fixture_ingestion import refresh_fixtures_for_date


TIMEZONE_NAME = "Africa/Addis_Ababa"


async def main() -> None:
    local_now = datetime.now(ZoneInfo(TIMEZONE_NAME))
    target_date = local_now.date()

    print(
        f"BetWise fixture refresh started: "
        f"{local_now.isoformat()}"
    )

    async with AsyncSessionLocal() as session:
        result = await refresh_fixtures_for_date(
            session=session,
            target_date=target_date,
            season_year=2026,
            timezone_name=TIMEZONE_NAME,
        )

    print(
        json.dumps(
            result,
            indent=2,
            default=str,
        )
    )

    if result.get("status") == "failed":
        raise RuntimeError(
            result.get("error", "Fixture refresh failed.")
        )


if __name__ == "__main__":
    asyncio.run(main())