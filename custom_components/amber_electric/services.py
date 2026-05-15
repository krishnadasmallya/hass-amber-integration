"""Services for the Amber Electric integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
import homeassistant.helpers.config_validation as cv

from .const import CHANNEL_TYPE_GENERAL, DOMAIN
from .coordinator import AmberDataUpdateCoordinator

SERVICE_GET_FORECASTS = "get_forecasts"

SERVICE_GET_FORECASTS_SCHEMA = vol.Schema(
    {
        vol.Optional("config_entry_id"): cv.string,
        vol.Optional("channel_type", default=CHANNEL_TYPE_GENERAL): vol.In(
            ["general", "controlledLoad", "feedIn"]
        ),
    }
)


async def async_setup_services(hass: HomeAssistant) -> None:
    """Set up the Amber Electric services."""

    async def handle_get_forecasts(call: ServiceCall) -> ServiceResponse:
        """Handle the get_forecasts service call."""
        channel_type = call.data.get("channel_type", CHANNEL_TYPE_GENERAL)
        config_entry_id = call.data.get("config_entry_id")

        entries = hass.config_entries.async_entries(DOMAIN)
        if config_entry_id:
            entry = next(
                (e for e in entries if e.entry_id == config_entry_id), None
            )
            if entry is None:
                return {"forecasts": []}
            entries = [entry]

        if not entries:
            return {"forecasts": []}

        entry = entries[0]
        coordinator: AmberDataUpdateCoordinator = entry.runtime_data["price_coordinator"]

        if not coordinator.data:
            return {"forecasts": []}

        forecasts = coordinator.data.get("forecasts", {}).get(channel_type, [])

        return {
            "forecasts": [
                {
                    "start_time": f.get("startTime"),
                    "end_time": f.get("endTime"),
                    "per_kwh": f.get("perKwh"),
                    "price_dollars": round(f.get("perKwh", 0) / 100, 4),
                    "spot_per_kwh": f.get("spotPerKwh"),
                    "descriptor": f.get("descriptor"),
                    "spike_status": f.get("spikeStatus"),
                    "renewables": f.get("renewables"),
                }
                for f in forecasts
            ]
        }

    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_FORECASTS,
        handle_get_forecasts,
        schema=SERVICE_GET_FORECASTS_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )


async def async_unload_services(hass: HomeAssistant) -> None:
    """Unload Amber Electric services."""
    if not hass.config_entries.async_entries(DOMAIN):
        hass.services.async_remove(DOMAIN, SERVICE_GET_FORECASTS)
