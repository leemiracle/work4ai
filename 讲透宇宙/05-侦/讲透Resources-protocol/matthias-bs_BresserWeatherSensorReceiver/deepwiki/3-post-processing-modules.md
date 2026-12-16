<!-- source: DeepWiki mcp.deepwiki.com · repo matthias-bs/BresserWeatherSensorReceiver · page 3 Post-Processing Modules · fetched 2026-11-16 -->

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

