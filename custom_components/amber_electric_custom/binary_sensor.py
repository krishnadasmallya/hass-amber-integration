"""Binary sensor platform for Amber Electric."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTR_CHANNEL_TYPE,
    ATTR_DESCRIPTOR,
    ATTR_PER_KWH,
    ATTR_SPIKE_STATUS,
    CHANNEL_TYPE_CONTROLLED_LOAD,
    CHANNEL_TYPE_FEED_IN,
    CHANNEL_TYPE_FRIENDLY,
    CHANNEL_TYPE_GENERAL,
    DOMAIN,
)
from .coordinator import AmberDataUpdateCoordinator

SPIKE_THRESHOLD_CENTS = 300  # $3.00/kWh = 300 c/kWh


def _build_unique_id(
    coordinator: AmberDataUpdateCoordinator,
    suffix: str,
    prefix_site_id: bool,
) -> str:
    """Build unique_id with or without site_id prefix."""
    if prefix_site_id:
        return f"{coordinator.site_id}_{suffix}"
    return suffix


def _get_device_info(coordinator: AmberDataUpdateCoordinator, prefix_site_id: bool = False) -> dict:
    """Return device info."""
    if prefix_site_id:
        name = f"Amber Electric ({coordinator.site_name})"
    else:
        name = "Amber Electric"
    return {
        "identifiers": {(DOMAIN, coordinator.site_id)},
        "name": name,
        "manufacturer": "Amber Electric",
        "model": "Smart Meter",
    }


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Amber Electric binary sensors."""
    coordinator: AmberDataUpdateCoordinator = entry.runtime_data["price_coordinator"]
    prefix_site_id: bool = entry.runtime_data.get("prefix_site_id", False)

    entities: list[BinarySensorEntity] = []

    for channel_type in coordinator.channel_types:
        entities.append(AmberPriceSpikeSensor(coordinator, channel_type, prefix_site_id))
        entities.append(AmberDemandWindowSensor(coordinator, channel_type, prefix_site_id))
        entities.append(AmberNegativePriceSensor(coordinator, channel_type, prefix_site_id))

    async_add_entities(entities)


class AmberPriceSpikeSensor(
    CoordinatorEntity[AmberDataUpdateCoordinator], BinarySensorEntity
):
    """Binary sensor that indicates a price spike on a channel."""

    _attr_has_entity_name = True
    _attr_device_class = BinarySensorDeviceClass.SAFETY
    _attr_icon = "mdi:flash-alert"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_price_spike", prefix_site_id)
        self._attr_name = f"{friendly} Price Spike"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def is_on(self) -> bool | None:
        if not self.coordinator.data:
            return None
        current = self.coordinator.data.get("current", {}).get(self._channel_type)
        if current is None:
            return None

        spike_status = current.get("spikeStatus", "none")
        if spike_status == "spike":
            return True

        per_kwh = current.get("perKwh", 0)
        return per_kwh >= SPIKE_THRESHOLD_CENTS

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if not self.coordinator.data:
            return {}
        current = self.coordinator.data.get("current", {}).get(self._channel_type)
        if current is None:
            return {}
        return {
            ATTR_SPIKE_STATUS: current.get("spikeStatus"),
            ATTR_DESCRIPTOR: current.get("descriptor"),
            ATTR_PER_KWH: current.get("perKwh"),
            ATTR_CHANNEL_TYPE: self._channel_type,
        }


class AmberDemandWindowSensor(
    CoordinatorEntity[AmberDataUpdateCoordinator], BinarySensorEntity
):
    """Binary sensor that indicates the current interval is in a demand window."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:meter-electric"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_demand_window", prefix_site_id)
        self._attr_name = f"{friendly} Demand Window"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def is_on(self) -> bool | None:
        if not self.coordinator.data:
            return None
        current = self.coordinator.data.get("current", {}).get(self._channel_type)
        if current is None:
            return None
        tariff_info = current.get("tariffInformation")
        if not tariff_info:
            return None
        return tariff_info.get("demandWindow")


class AmberNegativePriceSensor(
    CoordinatorEntity[AmberDataUpdateCoordinator], BinarySensorEntity
):
    """Binary sensor that indicates when the price is negative (you get paid to use power)."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:cash-plus"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_negative_price", prefix_site_id)
        self._attr_name = f"{friendly} Negative Price"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def is_on(self) -> bool | None:
        if not self.coordinator.data:
            return None
        current = self.coordinator.data.get("current", {}).get(self._channel_type)
        if current is None:
            return None
        per_kwh = current.get("perKwh")
        if per_kwh is None:
            return None
        return per_kwh < 0

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if not self.coordinator.data:
            return {}
        current = self.coordinator.data.get("current", {}).get(self._channel_type)
        if current is None:
            return {}
        return {
            ATTR_PER_KWH: current.get("perKwh"),
            "spot_per_kwh": current.get("spotPerKwh"),
        }
