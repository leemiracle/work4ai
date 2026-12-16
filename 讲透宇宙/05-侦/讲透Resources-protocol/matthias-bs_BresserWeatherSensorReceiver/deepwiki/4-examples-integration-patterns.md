<!-- source: DeepWiki mcp.deepwiki.com · repo matthias-bs/BresserWeatherSensorReceiver · page 4 Examples & Integration Patterns · fetched 2026-11-16 -->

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

