"""Data update coordinator for Amber Electric."""

from __future__ import annotations

from datetime import date, timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import AmberApiClient, AmberApiError
from .const import (
    CHANNEL_TYPE_CONTROLLED_LOAD,
    CHANNEL_TYPE_FEED_IN,
    CHANNEL_TYPE_GENERAL,
    DOMAIN,
    UPDATE_INTERVAL,
    USAGE_UPDATE_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)


class AmberDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to fetch price data from Amber Electric API."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: AmberApiClient,
        site_id: str,
        site_name: str,
        channels: list[dict[str, Any]],
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{site_name}",
            update_interval=timedelta(seconds=UPDATE_INTERVAL),
        )
        self.client = client
        self.site_id = site_id
        self.site_name = site_name
        self.channels = channels
        self.channel_types: list[str] = [ch["type"] for ch in channels]
        self.has_general = CHANNEL_TYPE_GENERAL in self.channel_types
        self.has_controlled_load = CHANNEL_TYPE_CONTROLLED_LOAD in self.channel_types
        self.has_feed_in = CHANNEL_TYPE_FEED_IN in self.channel_types

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from the API."""
        try:
            intervals = await self.client.get_current_prices(
                self.site_id, next_intervals=48, previous_intervals=48
            )
        except AmberApiError as err:
            raise UpdateFailed(f"Error fetching Amber data: {err}") from err

        current: dict[str, dict[str, Any]] = {}
        forecasts: dict[str, list[dict[str, Any]]] = {
            CHANNEL_TYPE_GENERAL: [],
            CHANNEL_TYPE_CONTROLLED_LOAD: [],
            CHANNEL_TYPE_FEED_IN: [],
        }
        actuals: dict[str, list[dict[str, Any]]] = {
            CHANNEL_TYPE_GENERAL: [],
            CHANNEL_TYPE_CONTROLLED_LOAD: [],
            CHANNEL_TYPE_FEED_IN: [],
        }

        for interval in intervals:
            channel_type = interval.get("channelType", CHANNEL_TYPE_GENERAL)
            interval_type = interval.get("type", "")

            if interval_type == "CurrentInterval":
                current[channel_type] = interval
            elif interval_type == "ForecastInterval":
                forecasts[channel_type].append(interval)
            elif interval_type == "ActualInterval":
                actuals[channel_type].append(interval)

        for channel_type in forecasts:
            forecasts[channel_type].sort(key=lambda x: x.get("startTime", ""))
        for channel_type in actuals:
            actuals[channel_type].sort(key=lambda x: x.get("startTime", ""))

        return {
            "current": current,
            "forecasts": forecasts,
            "actuals": actuals,
        }


class AmberUsageUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to fetch usage data from Amber Electric API."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: AmberApiClient,
        site_id: str,
        site_name: str,
        channels: list[dict[str, Any]],
    ) -> None:
        """Initialize the usage coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{site_name}_usage",
            update_interval=timedelta(seconds=USAGE_UPDATE_INTERVAL),
        )
        self.client = client
        self.site_id = site_id
        self.site_name = site_name
        self.channels = channels
        self.channel_types: list[str] = [ch["type"] for ch in channels]

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch usage data from the API.

        Usage data typically has a 1-2 day delay from the network distributor.
        We try today first, then fall back to yesterday if today has no data.
        """
        today = date.today()
        yesterday = today - timedelta(days=1)

        usage_data = []
        query_date = today

        try:
            usage_data = await self.client.get_usage(
                self.site_id,
                start_date=today,
                end_date=today,
            )
        except AmberApiError:
            pass

        if not usage_data:
            query_date = yesterday
            try:
                usage_data = await self.client.get_usage(
                    self.site_id,
                    start_date=yesterday,
                    end_date=yesterday,
                )
            except AmberApiError as err:
                raise UpdateFailed(f"Error fetching Amber usage: {err}") from err

        daily_kwh: dict[str, float] = {
            CHANNEL_TYPE_GENERAL: 0.0,
            CHANNEL_TYPE_CONTROLLED_LOAD: 0.0,
            CHANNEL_TYPE_FEED_IN: 0.0,
        }
        daily_cost: dict[str, float] = {
            CHANNEL_TYPE_GENERAL: 0.0,
            CHANNEL_TYPE_CONTROLLED_LOAD: 0.0,
            CHANNEL_TYPE_FEED_IN: 0.0,
        }
        intervals: dict[str, list[dict[str, Any]]] = {
            CHANNEL_TYPE_GENERAL: [],
            CHANNEL_TYPE_CONTROLLED_LOAD: [],
            CHANNEL_TYPE_FEED_IN: [],
        }

        for entry in usage_data:
            channel_type = entry.get("channelType", CHANNEL_TYPE_GENERAL)
            kwh = entry.get("kwh", 0)
            cost = entry.get("cost", 0)

            daily_kwh[channel_type] += kwh
            daily_cost[channel_type] += cost
            intervals[channel_type].append(entry)

        return {
            "daily_kwh": daily_kwh,
            "daily_cost": daily_cost,
            "intervals": intervals,
            "date": query_date.isoformat(),
        }
