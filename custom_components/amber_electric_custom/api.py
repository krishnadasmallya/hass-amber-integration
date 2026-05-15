"""Amber Electric API client."""

from __future__ import annotations

from datetime import date
from typing import Any

import aiohttp

from .const import API_BASE_URL


class AmberApiError(Exception):
    """Exception for Amber API errors."""


class AmberAuthError(AmberApiError):
    """Exception for authentication errors."""


class AmberApiClient:
    """Client for the Amber Electric API."""

    def __init__(self, api_key: str, session: aiohttp.ClientSession) -> None:
        """Initialize the API client."""
        self._api_key = api_key
        self._session = session
        self._headers = {
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
        }

    async def _request(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Make a request to the Amber API."""
        url = f"{API_BASE_URL}{path}"
        try:
            async with self._session.get(
                url, headers=self._headers, params=params
            ) as response:
                if response.status == 401:
                    raise AmberAuthError("Invalid API key")
                if response.status == 404:
                    raise AmberApiError(f"Resource not found: {path}")
                if response.status != 200:
                    text = await response.text()
                    raise AmberApiError(
                        f"API error {response.status}: {text}"
                    )
                return await response.json()
        except aiohttp.ClientError as err:
            raise AmberApiError(f"Connection error: {err}") from err

    async def get_sites(self) -> list[dict[str, Any]]:
        """Get all sites linked to the account."""
        return await self._request("/sites")

    async def get_current_prices(
        self,
        site_id: str,
        next_intervals: int = 48,
        previous_intervals: int = 0,
        resolution: int | None = None,
    ) -> list[dict[str, Any]]:
        """Get current prices for a site."""
        params: dict[str, Any] = {}
        if next_intervals:
            params["next"] = next_intervals
        if previous_intervals:
            params["previous"] = previous_intervals
        if resolution:
            params["resolution"] = resolution
        return await self._request(f"/sites/{site_id}/prices/current", params)

    async def get_prices(
        self,
        site_id: str,
        start_date: date | None = None,
        end_date: date | None = None,
        resolution: int | None = None,
    ) -> list[dict[str, Any]]:
        """Get historical prices for a site."""
        params: dict[str, Any] = {}
        if start_date:
            params["startDate"] = start_date.isoformat()
        if end_date:
            params["endDate"] = end_date.isoformat()
        if resolution:
            params["resolution"] = resolution
        return await self._request(f"/sites/{site_id}/prices", params)

    async def get_usage(
        self,
        site_id: str,
        start_date: date,
        end_date: date,
    ) -> list[dict[str, Any]]:
        """Get usage data for a site."""
        params = {
            "startDate": start_date.isoformat(),
            "endDate": end_date.isoformat(),
        }
        return await self._request(f"/sites/{site_id}/usage", params)

    async def get_renewables(
        self,
        state: str,
        next_intervals: int = 48,
        previous_intervals: int = 0,
        resolution: int = 30,
    ) -> list[dict[str, Any]]:
        """Get current renewables percentage for a state."""
        params: dict[str, Any] = {"resolution": resolution}
        if next_intervals:
            params["next"] = next_intervals
        if previous_intervals:
            params["previous"] = previous_intervals
        return await self._request(
            f"/state/{state}/renewables/current", params
        )
