"""Config flow for Amber Electric integration."""

from __future__ import annotations

from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AmberApiClient, AmberApiError, AmberAuthError
from .const import CONF_API_KEY, CONF_SITE_ID, CONF_SITE_NAME, DOMAIN

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): str,
    }
)


class AmberElectricConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Amber Electric."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._api_key: str = ""
        self._sites: list[dict[str, Any]] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step - API key entry."""
        errors: dict[str, str] = {}

        if user_input is not None:
            api_key = user_input[CONF_API_KEY]
            session = async_get_clientsession(self.hass)
            client = AmberApiClient(api_key, session)

            try:
                sites = await client.get_sites()
            except AmberAuthError:
                errors["base"] = "invalid_auth"
            except AmberApiError:
                errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "unknown"
            else:
                if not sites:
                    errors["base"] = "no_sites"
                else:
                    self._api_key = api_key
                    self._sites = sites

                    if len(sites) == 1:
                        site = sites[0]
                        return self._create_entry(site)

                    return await self.async_step_site()

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )

    async def async_step_site(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle site selection when multiple sites exist."""
        if user_input is not None:
            site_id = user_input[CONF_SITE_ID]
            site = next(s for s in self._sites if s["id"] == site_id)
            return self._create_entry(site)

        site_options = {
            site["id"]: f"{site.get('nmi', 'Unknown')} ({site.get('network', 'Unknown')})"
            for site in self._sites
            if site.get("status") == "active"
        }

        return self.async_show_form(
            step_id="site",
            data_schema=vol.Schema(
                {vol.Required(CONF_SITE_ID): vol.In(site_options)}
            ),
        )

    def _create_entry(self, site: dict[str, Any]) -> ConfigFlowResult:
        """Create the config entry."""
        site_name = site.get("nmi", site["id"])
        return self.async_create_entry(
            title=f"Amber - {site_name}",
            data={
                CONF_API_KEY: self._api_key,
                CONF_SITE_ID: site["id"],
                CONF_SITE_NAME: site_name,
            },
        )
