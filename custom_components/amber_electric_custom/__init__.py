"""The Amber Electric integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AmberApiClient
from .const import CONF_API_KEY, CONF_PREFIX_SITE_ID, CONF_SITE_ID, CONF_SITE_NAME, DOMAIN
from .coordinator import AmberDataUpdateCoordinator, AmberUsageUpdateCoordinator
from .services import async_setup_services, async_unload_services

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR]

type AmberConfigEntry = ConfigEntry[dict]


async def async_setup_entry(hass: HomeAssistant, entry: AmberConfigEntry) -> bool:
    """Set up Amber Electric from a config entry."""
    session = async_get_clientsession(hass)
    client = AmberApiClient(entry.data[CONF_API_KEY], session)

    sites = await client.get_sites()
    site_id = entry.data[CONF_SITE_ID]
    site = next((s for s in sites if s["id"] == site_id), None)

    if site is None:
        return False

    channels = site.get("channels", [])
    site_name = entry.data.get(CONF_SITE_NAME, site.get("nmi", site_id))
    prefix_site_id = entry.options.get(
        CONF_PREFIX_SITE_ID, entry.data.get(CONF_PREFIX_SITE_ID, False)
    )

    price_coordinator = AmberDataUpdateCoordinator(
        hass,
        client,
        site_id=site_id,
        site_name=site_name,
        channels=channels,
    )

    usage_coordinator = AmberUsageUpdateCoordinator(
        hass,
        client,
        site_id=site_id,
        site_name=site_name,
        channels=channels,
    )

    await price_coordinator.async_config_entry_first_refresh()
    await usage_coordinator.async_config_entry_first_refresh()

    entry.runtime_data = {
        "price_coordinator": price_coordinator,
        "usage_coordinator": usage_coordinator,
        "prefix_site_id": prefix_site_id,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await async_setup_services(hass)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: AmberConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await async_unload_services(hass)
    return unload_ok
