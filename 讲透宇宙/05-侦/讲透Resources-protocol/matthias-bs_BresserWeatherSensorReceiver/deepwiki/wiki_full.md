# Page: Overview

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

# Page: Getting Started & Build Setup

# Getting Started & Build Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.md](BUILD.md)
- [DEBUG_OUTPUT.md](DEBUG_OUTPUT.md)
- [ESP8266_WeMos_D1-Mini_pinout_cc1101_v2.pdf](ESP8266_WeMos_D1-Mini_pinout_cc1101_v2.pdf)
- [examples/BresserWeatherSensorMQTTCustom/src/InitBoard.cpp](examples/BresserWeatherSensorMQTTCustom/src/InitBoard.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/InitBoard.h](examples/BresserWeatherSensorMQTTCustom/src/InitBoard.h)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorConfig.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorConfig.cpp)
- [src/InitBoard.cpp](src/InitBoard.cpp)
- [src/InitBoard.h](src/InitBoard.h)
- [src/WeatherSensorCfg.h](src/WeatherSensorCfg.h)
- [src/WeatherSensorConfig.cpp](src/WeatherSensorConfig.cpp)

</details>



This guide provides a comprehensive walkthrough for setting up the **BresserWeatherSensorReceiver** library. It covers installation, hardware configuration via `WeatherSensorCfg.h`, wiring requirements for radio transceivers, and the process for compiling your first sketch.

## Installation and Dependencies

The library is available via the Arduino Library Manager. To ensure a successful build, follow these steps:

1.  **Library Manager**: Search for `BresserWeatherSensorReceiver` and install the latest version [BUILD.md:9-11]().
2.  **Dependencies**: When prompted, select **"Install all"** to include required dependencies such as `RadioLib` and `ArduinoJson` [BUILD.md:13-15]().
3.  **Board Manager**: Ensure the appropriate board URL (e.g., for ESP32 or ESP8266) is configured in the Arduino IDE Preferences [BUILD.md:5-7]().

### Build Data Flow
The following diagram illustrates how configuration flows from the user-defined header files into the core library entities.

**Configuration Data Flow**
```mermaid
graph TD
    subgraph "User Configuration Space"
        A["WeatherSensorCfg.h"]
        B["secrets.h / Sketch Defines"]
    end

    subgraph "Code Entity Space"
        C["WeatherSensor Class"]
        D["RadioLib Transceiver Instance"]
        E["Preferences (NVS)"]
    end

    A -- "MAX_SENSORS_DEFAULT" --> C
    A -- "PIN_RECEIVER_CS/IRQ/RST" --> D
    A -- "RAINGAUGE_USE_PREFS" --> E
    C -- "initList()" --> E
    B -- "SSID/MQTT_HOST" --> F["MQTT Client"]
```
Sources: [src/WeatherSensorCfg.h:89-131](), [src/WeatherSensorConfig.cpp:57-60](), [BUILD.md:75-95]()

---

## Hardware Configuration

Hardware-specific settings are managed in `src/WeatherSensorCfg.h`. This file contains definitions for radio modules, pin mappings, and sensor filtering.

### Radio Module Selection
You must enable the driver for your specific transceiver by uncommenting the corresponding define:
*   `USE_CC1101`: For TI CC1101 modules [BUILD.md:32]().
*   `USE_SX1276`: For Semtech SX1276 or RFM95W modules [BUILD.md:33]().
*   `USE_SX1262`: For newer Semtech SX1262 modules (e.g., Heltec V3) [src/WeatherSensorCfg.h:51]().

### Pin Mapping
The library includes pre-defined pin configurations for many popular boards (TTGO LoRa32, Heltec WiFi LoRa 32, Adafruit Feather, etc.) [src/WeatherSensorCfg.h:138-155](). If your board is not listed, you must manually define the SPI and control pins:

| Pin Function | Description | Default (ESP32) | Default (ESP8266) |
| :--- | :--- | :--- | :--- |
| `PIN_RECEIVER_CS` | SPI Chip Select | 27 | 15 |
| `PIN_RECEIVER_IRQ` | GDO0 (CC1101) / DIO0 (SX127x) | 21 | 4 |
| `PIN_RECEIVER_GPIO` | GDO2 (CC1101) / DIO1 (SX127x) | 33 | 5 |
| `PIN_RECEIVER_RST` | Reset Pin | 32 | 2 |

Sources: [BUILD.md:50-73](), [src/WeatherSensorCfg.h:138-155]()

---

## Software Configuration

### Sensor Filtering
The library allows you to filter which sensors are processed to save memory and processing time.
*   **Include List**: If `SENSOR_IDS_INC` is populated, only these IDs are accepted [src/WeatherSensorCfg.h:96]().
*   **Exclude List**: IDs in `SENSOR_IDS_EXC` are explicitly ignored [src/WeatherSensorCfg.h:92]().
*   **Max Sensors**: `MAX_SENSORS_DEFAULT` defines the size of the internal sensor data vector [src/WeatherSensorCfg.h:89]().

### Data Persistence
For sensors with accumulated counters (Rain and Lightning), the library can persist data during deep sleep.
*   `RAINGAUGE_USE_PREFS`: Uses the `Preferences` library (NVS) to store rainfall data [src/WeatherSensorCfg.h:125]().
*   `LIGHTNING_USE_PREFS`: Uses `Preferences` for lightning strike data [src/WeatherSensorCfg.h:126]().
*   If these are commented out on ESP32, the library attempts to use RTC RAM instead [src/WeatherSensorCfg.h:121]().

---

## Debug Output Configuration

The library uses the standard Arduino logging macros (`log_d`, `log_e`, etc.). Configuration varies by platform.

### ESP32 Setup
1.  Open **Tools -> Core Debug Level** in the Arduino IDE [DEBUG_OUTPUT.md:13-15]().
2.  Select **Debug** or **Verbose** to see the radio initialization and packet decoding details [DEBUG_OUTPUT.md:15-17]().

### ESP8266 Setup
1.  Select the **Debug Port** (usually `Serial`) [DEBUG_OUTPUT.md:31-33]().
2.  The debug level can be overridden in `WeatherSensorCfg.h` by defining `CORE_DEBUG_LEVEL` [DEBUG_OUTPUT.md:35-38]().

---

## Compiling the First Sketch

### Initialization Sequence
When `WeatherSensor::begin()` is called, the library performs board-specific initialization and configures the radio.

**System Initialization Sequence**
```mermaid
sequenceDiagram
    participant S as Sketch (setup)
    participant B as InitBoard.cpp
    participant W as WeatherSensor Class
    participant R as RadioLib (Driver)

    S->>B: initBoard()
    Note over B: Configures Power/Display<br/>(M5Stack/PowerFeather)
    S->>W: begin()
    W->>W: initList(sensor_ids_inc)
    Note over W: Loads filters from Preferences
    W->>R: begin()
    R-->>W: Status Code
    W->>R: setFrequency()
    W->>R: setSyncWord(0xAA2D)
```
Sources: [src/InitBoard.cpp:54-72](), [src/WeatherSensorConfig.cpp:56-60](), [src/WeatherSensor.cpp:145-180]()

### Steps to Compile
1.  Open the example via **File -> Examples -> BresserWeatherSensorReceiver -> BresserWeatherSensorBasic** [BUILD.md:17-19]().
2.  Modify `WeatherSensorCfg.h` within the library folder or the sketch folder to match your transceiver type (`USE_CC1101` vs `USE_SX1276`) [BUILD.md:25-34]().
3.  Click **Verify/Compile**. Because the library examples are read-only, the IDE will prompt you to save a copy in your local sketchbook [BUILD.md:110-112]().

Sources: [BUILD.md:1-117](), [DEBUG_OUTPUT.md:1-41](), [src/WeatherSensorCfg.h:1-136]()

---

# Page: Supported Hardware

# Supported Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensor.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensor.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h)
- [library.properties](library.properties)
- [package.json](package.json)
- [src/WeatherSensor.cpp](src/WeatherSensor.cpp)
- [src/WeatherSensorCfg.h](src/WeatherSensorCfg.h)

</details>



The `BresserWeatherSensorReceiver` library is designed to be cross-platform, supporting a variety of microcontrollers and sub-GHz radio transceivers. It abstracts hardware differences through a unified interface, allowing the same decoding logic to run on diverse hardware configurations [src/WeatherSensor.cpp:5-16]().

## Microcontroller Support

The library officially supports three major architectures: **ESP32**, **ESP8266**, and **RP2040** [library.properties:10-10](). These platforms are validated via a CI matrix that ensures compatibility across various board variants [ .github/workflows/CI.yml:15-35]().

### Supported Architectures and FQBNs

| Architecture | Example Boards | FQBN Identifier |
| :--- | :--- | :--- |
| **ESP32** | Generic ESP32, FireBeetle, TTGO LoRa32, Heltec V3, LilyGo T3-S3 | `esp32:esp32:esp32` |
| **ESP8266** | Generic ESP8266 | `esp8266:esp8266:generic` |
| **RP2040** | Adafruit Feather RP2040 | `rp2040:rp2040:adafruit_feather` |

Sources: [library.properties:10-10](), [.github/workflows/CI.yml:15-35]()

## Radio Transceiver Support

The library utilizes the `RadioLib` framework to interface with several FSK-capable radio modules [package.json:22-22](). Each transceiver has specific pin requirements and initialization sequences handled within `WeatherSensor::begin()` [src/WeatherSensor.cpp:200-350]().

### Supported Transceivers
*   **CC1101**: A low-cost sub-1GHz transceiver.
*   **SX1276 / RFM95W**: Common LoRa transceivers used in FSK mode for Bresser sensors.
*   **SX1262**: Newer LoRa transceiver with improved power consumption.
*   **LR1121**: Advanced transceiver supporting multi-band (Sub-GHz, 2.4GHz, Sat) [src/WeatherSensor.cpp:105-105]().

### Implementation Flow: Radio Abstraction
The following diagram illustrates how the `WeatherSensor` class interacts with the `RadioLib` entities.

**Radio Interface Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        WS["WeatherSensor Class"]
        RL["RadioLib Namespace"]
        WS_B["WeatherSensor::begin()"]
        WS_GM["WeatherSensor::getMessage()"]
    end

    subgraph "Hardware Abstraction"
        CC["CC1101 Instance"]
        SX127X["SX127x Instance"]
        SX126X["SX126x Instance"]
        LR["LR1121 Instance"]
    end

    WS --> WS_B
    WS --> WS_GM
    WS_B --> RL
    RL --> CC
    RL --> SX127X
    RL --> SX126X
    RL --> LR
    WS_GM --> RL
```
Sources: [src/WeatherSensor.cpp:5-16](), [src/WeatherSensor.cpp:113-113](), [src/WeatherSensor.cpp:200-350]()

## Pin Mappings and Configuration

Hardware-specific configurations, including SPI pins and radio control lines (NSS, DIO0/DIO1, RST), are defined in `WeatherSensorCfg.h`. The library uses preprocessor macros to detect the board selected in the Arduino IDE and apply the correct mapping [src/WeatherSensorCfg.h:138-160]().

### Example Pin Definitions (TTGO LoRa32 V2.1)
For the `ARDUINO_TTGO_LoRa32_v21new` board, the following pins are automatically assigned:
*   **SCK**: 5, **MISO**: 19, **MOSI**: 27
*   **NSS**: 18, **RST**: 23, **BUSY/DIO1**: 26

Sources: [src/WeatherSensorCfg.h:154-160](), [src/WeatherSensor.cpp:115-116]()

### Advanced Hardware Features

#### SPI Bus Selection (ESP32)
On ESP32 platforms, the library supports selecting a specific SPI bus (e.g., VSPI or HSPI) to avoid conflicts with other peripherals [src/WeatherSensor.cpp:115-115](). This is particularly important for boards like the **LilyGo T3 S3**, where the radio is connected to a specific SPI interface [src/WeatherSensor.cpp:114-114]().

#### Front-End Module (FEM) and RF Switch Control
Certain boards require explicit control of RF switches or Front-End Modules (FEM) to route the signal between the antenna and the transceiver:
*   **LilyGo T3 S3 (LR1121)**: Configures RF switches and TCXO voltage [src/WeatherSensor.cpp:106-106]().
*   **Heltec WiFi LoRa 32 (V4)**: Requires RF switch and TCXO configuration for proper reception [src/WeatherSensor.cpp:117-117]().
*   **Seeed Studio XIAO ESP32S3 (Wio-SX1262)**: Configures TCXO voltage to 1.7V for the SX1262 module [src/WeatherSensor.cpp:110-112]().

**Hardware Initialization Sequence**
```mermaid
sequenceDiagram
    participant App as "Sketch (setup)"
    participant WS as "WeatherSensor::begin()"
    participant SPI as "SPI Bus (ESP32/RP2040)"
    participant Radio as "RadioLib Module"
    participant FEM as "RF Switch / TCXO"

    App->>WS: begin()
    WS->>SPI: begin(SCK, MISO, MOSI)
    WS->>Radio: radio.begin()
    alt Board has FEM/TCXO
        WS->>FEM: setRfSwitch() / setTCXO()
    end
    WS->>Radio: setFrequency(), setBitRate()
    WS->>Radio: startReceive()
```
Sources: [src/WeatherSensor.cpp:200-350](), [src/WeatherSensor.cpp:106-112]()

### Power Management
For battery-operated devices like the **ESP32-S3 PowerFeather**, the library includes logic to enable the 3.3V power supply for external FeatherWings [src/WeatherSensor.cpp:90-90](). Additionally, the `WeatherSensor::sleep()` function is provided to put the radio transceiver into a low-power state during microcontroller deep sleep [src/WeatherSensor.cpp:81-81]().

---

# Page: Core Library Architecture

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/WeatherSensor.cpp](src/WeatherSensor.cpp)
- [src/WeatherSensor.h](src/WeatherSensor.h)

</details>



The **BresserWeatherSensorReceiver** library is designed as a modular framework for receiving, decoding, and processing radio signals from various Bresser weather sensors. It abstracts the complexities of radio hardware management and proprietary protocol decoding into a high-level interface.

The architecture is divided into four primary functional areas:
1.  **Radio Management**: Low-level abstraction of SPI-based transceivers (CC1101, SX1276, SX1262, etc.).
2.  **Decoding Pipeline**: A bit-stream processing engine that validates data integrity and extracts physical metrics.
3.  **Data Modeling**: Unified structures and filtering logic for managing multiple sensor types.
4.  **Meteorological Processing**: Utility functions for calculating derived metrics like Dew Point or Heat Index.

### System Component Overview

The following diagram illustrates the data flow from the physical radio transceiver to the application-level data structures.

**Data Flow: Radio to Application**
```mermaid
graph TD
    subgraph "Hardware Layer"
        [RadioTransceiver] -- "RF Signal" --> [SPI_Bus]
    end

    subgraph "Radio Abstraction (WeatherSensor.cpp)"
        [SPI_Bus] --> [WeatherSensor::getMessage]
        [WeatherSensor::getMessage] --> [RadioLib_Interface]
        [RadioLib_Interface] --> [Raw_Payload_Buffer]
    end

    subgraph "Decoding Pipeline (WeatherSensorDecoders.cpp)"
        [Raw_Payload_Buffer] --> [decodeMessage]
        [decodeMessage] --> [CRC_Checksum_Validation]
        [CRC_Checksum_Validation] --> [Protocol_Specific_Decoders]
        [Protocol_Specific_Decoders] --> [findSlot]
    end

    subgraph "Data Space (WeatherSensor.h)"
        [findSlot] --> [sensor_t_Vector]
        [sensor_t_Vector] --> [sensor_t_Union]
    end

    [sensor_t_Union] -- "Raw Data" --> [WeatherUtils]
    [WeatherUtils] -- "Derived Metrics" --> [Application_Code]
```
Sources: [src/WeatherSensor.cpp:127-140](), [src/WeatherSensorDecoders.cpp:1-50](), [src/WeatherSensor.h:115-143]()

---

### Core Components

#### 1. WeatherSensor Class & Radio Interface
The `WeatherSensor` class is the central coordinator. It manages the lifecycle of the radio module, including initialization (`begin()`), power management (`sleep()`), and the interrupt-driven reception loop. It utilizes **RadioLib** to provide a consistent interface across different transceiver hardware.
*   **Key Responsibilities**: SPI bus management, frequency calibration, and message buffering.
*   **For details, see [WeatherSensor Class & Radio Interface](#2.1)**.

#### 2. Protocol Decoders
The library implements a multi-stage decoding pipeline in `WeatherSensorDecoders.cpp`. When a raw message is received, the `decodeMessage()` dispatcher routes the payload through various decoders (5-in-1, 6-in-1, 7-in-1, etc.). It handles complex tasks such as de-whitening bitstreams and validating integrity via CRC16 or LFSR-16 algorithms.
*   **Key Responsibilities**: Bit manipulation, checksum verification, and sensor ID extraction.
*   **For details, see [Protocol Decoders](#2.2)**.

#### 3. Sensor Data Structures & Filtering
Data is stored in a `std::vector` of `Sensor` objects. Each sensor's data is represented by the `sensor_t` union, which optimizes memory by overlaying different sensor types (e.g., Lightning, Soil, or Weather) in the same memory space. The system includes robust filtering logic to include or exclude specific sensor IDs.
*   **Key Responsibilities**: Memory-efficient data storage, runtime configuration, and ID filtering.
*   **For details, see [Sensor Data Structures & Filtering](#2.3)**.

#### 4. WeatherUtils — Derived Calculations
Raw sensor data (temperature, humidity, wind speed) is often insufficient for advanced meteorological analysis. `WeatherUtils` provides standardized implementations for calculating derived values such as Beaufort scale, Wind Chill, and Perceived Temperature.
*   **Key Responsibilities**: Mathematical conversions and meteorological formulas.
*   **For details, see [WeatherUtils — Derived Meteorological Calculations](#2.4)**.

---

### Entity Mapping: Logic to Code

This diagram maps high-level architectural concepts to their specific implementations in the C++ source code.

**Entity Mapping Diagram**
```mermaid
classDiagram
    class WeatherSensor {
        +begin()
        +getMessage()
        +getData()
        -sensor_t sensor
        -std::vector~Sensor~ sensor_vector
    }
    
    class Decoders {
        <<WeatherSensorDecoders.cpp>>
        +decodeMessage()
        +decodeBresser6In1Payload()
        +decodeBresser7In1Payload()
    }

    class DataStructures {
        <<WeatherSensor.h>>
        +struct sensor_t
        +union s_data
        +SENSOR_TYPE_WEATHER0
    }

    class Utils {
        <<WeatherUtils.cpp>>
        +calcDewPoint()
        +windspeed_ms_to_bft()
    }

    WeatherSensor ..> Decoders : calls
    Decoders ..> DataStructures : populates
    WeatherSensor --> DataStructures : manages
    DataStructures <.. Utils : processes
```
Sources: [src/WeatherSensor.h:234-315](), [src/WeatherSensor.cpp:142-160](), [src/WeatherUtils.h:45-70]()

### Summary Table of Core Modules

| Module | File(s) | Primary Purpose |
| :--- | :--- | :--- |
| **Radio Control** | `WeatherSensor.cpp/h` | Hardware abstraction, SPI, and RX interrupts. |
| **Decoders** | `WeatherSensorDecoders.cpp` | Validating and parsing raw radio frames. |
| **Data Models** | `WeatherSensor.h` | `sensor_t` structures and `SENSOR_TYPE_*` definitions. |
| **Config** | `WeatherSensorConfig.cpp` | Runtime management of sensor lists and filters. |
| **Meteorology** | `WeatherUtils.cpp/h` | Unit conversions and derived weather indices. |

Sources: [src/WeatherSensor.cpp:97-101](), [src/WeatherSensor.h:131-143]()

---

# Page: WeatherSensor Class & Radio Interface

# WeatherSensor Class & Radio Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensor.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensor.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensor.h](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensor.h)
- [src/WeatherSensor.cpp](src/WeatherSensor.cpp)
- [src/WeatherSensor.h](src/WeatherSensor.h)

</details>



The `WeatherSensor` class is the central coordinator of the BresserWeatherSensorReceiver library. It manages the physical radio hardware interface via RadioLib, handles interrupt-driven packet reception, and maintains the internal storage for decoded sensor data.

## Class Architecture & Data Flow

The `WeatherSensor` class abstracts the complexities of the radio transceiver and the multi-step decoding process. It manages a vector of `Sensor` structures, which act as "slots" for different physical devices discovered during operation [src/WeatherSensor.h:312-313]().

### Code Entity Mapping

The following diagram illustrates the relationship between the `WeatherSensor` class and the underlying hardware/data entities.

**WeatherSensor Component Mapping**
```mermaid
graph TD
    subgraph "WeatherSensor Class"
        WS["WeatherSensor"]
        SLOTS["std::vector&lt;Sensor&gt; sensor"]
        MSG_BUF["uint8_t msgBuf[MSG_BUF_SIZE]"]
    end

    subgraph "Radio Interface (Namespace WeatherSensorReceiver)"
        RAD["RADIO_CHIP radio"]
        INT["setFlag() Interrupt Service Routine"]
    end

    subgraph "Hardware"
        SPI["SPI Bus (HSPI/VSPI/Custom)"]
        GDO0["GDO0/DIO0/DIO1 Interrupt Pin"]
    end

    WS -- "manages" --> SLOTS
    WS -- "initializes" --> RAD
    RAD -- "communicates via" --> SPI
    GDO0 -- "triggers" --> INT
    INT -- "sets" --> WS
    WS -- "reads from" --> MSG_BUF
```
Sources: [src/WeatherSensor.h:110-112](), [src/WeatherSensor.h:258-260](), [src/WeatherSensor.h:312-313](), [src/WeatherSensor.cpp:127-129]()

## Radio Interface Management

The library supports multiple transceivers (CC1101, SX1276, SX1262, LR1121) through a unified `radio` object defined in the `WeatherSensorReceiver` namespace [src/WeatherSensor.h:110-112]().

### Initialization and SPI Bus
The `begin()` function handles the hardware-specific setup, including SPI bus selection and radio configuration [src/WeatherSensor.cpp:153-154](). On ESP32 platforms, it supports custom SPI bus assignment [src/WeatherSensor.cpp:164-171]().

Key initialization steps:
1.  **Hardware Reset**: Calls `radioReset()` to cycle the reset pin if defined [src/WeatherSensor.cpp:157]().
2.  **Radio Initialization**: Configures frequency (868.3 MHz), bandwidth, and bit rate based on the selected chip [src/WeatherSensor.cpp:218-350]().
3.  **Sync Word Strategy**: The receiver uses a dual-stage sync word strategy. It initially looks for `0xAA 2D` (the standard Bresser preamble/sync). However, because different Bresser protocols use different subsequent bytes, the library often relies on the radio to trigger on `0xAA 2D` and then processes the "payload" starting with the next byte (often `0xD4`) in software or via secondary sync configuration [src/WeatherSensor.cpp:232-234]().

### Interrupt-Driven Reception
Reception is non-blocking and interrupt-driven.
*   **`setFlag()`**: A static member function used as an Interrupt Service Routine (ISR) that sets a volatile flag when the radio detects a valid preamble/sync word [src/WeatherSensor.h:318]().
*   **`getMessage()`**: Polled in the main loop. It checks the interrupt flag, reads the raw data from the radio FIFO into `msgBuf`, and initiates the decoding pipeline [src/WeatherSensor.cpp:705-720]().

Sources: [src/WeatherSensor.cpp:153-400](), [src/WeatherSensor.cpp:705-725](), [src/WeatherSensor.h:318]()

## Core Methods

| Method | Description |
| :--- | :--- |
| `begin()` | Initializes SPI, pins, radio registers, and sensor filters [src/WeatherSensor.cpp:153](). |
| `getData()` | High-level API. Waits for a complete set of data (defined by `rx_flags`) or a timeout [src/WeatherSensor.cpp:515](). |
| `getMessage()` | Low-level API. Checks if a single radio packet has been received and calls decoders [src/WeatherSensor.cpp:705](). |
| `sleep()` | Puts the radio transceiver into low-power standby or sleep mode [src/WeatherSensor.cpp:1034](). |
| `radioReset()` | Performs a hardware reset of the radio module via the RESET pin [src/WeatherSensor.cpp:1016](). |

Sources: [src/WeatherSensor.cpp:153](), [src/WeatherSensor.cpp:515](), [src/WeatherSensor.cpp:705](), [src/WeatherSensor.cpp:1016](), [src/WeatherSensor.cpp:1034]()

## Sensor Slot Management

The library maintains a `std::vector<Sensor> sensor` to store data from multiple physical transmitters [src/WeatherSensor.h:313]().

### Data Flow: Reception to Slot
When a message is received, the `WeatherSensor` logic follows this path:
1.  **Capture**: `radio.readData()` fills `msgBuf` [src/WeatherSensor.cpp:746]().
2.  **Dispatch**: `decodeMessage()` is called to identify the protocol [src/WeatherSensor.cpp:777]().
3.  **Filtering**: The `Sensor` ID is checked against `sensor_ids_inc` (include) and `sensor_ids_exc` (exclude) lists [src/WeatherSensor.cpp:862-870]().
4.  **Slot Assignment**: `findSlot()` searches for an existing entry in the vector with a matching ID and Type. If not found, and space permits, a new slot is allocated [src/WeatherSensor.cpp:858-860]().

**Message Processing Flow**
```mermaid
sequenceDiagram
    participant R as Radio Hardware
    participant WS as WeatherSensor::getMessage()
    participant D as WeatherSensorDecoders
    participant V as sensor vector

    R->>WS: Interrupt (GDO0/DIO1)
    WS->>R: readData(msgBuf)
    WS->>D: decodeMessage(msgBuf)
    D-->>WS: DecodeStatus & Sensor Data
    WS->>WS: findSlot(ID, Type)
    alt Slot Exists
        WS->>V: Update Slot Data
    else New Sensor
        WS->>V: push_back(New Sensor)
    end
    WS-->>WS: update rx_flags (DATA_TYPE_*)
```
Sources: [src/WeatherSensor.cpp:746-777](), [src/WeatherSensor.cpp:858-870](), [src/WeatherSensor.h:313]()

## Power Management
The library provides a `sleep()` method that transitions the radio to a low-power state. This is critical for battery-operated ESP32/ESP8266 nodes. When `sleep()` is called, the radio is instructed to enter the state defined by `RADIOLIB_SOLO_EXIT_STATUS` or equivalent power-down modes supported by the specific chip [src/WeatherSensor.cpp:1034-1052]().

Sources: [src/WeatherSensor.cpp:1034-1052]()

---

# Page: Protocol Decoders

# Protocol Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorDecoders.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorDecoders.cpp)
- [examples/BresserWeatherSensorTest/BresserWeatherSensorTest.ino](examples/BresserWeatherSensorTest/BresserWeatherSensorTest.ino)
- [src/WeatherSensor.h](src/WeatherSensor.h)
- [src/WeatherSensorCfg.h](src/WeatherSensorCfg.h)
- [src/WeatherSensorDecoders.cpp](src/WeatherSensorDecoders.cpp)

</details>



The Protocol Decoders module is responsible for transforming raw bitstreams received by the radio hardware into structured meteorological and sensor data. It handles multiple Bresser-specific transmission formats, data integrity validation, and sensor identity management.

## Message Dispatcher

The entry point for all decoding logic is `decodeMessage()`. This function acts as a dispatcher, attempting to decode the raw message buffer against enabled decoders in a prioritized sequence.

### Execution Flow
1. **Decoder Selection**: It checks the `enDecoders` bitmask to see which decoders are active [src/WeatherSensorDecoders.cpp:154-199]().
2. **Sequential Attempt**: It tries decoders in the following order: 7-in-1, 6-in-1, 5-in-1, Lightning, and Leakage [src/WeatherSensorDecoders.cpp:153-201]().
3. **Short-Circuit Logic**: If a decoder returns `DECODE_OK`, `DECODE_FULL`, or `DECODE_SKIP`, the process stops and returns that status [src/WeatherSensorDecoders.cpp:156-161]().

### DecodeStatus Codes
| Code | Meaning |
| :--- | :--- |
| `DECODE_OK` | Message decoded successfully and stored/updated in a slot [src/WeatherSensor.h:193](). |
| `DECODE_INVALID` | Data integrity check (CRC/Checksum) failed or format mismatch [src/WeatherSensor.h:194](). |
| `DECODE_FULL` | Valid message, but no free slots available in the sensor array [src/WeatherSensor.h:195](). |
| `DECODE_SKIP` | Valid message, but the Sensor ID is in the exclusion list [src/WeatherSensor.h:196](). |

**Sources:** [src/WeatherSensorDecoders.cpp:149-203](), [src/WeatherSensor.h:192-197]()

---

## Data Integrity Mechanisms

Bresser protocols employ various methods to ensure data has not been corrupted during transmission.

### 1. LFSR-16 (Linear Feedback Shift Register)
Used primarily by the 6-in-1 and 7-in-1 protocols to "de-whiten" the data. The sensors use a pseudo-random sequence to randomize the data for better transmission characteristics. The receiver applies the same LFSR sequence to recover the original bytes [src/WeatherSensorDecoders.cpp:495-509]().

### 2. CRC16
A 16-bit Cyclic Redundancy Check is used in the 6-in-1 and 7-in-1 protocols. The implementation uses the polynomial `0x8005` (CCITT-16) [src/WeatherSensor.cpp:478-496]().

### 3. Additive Checksum
The 5-in-1 protocol uses a simpler checksum where the value is the count of set bits (population count) within specific byte ranges of the message [src/WeatherSensorDecoders.cpp:212]().

### 4. BCD (Binary Coded Decimal) Decoding
Many fields (like temperature and humidity) are encoded as BCD. The decoders convert these nibbles into standard integers or floats [src/WeatherSensorDecoders.cpp:322-324]().

**Sources:** [src/WeatherSensorDecoders.cpp:212-324](), [src/WeatherSensor.cpp:478-496]()

---

## Decoder Implementations

### Bresser 5-in-1 Decoder
*   **Target**: 5-in-1 Weather Stations (e.g., PN 7002510).
*   **Logic**: Validates by checking if the first 13 bytes are the bitwise inverse of the subsequent 13 bytes [src/WeatherSensorDecoders.cpp:206-220]().
*   **Data**: Wind speed, wind direction, temperature, humidity, and rain [src/WeatherSensorDecoders.cpp:210-211]().

### Bresser 6-in-1 Decoder
*   **Target**: 6-in-1 Stations, Soil Moisture, Pool Thermometers, and High-Precision Thermo-Hygro sensors [src/WeatherSensor.h:117-123]().
*   **Logic**: Uses de-whitening and a Digest (CRC) check. It identifies the sensor type via a `type` field in the payload [src/WeatherSensorDecoders.cpp:484-520]().
*   **Special Handling**: Includes logic for negative temperatures using sign-magnitude or two's complement depending on the specific model [src/WeatherSensorDecoders.cpp:575-585]().

### Bresser 7-in-1 Decoder
*   **Target**: 7-in-1 Stations (PN 7003300), PM2.5/PM10, CO2, and HCHO/VOC sensors [src/WeatherSensor.h:119-128]().
*   **Logic**: Similar to 6-in-1 but with a different payload structure and additional fields for UV index and Light Intensity [src/WeatherSensorDecoders.cpp:846-860]().

### Bresser Lightning & Leakage
*   **Lightning**: Decodes strike count and distance (km) [src/WeatherSensorDecoders.cpp:1113-1130]().
*   **Leakage**: Decodes a simple binary alarm state (leak detected or not) [src/WeatherSensorDecoders.cpp:1210-1225]().

**Sources:** [src/WeatherSensorDecoders.cpp:206-1225](), [src/WeatherSensor.h:115-144]()

---

## Slot Management and Filtering

The `findSlot()` function manages how decoded data is stored in the `sensor` vector.

### Logical Flow of `findSlot()`
1.  **Exclude List**: If the ID is in `sensor_ids_exc`, return `DECODE_SKIP` [src/WeatherSensorDecoders.cpp:75-83]().
2.  **Include List**: If `sensor_ids_inc` is not empty and the ID is NOT present, return `DECODE_SKIP` [src/WeatherSensorDecoders.cpp:86-103]().
3.  **Update Existing**: If the ID matches a `valid` entry in the `sensor` vector, return that index [src/WeatherSensorDecoders.cpp:119-123]().
4.  **Allocate New**: If the ID is new, find the first entry where `valid == false` [src/WeatherSensorDecoders.cpp:113-116]().
5.  **Overflow**: If no slots are available, return `DECODE_FULL` [src/WeatherSensorDecoders.cpp:143]().

### Decoder Data Flow Diagram

The following diagram illustrates the transformation from a raw `msg` buffer to a `sensor_t` structure.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Radio Signal"] --> B["Bitstream"]
    end

    subgraph "Code Entity Space"
        B --> C["WeatherSensor::decodeMessage()"]
        C --> D{"enDecoders Mask"}
        D -- "7IN1" --> E["decodeBresser7In1Payload()"]
        D -- "6IN1" --> F["decodeBresser6In1Payload()"]
        D -- "5IN1" --> G["decodeBresser5In1Payload()"]
        
        E --> H["LFSR-16 De-whitening"]
        F --> H
        
        H --> I["CRC16 / Checksum Validation"]
        G --> I
        
        I -- "Valid" --> J["WeatherSensor::findSlot()"]
        J -- "Slot Found" --> K["Update sensor_t struct"]
        K --> L["Set sensor[slot].valid = true"]
    end
```
**Sources:** [src/WeatherSensorDecoders.cpp:70-203](), [src/WeatherSensor.h:102-112]()

---

## Code Entity Association

This diagram maps the functional requirements of decoding to specific code entities.

```mermaid
classDiagram
    class WeatherSensor {
        +vector~sensor_t~ sensor
        +decodeMessage(msg, size) DecodeStatus
        +findSlot(id, status) int
        -decodeBresser5In1Payload()
        -decodeBresser6In1Payload()
        -decodeBresser7In1Payload()
        -decodeBresserLightningPayload()
        -decodeBresserLeakagePayload()
    }

    class DataIntegrity {
        <<Utility>>
        +crc16(data, len) uint16_t
        +lfsr_digest(data, len)
    }

    class DecodeStatus {
        <<Enumeration>>
        DECODE_OK
        DECODE_INVALID
        DECODE_FULL
        DECODE_SKIP
    }

    WeatherSensor ..> DataIntegrity : uses
    WeatherSensor ..> DecodeStatus : returns
```
**Sources:** [src/WeatherSensor.h:100-200](), [src/WeatherSensorDecoders.cpp:1-70]()

---

# Page: Sensor Data Structures & Filtering

# Sensor Data Structures & Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.md](BUILD.md)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorCfg.h)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorConfig.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorConfig.cpp)
- [extras/hw_test/docs/flowcharts/data_storage.txt](extras/hw_test/docs/flowcharts/data_storage.txt)
- [extras/hw_test/docs/flowcharts/reception+filtering.txt](extras/hw_test/docs/flowcharts/reception+filtering.txt)
- [src/WeatherSensor.h](src/WeatherSensor.h)
- [src/WeatherSensorCfg.h](src/WeatherSensorCfg.h)
- [src/WeatherSensorConfig.cpp](src/WeatherSensorConfig.cpp)

</details>



This page documents the internal data representations used by the BresserWeatherSensorReceiver library and the mechanisms available for filtering and managing sensor data at both compile-time and run-time.

## Sensor Data Structures

The library uses a hierarchical and memory-efficient structure to store data from various Bresser sensor types.

### The `sensor_t` Structure
The primary data container is the `sensor_t` struct. To minimize RAM usage, sensor-specific data is organized into a `union` within the struct, as most sensors only report a subset of possible meteorological metrics [src/WeatherSensor.h:225-274]().

**Sensor Data Union Members:**
*   **`weather`**: Used by 5-in-1, 6-in-1, and 7-in-1 stations. Includes temperature, humidity, wind speed/direction, and rainfall [src/WeatherSensor.h:234-245]().
*   **`lightning`**: Dedicated to the Lightning Sensor (P/N 7009976). Stores strike count, distance, and timestamp [src/WeatherSensor.h:247-251]().
*   **`leakage`**: For Water Leakage sensors (P/N 7009975) [src/WeatherSensor.h:253-256]().
*   **`air_pm`**: For Particulate Matter sensors (P/N 7009970). Covers PM1.0, PM2.5, and PM10 [src/WeatherSensor.h:258-263]().
*   **`soil`**: For Soil Moisture and Temperature sensors (P/N 7009972) [src/WeatherSensor.h:265-268]().
*   **`co2`**: For CO2 sensors (P/N 7009977) [src/WeatherSensor.h:270-271]().
*   **`voc`**: For HCHO/VOC sensors (P/N 7009978) [src/WeatherSensor.h:273-274]().

### Sensor Type Constants
The `type` field in `sensor_t` corresponds to the following constants:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `SENSOR_TYPE_WEATHER0` | 0 | 5-in-1 Weather Station |
| `SENSOR_TYPE_WEATHER1` | 1 | 6-in-1/7-in-1 Weather Station |
| `SENSOR_TYPE_THERMO_HYGRO` | 2 | Thermo-/Hygro-Sensor |
| `SENSOR_TYPE_LEAKAGE` | 5 | Water Leakage Sensor |
| `SENSOR_TYPE_AIR_PM` | 8 | Air Quality (PM) Sensor |
| `SENSOR_TYPE_LIGHTNING` | 9 | Lightning Sensor |

Sources: `[src/WeatherSensor.h:131-143]()`, `[src/WeatherSensor.h:225-281]()`

### Data Storage Architecture
The `WeatherSensor` class maintains a `std::vector` of `sensor_t` objects named `sensor` [src/WeatherSensor.h:351](). When new data is received, the library attempts to find an existing slot for that sensor ID or allocate a new one if `MAX_SENSORS_DEFAULT` has not been reached [src/WeatherSensorCfg.h:89]().

**Data Storage Logic Flow**
```mermaid
graph TD
    A["RX Data (sensor_t)"] --> B{"findSlot(id)?"}
    B -- "Found" --> C["Update existing sensor entry"]
    B -- "Not Found" --> D{"sensor.size() < max_sensors?"}
    D -- "Yes" --> E["Push back new sensor entry"]
    D -- "No" --> F["Discard data"]
    C --> G["Set valid flag"]
    E --> G
```
Sources: `[extras/hw_test/docs/flowcharts/data_storage.txt:5-13]()`, `[src/WeatherSensor.h:351]()`

---

## Filtering Mechanisms

The library provides three layers of filtering: ID-based (Include/Exclude), Decoder-based, and Run-time configuration.

### ID Filtering (Include/Exclude)
Filtering is performed based on the unique 32-bit sensor ID.
*   **Include List (`sensor_ids_inc`)**: If not empty, only IDs in this list are processed [src/WeatherSensorConfig.cpp:57-96]().
*   **Exclude List (`sensor_ids_exc`)**: IDs in this list are explicitly ignored [src/WeatherSensorConfig.cpp:136-156]().

**Reception and Filtering Logic**
```mermaid
flowchart TB
    A["Start Reception"] --> B["Receive Message"]
    B --> C{"Valid Checksum?"}
    C -- "No" --> B
    C -- "Yes" --> D{"Include List Empty?"}
    D -- "No" --> E{"ID in Include List?"}
    E -- "Yes" --> F["Store in RX Buffer"]
    E -- "No" --> B
    D -- "Yes" --> G{"ID in Exclude List?"}
    G -- "Yes" --> B
    G -- "No" --> F
```
Sources: `[extras/hw_test/docs/flowcharts/reception+filtering.txt:5-20]()`

### Decoder Filtering
To save processing time and RAM, specific decoders can be disabled in `WeatherSensorCfg.h` [src/WeatherSensorCfg.h:108-112]().
*   `BRESSER_5_IN_1`
*   `BRESSER_6_IN_1`
*   `BRESSER_7_IN_1`
*   `BRESSER_LIGHTNING`
*   `BRESSER_LEAKAGE`

---

## Run-time Configuration

While default filters are set in `WeatherSensorCfg.h`, they can be modified at runtime using the `WeatherSensorConfig.cpp` implementation.

### JSON-Based Filter Management
The library supports importing and exporting sensor ID lists as JSON strings, which is particularly useful for remote configuration via MQTT or Web UI [src/WeatherSensorConfig.cpp:173-209]().

**Key Functions:**
*   `getSensorsIncJson()` / `getSensorsExcJson()`: Returns the current filter lists as a JSON string like `{"ids": ["0x12345678", "0xABCDEF01"]}` [src/WeatherSensorConfig.cpp:200-209]().
*   `setSensorsIncJson(String json)` / `setSensorsExcJson(String json)`: Parses a JSON string and updates the active filters [src/WeatherSensorConfig.cpp:232-237]().

### Persistence via Preferences
On ESP32 and RP2040, filters are persisted in NVS (Non-Volatile Storage) using the `Preferences` library under the namespace `"BWS-CFG"` [src/WeatherSensorConfig.cpp:60-102]().
*   `initList()`: Loads filters from Preferences on startup. If no saved filters exist, it falls back to the defaults defined in `WeatherSensorCfg.h` [src/WeatherSensorConfig.cpp:57-96]().
*   `setSensorsInc()` / `setSensorsExc()`: Writes the provided ID list to NVS [src/WeatherSensorConfig.cpp:99-156]().

Sources: `[src/WeatherSensorConfig.cpp:1-240]()`, `[src/WeatherSensor.h:433-467]()`

---

# Page: WeatherUtils — Derived Meteorological Calculations

# WeatherUtils — Derived Meteorological Calculations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/BresserWeatherSensorMQTTCustom/src/WeatherUtils.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherUtils.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherUtils.h](examples/BresserWeatherSensorMQTTCustom/src/WeatherUtils.h)
- [src/WeatherUtils.cpp](src/WeatherUtils.cpp)
- [src/WeatherUtils.h](src/WeatherUtils.h)
- [test/.gitignore](test/.gitignore)
- [test/README.md](test/README.md)
- [test/src/TestWeatherUtils.cpp](test/src/TestWeatherUtils.cpp)

</details>



The `WeatherUtils` module provides a comprehensive suite of functions for calculating derived meteorological metrics. While the Bresser sensors transmit raw data such as temperature, humidity, and wind speed, many useful indicators (e.g., Dew Point, Heat Index, Wind Chill) must be calculated on the receiver side using established empirical formulas.

## Architecture and Data Flow

The `WeatherUtils` module is implemented as a set of stateless utility functions. It takes raw physical measurements as input and returns calculated "perceived" or "derived" values.

### Logical Data Transformation

The following diagram illustrates how raw sensor inputs are transformed into derived metrics via `WeatherUtils.cpp`.

**Derived Metric Calculation Flow**
```mermaid
graph TD
    subgraph "Raw Sensor Inputs"
        T["Temperature (°C)"]
        H["Humidity (%)"]
        WS["Wind Speed (m/s)"]
        WD["Wind Direction (°)"]
    end

    subgraph "WeatherUtils Functions"
        DP["calcdewpoint()"]
        WC["calcwindchill()"]
        HI["calcheatindex()"]
        HX["calchumidex()"]
        PT["perceived_temperature()"]
        BFT["windspeed_ms_to_bft()"]
        WDS["winddir_flt_to_str()"]
    end

    T --> DP
    H --> DP
    
    T --> WC
    WS --> WC
    
    T --> HI
    H --> HI
    
    T --> HX
    H --> HX
    
    T --> PT
    WS --> PT
    H --> PT
    
    WS --> BFT
    WD --> WDS
    
    subgraph "Derived Outputs"
        OUT1["Dew Point"]
        OUT2["Wind Chill"]
        OUT3["Heat Index"]
        OUT4["Humidex"]
        OUT5["Feels Like"]
        OUT6["Beaufort Scale"]
        OUT7["Compass String (N, NE...)"]
    end

    DP --> OUT1
    WC --> OUT2
    HI --> OUT3
    HX --> OUT4
    PT --> OUT5
    BFT --> OUT6
    WDS --> OUT7
```
Sources: `[src/WeatherUtils.h:8-106]()`, `[src/WeatherUtils.cpp:23-196]()`

---

## Temperature & Humidity Metrics

The library implements several formulas to describe how air "feels" based on moisture and heat.

### Dew Point (`calcdewpoint`)
Calculates the temperature at which water vapor condenses into liquid water. It uses different coefficients based on whether the temperature is above or below freezing `[src/WeatherUtils.cpp:93-99]()`.
*   **Formula**: Magnus-Tetens approximation.
*   **Input**: Celsius, Humidity (%).
*   **Implementation**: `[src/WeatherUtils.cpp:88-117]()`.

### Perceived Temperature Logic
The function `perceived_temperature()` acts as a dispatcher to decide which "feels-like" algorithm to apply based on current conditions `[src/WeatherUtils.cpp:185-196]()`:
1.  **Wind Chill**: Applied if Temperature $\le 10^\circ C$ AND Wind Speed $> 4.8\text{ km/h}$ `[src/WeatherUtils.cpp:187-189]()`.
2.  **Heat Index**: Applied if Temperature $\ge 16.7^\circ C$ AND Humidity $> 40\%$ `[src/WeatherUtils.cpp:190-192]()`.
3.  **Raw Temperature**: Returned if neither condition is met `[src/WeatherUtils.cpp:194]()`.

### Heat Stress Indices
| Function | Purpose | Requirements | Source |
| :--- | :--- | :--- | :--- |
| `calcheatindex` | US National Weather Service Heat Index | $T \ge 16.7^\circ C$, $H > 40\%$ | `[src/WeatherUtils.cpp:139-141]()` |
| `calchumidex` | Canadian Humidex (vapor pressure based) | $T \ge 27^\circ C$, $H \ge 40\%$ | `[src/WeatherUtils.cpp:179-183]()` |
| `calcnaturalwetbulb` | Natural Wet Bulb Temperature (Stull, 2011) | N/A | `[src/WeatherUtils.cpp:153-160]()` |
| `calcwbgt` | Wet Bulb Globe Temperature (WBGT) | Requires Globe Temp | `[src/WeatherUtils.cpp:169-172]()` |

Sources: `[src/WeatherUtils.cpp:119-196]()`, `[src/WeatherUtils.h:18-86]()`

---

## Wind Conversions

### Beaufort Scale
The `windspeed_ms_to_bft(float ms)` function maps wind speed in meters per second to the Beaufort scale (0-12) `[src/WeatherUtils.cpp:36-74]()`.

| Speed (m/s) | Beaufort | Description |
| :--- | :--- | :--- |
| $< 0.9$ | 0 | Calm |
| $0.9 - 1.5$ | 1 | Light air |
| $1.6 - 3.3$ | 2 | Light breeze |
| ... | ... | ... |
| $\ge 32.7$ | 12 | Hurricane |

Sources: `[src/WeatherUtils.cpp:36-74]()`

### Compass Direction String
The function `winddir_flt_to_str()` converts a degree value ($0-360^\circ$) into a human-readable string (e.g., "NNE"). This function is protected by compilation guards and is available on **ESP32** and **ESP8266** platforms `[src/WeatherUtils.cpp:9-30]()`.

**Compass Mapping Implementation**
```mermaid
classDiagram
    class WeatherUtils {
        +COMPASS_POINTS[17] std::string
        +winddir_flt_to_str(float dir, char* buf, size_t size) char*
    }
    note for WeatherUtils "Index = (dir + 11.25) / 22.5\nReturns strings like 'N', 'NNE', 'NE'..."
```
Sources: `[src/WeatherUtils.cpp:12-29]()`

---

## Platform-Specific Implementation

The library uses conditional compilation to handle differences between architectures (AVR vs. ESP).

### Compilation Guards
*   **String Handling**: The `std::string` based compass mapping and `winddir_flt_to_str` are only compiled for `ESP32` or `ESP8266` `[src/WeatherUtils.cpp:9-30]()`.
*   **Standard Types**: On `ARDUINO_ARCH_AVR`, `<stdint.h>` is explicitly included to ensure type availability `[src/WeatherUtils.h:4-6]()`.

### Dependency Graph
```mermaid
graph LR
    subgraph "External Dependencies"
        A["Arduino.h"]
        M["math.h"]
        S["string (ESP only)"]
    end

    subgraph "WeatherUtils"
        H["WeatherUtils.h"]
        C["WeatherUtils.cpp"]
    end

    C --> H
    H --> A
    C --> M
    C --> S
```
Sources: `[src/WeatherUtils.cpp:1-7]()`, `[src/WeatherUtils.h:1-6]()`

---

## Unit Testing

The calculations are verified using the CppUTest framework in `test/src/TestWeatherUtils.cpp`. These tests ensure that the empirical formulas remain accurate across different platforms and edge cases (e.g., negative temperatures for dew point).

**Key Test Groups:**
*   `TestDewPoint`: Validates positive/negative temperatures and 100% humidity scenarios `[test/src/TestWeatherUtils.cpp:115-160]()`.
*   `TestWindChill`: Verifies wind speed effects on perceived cold `[test/src/TestWeatherUtils.cpp:164-192]()`.
*   `TestWindConversions`: Validates Beaufort mapping and compass string indexing `[test/src/TestWeatherUtils.cpp:104-110]()`.

Sources: `[test/src/TestWeatherUtils.cpp:48-110]()`, `[test/README.md:38-56]()`

---

# Page: Post-Processing Modules

# Post-Processing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lightning.cpp](src/Lightning.cpp)
- [src/Lightning.h](src/Lightning.h)
- [src/RainGauge.cpp](src/RainGauge.cpp)
- [src/RainGauge.h](src/RainGauge.h)
- [test/src/TestLightning.cpp](test/src/TestLightning.cpp)

</details>



The post-processing modules are stateful subsystems designed to transform raw, accumulated sensor data into meaningful meteorological statistics. While sensors typically transmit monotonically increasing counters (e.g., total rainfall since battery insertion), these modules calculate time-windowed values such as rainfall over the last 60 minutes or lightning strikes per hour.

Both primary modules, `RainGauge` and `Lightning`, inherit from the `RollingCounter` base class to manage circular history buffers and data quality validation [src/RainGauge.h:164](), [src/Lightning.h:144]().

### Module Overview

The following diagram illustrates the relationship between the raw sensor inputs and the post-processing entities.

**Post-Processing Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Accumulated Counters"]
        B["Time-Windowed Stats"]
        C["Persistent Storage"]
    end

    subgraph "Code Entity Space"
        S1["sensor_t"] -->|update| RG["RainGauge Class"]
        S1 -->|update| LN["Lightning Class"]
        
        RG -->|Inherits| RC["RollingCounter"]
        LN -->|Inherits| RC
        
        RG -->|Persists to| NV1["nvData_t (RTC RAM/Prefs)"]
        LN -->|Persists to| NV2["nvLightning_t (RTC RAM/Prefs)"]
        
        RG -.->|Output| Out1["pastHour(), currentDay()"]
        LN -.->|Output| Out2["pastHour(), lastEvent()"]
    end
```
Sources: [src/RainGauge.h:124-164](), [src/Lightning.h:116-144](), [src/RollingCounter.h:1-20]()

---

### RainGauge — Rainfall Statistics

The `RainGauge` module tracks precipitation across various timeframes, including the past 60 minutes, past 24 hours, and current day/week/month [src/RainGauge.cpp:4-5](). It handles complex sensor behaviors such as counter overflows (at `RAINGAUGE_MAX_VALUE`, default 1000) and sensor startups/resets [src/RainGauge.h:84](), [src/RainGauge.cpp:40]().

Key features include:
*   **Persistence**: Uses `nvData_t` to store state in ESP32 RTC RAM or Flash via `Preferences` [src/RainGauge.cpp:7-77]().
*   **Scaling**: Internally manages rainfall as floating-point values, often scaled to 0.01 mm increments [src/RainGauge.h:124-155]().
*   **History Bins**: Maintains a rolling buffer (`hist[]`) typically sized for 10 bins at 6-minute intervals [src/RainGauge.h:92-99]().

For details, see [RainGauge — Rainfall Statistics](#3.1).

Sources: [src/RainGauge.cpp:1-94](), [src/RainGauge.h:79-116]()

---

### Lightning — Strike Tracking & History

The `Lightning` module processes lightning sensor data to determine strike frequency and proximity. It tracks the "last event" (timestamp and distance) and maintains a 60-minute rolling history of strike counts [src/Lightning.cpp:4-15]().

Key features include:
*   **Overflow Management**: Handles the specific 1600-count overflow limit of the Bresser lightning sensor [src/Lightning.h:93]().
*   **Quality Threshold**: Uses `qualityThreshold` to determine if enough history bins are populated to provide a valid "past hour" strike count [src/Lightning.h:173-176]().
*   **State Management**: Tracks `accCount` (accumulated) and `prevCount` to differentiate between new strikes and sensor resets [src/Lightning.h:123-127]().

For details, see [Lightning — Strike Tracking & History](#3.2).

Sources: [src/Lightning.cpp:1-15](), [src/Lightning.h:89-135]()

---

### System Integration & Storage

The modules are designed to survive deep sleep cycles by utilizing non-volatile storage. The choice of storage is configurable via build flags.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **RTC RAM** | Fast, no wear, cleared on power loss. | `RTC_DATA_ATTR` [src/RainGauge.cpp:77]() |
| **Preferences** | Persistent across power loss, uses Flash. | `Preferences.h` [src/Lightning.h:83]() |
| **Base Logic** | Circular buffer index and quality logic. | `RollingCounter` [src/RollingCounter.h:1-20]() |

**Persistence and Update Logic**
```mermaid
sequenceDiagram
    participant S as Sensor Decoder
    participant M as Post-Processing Module
    participant NV as nvData_t / nvLightning_t
    
    S->>M: update(timestamp, raw_count, ...)
    Note over M: Check for Startup/Overflow
    M->>NV: Load previous state
    M->>M: Calculate Delta & AccCount
    M->>M: Update hist[index]
    M->>NV: Save current state
    M-->>S: Return (e.g., deltaEvents)
```
Sources: [src/RainGauge.cpp:196-250](), [src/Lightning.cpp:173-210]()

---

# Page: RainGauge — Rainfall Statistics

# RainGauge — Rainfall Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RollingCounter.md](docs/RollingCounter.md)
- [docs/TEST_COVERAGE_SUMMARY.md](docs/TEST_COVERAGE_SUMMARY.md)
- [docs/TEST_RAINGAUGE_COVERAGE.md](docs/TEST_RAINGAUGE_COVERAGE.md)
- [examples/BresserWeatherSensorMQTTCustom/src/RainGauge.cpp](examples/BresserWeatherSensorMQTTCustom/src/RainGauge.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/RainGauge.h](examples/BresserWeatherSensorMQTTCustom/src/RainGauge.h)
- [examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.cpp](examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.h](examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.h)
- [keywords.txt](keywords.txt)
- [src/RainGauge.cpp](src/RainGauge.cpp)
- [src/RainGauge.h](src/RainGauge.h)
- [src/RollingCounter.cpp](src/RollingCounter.cpp)
- [src/RollingCounter.h](src/RollingCounter.h)
- [test/makefiles/Makefile_Tests.mk](test/makefiles/Makefile_Tests.mk)
- [test/src/AllTests.cpp](test/src/AllTests.cpp)
- [test/src/TestRainGauge.cpp](test/src/TestRainGauge.cpp)
- [test/src/TestRainGaugeReal.cpp](test/src/TestRainGaugeReal.cpp)
- [test/src/TestRainGaugeReal_head.txt](test/src/TestRainGaugeReal_head.txt)

</details>



The `RainGauge` module provides stateful tracking and statistical analysis of rainfall data. It transforms raw, monotonically increasing counter values from Bresser weather sensors into meaningful time-windowed metrics, including hourly, daily, weekly, and monthly totals.

## Core Implementation and Architecture

The `RainGauge` class is a specialized implementation of the `RollingCounter` base class. It handles sensor-specific challenges such as counter overflows, sensor resets (startup handling), and data persistence across deep-sleep cycles.

### RollingCounter Base Class
The `RollingCounter` class provides the underlying logic for managing circular history buffers. It handles the mapping of timestamps to buffer indices and calculates "quality" metrics based on the number of valid data points within a time window.

*   **Index Calculation**: Determines the buffer bin based on time. Sub-hourly rates use minutes, while hourly rates use `tm_hour` [examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.cpp:49-59]().
*   **Gap Filling**: If updates are missed, `markMissedEntries()` invalidates the skipped bins to prevent stale data from polluting the statistics [examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.cpp:61-88]().
*   **Summation**: `sumHistory()` aggregates values across bins, applying a scaling factor and checking against a `qualityThreshold` [examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.cpp:90-160]().

### Rain Statistics Logic
Rainfall is tracked using two primary history buffers:
1.  **Short-term History (`hist`)**: Typically 10 bins at 6-minute intervals (60 minutes total) [src/RainGauge.h:92-99]().
2.  **Long-term History (`hist24h`)**: 24 bins at 60-minute intervals (24 hours total) [src/RainGauge.h:106-106]().

### Data Flow: Sensor to Statistics
The following diagram illustrates how raw sensor data is processed through the `RainGauge` class.

**Diagram: Rainfall Data Processing Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        S["Raw Sensor Counter (mm)"]
    end

    subgraph "RainGauge Entity"
        U["update(timestamp, rainSensor)"]
        OV["Overflow/Startup Logic"]
        ACC["nvData.rainAcc (Accumulated)"]
        H1["nvData.hist (Rolling Hour)"]
        H24["nvData.hist24h (Rolling 24h)"]
        CAL["Calendar Logic (Day/Week/Month)"]
    end

    subgraph "Output Space"
        PH["pastHour()"]
        P24["past24Hours()"]
        CD["currentDay()"]
        CW["currentWeek()"]
        CM["currentMonth()"]
    end

    S --> U
    U --> OV
    OV --> ACC
    ACC --> H1
    ACC --> H24
    ACC --> CAL
    H1 --> PH
    H24 --> P24
    CAL --> CD
    CAL --> CW
    CAL --> CM
```
Sources: [src/RainGauge.cpp:241-450](), [src/RainGauge.h:124-155]()

---

## Key Functions and Algorithms

### `update(time_t timestamp, float rainSensor)`
This is the primary entry point for data. It performs several critical checks:
*   **Startup Handling**: Detects if the sensor has been reset (e.g., battery change) by checking if the counter is significantly lower than the previous value without reaching the overflow threshold [src/RainGauge.cpp:259-273]().
*   **Overflow Handling**: Detects when the sensor's internal counter wraps around (defined by `raingaugeMax`, default 1000mm) [src/RainGauge.cpp:276-281]().
*   **Accumulation**: Maintains `nvData.rainAcc`, a virtual counter that never resets, by adding deltas from the raw sensor [src/RainGauge.cpp:283-283]().
*   **History Updates**: Calls `updateHistoryBuffer()` for both the 60-minute and 24-hour rolling windows [src/RainGauge.cpp:328-333]().

### `pastHour()` and `past24Hours()`
These functions calculate the total rainfall in the respective sliding windows.
*   They utilize `sumHistory()` from the base class.
*   Data is stored internally as `int16_t` representing units of 0.01mm to save space; these functions scale the result back to `float` (mm) using a `0.01f` multiplier [src/RainGauge.cpp:468-472]().

### Calendar Totals
`currentDay()`, `currentWeek()`, and `currentMonth()` compare the current `rainAcc` against the `rainAcc` recorded at the start of the period (e.g., `nvData.rainDayBegin`) [src/RainGauge.cpp:525-545](). The module detects period boundaries (like midnight or Monday morning) during the `update()` call [src/RainGauge.cpp:337-375]().

Sources: [src/RainGauge.cpp:241-334](), [src/RainGauge.cpp:453-545](), [src/RainGauge.h:199-255]()

---

## Data Persistence (`nvData_t`)

To maintain statistics across ESP32 deep sleep cycles or power cycles, the `RainGauge` state is stored in a `nvData_t` structure.

| Field | Type | Description |
| :--- | :--- | :--- |
| `lastUpdate` | `time_t` | Timestamp of the last processed sensor message. |
| `hist[10]` | `int16_t` | Delta rain per 6-min bin (scaled by 100). |
| `hist24h[24]` | `int16_t` | Delta rain per 1-hour bin (scaled by 100). |
| `rainAcc` | `float` | Total accumulated rain since the very first run/reset. |
| `rainDayBegin` | `float` | The value of `rainAcc` when the current day started. |

### Persistence Mechanisms
The library supports two storage backends:
1.  **RTC RAM**: Default for ESP32. Data is preserved during deep sleep but lost on power-off. Defined using `RTC_DATA_ATTR` [src/RainGauge.cpp:76-94]().
2.  **Preferences (NVS)**: Enabled via `RAINGAUGE_USE_PREFS`. Data is saved to Flash memory, preserving it across power cycles. This uses the `prefs_load()` and `prefs_save()` methods [src/RainGauge.cpp:196-238]().

**Diagram: Persistence Layer Association**
```mermaid
classDiagram
    class RainGauge {
        -nvData_t nvData
        -Preferences preferences
        +update()
        +prefs_save()
        +prefs_load()
    }
    class nvData_t {
        +time_t lastUpdate
        +int16_t[] hist
        +float rainAcc
        +float rainDayBegin
    }
    RainGauge --* nvData_t : manages
    RainGauge ..> Preferences : uses for Flash
```
Sources: [src/RainGauge.h:124-155](), [src/RainGauge.cpp:76-94](), [src/RainGauge.cpp:100-148]()

---

## Error Handling and Unit Testing

The `RainGauge` implementation is heavily verified through unit tests in `TestRainGauge.cpp`. These tests simulate various edge cases:
*   **Counter Overflow**: Validates that statistics remain accurate when the sensor counter wraps from 999.9mm to 0.0mm [test/src/TestRainGauge.cpp:204-320]().
*   **Sensor Startup**: Ensures that if a sensor resets (e.g., counter goes from 500mm to 0mm suddenly), the library distinguishes this from a wrap-around and continues accumulating correctly [test/src/TestRainGauge.cpp:1315-1360]().
*   **Time Jumps**: Tests how the history buffers react to NTP time syncs or large gaps in reception [test/src/TestRainGauge.cpp:425-500]().

Sources: [test/src/TestRainGauge.cpp:1-200](), [test/makefiles/Makefile_Tests.mk:1-20]()

---

# Page: Lightning — Strike Tracking & History

# Lightning — Strike Tracking & History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/spell-check-exclude.txt](.github/workflows/spell-check-exclude.txt)
- [examples/BresserWeatherSensorMQTTCustom/src/Lightning.cpp](examples/BresserWeatherSensorMQTTCustom/src/Lightning.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/Lightning.h](examples/BresserWeatherSensorMQTTCustom/src/Lightning.h)
- [extras/hw_test/lightning/lightning_tester/lightning_tester.ino](extras/hw_test/lightning/lightning_tester/lightning_tester.ino)
- [src/Lightning.cpp](src/Lightning.cpp)
- [src/Lightning.h](src/Lightning.h)
- [src/RollingCounter.cpp](src/RollingCounter.cpp)
- [src/RollingCounter.h](src/RollingCounter.h)
- [test/src/TestLightning.cpp](test/src/TestLightning.cpp)

</details>



The `Lightning` class provides stateful post-processing of lightning sensor data. It transforms raw accumulated strike counters and distance estimates from Bresser lightning sensors into actionable statistics, such as strikes per hour and tracking of the most recent event. It handles complex edge cases including sensor restarts (startup flag), counter overflows, and non-volatile data persistence for deep sleep cycles.

## Core Architecture

The lightning subsystem is built upon the `RollingCounter` base class, which provides the underlying logic for history buffer management.

### Class Relationship
The following diagram illustrates how the `Lightning` class relates to its base class and the data structures used for persistence.

**Lightning Class Diagram**
```mermaid
classDiagram
    class RollingCounter {
        <<interface>>
        #float qualityThreshold
        #time_t lastUpdate
        #uint8_t updateRate
        #calculateIndex(tm, rate)
        #sumHistory(History, valid, nbins, quality)
        #updateHistoryBuffer(hist, size, idx, delta, ...)
    }
    class Lightning {
        -int currCount
        -int deltaEvents
        -nvLightning_t nvLightning
        +update(timestamp, count, distance, startup)
        +pastHour(valid, nbins, quality)
        +lastEvent(ts, events, distance)
        +lastCycle()
        +reset()
    }
    struct nvLightning_t {
        +time_t lastUpdate
        +bool startupPrev
        +int16_t preStCount
        +uint32_t accCount
        +int16_t prevCount
        +int16_t hist[10]
        +uint8_t updateRate
    }
    RollingCounter <|-- Lightning
    Lightning ..> nvLightning_t : manages
```
Sources: [src/Lightning.h:116-144](), [src/RollingCounter.h:77-201]()

## Data Processing Flow

The `update()` function is the entry point for raw sensor data. It processes the current counter value, compares it against historical data, and updates the 60-minute rolling history.

### Counter & Startup Handling
The sensor provides an accumulated counter that resets at `LIGHTNINGCOUNT_MAX_VALUE` (1600) [src/Lightning.h:93](). Additionally, if the sensor hardware restarts, the `startup` flag is set, requiring the library to reconcile the new counter starting from zero with the previous total [src/Lightning.cpp:218-243]().

**Data Flow: Raw Sensor to Statistics**
```mermaid
flowchart TD
    A["decodeMessage()"] -->|"raw count, dist, startup"| B["Lightning::update()"]
    B --> C{Check Startup?}
    C -- "Yes" --> D["Reconcile accCount"]
    C -- "No" --> E{Check Overflow?}
    E -- "Yes" --> F["Adjust accCount (max=1600)"]
    F --> G["Calculate deltaEvents"]
    E -- "No" --> G
    D --> G
    G --> H["Update Rolling History Buffer"]
    H --> I["Store to nvLightning_t"]
    I --> J["pastHour() / lastEvent()"]
```
Sources: [src/Lightning.cpp:173-288](), [src/Lightning.h:93]()

## Key Functions

### `update()`
Updates the internal state with new sensor readings.
* **Parameters**: `timestamp` (current time), `count` (raw counter), `distance` (km), `startup` (sensor reset flag).
* **Logic**: It calculates `deltaEvents` by comparing the new count (plus any accumulated overflows) to the `prevCount` [src/Lightning.cpp:195-207]().
* **History Update**: It uses `updateHistoryBuffer()` to find the correct bin in the `hist` array based on the current minute and adds the `deltaEvents` [src/Lightning.cpp:283-286]().

### `pastHour()`
Calculates the total number of strikes in the last 60 minutes.
* **Mechanism**: Sums all valid entries in the `nvLightning.hist` buffer [src/Lightning.cpp:328-333]().
* **Quality Check**: Returns a `valid` flag based on whether the number of available data points meets the `qualityThreshold` (default 0.8) [src/RollingCounter.h:67](), [src/RollingCounter.cpp:142-148]().

### `lastEvent()`
Provides details about the most recent strike event.
* **Returns**: `true` if an event has been recorded since the last reset [src/Lightning.cpp:342-355]().
* **Data**: Provides the timestamp, number of strikes in that specific event, and the estimated distance [src/Lightning.cpp:347-350]().

### `lastCycle()`
Returns the number of strikes detected in the very last `update()` call [src/Lightning.cpp:360-363]().

Sources: [src/Lightning.cpp:173-363](), [src/RollingCounter.cpp:90-160]()

## Persistence & Memory

To maintain history across ESP32 deep sleep cycles, the `nvLightning_t` structure is stored in non-volatile memory.

| Storage Method | Implementation |
| :--- | :--- |
| **RTC RAM** | Default behavior on ESP32; uses `RTC_DATA_ATTR` to keep data alive during deep sleep [src/Lightning.cpp:83-95](). |
| **Preferences** | Optional Flash-based storage; enabled via `LIGHTNING_USE_PREFS`. Uses `prefs_load()` and `prefs_save()` [src/Lightning.cpp:120-170](). |

### History Buffer Configuration
The history buffer is a fixed-size array of 10 bins (`LIGHTNING_HIST_SIZE`) [src/Lightning.h:107](). 
* By default, each bin represents 6 minutes (`LIGHTNING_UPD_RATE`), totaling 60 minutes [src/Lightning.h:100]().
* Users can change this via `setUpdateRate()`, provided the new rate evenly divides 60 and fits within the buffer [src/Lightning.h:208-233]().

Sources: [src/Lightning.h:100-135](), [src/Lightning.cpp:82-95]()

## Testing & Validation
The implementation is verified via `TestLightning.cpp`, which simulates various scenarios:
* **Basic Strikes**: Sequential updates with increasing counters [test/src/TestLightning.cpp:137-196]().
* **Overflows**: Handling the transition when the counter exceeds 1600 [test/src/TestLightning.cpp:110-116]().
* **Startup**: Verifying logic when the sensor's internal counter resets to zero while the receiver stays powered [test/src/TestLightning.cpp:118-124]().
* **Irregular Updates**: Testing the `markMissedEntries` logic when the receiver misses several sensor transmissions [test/src/TestLightning.cpp:126-132]().

Sources: [test/src/TestLightning.cpp:137-268](), [src/RollingCounter.cpp:61-88]()

---

# Page: Examples & Integration Patterns

# Examples & Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino](examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino)
- [examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino](examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino)
- [examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino](examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino)
- [examples/BresserWeatherSensorWaiting/BresserWeatherSensorWaiting.ino](examples/BresserWeatherSensorWaiting/BresserWeatherSensorWaiting.ino)

</details>



This library provides a wide range of example sketches to facilitate integration with various hardware platforms and backend services. The examples are designed around a consistent lifecycle: initializing the hardware via `initBoard()`, configuring the `WeatherSensor` object, and entering a reception loop using either `getMessage()` for raw packet capture or `getData()` for stateful message aggregation.

### Common Usage Patterns

Most examples follow a standard execution flow to manage the radio transceiver and process incoming sensor data.

#### The Reception Loop
The core of every sketch is the choice between non-blocking and blocking reception:
*   **Non-blocking (`getMessage()`):** Used in `BresserWeatherSensorBasic`. It attempts to decode a single radio packet and returns immediately with a status code.
*   **Blocking (`getData()`):** Used in most advanced examples. It remains active for a specified timeout, aggregating data into sensor slots until specific criteria (defined by flags) are met.

#### Callback Pattern
For applications requiring background tasks (e.g., servicing a watchdog or updating a display) during the blocking radio reception phase, the library supports a callback mechanism.

```mermaid
sequenceDiagram
    participant App as Sketch Loop
    participant WS as WeatherSensor::getData
    participant CB as loopCallback()
    participant Radio as RadioLib/Hardware

    App->>WS: getData(timeout, flags, callback)
    loop until timeout or flags met
        WS->>Radio: Check for Packet
        Radio-->>WS: No Packet / Incomplete
        WS->>CB: Invoke loopCallback()
        CB-->>WS: Return
    end
    WS-->>App: Return decode_status
```

**Sources:**
* [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino:89-91]()
* [examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino:69-73]()
* [examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino:90-90]()

---

### Integration Categories

The examples are organized into three major categories based on their complexity and intended output.

#### [4.1 Basic & Diagnostic Examples](#)
These sketches focus on library fundamentals and hardware verification. They demonstrate how to handle different sensor types (Weather, Lightning, Leakage, Air Quality) and how to use the frequency test utility to calibrate CC1101 modules.
*   **Key Concepts:** `DATA_COMPLETE` vs `DATA_TYPE` flags, frequency offset calibration, and manual slot management.
*   For details, see [Basic & Diagnostic Examples](#4.1).

#### [4.2 MQTT Integration Examples](#)
Advanced patterns for IoT connectivity. These examples demonstrate how to bridge sensor data to MQTT brokers, implement Home Assistant Auto-Discovery, and manage power consumption using Deep Sleep.
*   **Key Concepts:** `mqtt_comm.h` architecture, WiFiManager for captive portal configuration, and JSON-based remote filtering.
*   For details, see [MQTT Integration Examples](#4.2).

#### [4.3 Display, Logging & Other Output Examples](#)
Visual and persistent storage integrations. Includes support for OLED displays, M5Stack hardware, SD card logging, and web-based dashboards using Server-Sent Events (SSE).
*   **Key Concepts:** `SSD1306` integration, `CanvasGauges` for web UI, and Domoticz API compatibility.
*   For details, see [Display, Logging & Other Output Examples](#4.3).

---

### System Entity Mapping

The following diagrams map high-level functional requirements to specific code entities and example implementations.

**Data Flow: From Radio to Application Space**
```mermaid
graph TD
    subgraph "Radio Space"
        R["Physical Sensor"] -- "868MHz FSK" --> T["Transceiver (CC1101/SX1276)"]
    end

    subgraph "Library Core (WeatherSensor.h)"
        T --> WS["WeatherSensor::getMessage()"]
        WS --> SL["sensor_t slots[ ]"]
    end

    subgraph "Example Implementations"
        SL --> EB["BresserWeatherSensorBasic.ino"]
        SL --> EW["BresserWeatherSensorWaiting.ino"]
        SL --> EO["BresserWeatherSensorOptions.ino"]
    end

    EB -- "Serial.printf()" --> D1["Debug Console"]
    EW -- "ws.sensor[i].valid" --> D2["Filtered Output"]
    EO -- "DATA_COMPLETE flag" --> D3["Aggregated Data"]
```
**Sources:**
* [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino:61-66]()
* [examples/BresserWeatherSensorWaiting/BresserWeatherSensorWaiting.ino:85-91]()
* [examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino:204-222]()

**Integration Mapping: Output Destinations**
```mermaid
graph LR
    subgraph "Integration Logic"
        M["mqtt_comm.cpp"]
        S["SDCard Logger"]
        O["OLED Display"]
    end

    subgraph "Target Examples"
        M --- EMQ["BresserWeatherSensorMQTT"]
        S --- ESD["BresserWeatherSensorSDCard"]
        O --- EOL["BresserWeatherSensorOLED"]
    end

    subgraph "External Systems"
        EMQ --> HA["Home Assistant"]
        ESD --> FILE["CSV on SD Card"]
        EOL --> SSD["SSD1306 Screen"]
    end
```
**Sources:**
* [README.md:90-97]()
* [examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino:178-195]()

---

# Page: Basic & Diagnostic Examples

# Basic & Diagnostic Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino](examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino)
- [examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino](examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino)
- [examples/BresserWeatherSensorFreqTest/BresserWeatherSensorFreqTest.ino](examples/BresserWeatherSensorFreqTest/BresserWeatherSensorFreqTest.ino)
- [examples/BresserWeatherSensorFreqTest/README.md](examples/BresserWeatherSensorFreqTest/README.md)
- [examples/BresserWeatherSensorFreqTest/example_output.log](examples/BresserWeatherSensorFreqTest/example_output.log)
- [examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorDecoders.cpp](examples/BresserWeatherSensorMQTTCustom/src/WeatherSensorDecoders.cpp)
- [examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino](examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino)
- [examples/BresserWeatherSensorTest/BresserWeatherSensorTest.ino](examples/BresserWeatherSensorTest/BresserWeatherSensorTest.ino)
- [examples/BresserWeatherSensorTestCfg/BresserWeatherSensorTestCfg.ino](examples/BresserWeatherSensorTestCfg/BresserWeatherSensorTestCfg.ino)
- [examples/BresserWeatherSensorWaiting/BresserWeatherSensorWaiting.ino](examples/BresserWeatherSensorWaiting/BresserWeatherSensorWaiting.ino)
- [src/WeatherSensorDecoders.cpp](src/WeatherSensorDecoders.cpp)

</details>



The BresserWeatherSensorReceiver library provides several example sketches to demonstrate different reception strategies and diagnostic tools for radio calibration. These examples range from simple non-blocking single-message reception to complex data-gathering loops with callbacks.

## Reception Strategies: getMessage() vs getData()

The library offers two primary methods for retrieving sensor data, which differ in their blocking behavior and data completeness.

### Non-blocking Reception: `getMessage()`
Used in **BresserWeatherSensorBasic**, this function attempts to receive a single radio message and decode it immediately [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino:89](). 
*   **Behavior**: It returns `DECODE_OK` if a valid message is found or a timeout occurs after a short multiple of the expected time-on-air.
*   **Data Completeness**: Since some sensors (like the 6-in-1) distribute data across multiple messages (e.g., one for Wind/Rain and another for Temp/Hum), the data in the sensor slot may be incomplete after a single call [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino:7-8]().

### Blocking Reception: `getData()`
Used in **BresserWeatherSensorWaiting**, **BresserWeatherSensorCallback**, and **BresserWeatherSensorOptions**, this function blocks until specific criteria are met or a user-defined timeout expires [examples/BresserWeatherSensorWaiting/BresserWeatherSensorWaiting.ino:85]().
*   **Flags**: Behavior is controlled by flags like `DATA_COMPLETE` (wait for all fields to be populated) or `DATA_TYPE` (wait for a specific sensor type) [examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino:222]().
*   **Callbacks**: `getData()` can accept a function pointer (e.g., `loopCallback`) to execute code (like blinking an LED or servicing a watchdog) while waiting for radio packets [examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino:90]().

### Data Flow Diagram
This diagram illustrates how raw radio packets are processed into the `sensor` array using these two methods.

**Reception Method Comparison**
```mermaid
graph TD
    subgraph "Hardware Space"
        Radio["Radio Transceiver (CC1101/SX127x)"]
    end

    subgraph "Code Entity Space: WeatherSensor Class"
        WS_Begin["begin()"]
        WS_GetMsg["getMessage()"]
        WS_GetData["getData()"]
        WS_DecMsg["decodeMessage()"]
        WS_Slots["sensor[MAX_SENSORS] (sensor_t)"]
    end

    Radio -- "Raw Packet" --> WS_GetMsg
    Radio -- "Multiple Packets" --> WS_GetData
    
    WS_GetMsg -- "msg buffer" --> WS_DecMsg
    WS_GetData -- "msg buffer (loop)" --> WS_DecMsg
    
    WS_DecMsg -- "Updates" --> WS_Slots
    
    WS_GetMsg -- "Returns DECODE_OK" --> UserLoop["user loop()"]
    WS_GetData -- "Returns bool (success)" --> UserLoop
```
Sources: [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino:81-91](), [examples/BresserWeatherSensorWaiting/BresserWeatherSensorWaiting.ino:80-85](), [src/WeatherSensorDecoders.cpp:149-151]()

---

## Basic & Waiting Examples

### BresserWeatherSensorBasic
Demonstrates the simplest integration. It clears the sensor slots and calls `getMessage()` in a loop. It manually checks the `s_type` (Sensor Type) and `battery_ok` status to print formatted output to the Serial console [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino:85-111]().

### BresserWeatherSensorWaiting
Uses `ws.getData(RX_TIMEOUT, DATA_COMPLETE)` to ensure that if a sensor sends data in fragments, the library waits to assemble a full record before returning control to the sketch [examples/BresserWeatherSensorWaiting/BresserWeatherSensorWaiting.ino:85]().

### BresserWeatherSensorOptions
A comprehensive test for the different `getData()` flags. It demonstrates:
1.  **Default**: Return on any valid message [examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino:204]().
2.  **DATA_COMPLETE**: Wait until all expected fields for a sensor ID are filled [examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino:222]().
3.  **DATA_ALL_SLOTS**: Wait until all available sensor slots in the array have been populated with at least one message [examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino:258]().

---

## Diagnostic & Test Examples

### BresserWeatherSensorTest
This sketch allows developers to test the decoding logic without needing a physical radio or transmitter. It defines an array `testData` containing hex payloads from various Bresser sensors (Lightning, 5-in-1, 6-in-1, Leakage, Air Quality, etc.) [examples/BresserWeatherSensorTest/BresserWeatherSensorTest.ino:60-112](). It calls `ws.decodeMessage()` directly on these buffers [examples/BresserWeatherSensorTest/BresserWeatherSensorTest.ino:138]().

### BresserWeatherSensorTestCfg
Validates the configuration persistence mechanism. It tests the ability to store and retrieve sensor "Include" and "Exclude" lists from the ESP32 `Preferences` (NVS) [examples/BresserWeatherSensorTestCfg/BresserWeatherSensorTestCfg.ino:76-81](). This is critical for systems that must filter out neighboring sensors across reboots [examples/BresserWeatherSensorTestCfg/BresserWeatherSensorTestCfg.ino:87-95]().

### BresserWeatherSensorFreqTest
A utility for calibrating CC1101 (and other) modules. Due to crystal tolerances, modules may be slightly off the nominal 868.3 MHz frequency.
*   **Process**: The sketch scans a range (default -250 kHz to +250 kHz) in steps (25 kHz) [examples/BresserWeatherSensorFreqTest/BresserWeatherSensorFreqTest.ino:72-74]().
*   **Metric**: It records the message count and RSSI (Signal Strength) at each step [examples/BresserWeatherSensorFreqTest/BresserWeatherSensorFreqTest.ino:163-169]().
*   **Outcome**: It recommends an optimal offset to be passed to `ws.begin()` for maximum reliability [examples/BresserWeatherSensorFreqTest/README.md:25-33]().

**Frequency Calibration Workflow**
```mermaid
sequenceDiagram
    participant U as User
    participant S as FreqTest Sketch
    participant WS as WeatherSensor Class
    participant R as Radio Hardware

    U->>S: Upload & Open Serial Monitor
    S->>WS: begin(offset_khz)
    loop For each frequency step
        S->>WS: getMessage()
        WS->>R: RSSI check & Receive
        R-->>WS: Packet Data
        WS-->>S: DECODE_OK + RSSI
        S->>S: Store in scanResults[i]
    end
    S->>U: Display Optimal Offset Recommendation
    U->>S: Copy offset to main sketch ws.begin(1, true, offset)
```
Sources: [examples/BresserWeatherSensorFreqTest/BresserWeatherSensorFreqTest.ino:137-179](), [examples/BresserWeatherSensorFreqTest/README.md:11-18]()

---

## Summary of Sensor Data Access

| Feature | `getMessage()` | `getData()` |
| :--- | :--- | :--- |
| **Blocking** | No (Minimal timeout) | Yes (User-defined timeout) |
| **Completion** | Single Packet | Multiple Packets (via `DATA_COMPLETE`) |
| **Use Case** | Real-time / Low Latency | Battery-powered / Deep Sleep |
| **Callbacks** | Not supported | Supported |

Sources: [examples/BresserWeatherSensorBasic/BresserWeatherSensorBasic.ino:89](), [examples/BresserWeatherSensorCallback/BresserWeatherSensorCallback.ino:90](), [examples/BresserWeatherSensorOptions/BresserWeatherSensorOptions.ino:222]()

---

# Page: MQTT Integration Examples

# MQTT Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Bresser_HA_MQTT_custom_config.yaml](Bresser_HA_MQTT_custom_config.yaml)
- [docs/BUG_FIX_SIOF_SPICLASS.md](docs/BUG_FIX_SIOF_SPICLASS.md)
- [docs/MQTT_REFACTORING.md](docs/MQTT_REFACTORING.md)
- [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino](examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino)
- [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp](examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp)
- [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h](examples/BresserWeatherSensorMQTT/src/mqtt_comm.h)
- [examples/BresserWeatherSensorMQTTCustom/BresserWeatherSensorMQTTCustom.ino](examples/BresserWeatherSensorMQTTCustom/BresserWeatherSensorMQTTCustom.ino)
- [examples/BresserWeatherSensorMQTTCustom/Readme.md](examples/BresserWeatherSensorMQTTCustom/Readme.md)
- [examples/BresserWeatherSensorMQTTCustom/src/mqtt_comm.cpp](examples/BresserWeatherSensorMQTTCustom/src/mqtt_comm.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/mqtt_comm.h](examples/BresserWeatherSensorMQTTCustom/src/mqtt_comm.h)
- [examples/BresserWeatherSensorMQTTWifiMgr/BresserWeatherSensorMQTTWifiMgr.ino](examples/BresserWeatherSensorMQTTWifiMgr/BresserWeatherSensorMQTTWifiMgr.ino)
- [examples/BresserWeatherSensorMQTTWifiMgr/src/mqtt_comm.cpp](examples/BresserWeatherSensorMQTTWifiMgr/src/mqtt_comm.cpp)
- [examples/BresserWeatherSensorMQTTWifiMgr/src/mqtt_comm.h](examples/BresserWeatherSensorMQTTWifiMgr/src/mqtt_comm.h)

</details>



The BresserWeatherSensorReceiver library provides robust MQTT integration for exporting weather data to home automation systems like Home Assistant, OpenHAB, or Domoticz. This is implemented through a modular architecture where core MQTT logic is shared across multiple example sketches, each targeting a specific deployment scenario.

## Architecture Overview

The MQTT subsystem is designed to be memory-efficient and maintainable. The core logic resides in `mqtt_comm.h` and `mqtt_comm.cpp`, which are shared between the primary MQTT examples [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:1-5]().

### MQTTTopics Struct
To manage the numerous publication and subscription paths, the library uses a `MQTTTopics` structure. This ensures a clean organization of topic strings and reduces persistent heap memory usage [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h:76-90]().

### Data Flow & Publication
The primary function `publishWeatherdata()` orchestrates the transformation of internal sensor data into MQTT payloads. It supports:
*   **Individual Sensor Topics**: Data published as JSON to `<base_topic>/<ID|Name>/data` [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:36]().
*   **Combined Payload**: A single JSON object containing all sensor data, optimized for displays [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:143-146]().
*   **Derived Metrics**: Calculated values (Dew Point, Heat Index, etc.) published to the `extra` topic [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:155]().

### Memory Optimization
The implementation uses stack-allocated `char[]` buffers for JSON serialization to eliminate heap fragmentation during repeated publication cycles [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:148-158]().
*   `PAYLOAD_SIZE` (400 bytes): For standard sensor data [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h:57]().
*   `PAYLOAD_EXTRA_SIZE` (160 bytes): For derived meteorological data [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h:61]().

Sources: [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h:54-90](), [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:140-160](), [docs/MQTT_REFACTORING.md:16-64]()

---

## Example Sketches

| Sketch | Purpose | Key Features |
| :--- | :--- | :--- |
| `BresserWeatherSensorMQTT` | Standard deployment | WiFi/MQTT secrets in `secrets.h`, static sensor mapping [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:1-15](). |
| `BresserWeatherSensorMQTTCustom` | Advanced/Modified | Localized `WeatherSensorCfg.h` for specific radio/board overrides [examples/BresserWeatherSensorMQTTCustom/Readme.md:1-10](). |
| `BresserWeatherSensorMQTTWifiMgr` | End-user friendly | WiFiManager captive portal, LittleFS config storage, DoubleResetDetector [examples/BresserWeatherSensorMQTTWifiMgr/BresserWeatherSensorMQTTWifiMgr.ino:31-35](). |

### MQTT Integration Component Mapping
This diagram maps the logical MQTT components to their corresponding code entities and file locations.

Title: MQTT Integration Code Mapping
```mermaid
graph TD
    subgraph "Logic Space"
        MQTT_COMM["MQTT Communication Logic"]
        TOPIC_MGMT["Topic Management"]
        DISCOVERY["HA Auto-Discovery"]
    end

    subgraph "Code Entities"
        M_CPP["mqtt_comm.cpp"]
        M_H["mqtt_comm.h"]
        T_STRUCT["struct MQTTTopics"]
        HA_FUNC["haAutoDiscovery()"]
        PUB_FUNC["publishWeatherdata()"]
    end

    subgraph "Storage/Config"
        SECRETS["secrets.h"]
        CFG_JSON["config.json (LittleFS)"]
    end

    MQTT_COMM --> M_CPP
    MQTT_COMM --> M_H
    TOPIC_MGMT --> T_STRUCT
    DISCOVERY --> HA_FUNC
    M_CPP --> PUB_FUNC
    
    SECRETS -.-> M_CPP
    CFG_JSON -.-> M_CPP
```
Sources: [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h:76-90](), [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:140-142](), [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:320-330](), [examples/BresserWeatherSensorMQTTWifiMgr/BresserWeatherSensorMQTTWifiMgr.ino:104-106]()

---

## Home Assistant Integration

The library supports **Home Assistant MQTT Auto-Discovery**, allowing sensors to appear automatically in HA without manual YAML configuration.

### Auto-Discovery Lifecycle
1.  **Discovery Publication**: `haAutoDiscovery()` is called at a defined `DISCOVERY_INTERVAL` [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:17-18]().
2.  **Entity Creation**: `publishAutoDiscovery()` sends configuration payloads for each sensor metric (temperature, humidity, etc.) [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h:139-149]().
3.  **Receiver Controls**: `publishControlDiscovery()` and `publishStatusDiscovery()` create entities for monitoring the receiver itself (RSSI, LWT) [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h:157-165]().

### Last Will and Testament (LWT)
The receiver publishes a status of `online` when connected and uses a "Last Will" message to set the status to `dead` or `offline` if the connection is lost [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:41]().

Sources: [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:320-350](), [examples/BresserWeatherSensorMQTT/src/mqtt_comm.h:132-165]()

---

## Remote Configuration via MQTT

The library allows remote management of the receiver's sensor filters and state via MQTT subscriptions.

### Remote Commands
| Topic | Payload | Action |
| :--- | :--- | :--- |
| `<base_topic>/reset` | `<flags>` | Resets RainGauge or Lightning counters [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:103-112](). |
| `<base_topic>/get_sensors_inc` | (empty) | Triggers publication of current include-list JSON [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:113-117](). |
| `<base_topic>/set_sensors_inc` | `{"ids": [...]}` | Updates the runtime include-filter [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:123-127](). |

### MQTT Command Processing
This diagram illustrates how an incoming MQTT message is routed to the internal library state.

Title: Remote Configuration Flow
```mermaid
sequenceDiagram
    participant Broker as MQTT Broker
    participant Comm as messageReceived()
    participant WS as WeatherSensor Class
    participant RG as RainGauge Class

    Broker->>Comm: Topic: <base>/reset, Payload: "1"
    Comm->>RG: reset(1)
    
    Broker->>Comm: Topic: <base>/set_sensors_inc, Payload: {"ids": [...]}
    Comm->>WS: setSensorsIncJson(payload)
    WS->>WS: Update sensor_ids_inc
```
Sources: [examples/BresserWeatherSensorMQTT/src/mqtt_comm.cpp:101-137](), [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:49-55]()

---

## Deep Sleep Lifecycle

For battery-powered receivers (e.g., ESP32-based), the `SLEEP_EN` mode optimizes power consumption.

1.  **Wakeup**: Controller starts and connects to WiFi/MQTT.
2.  **Reception**: Receiver waits for sensor data until `NUM_SENSORS` is reached or `AWAKE_TIMEOUT` occurs [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:23-25]().
3.  **Publication**: `publishWeatherdata()` is called.
4.  **Sleep**: The device enters deep sleep for `SLEEP_INTERVAL` [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:25]().

In `BresserWeatherSensorMQTTWifiMgr`, the `DoubleResetDetector` is used to prevent entering the captive portal configuration mode inadvertently upon waking from deep sleep [examples/BresserWeatherSensorMQTTWifiMgr/BresserWeatherSensorMQTTWifiMgr.ino:101]().

Sources: [examples/BresserWeatherSensorMQTT/BresserWeatherSensorMQTT.ino:23-26](), [examples/BresserWeatherSensorMQTTWifiMgr/BresserWeatherSensorMQTTWifiMgr.ino:101]()

---

# Page: Display, Logging & Other Output Examples

# Display, Logging & Other Output Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/BresserWeatherSensorCanvasGauges/BresserWeatherSensorCanvasGauges.ino](examples/BresserWeatherSensorCanvasGauges/BresserWeatherSensorCanvasGauges.ino)
- [examples/BresserWeatherSensorCanvasGauges/config.h](examples/BresserWeatherSensorCanvasGauges/config.h)
- [examples/BresserWeatherSensorCanvasGauges/data/favicon.png](examples/BresserWeatherSensorCanvasGauges/data/favicon.png)
- [examples/BresserWeatherSensorCanvasGauges/data/gauge.min.js](examples/BresserWeatherSensorCanvasGauges/data/gauge.min.js)
- [examples/BresserWeatherSensorCanvasGauges/data/index.html](examples/BresserWeatherSensorCanvasGauges/data/index.html)
- [examples/BresserWeatherSensorCanvasGauges/data/script.js](examples/BresserWeatherSensorCanvasGauges/data/script.js)
- [examples/BresserWeatherSensorCanvasGauges/data/style.css](examples/BresserWeatherSensorCanvasGauges/data/style.css)
- [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino](examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino)
- [examples/BresserWeatherSensorM5Core2/BresserWeatherSensorM5Core2.ino](examples/BresserWeatherSensorM5Core2/BresserWeatherSensorM5Core2.ino)
- [examples/BresserWeatherSensorM5Core2/src/utils.cpp](examples/BresserWeatherSensorM5Core2/src/utils.cpp)
- [examples/BresserWeatherSensorM5Core2/src/utils.h](examples/BresserWeatherSensorM5Core2/src/utils.h)
- [examples/BresserWeatherSensorOLED/BresserWeatherSensorOLED.ino](examples/BresserWeatherSensorOLED/BresserWeatherSensorOLED.ino)
- [examples/BresserWeatherSensorSDCard/BresserWeatherSensorSDCard.ino](examples/BresserWeatherSensorSDCard/BresserWeatherSensorSDCard.ino)
- [examples/BresserWeatherSensorSDCard/config.h](examples/BresserWeatherSensorSDCard/config.h)
- [examples/BresserWeatherSensorSDCard/src/utils.cpp](examples/BresserWeatherSensorSDCard/src/utils.cpp)
- [examples/BresserWeatherSensorSDCard/src/utils.h](examples/BresserWeatherSensorSDCard/src/utils.h)

</details>



This section covers advanced integration examples that extend the core library functionality to physical displays (OLED, M5Stack), local storage (SD card), web-based dashboards (Canvas Gauges), and home automation platforms (Domoticz). These examples demonstrate how to process the `sensor_t` data structure into various human-readable and machine-interoperable formats.

## Display Integration

The library provides examples for both generic I2C OLED displays and the integrated hardware of the M5Stack ecosystem.

### BresserWeatherSensorOLED
This example uses the `Adafruit_SSD1306` library to drive small monochrome OLED displays typically found on LILYGO LoRa boards [examples/BresserWeatherSensorOLED/BresserWeatherSensorOLED.ino:49-51](). It initializes the display via I2C [examples/BresserWeatherSensorOLED/BresserWeatherSensorOLED.ino:95-101]() and cycles through received sensor data.

*   **Key Functionality**: Uses `weatherSensor.getData()` with `RX_FLAGS` set to `DATA_COMPLETE | DATA_ALL_SLOTS` to ensure a full data set before updating the screen [examples/BresserWeatherSensorOLED/BresserWeatherSensorOLED.ino:61, 132]().
*   **Power Management**: Implements light sleep between updates using `esp_light_sleep_start()` to conserve power while maintaining display state [examples/BresserWeatherSensorOLED/BresserWeatherSensorOLED.ino:179-180]().

### BresserWeatherSensorM5Core2
Tailored for the M5Stack Core2, this sketch utilizes `M5Unified` for display management and the M5Stack LoRa868 module for reception [examples/BresserWeatherSensorM5Core2/BresserWeatherSensorM5Core2.ino:4-54]().

*   **UI Implementation**: Draws a high-contrast interface using `M5.Lcd` functions [examples/BresserWeatherSensorM5Core2/BresserWeatherSensorM5Core2.ino:122-128]().
*   **RTC Synchronization**: Synchronizes the ESP32 internal clock with the M5Core2's hardware RTC IC via `syncRTCWithExtRTC()` [examples/BresserWeatherSensorM5Core2/src/utils.cpp:101-119]().

### Display Data Flow
The following diagram illustrates how raw radio packets are transformed into visual information on a display.

**Display Output Data Flow**
```mermaid
graph TD
    subgraph "Radio Space"
        A["SX1276/CC1101"] -- "Raw Pulse" --> B["WeatherSensor::decodeMessage()"]
    end

    subgraph "Code Entity Space"
        B -- "sensor_t" --> C["weatherSensor.sensor[i]"]
        C -- "temp_c, humidity" --> D["display.print() / M5.Lcd.printf()"]
    end

    subgraph "Physical Space"
        D -- "I2C/SPI" --> E["SSD1306 OLED / M5Stack LCD"]
    end
```
Sources: [examples/BresserWeatherSensorOLED/BresserWeatherSensorOLED.ino:143-176](), [examples/BresserWeatherSensorM5Core2/BresserWeatherSensorM5Core2.ino:175-210]()

---

## Data Logging (SD Card)

Logging examples provide persistent storage of weather history in CSV format on FAT32-formatted SD cards.

### Implementation Details
The `BresserWeatherSensorSDCard` sketch manages file I/O and time-stamping. It supports various LILYGO and M5Stack pin mappings for the SPI-based SD interface [examples/BresserWeatherSensorSDCard/BresserWeatherSensorSDCard.ino:76-95]().

*   **File Naming**: Files are created daily using the pattern `bresser-YYYY-MM-DD.csv` [examples/BresserWeatherSensorSDCard/config.h:63]().
*   **Data Formatting**: The `receiveSensorData()` function constructs a CSV string by checking `valid` and `ok` flags for each metric (temperature, humidity, wind, rain, UV, etc.) [examples/BresserWeatherSensorSDCard/BresserWeatherSensorSDCard.ino:120-200]().
*   **Time Management**: Supports internal ESP32 RTC (set from compile time) or external I2C RTC chips (DS3231, PCF8563, etc.) via `RTClib` [examples/BresserWeatherSensorSDCard/src/utils.cpp:49-55, 139-176]().

**Logging Execution Logic**
```mermaid
sequenceDiagram
    participant W as WeatherSensor
    participant U as utils.cpp (RTC)
    participant S as SD Card
    
    W->>W: getData(RX_TIMEOUT)
    W->>U: get_rtc() / unixtime_to_iso8601()
    U-->>W: Timestamp String
    W->>W: format CSV logEntry
    W->>S: SD.open(filename, FILE_APPEND)
    S->>S: logFile.println(logEntry)
    S->>W: close()
```
Sources: [examples/BresserWeatherSensorSDCard/BresserWeatherSensorSDCard.ino:102-205](), [examples/BresserWeatherSensorSDCard/src/utils.cpp:84-91]()

---

## Web Dashboard (Canvas Gauges)

The `BresserWeatherSensorCanvasGauges` example implements a modern web dashboard using Server-Sent Events (SSE) and the `canvas-gauges` JavaScript library [examples/BresserWeatherSensorCanvasGauges/BresserWeatherSensorCanvasGauges.ino:6-14]().

### System Components
1.  **Backend (ESP32)**:
    *   `AsyncWebServer`: Serves static files from LittleFS and handles the `/events` SSE stream [examples/BresserWeatherSensorCanvasGauges/BresserWeatherSensorCanvasGauges.ino:126-129]().
    *   `RainGauge`: Integrates the `RainGauge` class to provide hourly, daily, and monthly statistics [examples/BresserWeatherSensorCanvasGauges/BresserWeatherSensorCanvasGauges.ino:141, 177-181]().
    *   `JSON Serialization`: Uses `ArduinoJson` to package sensor readings into a `readings` object [examples/BresserWeatherSensorCanvasGauges/BresserWeatherSensorCanvasGauges.ino:132, 144-182]().

2.  **Frontend (HTML/JS)**:
    *   `index.html`: Defines the layout and containers for Temperature, Humidity, Wind, and Rain gauges [examples/BresserWeatherSensorCanvasGauges/data/index.html:20-46]().
    *   `script.js`: Initializes `RadialGauge` and `LinearGauge` objects and listens for SSE updates to refresh gauge values dynamically [examples/BresserWeatherSensorCanvasGauges/data/script.js:19-302]().

**Web Server Architecture**
```mermaid
graph LR
    subgraph "ESP32 Firmware"
        WS["WeatherSensor"] --> RG["RainGauge::update()"]
        RG --> JSON["readings (JsonDocument)"]
        JSON --> SSE["AsyncEventSource ('/events')"]
    end
    
    subgraph "Browser (Client)"
        SSE -- "SSE Data" --> JS["script.js (EventSource)"]
        JS --> CG["canvas-gauges (DOM Update)"]
    end
```
Sources: [examples/BresserWeatherSensorCanvasGauges/BresserWeatherSensorCanvasGauges.ino:129-141](), [examples/BresserWeatherSensorCanvasGauges/data/script.js:1-16]()

---

## Domoticz Integration

The `BresserWeatherSensorDomoticz` sketch bridges the library to the Domoticz home automation system via MQTT [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino:4-7]().

### MQTT Mapping
Data is published to the `domoticz/in` topic using a specific JSON format required by the Domoticz MQTT plugin [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino:38]().

| Sensor Type | Domoticz IDX Variable | JSON Payload Example |
| :--- | :--- | :--- |
| Wind | `DOMO_WIND_IDX` | `{"idx": 877, "svalue": "dir;dir_str;avg;gust;..."}` |
| Rain | `DOMO_RAIN_IDX` | `{"idx": 878, "svalue": "rate;total"}` |
| Temp/Hum | `DOMO_TH_IDX` | `{"idx": 876, "svalue": "temp;hum;status"}` |

### Logic Flow
1.  **Connection**: Establishes WiFi, then MQTT connection with Last Will and Testament (LWT) [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino:9, 37-39]().
2.  **Acquisition**: Calls `ws.getData()` until sensors defined in `NUM_SENSORS` are received or `RX_TIMEOUT` is reached [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino:12, 114]().
3.  **Calculation**: Uses `WeatherUtils` for derived metrics and `RainGauge` for rainfall accumulation [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino:153-154]().
4.  **Publication**: Formats and sends MQTT messages at `DATA_INTERVAL` [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino:19, 116]().
5.  **Sleep**: If `SLEEP_EN` is true, enters deep sleep until the next `SLEEP_INTERVAL` [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino:22-24, 121]().

Sources: [examples/BresserWeatherSensorDomoticz/BresserWeatherSensorDomoticz.ino:108-118]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CppUTest.yml](.github/workflows/CppUTest.yml)
- [.github/workflows/arduino-lint.yml](.github/workflows/arduino-lint.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/spell-check.yml](.github/workflows/spell-check.yml)
- [test/.gitkeep](test/.gitkeep)
- [test/Makefile](test/Makefile)
- [test/makefiles/Makefile_Tests.mk](test/makefiles/Makefile_Tests.mk)
- [test/src/AllTests.cpp](test/src/AllTests.cpp)
- [test/src/TestRainGaugeReal.cpp](test/src/TestRainGaugeReal.cpp)
- [test/src/TestRainGaugeReal_head.txt](test/src/TestRainGaugeReal_head.txt)

</details>



The **BresserWeatherSensorReceiver** project employs a robust unit testing suite to validate the complex logic involved in sensor data decoding, rainfall accumulation, and lightning strike tracking. Because the library is designed for Arduino-compatible microcontrollers, the testing infrastructure uses a combination of **CppUTest** and header mocks to allow core logic to be compiled and verified on a standard Linux environment (local or CI).

### Purpose and Scope
The test suite ensures that:
1.  **Stateful Logic** (e.g., `RainGauge` and `Lightning` counters) handles overflows, startups, and time-boundary transitions correctly.
2.  **Derived Metrics** (e.g., `WeatherUtils` calculations) produce mathematically accurate results.
3.  **Regressions** are caught automatically during development via GitHub Actions.

---

### Test Framework and Build System
The testing environment is decoupled from the Arduino IDE. It uses a `Makefile`-based system to compile the library source files alongside test scripts. 

**Key Components:**
*   **CppUTest:** The primary C++ testing framework [test/src/AllTests.cpp:30-32]().
*   **Mocks & Overrides:** To compile Arduino code on Linux, the system provides "header overrides" for `Arduino.h` and `Preferences.h`, along with mocks for logging [test/Makefile:17-19]().
*   **Coverage Reporting:** The build system integrates `lcov` to generate code coverage reports, which are then uploaded to Coveralls [test/Makefile:27-30]().

For details on setting up the local environment and the mock system, see **[Test Framework Setup & Build](#5.1)**.

### Unit Test Organization
Tests are organized by module, targeting specific classes and utility functions within the `src/` directory.

| Test Module | Target Class/Module | Primary Focus |
| :--- | :--- | :--- |
| `TestRainGauge.cpp` | `RainGauge` | Hourly/Daily/Weekly/Monthly bins, counter overflows. |
| `TestRainGaugeReal.cpp` | `RainGauge` | Replay of real-world precipitation data [test/src/TestRainGaugeReal.cpp:5-7](). |
| `TestLightning.cpp` | `Lightning` | Strike count updates and distance tracking. |
| `TestWeatherUtils.cpp` | `WeatherUtils` | Heat index, dew point, and Beaufort conversions. |
| `TestRollingCounter.cpp` | `RollingCounter` | Circular buffer index and history logic. |

For details on individual test cases and data replay strategies, see **[Unit Test Modules](#5.2)**.

---

### Code-to-Test Mapping
The following diagram illustrates how the test infrastructure maps specific test files to the core library components.

**Test Mapping Diagram**
```mermaid
graph TD
    subgraph "Test Space (test/src/)"
        TRG["TestRainGauge.cpp"]
        TRGR["TestRainGaugeReal.cpp"]
        TL["TestLightning.cpp"]
        TWU["TestWeatherUtils.cpp"]
        TRC["TestRollingCounter.cpp"]
    end

    subgraph "Code Entity Space (src/)"
        RG["RainGauge.cpp"]
        L["Lightning.cpp"]
        WU["WeatherUtils.cpp"]
        RC["RollingCounter.cpp"]
    end

    TRG --> RG
    TRGR --> RG
    TL --> L
    TWU --> WU
    TRC --> RC
    RG -- "inherits" --> RC
    L -- "inherits" --> RC
```
**Sources:** [test/makefiles/Makefile_Tests.mk:3-16](), [test/src/TestRainGaugeReal.cpp:48-49]()

---

### Continuous Integration (CI)
The project utilizes GitHub Actions to automate the testing lifecycle. Every push to the `main` branch or pull request triggers the `CppUTest.yml` workflow.

**CI Workflow Steps:**
1.  **Environment Setup:** Installs `cpputest` and `lcov` on an `ubuntu-latest` runner [.github/workflows/CppUTest.yml:30-31]().
2.  **Execution:** Runs the test suite via `make lcov` [.github/workflows/CppUTest.yml:43]().
3.  **Reporting:** Generates an `lcov.info` file and uploads it to Coveralls for tracking coverage trends [.github/workflows/CppUTest.yml:46-50]().
4.  **Compliance:** Parallel workflows run `arduino-lint` to ensure library metadata remains valid [.github/workflows/arduino-lint.yml:9-11]().

**CI Infrastructure Overview**
```mermaid
graph LR
    subgraph "GitHub Actions"
        W1["CppUTest.yml"]
        W2["arduino-lint.yml"]
        W3["doxygen.yml"]
    end

    subgraph "Local Actions"
        M["make lcov"]
        C["make clean"]
    end

    W1 -- "executes" --> M
    M -- "generates" --> L["lcov.info"]
    L -- "uploaded to" --> CO["Coveralls.io"]
    W3 -- "runs" --> DX["Doxygen"]
    DX -- "deploys" --> GP["GitHub Pages"]
```
**Sources:** [.github/workflows/CppUTest.yml:19-50](), [.github/workflows/doxygen.yml:19-33](), [test/Makefile:27-36]()

---
**Sources:**
* [.github/workflows/CppUTest.yml:1-51]()
* [.github/workflows/arduino-lint.yml:1-14]()
* [test/Makefile:1-39]()
* [test/makefiles/Makefile_Tests.mk:1-20]()
* [test/src/AllTests.cpp:28-32]()
* [test/src/TestRainGaugeReal.cpp:1-100]()

---

# Page: Test Framework Setup & Build

# Test Framework Setup & Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [test/.gitkeep](test/.gitkeep)
- [test/Makefile](test/Makefile)
- [test/MakefileWorker.mk](test/MakefileWorker.mk)
- [test/MakefileWorkerOverrides.mk](test/MakefileWorkerOverrides.mk)
- [test/header_overrides/Arduino.h](test/header_overrides/Arduino.h)
- [test/header_overrides/Preferences.h](test/header_overrides/Preferences.h)
- [test/makefiles/.gitkeep](test/makefiles/.gitkeep)
- [test/makefiles/Makefile_Tests.mk](test/makefiles/Makefile_Tests.mk)
- [test/mocks/WStringMock.cpp](test/mocks/WStringMock.cpp)
- [test/mocks/WStringMock.h](test/mocks/WStringMock.h)
- [test/mocks/log_w_mock.h](test/mocks/log_w_mock.h)
- [test/raindata2test.pl](test/raindata2test.pl)
- [test/src/AllTests.cpp](test/src/AllTests.cpp)
- [test/src/TestRainGaugeReal.cpp](test/src/TestRainGaugeReal.cpp)
- [test/src/TestRainGaugeReal_head.txt](test/src/TestRainGaugeReal_head.txt)
- [test/src/TestRollingCounter.cpp](test/src/TestRollingCounter.cpp)

</details>



The BresserWeatherSensorReceiver library utilizes the **CppUTest** framework to ensure the reliability of its post-processing algorithms (Rainfall and Lightning statistics) and meteorological calculations. Because the library is designed for the Arduino ecosystem, the test suite includes a sophisticated mocking layer to simulate Arduino-specific headers and types on a standard Linux/POSIX host environment.

## Framework Architecture

The testing infrastructure is built around a recursive Makefile system that decouples the test logic from the Arduino hardware. It allows for local execution, code coverage analysis, and automated validation via GitHub Actions.

### System Component Overview

| Component | Role | Code Entity |
|:---|:---|:---|
| **Test Runner** | Entry point for all unit tests | `test/src/AllTests.cpp` |
| **Build Logic** | Orchestrates compilation of mocks and sources | `test/Makefile`, `test/MakefileWorker.mk` |
| **Hardware Abstraction** | Stubs for Arduino-specific headers | `test/header_overrides/` |
| **Mocks** | Implementations of Arduino classes (e.g., String) | `test/mocks/WStringMock.cpp` |
| **Data Replay** | Script to convert real-world CSV to test vectors | `test/raindata2test.pl` |

### Test Data Flow
The following diagram illustrates how source code and test code are merged by the build system to produce a test executable.

**Test Build and Execution Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        SRC["src/*.cpp"]
    end

    subgraph "Test Space"
        TST_SRC["test/src/Test*.cpp"]
        ALL_TST["test/src/AllTests.cpp"]
    end

    subgraph "Mock Space"
        HDR_OVR["test/header_overrides/ (Arduino.h, Preferences.h)"]
        WSTR["test/mocks/WStringMock.cpp"]
    end

    subgraph "Build System"
        MK_MAIN["test/Makefile"]
        MK_WORK["test/MakefileWorker.mk"]
        MK_OVER["test/MakefileWorkerOverrides.mk"]
    end

    SRC --> MK_WORK
    TST_SRC --> MK_WORK
    ALL_TST --> MK_WORK
    HDR_OVR --> MK_WORK
    WSTR --> MK_WORK
    
    MK_MAIN -->|Invokes| MK_OVER
    MK_OVER -->|Includes| MK_WORK
    
    MK_WORK -->|Compiles| BIN["build/RainGauge/RainGauge_tests"]
    BIN -->|Executes| RES["Test Results / LCOV Coverage"]
```
**Sources:** [test/Makefile:1-20](), [test/MakefileWorker.mk:1-30](), [test/MakefileWorkerOverrides.mk:1-29]()

---

## Build System Implementation

The build system is based on `MakefileWorker.mk`, a standard CppUTest helper that handles dependency tracking and object file management.

### Makefile Structure
1.  **test/Makefile**: The top-level entry point. It defines paths like `PROJECT_SRC_DIR` and `UNITTEST_ROOT`, and searches for individual test makefiles in `test/makefiles/` [test/Makefile:1-15]().
2.  **test/MakefileWorkerOverrides.mk**: Configures the CppUTest environment. It sets `CPPUTEST_HOME` (defaulting to `/usr` on Linux), enables memory leak detection, and defines the `INSIDE_UNITTEST` macro used to guard code blocks in the main library [test/MakefileWorkerOverrides.mk:7-29]().
3.  **test/makefiles/Makefile_Tests.mk**: Defines the specific `SRC_FILES` from the library (e.g., `RainGauge.cpp`, `WeatherUtils.cpp`) and the `TEST_SRC_FILES` to be linked together [test/makefiles/Makefile_Tests.mk:3-16]().

### Code Coverage (lcov)
The build system integrates `gcov` and `lcov` to generate HTML coverage reports.
*   **Flags**: `CPPUTEST_USE_GCOV=Y` and `GCOV_ARGS=-b -c` are exported to enable branch coverage [test/MakefileWorkerOverrides.mk:34-36]().
*   **Generation**: Running `make lcov` triggers `genhtml` to process the tracefiles and output a report in `build/test_coverage/` [test/Makefile:28-30]().

**Sources:** [test/Makefile:27-33](), [test/MakefileWorkerOverrides.mk:34-37]()

---

## Mocking & Overrides

To compile Arduino code on a host PC, the framework "overrides" standard Arduino headers.

### Header Overrides
The directory `test/header_overrides/` contains stubs that satisfy the compiler without requiring the Arduino core:
*   **Arduino.h**: Maps ESP32 logging macros (`log_e`, `log_w`, etc.) to standard `printf` and defines `RTC_DATA_ATTR` as `static` so that variables intended for RTC memory work as normal static variables during tests [test/header_overrides/Arduino.h:3-7]().
*   **WStringMock**: A full implementation of the Arduino `String` class, including Short String Optimization (SSO) and `dtostrf` support, allowing the library's string manipulation to be tested exactly as it would run on an MCU [test/mocks/WStringMock.cpp:30-106]().

### Mock Logic Association
The following diagram shows how Arduino-specific code entities are mapped to testable host entities.

**Arduino-to-POSIX Mapping**
```mermaid
graph LR
    subgraph "Arduino Environment"
        LOG_W["log_w(...)"]
        RTC_ATTR["RTC_DATA_ATTR"]
        ARD_STR["String"]
        PREF["Preferences.h"]
    end

    subgraph "Test Mock Implementation"
        M_LOG["printf(...) via Arduino.h override"]
        M_RTC["static keyword"]
        M_STR["WStringMock.cpp implementation"]
        M_PREF["Preferences.h stub"]
    end

    LOG_W -.->|Overridden by| M_LOG
    RTC_ATTR -.->|Defined as| M_RTC
    ARD_STR -.->|Linked to| M_STR
    PREF -.->|Stubbed in| M_PREF
```
**Sources:** [test/header_overrides/Arduino.h:1-8](), [test/mocks/WStringMock.h:132-173](), [test/Makefile:17-19]()

---

## Test Execution

### Local Execution
To run the tests locally, a Linux environment with `cpputest`, `lcov`, and `build-essential` is required.

```bash
cd test
# Build and run all tests
make

# Run specific tests using a filter
make UNITTEST_MAKEFILE_FILTER=Tests

# Generate coverage report
make lcov
```

### Entry Point: AllTests.cpp
The `AllTests.cpp` file is the standard CppUTest entry point. It invokes the `CommandLineTestRunner`, which automatically discovers all `TEST()` and `TEST_GROUP()` blocks defined across the `Test*.cpp` files [test/src/AllTests.cpp:1-10]().

### Real-World Data Testing
The framework includes `raindata2test.pl`, a Perl script that converts CSV rainfall data (e.g., from public datasets like Pottery Fields) into C++ unit test calls. It calculates expected `pastHour`, `currentDay`, etc., and generates `DOUBLES_EQUAL` assertions [test/raindata2test.pl:131-139](). These generated tests are found in `TestRainGaugeReal.cpp` [test/src/TestRainGaugeReal.cpp:90-105]().

**Sources:** [test/Makefile:14-15](), [test/raindata2test.pl:48-70](), [test/src/TestRainGaugeReal.cpp:45-50]()

---

# Page: Unit Test Modules

# Unit Test Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/RollingCounter.md](docs/RollingCounter.md)
- [docs/TEST_COVERAGE_SUMMARY.md](docs/TEST_COVERAGE_SUMMARY.md)
- [docs/TEST_RAINGAUGE_COVERAGE.md](docs/TEST_RAINGAUGE_COVERAGE.md)
- [examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.cpp](examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.cpp)
- [examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.h](examples/BresserWeatherSensorMQTTCustom/src/RollingCounter.h)
- [keywords.txt](keywords.txt)
- [src/Lightning.cpp](src/Lightning.cpp)
- [src/Lightning.h](src/Lightning.h)
- [test/.gitignore](test/.gitignore)
- [test/README.md](test/README.md)
- [test/makefiles/Makefile_Tests.mk](test/makefiles/Makefile_Tests.mk)
- [test/src/AllTests.cpp](test/src/AllTests.cpp)
- [test/src/TestLightning.cpp](test/src/TestLightning.cpp)
- [test/src/TestRainGauge.cpp](test/src/TestRainGauge.cpp)
- [test/src/TestRainGaugeReal.cpp](test/src/TestRainGaugeReal.cpp)
- [test/src/TestRainGaugeReal_head.txt](test/src/TestRainGaugeReal_head.txt)
- [test/src/TestRollingCounter.cpp](test/src/TestRollingCounter.cpp)
- [test/src/TestWeatherUtils.cpp](test/src/TestWeatherUtils.cpp)

</details>



This page documents the unit test suite for the `BresserWeatherSensorReceiver` library. The tests are built using the **CppUTest** framework and provide extensive coverage for meteorological calculations, rainfall statistics, lightning tracking, and the underlying data buffering logic.

## Overview of Test Infrastructure

The unit tests are designed to validate the logic of stateful post-processing modules without requiring physical hardware. They use mocks for Arduino-specific functions (like `log_w()`) and simulate the passage of time using `time_t` and `tm` structures.

| Test File | Target Module | Key Coverage Areas |
| :--- | :--- | :--- |
| `TestRainGauge.cpp` | `RainGauge` | Overflows, startup flags, calendar boundary resets. |
| `TestRainGaugeReal.cpp` | `RainGauge` | Real-world data replay (Pottery Fields dataset). |
| `TestLightning.cpp` | `Lightning` | Strike counting, hourly history, distance tracking. |
| `TestWeatherUtils.cpp` | `WeatherUtils` | Derived metrics (Dew Point, Heat Index, etc.). |
| `TestRollingCounter.cpp` | `RollingCounter` | Circular buffer indexing and missed entry handling. |

Sources: [test/makefiles/Makefile_Tests.mk:1-20](), [test/src/AllTests.cpp:28-32]()

---

## RainGauge Testing

The `RainGauge` tests ensure that rainfall accumulation is calculated correctly across various edge cases, including sensor resets and counter wraps.

### Artificial Scenarios (`TestRainGauge.cpp`)
This module tests the logic of `RainGauge::update()` and the various timeframe getters.
*   **Hourly/Daily/Weekly/Monthly Totals**: Validates that rain is correctly attributed to the current hour, day, week, and month based on timestamps [test/src/TestRainGauge.cpp:204-295]().
*   **Overflow Handling**: Simulates the raw sensor counter reaching its maximum value (e.g., `WEATHER0_RAIN_OV`) and wrapping back to zero [test/src/TestRainGauge.cpp:136-150]().
*   **Startup Logic**: Ensures that if the sensor's "startup" flag is set, the class handles the jump in counter values as a reset rather than a massive rainfall event [test/src/TestRainGauge.cpp:184-190]().
*   **Update Rate Changes**: Tests the ability to change the effective history buffer size at runtime via `setUpdateRate()` [test/src/TestRainGauge.cpp:38-39]().

### Real-World Replay (`TestRainGaugeReal.cpp`)
This test uses data from the **Pottery Fields** rain gauge dataset. It validates the library's algorithm against a known sequence of rainfall events over several days [test/src/TestRainGaugeReal.cpp:4-6](). Data is fed into the `RainGauge::update()` method with 15-minute resolution to verify that the accumulated totals match expected values [test/src/TestRainGaugeReal.cpp:97-178]().

### RainGauge Test Data Flow
The following diagram illustrates how test data flows from the test harness into the `RainGauge` logic.

Title: RainGauge Test Data Flow
```mermaid
graph LR
    subgraph "Test Harness (TestRainGauge.cpp)"
        A["setTime()"] --> B["rainGauge.update(ts, rainSensor)"]
    end

    subgraph "Code Under Test (RainGauge.cpp)"
        B --> C["RollingCounter::calculateIndex()"]
        C --> D["Update nvData_t"]
        D --> E["sumHistory()"]
    end

    subgraph "Assertions"
        E --> F["DOUBLES_EQUAL(expected, pastHour())"]
    end
```
Sources: [test/src/TestRainGauge.cpp:64-70](), [test/src/TestRainGauge.cpp:218-219](), [test/src/TestRainGaugeReal.cpp:91-105]()

---

## Lightning Testing (`TestLightning.cpp`)

The `Lightning` test suite focuses on the `Lightning` class, which tracks strikes and estimated distances.

*   **Basic Event Tracking**: Validates `lastEvent()` returns the correct timestamp, strike count, and distance after an `update()` [test/src/TestLightning.cpp:151-165]().
*   **Hourly History**: Checks the `pastHour()` strike count and the "quality" metric (fraction of valid history bins) [test/src/TestLightning.cpp:214-233]().
*   **Counter Overflow**: Specifically tests the `LIGHTNINGCOUNT_MAX_VALUE` (1600) wrap-around logic [test/src/TestLightning.cpp:110-116]().
*   **Missed Cycles**: Simulates gaps in reception to ensure `markMissedEntries()` correctly invalidates the history buffer [test/src/TestLightning.cpp:102-108]().

Sources: [test/src/TestLightning.cpp:137-196](), [src/Lightning.h:93-107]()

---

## WeatherUtils Testing (`TestWeatherUtils.cpp`)

This module performs pure functional testing of the meteorological formulas defined in `WeatherUtils.cpp`.

| Function | Test Cases |
| :--- | :--- |
| `calcdewpoint()` | Positive/Negative temps, 100% humidity [test/src/TestWeatherUtils.cpp:115-159](). |
| `calcwindchill()` | Various wind speeds and sub-zero temperatures [test/src/TestWeatherUtils.cpp:164-192](). |
| `calcheatindex()` | High temperature and humidity combinations [test/src/TestWeatherUtils.cpp:197-225](). |
| `calcwbgt()` | Wet Bulb Globe Temperature calculation [test/src/TestWeatherUtils.cpp:264-268](). |
| `windspeed_ms_to_bft()` | Conversion from m/s to Beaufort scale. |

Sources: [test/src/TestWeatherUtils.cpp:48-110]()

---

## RollingCounter Base Class Testing (`TestRollingCounter.cpp`)

Because `RainGauge` and `Lightning` both inherit from `RollingCounter`, this test file validates the shared core logic using a `TestableRollingCounter` mock class [test/src/TestRollingCounter.cpp:10-34]().

### Logic Components Tested
1.  **Index Calculation**: Verifies `calculateIndex()` correctly maps time (minutes/hours) to buffer slots based on the `updateRate` [test/src/TestRollingCounter.cpp:54-69]().
2.  **Missed Entry Marking**: Ensures that gaps between updates result in history bins being set to `-1` (invalid) [test/src/TestRollingCounter.cpp:113-131]().
3.  **History Summation**: Tests `sumHistory()` with varying "Quality Thresholds" to determine if a result should be considered valid [test/src/TestRollingCounter.cpp:78-104]().

### RollingCounter Class Relationship
This diagram shows the relationship between the testable mock, the base class, and the production implementations.

Title: RollingCounter Inheritance and Test Mock
```mermaid
classDiagram
    class RollingCounter {
        #calculateIndex()
        #markMissedEntries()
        #sumHistory()
        +getUpdateRate()
    }
    class TestableRollingCounter {
        +calculateIndex()
        +sumHistoryPublic()
    }
    class RainGauge {
        +update()
        +pastHour()
    }
    class Lightning {
        +update()
        +pastHour()
    }

    RollingCounter <|-- TestableRollingCounter : "Unit Test Mock"
    RollingCounter <|-- RainGauge : "Production"
    RollingCounter <|-- Lightning : "Production"
```
Sources: [test/src/TestRollingCounter.cpp:10-34](), [src/Lightning.h:144](), [test/makefiles/Makefile_Tests.mk:3-7]()

---

# Page: CI/CD & Developer Tooling

# CI/CD & Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/CppUTest.yml](.github/workflows/CppUTest.yml)
- [.github/workflows/arduino-lint.yml](.github/workflows/arduino-lint.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/spell-check.yml](.github/workflows/spell-check.yml)
- [library.properties](library.properties)
- [package.json](package.json)

</details>



This section provides an overview of the automated pipelines and local development utilities used to maintain the **BresserWeatherSensorReceiver** library. The project leverages GitHub Actions for continuous integration and a suite of local scripts to streamline compilation and hardware testing.

## GitHub Actions Workflows

The repository includes a comprehensive CI suite that validates code quality, cross-platform compatibility, and documentation accuracy on every push to the `main` branch.

### Automated Pipelines Overview

| Workflow | Purpose | Key Tools |
| :--- | :--- | :--- |
| **CI** | Multi-board compilation matrix | `arduino-cli` |
| **CppUTest** | Unit testing and code coverage | `cpputest`, `lcov`, `Coveralls` |
| **Doxygen** | API documentation & `keywords.txt` | `doxygen`, `xsltproc` |
| **Arduino-lint** | Library structure compliance | `arduino-lint-action` |
| **Spell Check** | Static analysis of text/comments | `codespell` |

### CI Workflow (Compilation Matrix)
The primary CI pipeline [ .github/workflows/CI.yml:1-10 ]() ensures that the library and its examples compile correctly across a wide range of hardware architectures, including ESP32, ESP8266, and RP2040 [ .github/workflows/CI.yml:15-34 ](). It dynamically manages library dependencies such as `RadioLib`, `MQTT`, and `WiFiManager` [ .github/workflows/CI.yml:113-128 ]() to simulate a clean user environment.

For details, see [GitHub Actions Workflows](#6.1).

**Sources:** [ .github/workflows/CI.yml:1-153 ](), [ library.properties:10-10 ]()

---

## VS Code & Local Developer Tools

Local development is supported by a set of scripts and configuration files located in the `.vscode/` and `scripts/` directories. These tools are designed to bridge the gap between the IDE and the hardware.

### Tooling Architecture

The following diagram illustrates how local scripts interact with the codebase and hardware during the development cycle.

**Development Tooling Flow**
```mermaid
graph LR
    subgraph "Local Environment"
        VS["VS Code (tasks.json)"] --> ACR["arduino-compile-runner.sh"]
        ACR --> ACW["arduino-cli-wrapper.sh"]
        ACW --> ACH["arduino_compile_helper.py"]
    end

    subgraph "Hardware Interaction"
        SL["serial_logger.py"] --- HW["Target Board"]
        SRM["serial_reset_monitor.py"] --- HW
    end

    subgraph "External Integration"
        DUD["datacake_uplink_decoder.js"] --- MQTT["MQTT Broker"]
        R2T["raindata2test.pl"] --- UT["Unit Tests"]
    end
```

### Key Utilities
*   **Compilation Helpers**: A chain of scripts (`arduino-compile-runner.sh`, `arduino-cli-wrapper.sh`, and `arduino_compile_helper.py`) automates the `arduino-cli` commands for different board configurations.
*   **Serial Management**: `serial_logger.py` and `serial_reset_monitor.py` provide robust alternatives to the standard Arduino Serial Monitor, specifically tailored for long-term logging and debugging.
*   **Data Integration**:
    *   `scripts/datacake_uplink_decoder.js`: Provides a payload decoder for the Datacake IoT platform.
    *   `scripts/raindata2test.pl`: A Perl script used to transform raw sensor captures into test vectors for the `RainGauge` unit tests.

For details, see [VS Code & Local Developer Tools](#6.2).

**Sources:** [ package.json:1-36 ](), [ .github/workflows/CppUTest.yml:40-43 ]()

---

## Testing & Documentation

The project maintains a strict relationship between code changes and documentation updates.

### Documentation Pipeline
The Doxygen workflow [ .github/workflows/doxygen.yml:1-35 ]() performs two critical tasks:
1.  **API Reference**: Generates HTML documentation from source comments and deploys it to GitHub Pages.
2.  **Arduino IDE Integration**: Uses `xsltproc` and a custom stylesheet (`doxygen2keywords.xsl`) to transform Doxygen XML output into a `keywords.txt` file [ .github/workflows/doxygen.yml:22-28 ](), ensuring syntax highlighting in the Arduino IDE is always up to date.

### Unit Testing
Unit tests are executed using the CppUTest framework. The `CppUTest.yml` workflow [ .github/workflows/CppUTest.yml:3-11 ]() runs these tests and generates a coverage report via `lcov`, which is then uploaded to Coveralls to track testing progress over time [ .github/workflows/CppUTest.yml:46-50 ]().

**CI/CD Entity Mapping**
```mermaid
graph TD
    subgraph "GitHub Actions (CI Space)"
        CI_YML["CI.yml"]
        CPP_YML["CppUTest.yml"]
        DOX_YML["doxygen.yml"]
    end

    subgraph "Code Entities (Source Space)"
        LIB_PROP["library.properties"]
        DOXYFILE["Doxyfile"]
        TEST_MK["test/Makefile"]
    end

    CI_YML -->|Validates| LIB_PROP
    CPP_YML -->|Executes| TEST_MK
    DOX_YML -->|Processes| DOXYFILE
```

**Sources:** [ .github/workflows/doxygen.yml:1-35 ](), [ .github/workflows/CppUTest.yml:1-52 ]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/CppUTest.yml](.github/workflows/CppUTest.yml)
- [.github/workflows/arduino-lint.yml](.github/workflows/arduino-lint.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/spell-check.yml](.github/workflows/spell-check.yml)
- [Doxyfile](Doxyfile)
- [library.properties](library.properties)
- [package.json](package.json)

</details>



The BresserWeatherSensorReceiver library utilizes GitHub Actions to ensure code quality, cross-platform compatibility, and up-to-date documentation. The CI/CD pipeline consists of six distinct workflows that automate compilation tests across various hardware architectures, execute unit tests with coverage reporting, lint the library for Arduino compliance, and manage documentation deployment.

## Workflow Overview

The following diagram illustrates the triggers and data flow between the GitHub environment and the automated jobs.

### Workflow Execution Flow
```mermaid
graph TD
    subgraph "Triggers"
        A["Push to main"]
        B["Pull Request"]
        C["Workflow Dispatch"]
    end

    subgraph "Workflows"
        D["CI.yml (arduino-cli)"]
        E["CppUTest.yml (Unit Tests)"]
        F["doxygen.yml (Docs)"]
        G["arduino-lint.yml"]
        H["spell-check.yml"]
    end

    subgraph "Outputs"
        I["Build Artifacts/Status"]
        J["Coveralls Coverage"]
        K["GitHub Pages (API Docs)"]
        L["keywords.txt"]
    end

    A --> D & E & F & G & H
    B --> D & E & G & H
    C --> D & E & F & H

    D --> I
    E --> J
    F --> K & L
```
Sources: [.github/workflows/CI.yml:3-9](), [.github/workflows/CppUTest.yml:6-15](), [.github/workflows/doxygen.yml:3-7](), [.github/workflows/arduino-lint.yml:3](), [.github/workflows/spell-check.yml:3-10]()

---

## 1. CI (Continuous Integration)
The `CI.yml` workflow is the primary build validation suite. It uses a matrix strategy to compile the library's examples against a wide array of target hardware using the `arduino-cli`.

### Compilation Matrix
The workflow defines a board matrix covering three major architectures:
*   **ESP32**: Includes variants like standard ESP32, FireBeetle32, TTGO LoRa32, LilyGO T3S3 (SX1262/SX1276/LR1121), and Heltec V3 [[.github/workflows/CI.yml:16-31]()].
*   **ESP8266**: Generic ESP8266 modules [[.github/workflows/CI.yml:32-33]()].
*   **RP2040**: Adafruit Feather RP2040 [[.github/workflows/CI.yml:34-34]()].

### Build Logic and Filtering
The workflow implements complex skip-pattern logic to avoid compiling examples that are incompatible with specific hardware (e.g., skipping OLED examples on boards without integrated displays) [[.github/workflows/CI.yml:84-106]()].

### CI Build Pipeline
```mermaid
sequenceDiagram
    participant GH as GitHub Runner
    participant CLI as arduino-cli
    participant Libs as Library Manager
    
    GH->>CLI: Install arduino-cli
    GH->>Libs: Install Dependencies (RadioLib, ArduinoJson, etc.)
    GH->>CLI: Install Platforms (esp32:esp32, esp8266:esp8266, rp2040:rp2040)
    loop For each .ino in examples/
        GH->>GH: Check skip-pattern for matrix.board
        alt Not Skipped
            GH->>CLI: compile --fqbn matrix.board
            CLI-->>GH: Success/Failure
        else Skipped
            GH->>GH: Log Skip Message
        end
    end
```
Sources: [.github/workflows/CI.yml:13-35](), [.github/workflows/CI.yml:113-128](), [.github/workflows/CI.yml:145-155]()

---

## 2. CppUTest (Unit Testing & Coverage)
The `CppUTest.yml` workflow focuses on logic validation and code coverage. Unlike the CI workflow which tests hardware compilation, this runs in a native Linux environment using mocks for Arduino-specific functions.

*   **Framework**: Uses `CppUTest` and `lcov` [[.github/workflows/CppUTest.yml:31-31]()].
*   **Execution**: Navigates to the `test/` directory and executes `make lcov` [[.github/workflows/CppUTest.yml:42-43]()].
*   **Coverage**: Uploads the resulting `lcov.info` to **Coveralls** for tracking code coverage over time [[.github/workflows/CppUTest.yml:46-50]()].

Sources: [.github/workflows/CppUTest.yml:1-52]()

---

## 3. Doxygen (Documentation & Metadata)
The `doxygen.yml` workflow automates the generation of technical documentation and Arduino IDE metadata.

### Implementation Details
1.  **Doxygen Generation**: Runs `doxygen Doxyfile` to generate HTML and XML documentation [[.github/workflows/doxygen.yml:20-20]()].
2.  **Keywords Extraction**: Uses `xsltproc` and a custom XSLT stylesheet (`doxygen2keywords.xsl`) to transform Doxygen XML output into an Arduino-compatible `keywords.txt` file [[.github/workflows/doxygen.yml:24-24]()].
3.  **Deployment**: Automatically pushes the generated HTML to the `gh-pages` branch for hosting [[.github/workflows/doxygen.yml:29-33]()].

Sources: [.github/workflows/doxygen.yml:1-35](), [Doxyfile:1-61]()

---

## 4. Quality Assurance Workflows

### Arduino-lint
The `arduino-lint.yml` workflow uses the `arduino/arduino-lint-action` to verify that the library structure, `library.properties`, and metadata comply with Arduino's official specification [[.github/workflows/arduino-lint.yml:1-14]()].
*   **Properties Validated**: `name`, `version`, `architectures`, and `depends` [[library.properties:1-11]()].

### Spell Check
The `spell-check.yml` workflow utilizes `codespell` to maintain documentation quality.
*   **Configuration**: Ignores specific technical abbreviations like `accCount` and `ser` [[.github/workflows/spell-check.yml:32-32]()].
*   **Exclusions**: Skips `.pdf` and `.js` files to avoid false positives in binary or third-party assets [[.github/workflows/spell-check.yml:32-32]()].

### Dependabot
The `dependabot.yml` configuration manages automated updates for GitHub Actions.
*   **Note**: It specifically omits the `npm` ecosystem to avoid conflicts with the `package.json` file, which is used as a PlatformIO/Arduino manifest rather than a Node.js package [[.github/dependabot.yml:6-16]()].

Sources: [.github/workflows/arduino-lint.yml:1-14](), [.github/workflows/spell-check.yml:1-33](), [.github/dependabot.yml:1-16]()

---

## 5. Summary of Dependencies
The workflows ensure that the following core dependencies (defined in `package.json` and `library.properties`) are compatible across all supported platforms.

| Dependency | Version | Purpose |
| :--- | :--- | :--- |
| `RadioLib` | `7.6.0` | Core RF transceiver abstraction [[package.json:22]()] |
| `ArduinoJson` | `7.4.3` | Configuration and data serialization [[package.json:26]()] |
| `WiFiManager` | `2.0.17` | Network configuration portal [[package.json:27]()] |
| `MQTT` | `2.5.3` | Data integration for home automation [[.github/workflows/CI.yml:114]()] |

Sources: [package.json:21-35](), [library.properties:9-9](), [.github/workflows/CI.yml:113-128]()

---

# Page: VS Code & Local Developer Tools

# VS Code & Local Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/arduino-cli-wrapper.sh](.vscode/arduino-cli-wrapper.sh)
- [.vscode/arduino-compile-runner.sh](.vscode/arduino-compile-runner.sh)
- [.vscode/arduino_compile_helper.py](.vscode/arduino_compile_helper.py)
- [.vscode/serial_logger.py](.vscode/serial_logger.py)
- [.vscode/serial_reset_monitor.py](.vscode/serial_reset_monitor.py)
- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [scripts/datacake_uplink_decoder.js](scripts/datacake_uplink_decoder.js)
- [scripts/raindata2test.pl](scripts/raindata2test.pl)

</details>



This section documents the local development environment, specialized scripts, and VS Code integration used to compile, upload, and debug the `BresserWeatherSensorReceiver` library and its examples. These tools bridge the gap between the standard Arduino CLI and a productive IDE-based workflow, providing automated serial logging, hardware reset capabilities, and test data generation.

## Compilation & Upload Tooling

The project uses a layered approach to handle compilation and uploading across different operating systems and local environments.

### Implementation Details
*   **`arduino-cli-wrapper.sh`**: Acts as a discovery layer. It first checks for the `VSCODE_ARDUINO_CLI` environment variable, then searches for bundled binaries within the `vscode-arduino-community` extension directories (specifically looking for `linux-x64`), and finally falls back to the system `arduino-cli` [.vscode/arduino-cli-wrapper.sh:19-65]().
*   **`arduino_compile_helper.py`**: A Python script that orchestrates the build logic. It reads `.vscode/sketch.json` to extract the `fqbn` (Fully Qualified Board Name) and the target `sketch` path [.vscode/arduino_compile_helper.py:105-126]().
*   **`arduino-compile-runner.sh`**: A shell entry point that ensures the Python helper is executable and runs it using the available `python3` interpreter [.vscode/arduino-compile-runner.sh:4-26]().

### Data Flow: Compilation & Upload
The following diagram illustrates how a user action in VS Code triggers the toolchain.

**Build and Upload Sequence**
```mermaid
sequenceDiagram
    participant VS["VS Code (tasks.json)"]
    participant CR["arduino-compile-runner.sh"]
    participant CH["arduino_compile_helper.py"]
    participant WR["arduino-cli-wrapper.sh"]
    participant CLI["arduino-cli"]

    VS->>CR: exec (compile/upload)
    CR->>CH: exec with python3
    CH->>CH: Read .vscode/sketch.json
    CH->>CH: Detect Serial Ports (if upload)
    CH->>WR: call with fqbn, port, sketch
    WR->>CLI: exec actual binary
    CLI-->>VS: stdout/stderr (Problem Matcher)
```
Sources: [.vscode/tasks.json:5-73](), [.vscode/arduino-compile-runner.sh:1-27](), [.vscode/arduino_compile_helper.py:90-152](), [.vscode/arduino-cli-wrapper.sh:1-68]()

## Serial Monitoring & Logging

The repository provides advanced serial monitoring tools that go beyond the basic Arduino Serial Monitor by adding timestamps and persistent file logging.

### Serial Logger (`serial_logger.py`)
This tool opens a serial connection and streams output to both the console and a file in `extras/logs/` [.vscode/serial_logger.py:3-7]().
*   **Timestamping**: Every line is prefixed with `HH:MM:SS:mmm` [.vscode/serial_logger.py:88-92]().
*   **Log Naming**: Files are named using the format `<port>_<YYYY_MM_DD.HH.MM.SS.mmm>.txt` [.vscode/serial_logger.py:8-10]().
*   **Sentinel Support**: The `--stop-on` flag allows the logger to terminate automatically when a specific regex (e.g., "PASS" or "DONE") is detected in the stream [.vscode/serial_logger.py:172-181]().

### Serial Reset (`serial_reset_monitor.py`)
A utility script used to perform a hardware reset on ESP32 or Arduino boards by toggling the **DTR** (Data Terminal Ready) line [.vscode/serial_reset_monitor.py:3-6](). It sets DTR to `False`, waits 100ms, and sets it to `True` to trigger the bootloader/reset circuit [.vscode/serial_reset_monitor.py:33-38]().

**Serial Tooling Architecture**
```mermaid
graph TD
    subgraph "Python Scripts"
        SL["serial_logger.py"]
        SRM["serial_reset_monitor.py"]
    end

    subgraph "External Dependencies"
        PS["pyserial"]
    end

    subgraph "Hardware"
        MCU["Microcontroller (ESP32/RP2040)"]
    end

    SL --> PS
    SRM --> PS
    PS -- "DTR Toggle" --> MCU
    MCU -- "UART Data" --> PS
    PS -- "Line Buffer" --> SL
    SL -- "Write" --> LOGF["extras/logs/serial_log.txt"]
```
Sources: [.vscode/serial_logger.py:45-50](), [.vscode/serial_logger.py:142-181](), [.vscode/serial_reset_monitor.py:18-44]()

## VS Code Task Integration

The `.vscode/tasks.json` file integrates the scripts into the VS Code UI. It defines specific problem matchers to parse compiler warnings and errors directly into the "Problems" tab [.vscode/tasks.json:17-38]().

| Task Label | Command | Purpose |
| :--- | :--- | :--- |
| `Compile Arduino Sketch` | `arduino-compile-runner.sh compile` | Compiles the active sketch or default example [.vscode/tasks.json:5-40]() |
| `Upload Arduino Sketch` | `arduino-compile-runner.sh upload` | Uploads binary to board with auto-port detection [.vscode/tasks.json:42-73]() |
| `Serial Reset (DTR)` | `serial_reset_monitor.py` | Triggers hardware reset via DTR [.vscode/tasks.json:75-90]() |
| `Serial Logger` | `serial_logger.py` | Monitors and logs serial output with timestamps [.vscode/tasks.json:92-114]() |
| `Serial Logger with Reset`| `serial_logger.py --reset` | Resets board then starts monitoring [.vscode/tasks.json:116-139]() |

Sources: [.vscode/tasks.json:1-167]()

## Utility Scripts

### Datacake Uplink Decoder (`datacake_uplink_decoder.js`)
A JavaScript payload decoder designed for the [Datacake](https://datacake.co/) IoT platform. It maps JSON payloads published by the `BresserWeatherSensorMQTT` example to Datacake fields.
*   **Dispatcher**: Uses the MQTT topic to distinguish between `WeatherSensor/data`, `SoilSensor/data`, and `LightningSensor/data` [scripts/datacake_uplink_decoder.js:53-143]().
*   **Mapping**: Converts JSON keys (e.g., `temp_c`, `rain_h`) into Datacake field identifiers (e.g., `WS_TEMP_C`, `WS_RAIN_HOURLY_MM`) [scripts/datacake_uplink_decoder.js:62-110]().

### Rain Data Generator (`raindata2test.pl`)
A Perl script used to generate CppUTest unit test code from historical CSV rainfall data.
*   **Input**: A CSV file with `DateTime, mm` columns [scripts/raindata2test.pl:117-121]().
*   **Logic**: Simulates the `RainGauge` logic, calculating hourly, daily, weekly, and monthly accumulations while handling counter overflows (defined by `$RAINGAUGE_MAX_VALUE = 100`) [scripts/raindata2test.pl:9-20]().
*   **Output**: Generates C++ code snippets using `DOUBLES_EQUAL` macros for direct inclusion in `TestRainGaugeReal.cpp` [scripts/raindata2test.pl:88-95]().

Sources: [scripts/datacake_uplink_decoder.js:42-145](), [scripts/raindata2test.pl:1-103]()

---

# Page: Hardware Test Utilities (extras/)

# Hardware Test Utilities (extras/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extras/hw_test/docs/flowcharts/data_storage.txt](extras/hw_test/docs/flowcharts/data_storage.txt)
- [extras/hw_test/docs/flowcharts/reception+filtering.txt](extras/hw_test/docs/flowcharts/reception+filtering.txt)
- [extras/hw_test/find_transmitter/find_transmitter.ino](extras/hw_test/find_transmitter/find_transmitter.ino)
- [extras/hw_test/lightning/lightning_tester/README.md](extras/hw_test/lightning/lightning_tester/README.md)
- [extras/hw_test/lightning/lightning_tester/lightning_tester+bresser_lightning_sensor.mp4](extras/hw_test/lightning/lightning_tester/lightning_tester+bresser_lightning_sensor.mp4)
- [extras/hw_test/pm/Python-Sensirion-SPS30/LICENSE](extras/hw_test/pm/Python-Sensirion-SPS30/LICENSE)
- [extras/hw_test/pm/Python-Sensirion-SPS30/README.md](extras/hw_test/pm/Python-Sensirion-SPS30/README.md)
- [extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py](extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py)
- [extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py](extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py)

</details>



The `extras/` directory contains specialized utilities and documentation for validating hardware components, locating physical sensors, and verifying the library's internal data processing logic. These tools bridge the gap between raw hardware signals and the high-level library implementation.

## RF Transmitter Locator (`find_transmitter`)

The `find_transmitter.ino` sketch is designed for the TTGO LoRa32-OLED board equipped with a directional antenna. It assists in the physical location of a Bresser sensor by correlating the radio signal strength (RSSI) with a compass heading.

### Implementation Details
The sketch integrates the `WeatherSensor` class with an `Adafruit_LSM303DLH_Mag` electronic compass. It operates by clearing sensor slots and attempting a non-blocking reception in each loop iteration.

*   **Heading Calculation**: Uses `atan2(event.magnetic.y, event.magnetic.x)` from the LSM303DLH sensor to compute a 0-360° heading [extras/hw_test/find_transmitter/find_transmitter.ino:116-121]().
*   **Data Acquisition**: Calls `ws.getMessage()` to retrieve the latest packet [extras/hw_test/find_transmitter/find_transmitter.ino:131]().
*   **User Interface**: Displays the sensor ID, type, battery status, current heading, and RSSI on the built-in SSD1306 OLED [extras/hw_test/find_transmitter/find_transmitter.ino:150-163]().

### Hardware Mapping
| Code Entity | Physical Component | Role |
| :--- | :--- | :--- |
| `ws` (`WeatherSensor`) | CC1101/SX1276 | Radio reception and RSSI measurement |
| `mag` (`Adafruit_LSM303DLH_Mag_Unified`) | LSM303DLH Module | Electronic compass (I2C) |
| `display` (`Adafruit_SSD1306`) | SSD1306 OLED | Real-time telemetry display |

**Sources:** [extras/hw_test/find_transmitter/find_transmitter.ino:62-82](), [extras/hw_test/find_transmitter/find_transmitter.ino:107-166]()

---

## Lightning Sensor Validation

The library provides tools to validate the lightning sensor decoder without waiting for natural lightning events. This is achieved through a hardware emulator that mimics the electrical signature of a lightning strike detected by an AS3935 chip.

### Lightning Tester Components
1.  **Hardware Emulator**: Based on the Michael Gasperi AS3935 Workbook circuit, adapted for the ATtiny841 (e.g., Wattuino Nanite 841) [extras/hw_test/lightning/lightning_tester/README.md:3-4]().
2.  **Circuit Hints**: Recommends using a BC547 or 2N2222 transistor and a Fastron 77A 330µH inductor to generate the required pulse [extras/hw_test/lightning/lightning_tester/README.md:6-8]().
3.  **Visual Validation**: A video file (`lightning_tester+bresser_lightning_sensor.mp4`) demonstrates the emulator triggering a Bresser lightning sensor, which is then successfully decoded by the library [extras/hw_test/lightning/lightning_tester/lightning_tester+bresser_lightning_sensor.mp4:1]().

**Sources:** [extras/hw_test/lightning/lightning_tester/README.md:1-9]()

---

## PM Sensor Hardware Validation (`Python-Sensirion-SPS30`)

To validate the Bresser Air Quality (PM2.5/PM10) sensor, the project includes Python scripts to monitor the Sensirion SPS30 sensor used internally by the Bresser hardware.

### Implementation: `log_monitor.py`
This script performs passive monitoring of the SPS30 UART TX output. Its primary goal is to provide a "ground truth" for the actual particulate matter concentrations, allowing developers to identify where this data is stored in the 868 MHz FSK radio payload [extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py:34-38]().

*   **`SPS30` Class**: Handles SHDLC framing and byte-stuffing reversal for communication with the sensor [extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py:38-114]().
*   **`monitor_values()`**: Interprets the SHDLC frame (Command ID `0x03`) and unpacks the payload into floating-point values for PM1, PM2.5, PM4, and PM10 [extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py:50-60]().
*   **Averaging**: The script averages blocks of sensor data separated by transmission gaps to improve accuracy [extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py:77-93]().

**Sources:** [extras/hw_test/pm/Python-Sensirion-SPS30/log_monitor.py:41-114](), [extras/hw_test/pm/Python-Sensirion-SPS30/sps30.py:38-60]()

---

## Logic and Data Flow Diagrams

The following diagrams illustrate the internal logic of the library's reception and storage subsystems as documented in the `extras/` directory.

### Sensor Reception and Filtering
This flowchart describes the logic used during a reception cycle, specifically how the library handles `Include` and `Exclude` lists defined in `WeatherSensorCfg.h`.

```mermaid
graph TB
    A["Start Reception"] --> B["Receive (ws.getMessage)"]  
    B --> H{"RX Timeout?"}
    H -- "N" --> C{"Preamble, Checksum, Digest valid?"}
    H -- "Y" --> I["Process Data (ws.getData)"]
    C -- "Y" --> D{"Include List empty?"}
    C -- "N" --> B
    D -- "N" --> E{"ID in Include List?"}
    D -- "Y" --> G{"ID in Exclude List?"}
    G -- "Y" --> B
    G -- "N" --> F
    E -- "Y" --> F["Store in RX Buffer (ws.sensor[])"] 
    E -- "N" --> B
    F --> J{"RX Data Complete?"}
    J -- "Y" --> I
    J -- "N" --> B
```
**Sources:** [extras/hw_test/docs/flowcharts/reception+filtering.txt:1-21]()

### Sensor Data Storage Logic
This diagram bridges the gap between the incoming radio data and the `sensor_t` array management within the `WeatherSensor` class.

```mermaid
graph TB
    A["RX Data (decodeMessage)"] --> B{"ID already stored in ws.sensor[]?"} 
    B -- "Y" --> C["Update existing entry (findSlot)"]
    B -- "N" --> D{"Free entry available in ws.sensor[]?"}
    D -- "Y" --> E["Store as new entry"]
    D -- "N" --> F["Discard data"]
    C --> G["Done"]
    E --> G
    F --> G
```
**Sources:** [extras/hw_test/docs/flowcharts/data_storage.txt:1-14]()

---

# Page: Glossary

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