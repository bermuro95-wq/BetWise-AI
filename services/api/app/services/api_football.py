
from __future__ import annotations

from datetime import date
from typing import Any

import httpx

from app.core.config import get_settings


BASE_URL = "https://v3.football.api-sports.io"


class APIFootballError(Exception):
    """Raised when API-Football returns an error."""


class APIFootballClient:
    """Asynchronous client for the API-Football v3 API."""

    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.api_football_key

        if not self.api_key:
            raise APIFootballError(
                "API_FOOTBALL_KEY is not configured."
            )

        self.timeout = 30.0

    async def _get(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        headers = {
            "x-apisports-key": self.api_key,
        }

        url = f"{BASE_URL}/{endpoint.lstrip('/')}"

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:
                response = await client.get(
                    url,
                    headers=headers,
                    params=params,
                )
                response.raise_for_status()
                payload = response.json()

        except httpx.HTTPStatusError as exc:
            raise APIFootballError(
                f"API-Football HTTP error: {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            raise APIFootballError(
                f"API-Football connection error: {exc}"
            ) from exc

        except ValueError as exc:
            raise APIFootballError(
                "API-Football returned invalid JSON."
            ) from exc

        errors = payload.get("errors")

        if errors:
            raise APIFootballError(
                f"API-Football reported errors: {errors}"
            )

        return payload

    async def get_status(self) -> dict[str, Any]:
        """Check provider account and request quota."""
        return await self._get("status")

    async def get_fixtures(
        self,
        target_date: date,
        timezone: str = "Africa/Addis_Ababa",
        league_id: int | None = None,
        season: int | None = None,
    ) -> list[dict[str, Any]]:
        """Retrieve fixtures for one date."""

        params: dict[str, Any] = {
            "date": target_date.isoformat(),
            "timezone": timezone,
        }

        if league_id is not None:
            params["league"] = league_id

        if season is not None:
            params["season"] = season

        payload = await self._get(
            "fixtures",
            params=params,
        )

        fixtures = payload.get("response", [])

        if not isinstance(fixtures, list):
            raise APIFootballError(
                "Unexpected fixtures response format."
            )

        return fixtures
