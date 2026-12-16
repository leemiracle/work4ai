<!-- source: DeepWiki mcp.deepwiki.com · repo matthias-bs/BresserWeatherSensorReceiver · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [README.md](README.md)
- [library.properties](library.properties)
- [package.json](package.json)
- [src/WeatherSensor.h](src/WeatherSensor.h)

</details>



The **BresserWeatherSensorReceiver** is an Arduino-compatible library designed to receive and decode radio signals from Bresser 868 MHz weather sensors. It abstracts the complexities of radio frequency (RF) communication and proprietary protocol decoding, providing a high-level interface for accessing environmental data such as temperature, humidity, wind speed, rainfall, and lightning strikes.

The library is built upon [RadioLib](https://github.com/jgromes/RadioLib) [package.json:22-22](), enabling support for a wide range of transceivers including CC1101, SX1276 (RFM95W), SX1262, and LR1121 [README.md:11-11]().

### Supported Sensors & Protocols
The library features a multi-stage decoding pipeline that automatically identifies the sensor type by attempting to decode incoming payloads against known Bresser protocols in a specific order: 7-in-1, 6-in-1, 5-in-1, Lightning, and Water Leakage [README.md:15-20]().

| Sensor Category | Protocol Used | Example Models (P/N) |
| :--- | :--- | :--- |
| **Weather Stations** | 5-in-1 / 6-in-1 / 7-in-1 | 7002510, 7002585, 7003300 [README.md:26-44]() |
| **Specialized Gauges** | 6-in-1 / 7-in-1 | 7002530 (Rain), 7002531 (Wind) [README.md:28-29]() |
| **Environmental** | 7-in-1 | 7009970 (PM), 7009977 (CO2), 7009978 (VOC) [README.md:32-39]() |
| **Safety & Utilities** | Specialized | 7009975 (Leakage), 7009976 (Lightning) [README.md:36-37]() |

---

### System Architecture
The library is structured into three primary layers: the **Hardware Abstraction Layer**, the **Core Processing Engine**, and **Post-Processing Modules**.

#### High-Level Data Flow
The following diagram illustrates how a physical radio signal is transformed into structured data within the `WeatherSensor` class.

**Diagram: Signal to Entity Mapping**
```mermaid
graph TD
    subgraph "Physical Layer"
        RF["868 MHz Radio Signal"]
    end

    subgraph "Hardware Space (RadioLib Interface)"
        RADIO["WeatherSensorReceiver::radio"]
        SPI_BUS["SPI Bus"]
    end

    subgraph "Code Entity Space (Core Library)"
        WS_CLASS["class WeatherSensor"]
        DECODER["decodeMessage()"]
        SLOTS["std::vector<Sensor> sensor_slots"]
    end

    RF --> RADIO
    RADIO -- "Raw Bits" --> SPI_BUS
    SPI_BUS -- "Payload" --> WS_CLASS
    WS_CLASS -- "Buffer" --> DECODER
    DECODER -- "Parsed Data" --> SLOTS
```
**Sources:** [src/WeatherSensor.h:110-112](), [src/WeatherSensor.h:102-102](), [README.md:11-11]()

---

### Key Capabilities

*   **Multi-Board Support:** Compatible with ESP32, ESP8266, and RP2040 architectures [.github/workflows/CI.yml:15-34]().
*   **Stateful Data Handling:** The `getData()` method buffers and combines fragmented messages (common in 6-in-1 protocols) to provide a complete data set [README.md:75-76]().
*   **Advanced Meteorological Metrics:** Includes a `WeatherUtils` module for calculating derived values like Dew Point, Heat Index, and Beaufort scale [src/WeatherSensor.h:51-51]().
*   **Persistence & Statistics:** Integrated modules for tracking rainfall history (hourly, daily, weekly) and lightning strike counts using RTC RAM or flash memory [README.md:83-84]().
*   **Integration Ready:** Extensive examples for MQTT (with Home Assistant Auto-Discovery), OLED displays, and SD card logging [README.md:86-97]().

---

### Library Subsystems

The library is organized into several logical units that manage the lifecycle of sensor data:

**Diagram: Subsystem Relationships**
```mermaid
graph LR
    subgraph "Ingestion"
        WS["WeatherSensor Class"]
        RAD["Radio Interface"]
    end

    subgraph "Processing"
        DEC["Protocol Decoders"]
        UTIL["WeatherUtils"]
    end

    subgraph "State Management"
        RAIN["RainGauge"]
        LIGHT["Lightning"]
    end

    RAD --> WS
    WS --> DEC
    DEC --> RAIN
    DEC --> LIGHT
    DEC -.-> UTIL
```
**Sources:** [src/WeatherSensor.h:48-62](), [README.md:15-20]()

#### 1. Hardware & Setup
Covers the physical wiring of transceivers and the software configuration required to initialize the radio on different MCU architectures.
*   For details, see [Getting Started & Build Setup](#1.1) and [Supported Hardware](#1.2).

#### 2. Core Architecture
The internal logic for managing the radio state machine, interrupt handling, and the decoding pipeline that converts bitstreams into the `sensor_t` data structure.

#### 3. Post-Processing & Persistence
Stateless decoders only provide instantaneous values. These modules maintain historical buffers to calculate trends (e.g., "rain in the last 24 hours") and handle counter overflows.

#### 4. Integration & Testing
Pre-built examples for connecting sensors to the IoT ecosystem and the automated test suite used to ensure decoding accuracy.

---
**Sources:** [README.md:1-102](), [src/WeatherSensor.h:1-143](), [package.json:1-36]()

---

