# Amber Electric (Custom) - Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

A custom Home Assistant integration for [Amber Electric](https://www.amber.com.au/) — Australia's wholesale electricity retailer. Monitor real-time prices, forecasts, renewables percentage, and price spikes directly in your smart home.

---

## Features

- **Real-time pricing** for General, Controlled Load, and Feed In channels
- **NEM spot price** (wholesale market price before fees)
- **Price forecasts** up to 24 hours ahead with advanced prediction bands
- **Price descriptor** (Extremely Low → Spike) for easy automation triggers
- **Spike status** detection with potential spike warnings
- **Tariff period** tracking (Off Peak, Shoulder, Solar Sponge, Peak)
- **Advanced price predictions** (low/predicted/high bounds from Amber's model)
- **Price volatility range** (min/max during volatile periods)
- **Renewables percentage** and descriptor for grid greenness
- **Daily usage tracking** (kWh consumed per channel)
- **Daily cost tracking** (cumulative $ spend today)
- **Demand window** detection for demand tariff customers
- **Negative price** detection (get paid to use electricity!)
- **Price spike** binary sensor per channel
- **56 entities** for a full 3-channel site
- **Beautiful Lovelace cards** included (see below)

---

## Installation

### HACS (Recommended)

1. Open HACS in your Home Assistant instance
2. Click the three dots menu → **Custom repositories**
3. Add this repository URL with category **Integration**
4. Search for "Amber Electric (Custom)" and install
5. Restart Home Assistant

### Manual Installation

1. Copy the `custom_components/amber_electric_custom` folder to your Home Assistant `config/custom_components/` directory
2. Restart Home Assistant

---

## Configuration

### Getting an API Key

1. Log in at [app.amber.com.au](https://app.amber.com.au)
2. Go to **Settings**
3. Enable **Developer Mode**
4. Click **Generate API Key**
5. Copy the key immediately — it won't be shown again

### Adding the Integration

1. Go to **Settings → Devices & Services**
2. Click **+ Add Integration**
3. Search for **Amber Electric (Custom)**
4. Enter your API key
5. Choose entity naming mode (see below)
6. Select your site (if you have multiple)

### Entity Naming Mode

During setup you can choose whether to include the Site ID (NMI) in entity names:

| Option | Example Entity ID | Best For |
|--------|-------------------|----------|
| **Off** (default) | `sensor.amber_electric_general_price` | Single site — clean, short entity IDs |
| **On** | `sensor.amber_electric_1234567890_general_price` | Multiple sites — prevents conflicts |

You can change this later via **Settings → Devices & Services → Amber Electric (Custom) → Configure**.

> **Note:** Changing this option requires a Home Assistant restart and will create new entities (old ones become unavailable until removed).

---

## Entities

For a site with all three channels (General, Controlled Load, Feed In), the integration creates **56 entities**. Sensors are only created for channels your meter actually has.

> **Entity ID format:**
> - Default: `sensor.amber_electric_general_price`
> - With Site ID prefix enabled: `sensor.amber_electric_1234567890_general_price`
>
> The examples below use the default (no prefix) format.

### Sensors — Per Channel (×15 per channel)

| # | Entity | Unit | Description |
|---|--------|------|-------------|
| 1 | `sensor.amber_electric_*_price` | $/kWh | Current electricity price (includes all fees + GST) |
| 2 | `sensor.amber_electric_*_spot_price` | c/kWh | Raw NEM wholesale spot price (before network fees) |
| 3 | `sensor.amber_electric_*_price_descriptor` | — | Price level: Extremely Low, Very Low, Low, Neutral, High, Spike |
| 4 | `sensor.amber_electric_*_spike_status` | — | Spike status: None, Potential, Spike |
| 5 | `sensor.amber_electric_*_price_estimate` | — | Whether the current interval price is an "Estimate" or "Locked In" |
| 6 | `sensor.amber_electric_*_tariff_period` | — | Active TOU period: Off Peak, Shoulder, Solar Sponge, Peak |
| 7 | `sensor.amber_electric_*_renewables` | % | Renewables percentage on the grid for this interval |
| 8 | `sensor.amber_electric_*_price_range_min` | c/kWh | Estimated minimum NEM spot price (during volatility) |
| 9 | `sensor.amber_electric_*_price_range_max` | c/kWh | Estimated maximum NEM spot price (during volatility) |
| 10 | `sensor.amber_electric_*_advanced_price_low` | c/kWh | Amber's advanced prediction — lower bound |
| 11 | `sensor.amber_electric_*_advanced_price_predicted` | c/kWh | Amber's advanced prediction — best estimate |
| 12 | `sensor.amber_electric_*_advanced_price_high` | c/kWh | Amber's advanced prediction — upper bound |
| 13 | `sensor.amber_electric_*_forecast` | $/kWh | Next forecast interval price (full 24h forecast in attributes) |
| 14 | `sensor.amber_electric_*_daily_usage` | kWh | Today's cumulative energy usage |
| 15 | `sensor.amber_electric_*_daily_cost` | $ | Today's cumulative cost (from usage API) |

*Where `*` is `general`, `controlled_load`, or `feed_in`*

### Binary Sensors — Per Channel (×3 per channel)

| # | Entity | Description |
|---|--------|-------------|
| 1 | `binary_sensor.amber_electric_*_price_spike` | ON when spike status is "spike" or price ≥ $3/kWh |
| 2 | `binary_sensor.amber_electric_*_demand_window` | ON when the interval is in a demand tariff window |
| 3 | `binary_sensor.amber_electric_*_negative_price` | ON when price is negative (you're paid to consume) |

### Global Sensors (×2)

| Entity | Unit | Description |
|--------|------|-------------|
| `sensor.amber_electric_grid_renewables` | % | Current grid renewables percentage |
| `sensor.amber_electric_grid_renewables_descriptor` | — | Renewables level: Best, Great, OK, Not Great, Worst |

### Attributes on Price Sensor

The main price sensor carries rich attributes for advanced automations:

| Attribute | Description |
|-----------|-------------|
| `spot_per_kwh` | NEM spot price in c/kWh |
| `per_kwh` | Your price in c/kWh (including all fees) |
| `spike_status` | none / potential / spike |
| `descriptor` | Price level descriptor |
| `start_time` | Interval start (UTC) |
| `end_time` | Interval end (UTC) |
| `nem_time` | Interval end in NEM time (UTC+10) |
| `estimate` | Whether the price is still an estimate |
| `duration` | Interval length in minutes (5 or 30) |
| `renewables` | Grid renewables % for this interval |
| `range_min` / `range_max` | Price range during volatility |
| `advanced_price_low` / `predicted` / `high` | Amber's prediction band |
| `tariff_period` | Active tariff period (offPeak, shoulder, solarSponge, peak) |
| `tariff_season` | Active tariff season (summer, winter, etc.) |
| `tariff_block` | Active block number (block tariff only) |
| `demand_window` | Whether interval is in the demand window |

### Attributes on Forecast Sensor

| Attribute | Description |
|-----------|-------------|
| `forecasts` | Array of upcoming intervals, each containing: `start_time`, `end_time`, `per_kwh`, `price_dollars`, `spot_per_kwh`, `descriptor`, `spike_status`, `renewables`, `range_min/max`, `advanced_price_*` |
| `forecast_count` | Number of forecast intervals available |

### Attributes on Daily Cost Sensor

| Attribute | Description |
|-----------|-------------|
| `date` | The date being tracked |
| `interval_count` | Number of usage intervals recorded today |
| `avg_price_per_kwh_cents` | Average price paid today in c/kWh |
| `max_interval_cost_cents` | Most expensive interval today |
| `min_interval_cost_cents` | Cheapest interval today |

### Services

| Service | Description |
|---------|-------------|
| `amber_electric_custom.get_forecasts` | Returns forecast data for a channel type. Accepts `config_entry_id` and `channel_type` (general/controlledLoad/feedIn) |

---

## Lovelace Dashboard Cards

Below are example card configurations to create a visually appealing Amber Electric dashboard.

### Prerequisites

Install these via HACS for the best experience:
- [ApexCharts Card](https://github.com/RomRider/apexcharts-card) — for price forecast graphs
- [Mushroom Cards](https://github.com/piitaya/lovelace-mushroom) — for clean entity displays
- [card-mod](https://github.com/thomasloven/lovelace-card-mod) — for dynamic colour styling

---

### 1. Current Price Card with Dynamic Colour

A glanceable card that changes colour based on the price descriptor.

![Current Price Card](docs/cards/current-price.png)

```yaml
type: custom:mushroom-entity-card
entity: sensor.amber_electric_general_price
name: Current Price
icon: mdi:flash
layout: vertical
primary_info: state
secondary_info: last-updated
card_mod:
  style: |
    ha-card {
      {% set descriptor = state_attr('sensor.amber_electric_general_price', 'descriptor') %}
      {% if descriptor == 'extremelyLow' or descriptor == 'negative' %}
        background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 100%);
        --primary-text-color: white;
        --secondary-text-color: rgba(255,255,255,0.8);
      {% elif descriptor == 'veryLow' %}
        background: linear-gradient(135deg, #2e7d32 0%, #43a047 100%);
        --primary-text-color: white;
        --secondary-text-color: rgba(255,255,255,0.8);
      {% elif descriptor == 'low' %}
        background: linear-gradient(135deg, #43a047 0%, #66bb6a 100%);
        --primary-text-color: white;
        --secondary-text-color: rgba(255,255,255,0.8);
      {% elif descriptor == 'neutral' %}
        background: linear-gradient(135deg, #f9a825 0%, #fbc02d 100%);
        --primary-text-color: #333;
        --secondary-text-color: rgba(0,0,0,0.6);
      {% elif descriptor == 'high' %}
        background: linear-gradient(135deg, #e65100 0%, #f57c00 100%);
        --primary-text-color: white;
        --secondary-text-color: rgba(255,255,255,0.8);
      {% elif descriptor == 'spike' %}
        background: linear-gradient(135deg, #b71c1c 0%, #d32f2f 100%);
        --primary-text-color: white;
        --secondary-text-color: rgba(255,255,255,0.8);
        animation: pulse 2s infinite;
      {% else %}
        background: var(--ha-card-background);
      {% endif %}
      border-radius: 16px;
      transition: background 0.5s ease;
    }
    @keyframes pulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.85; }
    }
```

---

### 2. Price Forecast Chart (24-Hour)

A beautiful area chart showing upcoming prices colour-coded by descriptor.

![Forecast Chart](docs/cards/forecast-chart.png)

```yaml
type: custom:apexcharts-card
header:
  show: true
  title: Electricity Price Forecast
  show_states: true
  colorize_states: true
graph_span: 24h
span:
  start: minute
yaxis:
  - id: price
    min: 0
    apex_config:
      title:
        text: "$/kWh"
series:
  - entity: sensor.amber_electric_general_forecast
    name: General
    data_generator: |
      const forecasts = entity.attributes.forecasts || [];
      return forecasts.map(f => [new Date(f.start_time).getTime(), f.price_dollars]);
    type: area
    color: "#FF6D00"
    opacity: 0.3
    stroke_width: 2
    yaxis_id: price
    show:
      extremas: true
  - entity: sensor.amber_electric_general_price
    name: Current
    type: line
    color: "#2196F3"
    stroke_width: 3
    yaxis_id: price
apex_config:
  chart:
    height: 250
  tooltip:
    x:
      format: "HH:mm"
  annotations:
    yaxis:
      - y: 0.30
        borderColor: "#F44336"
        label:
          text: "High ($0.30)"
          style:
            color: "#F44336"
      - y: 0
        y2: 0
        borderColor: "#4CAF50"
        label:
          text: "Free"
```

---

### 3. Renewables Gauge Card

A visual gauge showing how green the grid currently is.

![Renewables Gauge](docs/cards/renewables-gauge.png)

```yaml
type: gauge
entity: sensor.amber_electric_grid_renewables
name: Grid Renewables
min: 0
max: 100
needle: true
segments:
  - from: 0
    color: "#795548"
    label: "Worst"
  - from: 20
    color: "#FF9800"
    label: "Not Great"
  - from: 40
    color: "#FFC107"
    label: "OK"
  - from: 60
    color: "#8BC34A"
    label: "Great"
  - from: 80
    color: "#4CAF50"
    label: "Best"
```

---

### 4. Full Dashboard Layout

A comprehensive dashboard with all entities, using `panel` view for compact spacing.

```yaml
title: Amber Electric
views:
  - title: Energy
    path: amber
    icon: mdi:flash
    type: panel
    cards:
      - type: vertical-stack
        cards:
          # --- Row 1: Prices + Spike Alert ---
          - type: horizontal-stack
            cards:
              - type: custom:mushroom-entity-card
                entity: sensor.amber_electric_general_price
                name: General Price
                icon: mdi:flash
                layout: vertical
                card_mod:
                  style: |
                    ha-card {
                      {% set descriptor = state_attr('sensor.amber_electric_general_price', 'descriptor') %}
                      {% if descriptor in ['extremelyLow', 'negative'] %}
                        background: linear-gradient(135deg, #1b5e20, #2e7d32);
                      {% elif descriptor == 'veryLow' %}
                        background: linear-gradient(135deg, #2e7d32, #43a047);
                      {% elif descriptor == 'low' %}
                        background: linear-gradient(135deg, #43a047, #66bb6a);
                      {% elif descriptor == 'neutral' %}
                        background: linear-gradient(135deg, #f9a825, #fbc02d);
                        --primary-text-color: #333;
                      {% elif descriptor == 'high' %}
                        background: linear-gradient(135deg, #e65100, #f57c00);
                      {% elif descriptor == 'spike' %}
                        background: linear-gradient(135deg, #b71c1c, #d32f2f);
                      {% endif %}
                      --primary-text-color: white;
                      border-radius: 12px;
                    }
              - type: custom:mushroom-entity-card
                entity: sensor.amber_electric_feed_in_price
                name: Feed In
                icon: mdi:solar-panel
                layout: vertical
                card_mod:
                  style: |
                    ha-card {
                      background: linear-gradient(135deg, #0d47a1, #1565c0);
                      --primary-text-color: white;
                      border-radius: 12px;
                    }
              - type: custom:mushroom-entity-card
                entity: sensor.amber_electric_general_spot_price
                name: NEM Spot
                icon: mdi:chart-line
                layout: vertical
                card_mod:
                  style: |
                    ha-card {
                      background: linear-gradient(135deg, #263238, #37474f);
                      --primary-text-color: white;
                      border-radius: 12px;
                    }
              - type: custom:mushroom-entity-card
                entity: binary_sensor.amber_electric_general_price_spike
                name: Spike
                icon: mdi:alert-octagon
                layout: vertical
                card_mod:
                  style: |
                    ha-card {
                      {% if is_state('binary_sensor.amber_electric_general_price_spike', 'on') %}
                        background: linear-gradient(135deg, #b71c1c, #d32f2f);
                      {% else %}
                        background: linear-gradient(135deg, #1b5e20, #388e3c);
                      {% endif %}
                      --primary-text-color: white;
                      border-radius: 12px;
                    }

          # --- Row 2: Daily Cost & Usage ---
          - type: horizontal-stack
            cards:
              - type: custom:mushroom-entity-card
                entity: sensor.amber_electric_general_daily_cost
                name: Today's Cost
                icon: mdi:cash-register
                layout: vertical
                card_mod:
                  style: |
                    ha-card {
                      background: linear-gradient(135deg, #4a148c, #7b1fa2);
                      --primary-text-color: white;
                      border-radius: 12px;
                    }
              - type: custom:mushroom-entity-card
                entity: sensor.amber_electric_general_daily_usage
                name: Usage
                icon: mdi:lightning-bolt
                layout: vertical
                card_mod:
                  style: |
                    ha-card {
                      background: linear-gradient(135deg, #1a237e, #283593);
                      --primary-text-color: white;
                      border-radius: 12px;
                    }
              - type: custom:mushroom-entity-card
                entity: sensor.amber_electric_feed_in_daily_usage
                name: Exported
                icon: mdi:solar-power-variant
                layout: vertical
                card_mod:
                  style: |
                    ha-card {
                      background: linear-gradient(135deg, #33691e, #558b2f);
                      --primary-text-color: white;
                      border-radius: 12px;
                    }
              - type: custom:mushroom-entity-card
                entity: sensor.amber_electric_feed_in_daily_cost
                name: Earnings
                icon: mdi:cash-plus
                layout: vertical
                card_mod:
                  style: |
                    ha-card {
                      background: linear-gradient(135deg, #004d40, #00695c);
                      --primary-text-color: white;
                      border-radius: 12px;
                    }

          # --- Row 3: Forecast Chart ---
          - type: custom:apexcharts-card
            header:
              show: true
              title: 24-Hour Price Forecast
              show_states: true
              colorize_states: true
            graph_span: 24h
            span:
              start: minute
            yaxis:
              - id: price
                min: 0
                apex_config:
                  title:
                    text: "$/kWh"
            series:
              - entity: sensor.amber_electric_general_forecast
                name: General
                data_generator: |
                  const forecasts = entity.attributes.forecasts || [];
                  return forecasts.map(f => [new Date(f.start_time).getTime(), f.price_dollars]);
                type: area
                color: "#FF6D00"
                opacity: 0.25
                stroke_width: 2
                yaxis_id: price
                show:
                  extremas: true
              - entity: sensor.amber_electric_feed_in_forecast
                name: Feed In
                data_generator: |
                  const forecasts = entity.attributes.forecasts || [];
                  return forecasts.map(f => [new Date(f.start_time).getTime(), f.price_dollars]);
                type: line
                color: "#4CAF50"
                stroke_width: 1
                yaxis_id: price
            apex_config:
              chart:
                height: 250
              tooltip:
                x:
                  format: "HH:mm"
              grid:
                borderColor: "rgba(255,255,255,0.1)"

          # --- Row 4: Prediction Band + Renewables Gauge ---
          - type: horizontal-stack
            cards:
              - type: custom:apexcharts-card
                header:
                  show: true
                  title: Price Prediction Band
                  show_states: false
                graph_span: 3h
                series:
                  - entity: sensor.amber_electric_general_advanced_price_high
                    name: High
                    color: "#F44336"
                    stroke_width: 1
                    type: line
                    opacity: 0.5
                  - entity: sensor.amber_electric_general_advanced_price_predicted
                    name: Predicted
                    color: "#2196F3"
                    stroke_width: 2
                    type: line
                  - entity: sensor.amber_electric_general_advanced_price_low
                    name: Low
                    color: "#4CAF50"
                    stroke_width: 1
                    type: line
                    opacity: 0.5
                apex_config:
                  chart:
                    height: 180
                  yaxis:
                    title:
                      text: "c/kWh"
              - type: gauge
                entity: sensor.amber_electric_grid_renewables
                name: Renewables
                min: 0
                max: 100
                needle: true
                segments:
                  - from: 0
                    color: "#795548"
                  - from: 20
                    color: "#FF9800"
                  - from: 40
                    color: "#FFC107"
                  - from: 60
                    color: "#8BC34A"
                  - from: 80
                    color: "#4CAF50"

          # --- Row 5: Status details (two columns) ---
          - type: horizontal-stack
            cards:
              - type: entities
                title: General Status
                show_header_toggle: false
                entities:
                  - entity: sensor.amber_electric_general_price_descriptor
                    name: Price Level
                    icon: mdi:tag-text
                  - entity: sensor.amber_electric_general_spike_status
                    name: Spike Status
                    icon: mdi:flash-alert
                  - entity: sensor.amber_electric_general_tariff_period
                    name: Tariff Period
                    icon: mdi:clock-time-four-outline
                  - entity: sensor.amber_electric_general_price_estimate
                    name: Price Lock
                    icon: mdi:clock-check-outline
                  - entity: sensor.amber_electric_general_renewables
                    name: Renewables
                    icon: mdi:leaf
                  - entity: sensor.amber_electric_grid_renewables_descriptor
                    name: Grid Status
                    icon: mdi:leaf-circle
              - type: entities
                title: Feed In Status
                show_header_toggle: false
                entities:
                  - entity: sensor.amber_electric_feed_in_price_descriptor
                    name: Price Level
                    icon: mdi:solar-panel-large
                  - entity: sensor.amber_electric_feed_in_spike_status
                    name: Spike Status
                    icon: mdi:flash-alert
                  - entity: sensor.amber_electric_feed_in_tariff_period
                    name: Tariff Period
                    icon: mdi:clock-time-four-outline
                  - entity: sensor.amber_electric_feed_in_price_estimate
                    name: Price Lock
                    icon: mdi:clock-check-outline
                  - entity: sensor.amber_electric_feed_in_renewables
                    name: Renewables
                    icon: mdi:leaf
                  - entity: sensor.amber_electric_feed_in_spot_price
                    name: Spot Price
                    icon: mdi:chart-line

          # --- Row 6: Volatility & Predictions (two columns) ---
          - type: horizontal-stack
            cards:
              - type: entities
                title: Price Range & Predictions
                show_header_toggle: false
                entities:
                  - entity: sensor.amber_electric_general_price_range_min
                    name: Range Min
                    icon: mdi:arrow-down-bold
                  - entity: sensor.amber_electric_general_price_range_max
                    name: Range Max
                    icon: mdi:arrow-up-bold
                  - entity: sensor.amber_electric_general_advanced_price_low
                    name: Predicted Low
                    icon: mdi:chevron-double-down
                  - entity: sensor.amber_electric_general_advanced_price_predicted
                    name: Predicted
                    icon: mdi:bullseye-arrow
                  - entity: sensor.amber_electric_general_advanced_price_high
                    name: Predicted High
                    icon: mdi:chevron-double-up
              - type: entities
                title: Feed In Range & Predictions
                show_header_toggle: false
                entities:
                  - entity: sensor.amber_electric_feed_in_price_range_min
                    name: Range Min
                    icon: mdi:arrow-down-bold
                  - entity: sensor.amber_electric_feed_in_price_range_max
                    name: Range Max
                    icon: mdi:arrow-up-bold
                  - entity: sensor.amber_electric_feed_in_advanced_price_low
                    name: Predicted Low
                    icon: mdi:chevron-double-down
                  - entity: sensor.amber_electric_feed_in_advanced_price_predicted
                    name: Predicted
                    icon: mdi:bullseye-arrow
                  - entity: sensor.amber_electric_feed_in_advanced_price_high
                    name: Predicted High
                    icon: mdi:chevron-double-up

          # --- Row 7: All Binary Sensors ---
          - type: horizontal-stack
            cards:
              - type: entities
                title: General Alerts
                show_header_toggle: false
                entities:
                  - entity: binary_sensor.amber_electric_general_price_spike
                    name: Price Spike
                    icon: mdi:alert-octagon
                  - entity: binary_sensor.amber_electric_general_negative_price
                    name: Negative Price
                    icon: mdi:cash-plus
                  - entity: binary_sensor.amber_electric_general_demand_window
                    name: Demand Window
                    icon: mdi:meter-electric
              - type: entities
                title: Feed In Alerts
                show_header_toggle: false
                entities:
                  - entity: binary_sensor.amber_electric_feed_in_price_spike
                    name: Price Spike
                    icon: mdi:alert-octagon
                  - entity: binary_sensor.amber_electric_feed_in_negative_price
                    name: Negative Price
                    icon: mdi:cash-plus
                  - entity: binary_sensor.amber_electric_feed_in_demand_window
                    name: Demand Window
                    icon: mdi:meter-electric
```

---

### 5. Daily Cost & Usage Cards

Track today's spending and energy consumption with a clean summary.

```yaml
type: horizontal-stack
cards:
  - type: custom:mushroom-entity-card
    entity: sensor.amber_electric_general_daily_cost
    name: Today's Cost
    icon: mdi:cash-register
    layout: vertical
    primary_info: state
    secondary_info: name
    card_mod:
      style: |
        ha-card {
          background: linear-gradient(135deg, #4a148c 0%, #7b1fa2 100%);
          --primary-text-color: white;
          --secondary-text-color: rgba(255,255,255,0.8);
          border-radius: 16px;
        }
  - type: custom:mushroom-entity-card
    entity: sensor.amber_electric_general_daily_usage
    name: Today's Usage
    icon: mdi:lightning-bolt
    layout: vertical
    primary_info: state
    secondary_info: name
    card_mod:
      style: |
        ha-card {
          background: linear-gradient(135deg, #1a237e 0%, #283593 100%);
          --primary-text-color: white;
          --secondary-text-color: rgba(255,255,255,0.8);
          border-radius: 16px;
        }
  - type: custom:mushroom-entity-card
    entity: sensor.amber_electric_feed_in_daily_usage
    name: Solar Exported
    icon: mdi:solar-power-variant
    layout: vertical
    primary_info: state
    secondary_info: name
    card_mod:
      style: |
        ha-card {
          background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 100%);
          --primary-text-color: white;
          --secondary-text-color: rgba(255,255,255,0.8);
          border-radius: 16px;
        }
```

---

### 6. Negative Price Alert

Shows a celebratory card when you're being paid to use electricity.

```yaml
type: conditional
conditions:
  - condition: state
    entity: binary_sensor.amber_electric_general_negative_price
    state: "on"
card:
  type: custom:mushroom-template-card
  primary: "NEGATIVE PRICE — FREE POWER!"
  secondary: >-
    You're earning {{ states('sensor.amber_electric_general_price') | abs }} $/kWh right now
  icon: mdi:party-popper
  icon_color: green
  card_mod:
    style: |
      ha-card {
        background: linear-gradient(135deg, #1b5e20 0%, #00c853 100%);
        --primary-text-color: white;
        --secondary-text-color: rgba(255,255,255,0.9);
        border-radius: 16px;
        animation: celebrate 2s infinite;
      }
      @keyframes celebrate {
        0%, 100% { box-shadow: 0 0 20px rgba(76,175,80,0.5); }
        50% { box-shadow: 0 0 40px rgba(76,175,80,0.8); }
      }
```

---

### 7. Advanced Price Prediction Band

Shows Amber's low/predicted/high price predictions.

```yaml
type: custom:apexcharts-card
header:
  show: true
  title: Amber Price Prediction Band
graph_span: 1h
series:
  - entity: sensor.amber_electric_general_advanced_price_high
    name: High
    color: "#F44336"
    stroke_width: 1
    type: line
    opacity: 0.5
  - entity: sensor.amber_electric_general_advanced_price_predicted
    name: Predicted
    color: "#2196F3"
    stroke_width: 2
    type: line
  - entity: sensor.amber_electric_general_advanced_price_low
    name: Low
    color: "#4CAF50"
    stroke_width: 1
    type: line
    opacity: 0.5
apex_config:
  chart:
    height: 200
  yaxis:
    title:
      text: "c/kWh"
```

---

### 8. Compact Price Ticker (Minimal)

A single-line price ticker with daily cost — great in a sidebar or at the top of a dashboard.

```yaml
type: custom:mushroom-chips-card
chips:
  - type: entity
    entity: sensor.amber_electric_general_price
    icon: mdi:flash
    content_info: state
    card_mod:
      style: |
        ha-card {
          {% set descriptor = state_attr('sensor.amber_electric_general_price', 'descriptor') %}
          {% if descriptor in ['extremelyLow', 'veryLow', 'low', 'negative'] %}
            --chip-background: #4CAF50;
          {% elif descriptor == 'neutral' %}
            --chip-background: #FFC107;
          {% elif descriptor == 'high' %}
            --chip-background: #FF9800;
          {% elif descriptor == 'spike' %}
            --chip-background: #F44336;
          {% endif %}
          --chip-text-color: white;
        }
  - type: entity
    entity: sensor.amber_electric_grid_renewables
    icon: mdi:leaf
  - type: entity
    entity: sensor.amber_electric_feed_in_price
    icon: mdi:solar-panel
  - type: entity
    entity: sensor.amber_electric_general_daily_cost
    icon: mdi:cash-register
```

---

### 9. Conditional Spike Alert Banner

Only appears when a price spike is active — great at the top of any dashboard.

```yaml
type: conditional
conditions:
  - condition: state
    entity: binary_sensor.amber_electric_general_price_spike
    state: "on"
card:
  type: custom:mushroom-template-card
  primary: "PRICE SPIKE ACTIVE"
  secondary: >-
    Current price: {{ states('sensor.amber_electric_general_price') }} $/kWh
  icon: mdi:alert
  icon_color: red
  card_mod:
    style: |
      ha-card {
        background: linear-gradient(135deg, #b71c1c 0%, #ff1744 100%);
        --primary-text-color: white;
        --secondary-text-color: rgba(255,255,255,0.9);
        border-radius: 16px;
        animation: spike-flash 1s infinite;
      }
      @keyframes spike-flash {
        0%, 100% { box-shadow: 0 0 20px rgba(244,67,54,0.5); }
        50% { box-shadow: 0 0 40px rgba(244,67,54,0.8); }
      }
```

---

## Automations Examples

### Turn Off High-Power Appliances During Spikes

```yaml
automation:
  - alias: "Amber - Turn off pool pump during spike"
    trigger:
      - platform: state
        entity_id: binary_sensor.amber_electric_general_price_spike
        to: "on"
    action:
      - service: switch.turn_off
        target:
          entity_id: switch.pool_pump
  - alias: "Amber - Turn on pool pump after spike"
    trigger:
      - platform: state
        entity_id: binary_sensor.amber_electric_general_price_spike
        to: "off"
        for:
          minutes: 5
    action:
      - service: switch.turn_on
        target:
          entity_id: switch.pool_pump
```

### Charge Battery When Price is Low

```yaml
automation:
  - alias: "Amber - Charge battery on low prices"
    trigger:
      - platform: state
        entity_id: sensor.amber_electric_general_price_descriptor
        to: "Extremely Low"
      - platform: state
        entity_id: sensor.amber_electric_general_price_descriptor
        to: "Very Low"
    action:
      - service: number.set_value
        target:
          entity_id: number.battery_charge_rate
        data:
          value: 100
```

### Notification on Negative Pricing

```yaml
automation:
  - alias: "Amber - Notify negative pricing"
    trigger:
      - platform: state
        entity_id: binary_sensor.amber_electric_general_negative_price
        to: "on"
    action:
      - service: notify.mobile_app
        data:
          title: "Free Electricity!"
          message: >-
            Amber price is {{ states('sensor.amber_electric_general_price') }} $/kWh.
            Time to run the dishwasher, dryer, and charge everything!
```

### Reduce Consumption During Demand Window

```yaml
automation:
  - alias: "Amber - Demand window active"
    trigger:
      - platform: state
        entity_id: binary_sensor.amber_electric_general_demand_window
        to: "on"
    action:
      - service: climate.set_temperature
        target:
          entity_id: climate.living_room
        data:
          temperature: 26
      - service: notify.mobile_app
        data:
          title: "Demand Window Active"
          message: "Reduce usage now to lower your demand charge!"
```

### Daily Cost Alert

```yaml
automation:
  - alias: "Amber - Daily cost warning"
    trigger:
      - platform: numeric_state
        entity_id: sensor.amber_electric_general_daily_cost
        above: 15
    action:
      - service: notify.mobile_app
        data:
          title: "High Daily Spend"
          message: >-
            You've spent ${{ states('sensor.amber_electric_general_daily_cost') }}
            today ({{ states('sensor.amber_electric_general_daily_usage') }} kWh).
            Consider reducing consumption.
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| No sites found | Ensure your Amber account is active and the API key is correct |
| Sensors unavailable | Check your internet connection; Amber API may be down |
| Missing channels | Not all sites have Controlled Load or Feed In — sensors only appear for channels your meter has |
| Stale prices | Price data updates every 5 minutes; usage data every 15 minutes |
| Daily usage shows 0 | Usage data may take up to 30 minutes to appear after each interval. The API has a 90-day retention limit. |
| Range/Advanced sensors show "Unknown" | These fields are only populated during volatile periods — they'll be `None` during calm markets |
| Demand window always "Unknown" | Only applicable if your tariff includes demand charges |
| Tariff period shows "Unknown" | Your tariff may not have time-of-use periods |

---

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## License

MIT License - see [LICENSE](LICENSE) for details.
