"""Sensor platform for Amber Electric."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTR_ADVANCED_PRICE_HIGH,
    ATTR_ADVANCED_PRICE_LOW,
    ATTR_ADVANCED_PRICE_PREDICTED,
    ATTR_CHANNEL_IDENTIFIER,
    ATTR_CHANNEL_TYPE,
    ATTR_DEMAND_WINDOW,
    ATTR_DESCRIPTOR,
    ATTR_DURATION,
    ATTR_END_TIME,
    ATTR_ESTIMATE,
    ATTR_NEM_TIME,
    ATTR_PER_KWH,
    ATTR_QUALITY,
    ATTR_RANGE_MAX,
    ATTR_RANGE_MIN,
    ATTR_RENEWABLES,
    ATTR_SPIKE_STATUS,
    ATTR_SPOT_PER_KWH,
    ATTR_START_TIME,
    ATTR_TARIFF_BLOCK,
    ATTR_TARIFF_PERIOD,
    ATTR_TARIFF_SEASON,
    CHANNEL_TYPE_CONTROLLED_LOAD,
    CHANNEL_TYPE_FEED_IN,
    CHANNEL_TYPE_FRIENDLY,
    CHANNEL_TYPE_GENERAL,
    DOMAIN,
    PRICE_DESCRIPTOR_MAP,
    RENEWABLE_DESCRIPTOR_MAP,
    SPIKE_STATUS_MAP,
    TARIFF_PERIOD_MAP,
)
from .coordinator import AmberDataUpdateCoordinator, AmberUsageUpdateCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Amber Electric sensors."""
    price_coordinator: AmberDataUpdateCoordinator = entry.runtime_data["price_coordinator"]
    usage_coordinator: AmberUsageUpdateCoordinator = entry.runtime_data["usage_coordinator"]
    prefix_site_id: bool = entry.runtime_data.get("prefix_site_id", False)

    entities: list[SensorEntity] = []

    for channel_type in price_coordinator.channel_types:
        # Price sensors (per channel)
        entities.append(AmberPriceSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberSpotPriceSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberDescriptorSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberSpikeStatusSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberForecastSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberRenewablesPerChannelSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberTariffPeriodSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberEstimateSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberRangeMinSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberRangeMaxSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberAdvancedPriceLowSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberAdvancedPricePredictedSensor(price_coordinator, channel_type, prefix_site_id))
        entities.append(AmberAdvancedPriceHighSensor(price_coordinator, channel_type, prefix_site_id))

        # Usage sensors (per channel)
        entities.append(AmberDailyUsageSensor(usage_coordinator, channel_type, prefix_site_id))
        entities.append(AmberDailyCostSensor(usage_coordinator, channel_type, prefix_site_id))

    # Global sensors
    entities.append(AmberRenewablesSensor(price_coordinator, prefix_site_id))
    entities.append(AmberRenewablesDescriptorSensor(price_coordinator, prefix_site_id))

    async_add_entities(entities)


def _get_device_info(
    coordinator: AmberDataUpdateCoordinator | AmberUsageUpdateCoordinator,
    prefix_site_id: bool = False,
) -> dict:
    """Return device info for an Amber sensor."""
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


def _build_unique_id(
    coordinator: AmberDataUpdateCoordinator | AmberUsageUpdateCoordinator,
    suffix: str,
    prefix_site_id: bool,
) -> str:
    """Build unique_id with or without site_id prefix."""
    if prefix_site_id:
        return f"{coordinator.site_id}_{suffix}"
    return suffix


def _get_current_interval(
    coordinator: AmberDataUpdateCoordinator, channel_type: str
) -> dict[str, Any] | None:
    """Get the current interval for a channel type."""
    if not coordinator.data:
        return None
    return coordinator.data.get("current", {}).get(channel_type)


# =============================================================================
# PRICE SENSORS (per channel)
# =============================================================================


class AmberPriceSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Current electricity price in $/kWh."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "$/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:currency-usd"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_price", prefix_site_id)
        self._attr_name = f"{friendly} Price"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        per_kwh = current.get("perKwh")
        if per_kwh is None:
            return None
        return round(per_kwh / 100, 4)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return {}
        attrs: dict[str, Any] = {
            ATTR_CHANNEL_TYPE: self._channel_type,
            ATTR_SPOT_PER_KWH: current.get("spotPerKwh"),
            ATTR_PER_KWH: current.get("perKwh"),
            ATTR_SPIKE_STATUS: current.get("spikeStatus"),
            ATTR_DESCRIPTOR: current.get("descriptor"),
            ATTR_START_TIME: current.get("startTime"),
            ATTR_END_TIME: current.get("endTime"),
            ATTR_NEM_TIME: current.get("nemTime"),
            ATTR_ESTIMATE: current.get("estimate"),
            ATTR_DURATION: current.get("duration"),
            ATTR_RENEWABLES: current.get("renewables"),
        }
        if current.get("range"):
            attrs[ATTR_RANGE_MIN] = current["range"].get("min")
            attrs[ATTR_RANGE_MAX] = current["range"].get("max")
        if current.get("advancedPrice"):
            attrs[ATTR_ADVANCED_PRICE_LOW] = current["advancedPrice"].get("low")
            attrs[ATTR_ADVANCED_PRICE_PREDICTED] = current["advancedPrice"].get("predicted")
            attrs[ATTR_ADVANCED_PRICE_HIGH] = current["advancedPrice"].get("high")
        tariff_info = current.get("tariffInformation")
        if tariff_info:
            if tariff_info.get("period"):
                attrs[ATTR_TARIFF_PERIOD] = tariff_info["period"]
            if tariff_info.get("season"):
                attrs[ATTR_TARIFF_SEASON] = tariff_info["season"]
            if tariff_info.get("block"):
                attrs[ATTR_TARIFF_BLOCK] = tariff_info["block"]
            if tariff_info.get("demandWindow") is not None:
                attrs[ATTR_DEMAND_WINDOW] = tariff_info["demandWindow"]
        return attrs


class AmberSpotPriceSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """NEM spot price in c/kWh (wholesale market price before fees)."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "c/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:chart-line"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_spot_price", prefix_site_id)
        self._attr_name = f"{friendly} Spot Price"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        return current.get("spotPerKwh")


class AmberDescriptorSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Price descriptor (Extremely Low, Low, Neutral, High, Spike)."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:tag-text"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_descriptor", prefix_site_id)
        self._attr_name = f"{friendly} Price Descriptor"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> str | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        descriptor = current.get("descriptor")
        return PRICE_DESCRIPTOR_MAP.get(descriptor, descriptor)


class AmberSpikeStatusSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Price spike status (None, Potential, Spike)."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:flash-alert"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_spike_status", prefix_site_id)
        self._attr_name = f"{friendly} Spike Status"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> str | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        status = current.get("spikeStatus")
        return SPIKE_STATUS_MAP.get(status, status)


class AmberEstimateSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Whether the current price is an estimate or locked in."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:clock-check-outline"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_estimate", prefix_site_id)
        self._attr_name = f"{friendly} Price Estimate"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> str | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        estimate = current.get("estimate")
        if estimate is None:
            return None
        return "Estimate" if estimate else "Locked In"


class AmberTariffPeriodSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Active tariff period (Off Peak, Shoulder, Solar Sponge, Peak)."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:clock-time-four-outline"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_tariff_period", prefix_site_id)
        self._attr_name = f"{friendly} Tariff Period"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> str | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        tariff_info = current.get("tariffInformation")
        if not tariff_info:
            return None
        period = tariff_info.get("period")
        return TARIFF_PERIOD_MAP.get(period, period)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return {}
        tariff_info = current.get("tariffInformation")
        if not tariff_info:
            return {}
        attrs: dict[str, Any] = {}
        if tariff_info.get("season"):
            attrs[ATTR_TARIFF_SEASON] = tariff_info["season"]
        if tariff_info.get("block"):
            attrs[ATTR_TARIFF_BLOCK] = tariff_info["block"]
        if tariff_info.get("demandWindow") is not None:
            attrs[ATTR_DEMAND_WINDOW] = tariff_info["demandWindow"]
        return attrs


class AmberRangeMinSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Estimated minimum NEM spot price range during volatility."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "c/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:arrow-down-bold"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_range_min", prefix_site_id)
        self._attr_name = f"{friendly} Price Range Min"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        price_range = current.get("range")
        if not price_range:
            return None
        return price_range.get("min")


class AmberRangeMaxSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Estimated maximum NEM spot price range during volatility."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "c/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:arrow-up-bold"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_range_max", prefix_site_id)
        self._attr_name = f"{friendly} Price Range Max"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        price_range = current.get("range")
        if not price_range:
            return None
        return price_range.get("max")


class AmberAdvancedPriceLowSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Amber's advanced price prediction - lower bound (includes network/market fees)."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "c/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:chevron-double-down"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_advanced_price_low", prefix_site_id)
        self._attr_name = f"{friendly} Advanced Price Low"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        advanced = current.get("advancedPrice")
        if not advanced:
            return None
        return advanced.get("low")


class AmberAdvancedPricePredictedSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Amber's advanced price prediction - best estimate (includes network/market fees)."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "c/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:bullseye-arrow"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_advanced_price_predicted", prefix_site_id)
        self._attr_name = f"{friendly} Advanced Price Predicted"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        advanced = current.get("advancedPrice")
        if not advanced:
            return None
        return advanced.get("predicted")


class AmberAdvancedPriceHighSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Amber's advanced price prediction - upper bound (includes network/market fees)."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "c/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:chevron-double-up"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_advanced_price_high", prefix_site_id)
        self._attr_name = f"{friendly} Advanced Price High"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        advanced = current.get("advancedPrice")
        if not advanced:
            return None
        return advanced.get("high")


class AmberRenewablesPerChannelSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Renewables percentage for the current interval on this channel."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:leaf"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_renewables", prefix_site_id)
        self._attr_name = f"{friendly} Renewables"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        current = _get_current_interval(self.coordinator, self._channel_type)
        if current is None:
            return None
        return current.get("renewables")


class AmberForecastSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Next forecast price with full forecast array in attributes."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "$/kWh"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:crystal-ball"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_forecast", prefix_site_id)
        self._attr_name = f"{friendly} Forecast"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        if not self.coordinator.data:
            return None
        forecasts = self.coordinator.data.get("forecasts", {}).get(self._channel_type, [])
        if not forecasts:
            return None
        return round(forecasts[0].get("perKwh", 0) / 100, 4)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if not self.coordinator.data:
            return {}
        forecasts = self.coordinator.data.get("forecasts", {}).get(self._channel_type, [])
        forecast_list = []
        for interval in forecasts:
            entry: dict[str, Any] = {
                "start_time": interval.get("startTime"),
                "end_time": interval.get("endTime"),
                "nem_time": interval.get("nemTime"),
                "per_kwh": interval.get("perKwh"),
                "spot_per_kwh": interval.get("spotPerKwh"),
                "price_dollars": round(interval.get("perKwh", 0) / 100, 4),
                "descriptor": interval.get("descriptor"),
                "spike_status": interval.get("spikeStatus"),
                "renewables": interval.get("renewables"),
                "duration": interval.get("duration"),
            }
            if interval.get("range"):
                entry["range_min"] = interval["range"].get("min")
                entry["range_max"] = interval["range"].get("max")
            if interval.get("advancedPrice"):
                entry["advanced_price_low"] = interval["advancedPrice"].get("low")
                entry["advanced_price_predicted"] = interval["advancedPrice"].get("predicted")
                entry["advanced_price_high"] = interval["advancedPrice"].get("high")
            forecast_list.append(entry)

        return {
            "forecasts": forecast_list,
            "forecast_count": len(forecast_list),
        }


# =============================================================================
# GLOBAL SENSORS
# =============================================================================


class AmberRenewablesSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Current grid renewables percentage (from the general channel)."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:solar-power"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = _build_unique_id(coordinator, "renewables", prefix_site_id)
        self._attr_name = "Grid Renewables"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        if not self.coordinator.data:
            return None
        current = self.coordinator.data.get("current", {})
        general = current.get(CHANNEL_TYPE_GENERAL)
        if general:
            return general.get("renewables")
        for channel_data in current.values():
            if channel_data and "renewables" in channel_data:
                return channel_data["renewables"]
        return None


class AmberRenewablesDescriptorSensor(CoordinatorEntity[AmberDataUpdateCoordinator], SensorEntity):
    """Renewables descriptor (Best, Great, OK, Not Great, Worst)."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:leaf-circle"

    def __init__(self, coordinator: AmberDataUpdateCoordinator, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = _build_unique_id(coordinator, "renewables_descriptor", prefix_site_id)
        self._attr_name = "Grid Renewables Descriptor"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> str | None:
        if not self.coordinator.data:
            return None
        current = self.coordinator.data.get("current", {})
        general = current.get(CHANNEL_TYPE_GENERAL)
        if not general:
            for channel_data in current.values():
                if channel_data:
                    general = channel_data
                    break
        if not general:
            return None
        renewables_pct = general.get("renewables", 0)
        if renewables_pct >= 80:
            return "Best"
        elif renewables_pct >= 60:
            return "Great"
        elif renewables_pct >= 40:
            return "OK"
        elif renewables_pct >= 20:
            return "Not Great"
        return "Worst"


# =============================================================================
# USAGE SENSORS (per channel)
# =============================================================================


class AmberDailyUsageSensor(CoordinatorEntity[AmberUsageUpdateCoordinator], SensorEntity):
    """Today's cumulative energy usage in kWh."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "kWh"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_icon = "mdi:lightning-bolt"

    def __init__(self, coordinator: AmberUsageUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_daily_usage", prefix_site_id)
        self._attr_name = f"{friendly} Daily Usage"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        if not self.coordinator.data:
            return None
        daily_kwh = self.coordinator.data.get("daily_kwh", {})
        value = daily_kwh.get(self._channel_type)
        if value is None:
            return None
        return round(abs(value), 3)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if not self.coordinator.data:
            return {}
        intervals = self.coordinator.data.get("intervals", {}).get(self._channel_type, [])
        return {
            "date": self.coordinator.data.get("date"),
            "interval_count": len(intervals),
            "last_interval_quality": intervals[-1].get("quality") if intervals else None,
        }


class AmberDailyCostSensor(CoordinatorEntity[AmberUsageUpdateCoordinator], SensorEntity):
    """Today's cumulative cost in dollars."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = "$"
    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_icon = "mdi:cash-register"

    def __init__(self, coordinator: AmberUsageUpdateCoordinator, channel_type: str, prefix_site_id: bool = False) -> None:
        super().__init__(coordinator)
        friendly = CHANNEL_TYPE_FRIENDLY[channel_type]
        self._channel_type = channel_type
        self._attr_unique_id = _build_unique_id(coordinator, f"{channel_type}_daily_cost", prefix_site_id)
        self._attr_name = f"{friendly} Daily Cost"
        self._attr_device_info = _get_device_info(coordinator, prefix_site_id)

    @property
    def native_value(self) -> float | None:
        if not self.coordinator.data:
            return None
        daily_cost = self.coordinator.data.get("daily_cost", {})
        value = daily_cost.get(self._channel_type)
        if value is None:
            return None
        return round(value / 100, 2)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if not self.coordinator.data:
            return {}
        intervals = self.coordinator.data.get("intervals", {}).get(self._channel_type, [])
        if not intervals:
            return {"date": self.coordinator.data.get("date")}

        costs = [i.get("cost", 0) for i in intervals]
        per_kwh_values = [i.get("perKwh", 0) for i in intervals]

        return {
            "date": self.coordinator.data.get("date"),
            "interval_count": len(intervals),
            "avg_price_per_kwh_cents": round(sum(per_kwh_values) / len(per_kwh_values), 2) if per_kwh_values else None,
            "max_interval_cost_cents": max(costs) if costs else None,
            "min_interval_cost_cents": min(costs) if costs else None,
        }
