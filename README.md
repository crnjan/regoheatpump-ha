# Rego Heat Pump Home Assistant Integration

[![GitHub Release](https://img.shields.io/github/v/release/crnjan/regoheatpump-ha.svg)](https://github.com/crnjan/regoheatpump-ha/releases)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Integration-41BDF5?logo=home-assistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS%20%7C%20Marketplace-Default-41BDF5.svg)](https://hacs.xyz/)
[![Home Assistant Validation](https://github.com/crnjan/regoheatpump-ha/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/crnjan/regoheatpump-ha/actions/workflows/hassfest.yaml)
[![HACS Validation](https://github.com/crnjan/regoheatpump-ha/actions/workflows/hacs_validate.yml/badge.svg)](https://github.com/crnjan/regoheatpump-ha/actions/workflows/hacs_validate.yml)

Custom Home Assistant integration for **Rego 6xx heat pump controllers**.

This integration provides local monitoring and control of your heat pump via serial communication — no cloud required.

---

## ✨ Features

### 🔎 Monitoring

- Heat pump operational status  
- Supply and return temperatures  
- Domestic hot water temperature  
- Operating modes  
- Alarm and fault indicators  
- Operating hour counters  

### 🎛 Control

- Set domestic hot water temperature  
- Adjust heating curve parameters  
- Modify selected controller settings  
- Direct control from the Home Assistant UI  

### 🔌 Local & Reliable

- Direct serial communication  
- No internet dependency  
- Asynchronous polling  
- Native Config Flow support  

---

## 📦 Installation

Requires **Home Assistant 2026.6.0** or newer.

[![Open your Home Assistant instance and open this repository in the Marketplace or HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=crnjan&repository=regoheatpump-ha&category=integration)

The button opens this repository in your Home Assistant: in the Marketplace on 2026.11 and newer, in HACS on older versions. Or follow the steps below.

### Home Assistant 2026.11 and newer (Marketplace)

1. Go to **Settings → Marketplace**
2. Search for **Rego Heat Pump** and open it
3. Select **Install**, then confirm
4. Continue with the setup dialog, or later go to **Settings → Devices & Services → Add Integration** and search for **Rego Heat Pump**

If you added this repository as a custom repository before, there is nothing to do: the Marketplace treats it as a regular catalog repository.

### Home Assistant 2026.6 – 2026.10 (HACS)

1. Open **HACS**
2. Search for **Rego Heat Pump** and click **Download**
3. Restart Home Assistant
4. Go to **Settings → Devices & Services → Add Integration**
5. Search for **Rego Heat Pump**

### Updating

Updates appear in the Marketplace (or HACS). A restart of Home Assistant is required after updating.

---

## ⚙️ Configuration

After installation:

1. Go to **Settings → Devices & Services**
2. Click **Add Integration**
3. Search for **Rego Heat Pump**
4. Enter the connection URL of your serial device (see examples below)
5. Complete the setup wizard

No YAML configuration required.

### Connection URL examples

| Connection | Example URL |
|---|---|
| Local serial adapter | `/dev/ttyUSB0` or `/dev/serial/by-id/usb-FTDI_…` |
| Serial-to-network bridge (raw TCP) | `socket://192.168.1.100:9500` |
| RFC 2217 server | `rfc2217://192.168.1.100:4000` |
| [ESPHome serial proxy](https://esphome.io/components/serial_proxy/) | `esphome://heatpump.local/?port_name=rego&key=<api-encryption-key>` |

For the ESPHome serial proxy:

- `port_name` is the name of the serial proxy in your ESPHome config, and `key` is the device's API encryption key. The API port defaults to 6053.
- URL-encode the key, as it usually contains `+`, `/` or `=` (`+` → `%2B`, `/` → `%2F`, `=` → `%3D`).

### Controller type

| Controller | Choose |
|---|---|
| Rego 636 / 636MBK | **Rego 636** |
| Rego 637 | **Rego 637** |
| Rego 634 | **Rego 637** |
| Rego 600 – 633, 635 | **Rego 637** is likely to work. Only the models above have been verified by users. |

---

## 📊 Supported Entities

Entity IDs below assume the default device name **Heat Pump**. Home Assistant creates them when the integration is first set up, so they may differ if you renamed the device or entities. Entities not enabled by default can be enabled under **Settings → Devices & Services → Entities**.

On the device page, entities are grouped under **Controls**, **Sensors**, **Configuration** and **Diagnostic**. Each section below says where its entities are shown.

### 🌡️ Temperatures (`sensor`)

Shown under **Sensors**.

| Entity ID | Name | Enabled by default |
|---|---|:---:|
| `sensor.heat_pump_radiator_return` | Radiator return | ✅ |
| `sensor.heat_pump_outdoor` | Outdoor | ✅ |
| `sensor.heat_pump_dhw` | DHW | ✅ |
| `sensor.heat_pump_radiator_forward` | Radiator forward | ✅ |
| `sensor.heat_pump_indoor` | Indoor |  |
| `sensor.heat_pump_compressor` | Compressor | ✅ |
| `sensor.heat_pump_heat_fluid_out` | Heat fluid out | ✅ |
| `sensor.heat_pump_heat_fluid_in` | Heat fluid in | ✅ |
| `sensor.heat_pump_cold_fluid_in` | Cold fluid in | ✅ |
| `sensor.heat_pump_cold_fluid_out` | Cold fluid out | ✅ |
| `sensor.heat_pump_dhw_external` | DHW external (Rego 637 only) | ✅ |

---

### 🎯 Control values (`sensor`)

Values calculated by the controller (read-only). Shown under **Diagnostic**, except Additional heat power, which is shown under **Sensors**.

| Entity ID | Name | Enabled by default |
|---|---|:---:|
| `sensor.heat_pump_radiator_forward_target` | Radiator forward target | ✅ |
| `sensor.heat_pump_radiator_return_target` | Radiator return target |  |
| `sensor.heat_pump_radiator_return_on` | Radiator return on | ✅ |
| `sensor.heat_pump_radiator_return_off` | Radiator return off | ✅ |
| `sensor.heat_pump_dhw_on` | DHW on | ✅ |
| `sensor.heat_pump_dhw_off` | DHW off | ✅ |
| `sensor.heat_pump_additional_heat_power` | Additional heat power (Rego 637 only) |  |
| `sensor.heat_pump_additional_heat_max_power` | Additional heat max power (Rego 637 only) |  |

Additional heat power is the additional heat in use, in %. Additional heat max power is the allowed share of the installed additional heater, in % (33.3, 66.7 or 100). The installed power is not known to the integration, so the watts are calculated in a template.

The template below assumes that Additional heat power is relative to the allowed max power, as the installation manual states. This has not yet been verified on a Rego 637. If the power is relative to the installed power instead, leave out the max power factor. For a 6000 W heater, max 66.7 % and power 50 %, the result is about 2000 W:

```jinja
{{ (6000 * (states('sensor.heat_pump_additional_heat_max_power') | float(0)) / 100 * (states('sensor.heat_pump_additional_heat_power') | float(0)) / 100) | round(0) }}
```

---

### 🎛 Settings (`number`)

Writable controller settings.

#### Day-to-day settings

Shown under **Controls**.

| Entity ID | Name | Range | Enabled by default |
|---|---|---|:---:|
| `number.heat_pump_heat_curve` | Heat curve | 0&nbsp;…&nbsp;10 | ✅ |
| `number.heat_pump_heat_curve_fine_tune` | Heat curve fine tune | -10&nbsp;…&nbsp;10 | ✅ |
| `number.heat_pump_indoor_target` | Indoor target | 10&nbsp;…&nbsp;30 |  |
| `number.heat_pump_dhw_target` | DHW target | 35&nbsp;…&nbsp;54 | ✅ |

#### Installer settings

Shown under **Configuration**.

| Entity ID | Name | Range | Enabled by default |
|---|---|---|:---:|
| `number.heat_pump_heat_curve_coupling_diff` | Heat curve coupling diff | 2&nbsp;…&nbsp;15 |  |
| `number.heat_pump_heat_curve_2` | Heat curve 2 | 0&nbsp;…&nbsp;10 |  |
| `number.heat_pump_heat_curve_2_fine_tune` | Heat curve 2 fine tune | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_20_degc` | Adjust heat curve at 20 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_15_degc` | Adjust heat curve at 15 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_10_degc` | Adjust heat curve at 10 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_5_degc` | Adjust heat curve at 5 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_0_degc` | Adjust heat curve at 0 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_minus_5_degc` | Adjust heat curve at minus 5 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_minus_10_degc` | Adjust heat curve at minus 10 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_minus_15_degc` | Adjust heat curve at minus 15 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_minus_20_degc` | Adjust heat curve at minus 20 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_minus_25_degc` | Adjust heat curve at minus 25 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_minus_30_degc` | Adjust heat curve at minus 30 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_adjust_heat_curve_at_minus_35_degc` | Adjust heat curve at minus 35 °C | -10&nbsp;…&nbsp;10 |  |
| `number.heat_pump_indoor_sensor_influence` | Indoor sensor influence | 0&nbsp;…&nbsp;10 |  |
| `number.heat_pump_summer_disconnection` | Summer disconnection | 10&nbsp;…&nbsp;30 | ✅ |
| `number.heat_pump_dhw_hysteresis` | DHW hysteresis | 2&nbsp;…&nbsp;15 | ✅ |

---

### 🔄 Device states (`binary_sensor`)

Shown under **Sensors**.

| Entity ID | Name | Enabled by default |
|---|---|:---:|
| `binary_sensor.heat_pump_cold_fluid_pump` | Cold fluid pump | ✅ |
| `binary_sensor.heat_pump_compressor` | Compressor | ✅ |
| `binary_sensor.heat_pump_additional_heat_3kw` | Additional heat 3kW | ✅ |
| `binary_sensor.heat_pump_additional_heat_6kw` | Additional heat 6kW | ✅ |
| `binary_sensor.heat_pump_radiator_pump` | Radiator pump | ✅ |
| `binary_sensor.heat_pump_heat_fluid_pump` | Heat fluid pump | ✅ |
| `binary_sensor.heat_pump_switch_valve` | Switch valve | ✅ |
| `binary_sensor.heat_pump_alarm` | Alarm | ✅ |

---

### 💡 Front panel lamps (`binary_sensor`)

Shown under **Diagnostic**.

| Entity ID | Name | Enabled by default |
|---|---|:---:|
| `binary_sensor.heat_pump_power_lamp` | Power lamp |  |
| `binary_sensor.heat_pump_heat_pump_lamp` | Heat pump lamp |  |
| `binary_sensor.heat_pump_additional_heat_lamp` | Additional heat lamp |  |
| `binary_sensor.heat_pump_dhw_lamp` | DHW lamp |  |
| `binary_sensor.heat_pump_alarm_lamp` | Alarm lamp |  |

---

### ⏱ Operating times (`sensor`, hours)

Shown under **Diagnostic**.

| Entity ID | Name | Enabled by default |
|---|---|:---:|
| `sensor.heat_pump_hp_in_oper_radiators` | HP in oper. - radiators | ✅ |
| `sensor.heat_pump_hp_in_oper_dhw` | HP in oper. - DHW | ✅ |
| `sensor.heat_pump_add_heat_in_oper_radiators` | Add. heat in oper. - radiators | ✅ |
| `sensor.heat_pump_add_heat_in_oper_dhw` | Add. heat in oper. - DHW | ✅ |

---

### ⚠ Last error (`sensor`)

Shown under **Sensors**.

| Entity ID | Name | Enabled by default |
|---|---|:---:|
| `sensor.heat_pump_last_error` | Last error | ✅ |

The entity carries two pieces of information:

| What | Where | Example |
|---|---|---|
| Which error | State: the error code, shown as its description | `22`, shown as *High delta GT8/GT9* |
| When it occurred | `timestamp` attribute | `2025-01-28 05:11:52` |

To see the timestamp, open the entity and expand **Attributes**. To use it in a template, automation or dashboard card:

```jinja
{{ state_attr('sensor.heat_pump_last_error', 'timestamp') }}
```

The timestamp comes from the controller's own clock. When no error is recorded, the state is unknown and there is no `timestamp` attribute.

---

### 🕒 Real-time clock offset (`sensor`, Rego 637 only)

Shown under **Diagnostic**.

| Entity ID | Name | Enabled by default |
|---|---|:---:|
| `sensor.heat_pump_real_time_clock_offset` | Real-time clock offset |  |

The state says how many minutes the controller's own clock (the one shown on its panel and used for the last error timestamp) is from Home Assistant's clock: positive when the controller is ahead, negative when it is behind. The controller's date and time is Home Assistant's time plus this offset. For example, to get notified when the clock is more than 5 minutes off, use a numeric state trigger above 5 or below -5.

The clock can only be set on the heat pump's panel. The controller's time is read as Home Assistant's time zone; if the controller does not switch to and from summer time, expect an offset of about an hour for part of the year.

---

## 🔗 Resources

Where to ask questions about this integration, and where to find technical details on connecting to Rego 6xx based heat pumps: the serial interface, the communication protocol and hardware considerations.

- 🏠 **Home Assistant Community – Rego 6xx Based Heat Pumps**  
  The discussion thread for this integration: setup help, serial bridge and ESPHome examples, questions and feedback.  
  https://community.home-assistant.io/t/rego-6xx-based-heat-pumps/986807

- 🔧 **Rego600 Heat Pump Controller Interface (SourceForge)**  
  Documentation and tools related to the Rego600/6xx communication interface, including protocol insights and serial communication details.  
  https://rago600.sourceforge.io/

- 💬 **openHAB Community – Rego 6xx Based Heat Pumps**  
  Community discussion and implementation details for connecting to Rego 6xx controllers. Includes practical setup examples and parameter access information.  
  https://community.openhab.org/t/new-binding-rego-6xx-based-heat-pumps/17219

---

## 🔌 Hardware Connection Summary

Most Rego 6xx controllers expose a service serial interface used for diagnostics and control.

Typical communication parameters:

- **Interface type:** TTL serial (⚠ not full RS232 voltage levels)
- **Baud rate:** 19200 bps  
- **Data format:** 8N1 (8 data bits, no parity, 1 stop bit)  
- **Protocol:** Proprietary polling-based protocol  

---

## ⚠ Disclaimer

This is an independent, personal project and is not affiliated with or endorsed by any manufacturer.

The software is provided "AS IS", without warranty of any kind. Use of this integration and connection to your heat pump controller is entirely at your own risk.

The author assumes no liability for any damage, malfunction, data loss, warranty voidance, or other consequences resulting from its use. You are solely responsible for verifying correct wiring, voltage levels, and configuration before connecting to your equipment.
