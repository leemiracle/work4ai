<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · page 1 CAN Commander Overview · fetched 2026-11-16 -->

# CAN Commander Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)
- [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino](ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino)
- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



## Purpose and Scope

CAN Commander is a comprehensive toolkit for interacting with, analyzing, and diagnosing Controller Area Network (CAN) bus systems. This document provides a high-level overview of the CAN Commander repository, its primary components, and the relationships between various system modules. For detailed documentation on specific environments, refer to their respective wiki pages:

- For Arduino environment details, see [Arduino Environment](#2)
- For ESP32 analysis tools, see [ESP32 Environment](#3)
- For mobile integration, see [Android Environment](#4)
- For Flipper Zero functionality, see [Flipper Zero Environment](#5)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:1-5]()

## System Architecture

The CAN Commander toolkit consists of multiple environments, each targeting different hardware platforms and providing specialized functionality for CAN bus interactions.

### System Components Overview

```mermaid
graph TB
    subgraph "CAN Commander Repository"
        ArduinoEnv["Arduino Environment"]
        ESPEnv["ESP32 Environment"]
        AndroidEnv["Android Environment"]
        FlipperEnv["Flipper Zero Environment"]
    end
    
    ArduinoEnv --> CANCommander["CAN_Commander.ino<br>Main CAN bus interface"]
    ArduinoEnv --> RP2040["RP2040 CAN Controller Testing"]
    
    ESPEnv --> BitTracker["BitTracker.ino<br>CAN bit analyzer"]
    ESPEnv --> DataReverseTool["DataReverseTool.ino<br>CAN data reverse engineering"]
    ESPEnv --> FetchUnique["FetchAllUniqueCANID.ino<br>CAN ID discovery"]
    
    AndroidEnv --> BLEApp["BLE Interface<br>Mobile connectivity"]
    
    FlipperEnv --> XtremeFirmware["Xtreme-Firmware<br>Custom firmware"]
    
    CANCommander --> CANBus["CAN Bus"]
    BitTracker --> CANBus
    DataReverseTool --> CANBus
    FetchUnique --> CANBus
    XtremeFirmware --> CANBus
    
    CANBus --> Vehicle["Vehicle ECU Systems"]
    
    BLEApp -.-> CANCommander
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](), [CANCommander/BitTracker.ino](), [CANCommander/DataReverseTool.ino](), [CANCommander/FetchAllUniqueCANID.ino](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](), [.gitmodules]()

## Core Arduino Environment

The Arduino environment forms the foundation of the CAN Commander toolkit, providing a versatile interface for CAN bus operations through various operational modes.

### MCP2515 Integration

CAN Commander interfaces with the CAN bus through the MCP2515 controller chip, which handles the low-level CAN protocol details.

```mermaid
graph TD
    User["User"] <--> Serial["Serial Interface<br>115200 baud"]
    Serial <--> Arduino["Arduino Controller"]
    Arduino <--> WDT["Watchdog Timer"]
    Arduino <--> MCP2515["MCP2515 CAN Controller<br>CS pin 9"]
    MCP2515 <--> CANBus["CAN Bus<br>500 kbps"]
    CANBus <--> Vehicle["Vehicle ECU"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:6-14](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:49-50]()

### Operational Modes

CAN Commander provides six distinct operational modes:

```mermaid
graph LR
    subgraph "MODE Types"
        MODE_NONE["MODE_NONE"]
        MODE_READ_ALL["MODE_READ_ALL<br>Read all traffic"]
        MODE_READ_FILTERED["MODE_READ_FILTERED<br>Read filtered traffic"]
        MODE_WRITE["MODE_WRITE<br>Send custom messages"]
        MODE_SPEEDTEST["MODE_SPEEDTEST<br>Test bus throughput"]
        MODE_VALTRACKER["MODE_VALTRACKER<br>Track value changes"]
        MODE_PID_MANAGER["MODE_PID_MANAGER<br>OBD-II diagnostics"]
    end
    
    Setup["setup()"] --> ModeSelection{"Mode Selection"}
    ModeSelection --> MODE_READ_ALL
    ModeSelection --> MODE_WRITE
    ModeSelection --> MODE_SPEEDTEST
    ModeSelection --> MODE_READ_FILTERED
    ModeSelection --> MODE_VALTRACKER
    ModeSelection --> MODE_PID_MANAGER
    
    MODE_READ_ALL --> canRead["canRead()"]
    MODE_READ_FILTERED --> canRead
    MODE_WRITE --> canWrite["canWrite()"]
    MODE_SPEEDTEST --> canSpeedtest["canSpeedtest()"]
    MODE_VALTRACKER --> canValTracker["canValTracker()"]
    MODE_PID_MANAGER --> managePID["managePID()"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:52-61](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:86-137](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:144-214]()

## CAN Reading and Writing

The most fundamental operations in CAN Commander are reading from and writing to the CAN bus.

### CAN Read Functionality

The `canRead()` function handles receiving and displaying CAN messages with support for both hexadecimal and ASCII display modes.

```mermaid
sequenceDiagram
    participant User
    participant Arduino as CAN Commander
    participant MCP2515 as MCP2515 Controller
    participant CANBus as CAN Bus
    
    User->>Arduino: Select read mode
    Arduino->>MCP2515: readMessage(&canMsg)
    MCP2515->>CANBus: Listen for messages
    CANBus->>MCP2515: CAN frame received
    MCP2515->>Arduino: Return CAN frame
    
    alt ASCII Mode
        Arduino->>Arduino: Convert printable bytes to ASCII
    else HEX Mode
        Arduino->>Arduino: Format bytes as hexadecimal
    end
    
    Arduino->>User: Display CAN ID, DLC, and data
```

| Method Parameter | Description |
|------------------|-------------|
| `canMsg` | Structure to hold the received CAN frame |
| `asciiMode` | Boolean flag to toggle between ASCII and HEX display |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-284](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:46]()

### CAN Write Functionality

The system allows users to craft custom CAN messages and send them at configurable intervals.

```mermaid
sequenceDiagram
    participant User
    participant Arduino as CAN Commander
    participant MCP2515 as MCP2515 Controller
    participant CANBus as CAN Bus
    
    User->>Arduino: Select write mode
    Arduino->>User: Request CAN ID (hex)
    User->>Arduino: Input CAN ID
    Arduino->>User: Request DLC (decimal)
    User->>Arduino: Input DLC
    
    loop For each data byte
        Arduino->>User: Request data byte (hex)
        User->>Arduino: Input data byte
    end
    
    Arduino->>User: Request message frequency
    User->>Arduino: Input frequency (messages/s)
    
    loop Until stopped
        Arduino->>MCP2515: sendMessage(&canMsg)
        MCP2515->>CANBus: Transmit CAN message
        Arduino->>User: "Message sent"
        Arduino->>Arduino: Delay based on frequency
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:480-513](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:420-475]()

## Advanced Features

### CAN Filtering

CAN Commander supports message filtering through the MCP2515 hardware filters:

```
Input: Mask (e.g., 0x7FF)
Input: Filter (e.g., 0x201)
```

The mask determines which bits of the incoming CAN ID are compared to the filter value. Typically, 0x7FF ensures all bits are considered for standard CAN IDs.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:367-416]()

### Value Tracking

The value tracking mode (`MODE_VALTRACKER`) monitors changes in specific bytes of CAN messages:

- Establishes baseline data for a CAN ID
- Detects and reports changes to individual bytes
- Maintains minimum and maximum values for statistical analysis

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:287-365]()

### PID Management

CAN Commander includes OBD-II diagnostic capabilities for querying vehicle data using standard Parameter IDs (PIDs):

```mermaid
graph TD
    subgraph "PID Management"
        setupPID["setupPID()<br>Configure PID to monitor"]
        sendPidRequest["sendPidRequest()<br>Send OBD-II request"]
        managePID["managePID()<br>Process response"]
    end
    
    setupPID -->|"User selects PID"| sendPidRequest
    Loop["loop()"] -->|"MODE_PID_MANAGER"| sendPidRequest
    sendPidRequest -->|"OBD-II formatted request"| MCP["MCP2515"]
    MCP -->|"CAN frame"| CANBus["CAN Bus"]
    CANBus -->|"Response"| MCP
    MCP -->|"Response frame"| managePID
    managePID -->|"Decoded value"| User["User"]
    
    subgraph "PID Examples"
        COOLANT["PID_COOLANT_TEMP<br>0x05"]
        RPM["PID_ENGINE_RPM<br>0x0C"]
        SPEED["PID_VEHICLE_SPEED<br>0x0D"]
        THROTTLE["PID_THROTTLE_POSITION<br>0x11"]
    end
    
    setupPID -.-> COOLANT
    setupPID -.-> RPM
    setupPID -.-> SPEED
    setupPID -.-> THROTTLE
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:548-713]()

## ESP32 Analysis Tools

### BitTracker

BitTracker.ino provides bit-level analysis of CAN messages for a specific CAN ID:

- Monitors a specific CAN ID (default 0x273)
- Displays binary representation of each byte
- Only outputs when the frame data changes

Sources: [CANCommander/BitTracker.ino]()

### DataReverseTool

DataReverseTool.ino is designed for reverse engineering CAN data through a multi-phase approach:

1. **Calibration Phase**: Establishes baseline data for all CAN IDs
2. **Monitoring Phase**: Detects and reports changes from the baseline
3. **Read Mode**: Filters specific CAN IDs and bytes for focused analysis

Sources: [CANCommander/DataReverseTool.ino]()

### FetchAllUniqueCANID

FetchAllUniqueCANID.ino discovers and catalogs all unique CAN IDs present on the bus:

- Collects all CAN IDs into a set data structure
- Periodically outputs the complete list of unique IDs
- Indicates when new IDs are discovered

Sources: [CANCommander/FetchAllUniqueCANID.ino]()

## Hardware Requirements

The CAN Commander toolkit requires the following hardware components:

| Component | Description | Usage |
|-----------|-------------|-------|
| Arduino/ESP32 | Microcontroller | Main processing unit |
| MCP2515 Module | CAN Controller | Interface to CAN bus |
| CAN Transceiver | Physical layer interface | Electrical signaling for CAN |
| OBD-II Connector | Standard automotive connector | Connection to vehicle diagnostics port |
| Serial Interface | USB/UART | User interaction interface |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:49-50]()

## Cross-Platform Integration

```mermaid
graph LR
    subgraph "Hardware Platforms"
        Arduino["Arduino<br>CAN_Commander.ino"]
        ESP32["ESP32<br>Analysis Tools"]
        Android["Android<br>BLE App"]
        Flipper["Flipper Zero<br>Xtreme-Firmware"]
    end
    
    CANBus["CAN Bus"]
    
    Arduino --- CANBus
    ESP32 --- CANBus
    Flipper --- CANBus
    
    Android -.->|"BLE Connection"| Arduino
    
    Vehicle["Vehicle/ECU Systems"]
    CANBus --- Vehicle
```

The Android application connects to the Arduino CAN Commander via Bluetooth Low Energy (BLE), providing a mobile interface for CAN operations.

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](), [.gitmodules]()

## Watchdog Integration

CAN Commander implements watchdog timers for system stability:

- ESP32: Uses `esp_task_wdt` with configurable timeout
- AVR Arduino: Uses built-in `wdt_enable`/`wdt_disable`
- Provides automatic recovery from software hangs

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:10-14](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:70-76](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:222-230]()

## Conclusion

CAN Commander provides a versatile toolkit for CAN bus interactions across multiple hardware platforms. Its modular design allows for basic monitoring, diagnostic operations, and advanced analysis of CAN systems. The Arduino environment provides the core functionality, while the ESP32 tools extend capabilities for deeper analysis and reverse engineering.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](), [CANCommander/BitTracker.ino](), [CANCommander/DataReverseTool.ino](), [CANCommander/FetchAllUniqueCANID.ino]()

---

