<!-- source: DeepWiki mcp.deepwiki.com · repo matthias-bs/BresserWeatherSensorReceiver · page 2 Core Library Architecture · fetched 2026-11-16 -->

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

