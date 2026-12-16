<!-- source: DeepWiki mcp.deepwiki.com · repo matthias-bs/BresserWeatherSensorReceiver · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [README.md](README.md)
- [docs/BUG_FIX_SIOF_SPICLASS.md](docs/BUG_FIX_SIOF_SPICLASS.md)
- [docs/MQTT_REFACTORING.md](docs/MQTT_REFACTORING.md)
- [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino](examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino)
- [examples/BresserWeatherSensorMQTTCustom/BresserWeatherSensorMQTTCustom.ino](examples/BresserWeatherSensorMQTTCustom/BresserWeatherSensorMQTTCustom.ino)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorDecoders.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorDecoders.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherUtils.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherUtils.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherUtils.h](examples/BresserWeatherSensorMQTTCustom/src/WeatherUtils.h)
- [examples/BresserWeatherSensorTest/BresserWeatherSensorTest.ino](examples/BresserWeatherSensorTest/BresserWeatherSensorTest.ino)
- [library.properties](library.properties)
- [package.json](package.json)
- [src/Lightning.cpp](src/Lightning.cpp)
- [src/Lightning.h](src/Lightning.h)
- [src/RainGauge.cpp](src/RainGauge.cpp)
- [src/RainGauge.h](src/RainGauge.h)
- [src/RollingCounter.cpp](src/RollingCounter.cpp)
- [src/WeatherSensor.h](src/WeatherSensor.h)
- [src/WeatherSensorCfg.h](src/WeatherSensorCfg.h)
- [src/WeatherSensorDecoders.cpp](src/WeatherSensorDecoders.cpp)
- [src/WeatherUtils.cpp](src/WeatherUtils.cpp)
- [src/WeatherUtils.h](src/WeatherUtils.h)
- [test/src/TestLightning.cpp](test/src/TestLightning.cpp)

</details>



This page provides a comprehensive reference for the technical terminology, hardware model identifiers, and architectural concepts used within the `BresserWeatherSensorReceiver` project. It serves as an onboarding guide for engineers to map physical sensor behavior to internal code entities.

## Sensor Model & Protocol Mapping

The library identifies Bresser sensors based on their radio protocol signatures. While many sensors share the same physical appearance, they utilize different bitstream encodings.

| Term | Description | Associated Decoder |
| :--- | :--- | :--- |
| **5-in-1 Protocol** | Legacy Bresser protocol. Transmits a single message type containing all data. | `decodeBresser5In1Payload()` [src/WeatherSensorDecoders.cpp:115-201]() |
| **6-in-1 Protocol** | Modern protocol that alternates between two message types: 1) Temp/Humi/Wind/Batt and 2) Wind/Rain. | `decodeBresser6In1Payload()` [src/WeatherSensorDecoders.cpp:213-437]() |
| **7-in-1 Protocol** | High-density protocol used by professional stations and specialized air quality sensors. | `decodeBresser7In1Payload()` [src/WeatherSensorDecoders.cpp:449-656]() |
| **Lightning Protocol** | Specific to the 7009976 sensor; handles strike counts and distance estimation. | `decodeBresserLightningPayload()` [src/WeatherSensorDecoders.cpp:668-735]() |
| **Leakage Protocol** | Specific to the 7009975 water leakage sensor. | `decodeBresserLeakagePayload()` [src/WeatherSensorDecoders.cpp:747-798]() |

**Sources:** [README.md:15-45](), [src/WeatherSensor.h:115-143]()

---

## Core System Entities

### WeatherSensor Class
The primary interface for the library. It manages the radio hardware abstraction (via `RadioLib`) and orchestrates the decoding pipeline.
*   **`begin()`**: Initializes the SPI bus and configures the radio chip (frequency, sync words, bitrate). [src/WeatherSensor.cpp:46-248]()
*   **`getData()`**: The high-level polling function. It attempts to fill sensor "slots" until a complete set of data (defined by `RX_STRATEGY`) is collected. [src/WeatherSensor.cpp:328-440]()
*   **`getMessage()`**: A low-level function that returns the very next valid radio packet received, regardless of completeness. [src/WeatherSensor.cpp:261-314]()

### Data Structures
*   **`sensor_t`**: A union-based structure used to store decoded data for a single sensor. The use of a `union` minimizes RAM usage by overlapping fields for different sensor types (e.g., `Weather`, `Lightning`, `AirPM`). [src/WeatherSensor.h:205-273]()
*   **`DecodeStatus`**: An enum returned by decoders to indicate the result of a packet process (e.g., `DECODE_OK`, `DECODE_DIG_ERR`, `DECODE_CHK_ERR`). [src/WeatherSensor.h:165-173]()

### Logical Architecture Data Flow
The following diagram illustrates how raw radio signals are transformed into structured `sensor_t` data.

**Diagram: Radio to Data Entity Mapping**
```mermaid
graph TD
    subgraph "Hardware Space"
        RF["Radio Signal (868MHz)"]
        CHIP["RADIO_CHIP (CC1101/SX1276/etc)"]
    end

    subgraph "Code Entity Space: WeatherSensor.cpp"
        WS_BEGIN["WeatherSensor::begin()"]
        WS_GET["WeatherSensor::getData()"]
        WS_MSG["WeatherSensor::getMessage()"]
    end

    subgraph "Logic Space: WeatherSensorDecoders.cpp"
        DISP["decodeMessage() Dispatcher"]
        D5["decodeBresser5In1Payload()"]
        D6["decodeBresser6In1Payload()"]
        D7["decodeBresser7In1Payload()"]
    end

    subgraph "Data Space: WeatherSensor.h"
        SLOT["sensor_t vector (slots)"]
    end

    RF --> CHIP
    CHIP -- "SPI / GDO0" --> WS_MSG
    WS_GET --> WS_MSG
    WS_MSG -- "Raw Buffer" --> DISP
    DISP --> D5 & D6 & D7
    D5 & D6 & D7 -- "Populates" --> SLOT
```
**Sources:** [src/WeatherSensor.cpp:261-314](), [src/WeatherSensor.h:110-112](), [src/WeatherSensorDecoders.cpp:63-103]()

---

## Post-Processing Concepts

### RollingCounter
A base class providing a circular buffer for tracking changes in sensor counters over time. It is used to calculate rates (e.g., "Rain per hour") even when the sensor only provides an "accumulated total."
*   **File:** [src/RollingCounter.h]() (Base class for `RainGauge` and `Lightning`)

### RainGauge Logic
Calculates meteorological rainfall statistics.
*   **`nvData_t`**: The non-volatile structure used to store rainfall history across deep sleep cycles. [src/RainGauge.h:74-95]()
*   **`pastHour()`**: Uses the history buffer to determine rainfall in the last 60 minutes. [src/RainGauge.cpp:401-460]()
*   **Overflow Handling**: Detects when the physical sensor counter wraps around (e.g., `WEATHER0_RAIN_OV = 1000mm`). [src/RainGauge.cpp:273-300]()

### Lightning Logic
Processes strike events and maintains history.
*   **`LIGHTNINGCOUNT_MAX_VALUE`**: The threshold (1600) at which the physical sensor counter resets to zero. [src/Lightning.h:46]()
*   **`qualityThreshold`**: A filter used in `pastHour()` to ensure statistics are only calculated if enough data points were successfully received in the time window. [src/Lightning.cpp:322-338]()

**Diagram: Post-Processing Data Persistence**
```mermaid
graph LR
    subgraph "Input"
        S_DATA["sensor_t::Weather.rain_mm"]
        L_DATA["sensor_t::Lightning.strike_count"]
    end

    subgraph "Processing Classes"
        RG["RainGauge Class"]
        LG["Lightning Class"]
    end

    subgraph "Storage Entities"
        PREFS["Preferences (Flash)"]
        RTC["RTC_DATA_ATTR (RAM)"]
    end

    S_DATA --> RG
    L_DATA --> LG
    RG -- "update()" --> PREFS
    RG -- "update()" --> RTC
    LG -- "update()" --> PREFS
    LG -- "update()" --> RTC
```
**Sources:** [src/RainGauge.cpp:76-94](), [src/Lightning.cpp:82-95](), [src/WeatherSensorCfg.h:119-132]()

---

## Embedded & Radio Terminology

*   **CC1101 / SX1276 / SX1262 / LR1121**: Supported Sub-GHz radio transceiver chips. The library uses `RADIO_CHIP` as a generic define to handle these via RadioLib. [src/WeatherSensorCfg.h:5-11]()
*   **De-whitening**: A process used in the 6-in-1 and 7-in-1 decoders to reverse the data scrambling applied by the transmitter for better DC balance. [src/WeatherSensorDecoders.cpp:234-245]()
*   **LFSR-16**: Linear Feedback Shift Register used for data integrity checks in the 5-in-1 protocol. [src/WeatherSensorDecoders.cpp:126-140]()
*   **Sync Word**: A specific byte sequence (`0xAA 2D` or `0xD4`) used by the radio hardware to detect the start of a Bresser packet. [src/WeatherSensor.cpp:131-140]()
*   **LWT (Last Will and Testament)**: An MQTT feature used in the integration examples to signal when the receiver has gone "offline" unexpectedly. [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:41-57]()
*   **Deep Sleep**: A power-saving mode where the MCU is powered down. The library supports retaining rain and lightning stats during this state using `RTC_DATA_ATTR` or `Preferences`. [src/WeatherSensorCfg.h:119-132]()

**Sources:** [README.md:11](), [src/WeatherSensor.cpp:46-248](), [src/WeatherSensorDecoders.cpp:213-437]()