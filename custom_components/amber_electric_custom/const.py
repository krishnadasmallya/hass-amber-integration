"""Constants for the Amber Electric integration."""

DOMAIN = "amber_electric_custom"

CONF_API_KEY = "api_key"
CONF_SITE_ID = "site_id"
CONF_SITE_NAME = "site_name"
CONF_PREFIX_SITE_ID = "prefix_site_id"

API_BASE_URL = "https://api.amber.com.au/v1"

UPDATE_INTERVAL = 300  # 5 minutes
USAGE_UPDATE_INTERVAL = 900  # 15 minutes

CHANNEL_TYPE_GENERAL = "general"
CHANNEL_TYPE_CONTROLLED_LOAD = "controlledLoad"
CHANNEL_TYPE_FEED_IN = "feedIn"

CHANNEL_TYPES = [
    CHANNEL_TYPE_GENERAL,
    CHANNEL_TYPE_CONTROLLED_LOAD,
    CHANNEL_TYPE_FEED_IN,
]

CHANNEL_TYPE_FRIENDLY = {
    CHANNEL_TYPE_GENERAL: "General",
    CHANNEL_TYPE_CONTROLLED_LOAD: "Controlled Load",
    CHANNEL_TYPE_FEED_IN: "Feed In",
}

PRICE_DESCRIPTOR_MAP = {
    "negative": "Negative",
    "extremelyLow": "Extremely Low",
    "veryLow": "Very Low",
    "low": "Low",
    "neutral": "Neutral",
    "high": "High",
    "spike": "Spike",
}

SPIKE_STATUS_MAP = {
    "none": "None",
    "potential": "Potential",
    "spike": "Spike",
}

RENEWABLE_DESCRIPTOR_MAP = {
    "best": "Best",
    "great": "Great",
    "ok": "OK",
    "notGreat": "Not Great",
    "worst": "Worst",
}

TARIFF_PERIOD_MAP = {
    "offPeak": "Off Peak",
    "shoulder": "Shoulder",
    "solarSponge": "Solar Sponge",
    "peak": "Peak",
}

TARIFF_SEASON_MAP = {
    "default": "Default",
    "summer": "Summer",
    "autumn": "Autumn",
    "winter": "Winter",
    "spring": "Spring",
    "nonSummer": "Non-Summer",
    "holiday": "Holiday",
    "weekend": "Weekend",
    "weekendHoliday": "Weekend/Holiday",
    "weekday": "Weekday",
}

ATTR_CHANNEL_TYPE = "channel_type"
ATTR_SPIKE_STATUS = "spike_status"
ATTR_DESCRIPTOR = "descriptor"
ATTR_SPOT_PER_KWH = "spot_per_kwh"
ATTR_PER_KWH = "per_kwh"
ATTR_RENEWABLES = "renewables"
ATTR_START_TIME = "start_time"
ATTR_END_TIME = "end_time"
ATTR_NEM_TIME = "nem_time"
ATTR_ESTIMATE = "estimate"
ATTR_DURATION = "duration"
ATTR_RANGE_MIN = "range_min"
ATTR_RANGE_MAX = "range_max"
ATTR_TARIFF_PERIOD = "tariff_period"
ATTR_TARIFF_SEASON = "tariff_season"
ATTR_TARIFF_BLOCK = "tariff_block"
ATTR_DEMAND_WINDOW = "demand_window"
ATTR_ADVANCED_PRICE_LOW = "advanced_price_low"
ATTR_ADVANCED_PRICE_PREDICTED = "advanced_price_predicted"
ATTR_ADVANCED_PRICE_HIGH = "advanced_price_high"
ATTR_QUALITY = "quality"
ATTR_CHANNEL_IDENTIFIER = "channel_identifier"
