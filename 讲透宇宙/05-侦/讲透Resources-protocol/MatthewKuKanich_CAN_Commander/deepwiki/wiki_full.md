# Page: CAN Commander Overview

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

# Page: Arduino Environment

# Arduino Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)
- [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino](ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino)

</details>



The Arduino Environment in the CAN Commander repository provides the core functionality for interacting with CAN bus systems. This environment includes the main CAN Commander tool and RP2040 CAN Controller testing components, implemented as Arduino sketches that can run on various Arduino-compatible hardware.

For ESP32-specific analysis tools, see [ESP32 Environment](#3), and for mobile integration, refer to the [Android Environment](#4).

## Architecture Overview

The Arduino Environment consists of the main CAN Commander application and a simplified test implementation for RP2040-based boards. Both provide an interface between a user (via serial communication) and a CAN bus (via the MCP2515 controller).

```mermaid
graph TD
    subgraph "Arduino Environment"
        Arduino["Arduino Controller"] --- Serial["Serial Interface<br>115200 baud"]
        Arduino --- MCP2515["MCP2515 CAN Controller<br>(SPI Connection)"]
        MCP2515 --- CANBus["CAN Bus"]
        
        Arduino --- WDT["Watchdog Timer<br>ESP32 or AVR"]
    end
    
    Serial --- User["User/Computer"]
    CANBus --- VehicleECU["Vehicle/ECU Systems"]
    
    subgraph "Mode Selection"
        Arduino --- Mode["Operational Modes"]
        Mode --- MODE_READ_ALL["MODE_READ_ALL"]
        Mode --- MODE_WRITE["MODE_WRITE"]
        Mode --- MODE_SPEEDTEST["MODE_SPEEDTEST"]
        Mode --- MODE_READ_FILTERED["MODE_READ_FILTERED"]
        Mode --- MODE_VALTRACKER["MODE_VALTRACKER"]
        Mode --- MODE_PID_MANAGER["MODE_PID_MANAGER"]
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:46-64](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:6-14]()

## Hardware Configuration

The Arduino Environment requires the following hardware configuration:

| Component | Description | Connection |
|-----------|-------------|------------|
| Arduino-compatible board | Main controller (Arduino, ESP32, RP2040) | - |
| MCP2515 CAN Controller | Interface between SPI and CAN bus | CS pin to Arduino pin 9 (configurable) |
| CAN Transceiver | Physical layer interface (typically included with MCP2515 modules) | Connected to vehicle CAN bus |
| USB Serial Connection | Interface with computer | 115200 baud rate |

The MCP2515 controller is configured for 500Kbps by default (standard for high-speed CAN), but can be adjusted to 125Kbps for medium-speed CAN applications.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:50](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83]()

## Operational Modes

CAN Commander offers multiple operational modes, each serving different use cases for CAN bus interaction:

```mermaid
flowchart TD
    Start["Start"] --> SerialPrompt["Serial Prompt<br>Mode Selection"]
    SerialPrompt --> Mode1["1: MODE_READ_ALL<br>Read all CAN traffic"]
    SerialPrompt --> Mode2["2: MODE_WRITE<br>Write custom CAN messages"]
    SerialPrompt --> Mode3["3: MODE_SPEEDTEST<br>Measure bus message rate"]
    SerialPrompt --> Mode4["4: MODE_READ_FILTERED<br>Read filtered traffic"]
    SerialPrompt --> Mode5["5: MODE_VALTRACKER<br>Track value changes"]
    SerialPrompt --> Mode6["6: MODE_PID_MANAGER<br>OBD-II diagnostics"]
    
    Mode1 --> CanRead["canRead() function<br>Displays all CAN messages"]
    Mode2 --> PrepareCanWrite["prepareCanWrite() function<br>User input for CAN ID, DLC, DATA"]
    Mode2 --> CanWrite["canWrite() function<br>Sends messages at specified frequency"]
    Mode3 --> CanSpeedtest["canSpeedtest() function<br>Counts messages per second"]
    Mode4 --> SetupCanFilters["setupCanFilters() function<br>User input for mask and filter"]
    Mode4 --> CanRead
    Mode5 --> SetupCanFilters
    Mode5 --> CanValTracker["canValTracker() function<br>Tracks changing values"]
    Mode6 --> SetupPID["setupPID() function<br>User selects PID to monitor"]
    Mode6 --> ManagePID["managePID() function<br>Interprets and displays PID data"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:86-142](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:144-215]()

### Mode 1: Read All Traffic

This mode monitors and displays all CAN messages on the bus. It allows toggling between hexadecimal and ASCII display formats.

Usage:
- Press 'a' to toggle ASCII mode
- Press 's' to stop execution and reset

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:149-164](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-284]()

### Mode 2: Write CAN Messages

This mode allows crafting and sending custom CAN messages at a specified frequency.

Steps:
1. Enter CAN ID in hexadecimal
2. Enter data length code (DLC)
3. Enter each data byte in hexadecimal
4. Set message frequency (messages per second)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:420-513]()

### Mode 3: Speed Test

This mode counts and displays the number of CAN messages received per second, useful for measuring bus utilization.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:518-546]()

### Mode 4: Read Filtered Traffic

Similar to Mode 1, but allows setting up hardware filters to only display messages with specific CAN IDs.

Steps:
1. Enter mask in hexadecimal (e.g., 0x7FF for standard 11-bit IDs)
2. Enter filter in hexadecimal (CAN ID to filter)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:367-416]()

### Mode 5: Value Tracker

This mode monitors a specific CAN ID and tracks changes in data bytes, displaying when values change and maintaining minimum/maximum values.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:287-365]()

### Mode 6: PID Manager

This mode specializes in OBD-II diagnostic communication, allowing requests for specific Parameter IDs (PIDs) and displaying decoded responses.

Available PIDs include:
- Coolant temperature (0x05)
- Engine RPM (0x0C)
- Vehicle speed (0x0D)
- Throttle position (0x11)
- Engine load (0x04)
- And many others

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:548-713](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44]()

## CAN Message Handling

CAN messages are processed through the following data flow:

```mermaid
sequenceDiagram
    participant User
    participant Serial as "Serial Interface"
    participant Arduino as "Arduino Controller"
    participant MCP2515 as "MCP2515 Controller"
    participant CAN as "CAN Bus"
    
    User->>Serial: Select mode
    Serial->>Arduino: Mode selection
    
    alt MODE_READ_ALL or MODE_READ_FILTERED
        CAN->>MCP2515: CAN message
        MCP2515->>Arduino: readMessage(&canMsg)
        Arduino->>Serial: Format and print message
        Serial->>User: Display CAN data
    else MODE_WRITE
        User->>Serial: Input message parameters
        Serial->>Arduino: Parse inputs
        Arduino->>MCP2515: sendMessage(&canMsg)
        MCP2515->>CAN: Transmit message
    else MODE_PID_MANAGER
        Arduino->>MCP2515: Send PID request (0x7DF)
        MCP2515->>CAN: Transmit request
        CAN->>MCP2515: ECU response (0x7E8-0x7EF)
        MCP2515->>Arduino: Read response
        Arduino->>Serial: Decode and display value
        Serial->>User: Display decoded data
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-284](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:480-513](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

## OBD-II Communication

For vehicle diagnostics, CAN Commander supports standard OBD-II communication through Mode 6 (PID Manager). This follows the ISO 15765-4 protocol for CAN-based diagnostic communication.

OBD-II request structure:
- CAN ID: 0x7DF (standard OBD-II request ID)
- DLC: 8 bytes
- Data:
  1. Number of additional data bytes (typically 0x02)
  2. Service mode (0x01 for current data)
  3. PID code
  4. Padding bytes (0xCC)

OBD-II response structure:
- CAN ID: 0x7E8-0x7EF (depending on responding ECU)
- DLC: 8 bytes
- Data:
  1. Number of additional data bytes
  2. Service mode + 0x40 (0x41 for current data responses)
  3. PID code
  4-8. Response data (format depends on PID)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:591-614](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:624-713]()

## Watchdog Timer Implementation

CAN Commander implements watchdog timer support for both ESP32 and AVR-based Arduinos, ensuring the device can recover from software hangs:

```mermaid
graph TD
    Setup["setup()"] --> Condition{"Platform?"}
    Condition -->|"ESP32"| ESP32WDT["Configure ESP32 WDT<br>esp_task_wdt_init()"]
    Condition -->|"AVR"| AVRWDT["Disable AVR WDT<br>wdt_disable()"]
    
    Loop["loop()"] -->|"ESP32"| ResetESP["Reset WDT<br>esp_task_wdt_reset()"]
    
    Reset["resetDevice()"] --> ResetCondition{"Platform?"}
    ResetCondition -->|"ESP32"| ResetESP32["Configure short timeout<br>esp_task_wdt_init(1, true)"]
    ResetCondition -->|"AVR"| ResetAVR["Enable WDT<br>wdt_enable(WDTO_15MS)"]
    ResetESP32 --> WaitForTrigger["Wait for WDT<br>while(true)"]
    ResetAVR --> WaitForTrigger
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:70-76](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:217-219](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:222-230]()

## RP2040 CAN Controller Testing

The repository includes a simplified version of the CAN Commander for testing with RP2040-based boards (such as Raspberry Pi Pico). This implementation includes four modes:

1. Read All Traffic
2. Write CAN Messages
3. Speed Test
4. Read Filtered Traffic

The main differences from the full CAN Commander:
- No PID Manager mode
- No Value Tracker mode
- No watchdog timer implementation
- Fewer error handling capabilities

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:9-15](), [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:35-71]()

## Limitations and Considerations

When using the Arduino Environment, be aware of these limitations:

1. **Bus Speed** - Default configuration is 500Kbps (high-speed CAN). For medium-speed CAN (125Kbps), modify the `setBitrate()` call.

2. **Memory Constraints** - Basic Arduino boards may have limited memory for complex CAN operations. ESP32 or RP2040 boards are recommended for more demanding applications.

3. **MCP2515 CS Pin** - Default configuration uses pin 9 for CS (chip select). Most MCP2515 modules use pin 10 by default.

4. **Hardware Filtering** - When using filtered modes, all six hardware filters must be set, even if only one is needed.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:50](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:407-415]()

---

# Page: CAN Commander

# CAN Commander

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)

</details>



CAN Commander is the primary Arduino-based tool for interfacing with Controller Area Network (CAN) bus systems. It provides comprehensive functionality for reading, writing, filtering, and analyzing CAN messages, as well as specialized diagnostics capabilities for automotive systems.

## Purpose and Scope

This document covers the core CAN Commander tool, its architecture, functionality, and usage. It focuses specifically on the Arduino implementation and its various operational modes. For ESP32-based analysis tools like BitTracker and DataReverseTool, see [ESP32 Environment](#3). For mobile control options, see [Android Environment](#4).

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:1-5]()

## System Architecture

**CAN Commander System Architecture**

```mermaid
graph TD
    User(("User")) <--> Serial["Serial Interface<br>(115200 baud)"]
    Serial <--> Arduino["Arduino Controller"]
    Arduino <--> WDT["Watchdog Timer<br>wdt_disable/enable"]
    Arduino <--> SPI["SPI Interface"]
    SPI <--> MCP2515["MCP2515 CAN Controller<br>(CS pin 9)"]
    MCP2515 <--> CANBus["CAN Bus<br>(500 KBPS default)"]
    CANBus <--> Vehicle["Vehicle ECU"]
    
    subgraph "Core Data Structures"
        canMsg["struct can_frame canMsg"]
        currentMode["enum Mode currentMode"]
        asciiMode["bool asciiMode"]
    end
    
    Arduino --- canMsg
    Arduino --- currentMode
    Arduino --- asciiMode
```

The system uses an Arduino microcontroller connected to an MCP2515 CAN controller chip via SPI. The MCP2515 interfaces with the vehicle's CAN bus, allowing bidirectional communication with the Electronic Control Units (ECUs).

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:6-50]()

## Operation Modes

CAN Commander provides six distinct operation modes, each tailored for specific CAN bus interaction tasks:

```mermaid
graph TD
    ModeSelect["Mode Selection Interface"] --> ReadAll["MODE_READ_ALL<br>Read All CAN Traffic"]
    ModeSelect --> Write["MODE_WRITE<br>Send Custom Messages"]
    ModeSelect --> SpeedTest["MODE_SPEEDTEST<br>Measure Bus Throughput"]
    ModeSelect --> ReadFiltered["MODE_READ_FILTERED<br>Read Filtered Traffic"]
    ModeSelect --> ValTracker["MODE_VALTRACKER<br>Track Value Changes"]
    ModeSelect --> PIDManager["MODE_PID_MANAGER<br>Vehicle Diagnostics"]
    
    ReadAll --> canRead["canRead() function"]
    Write --> prepareCanWrite["prepareCanWrite() function"]
    Write --> canWrite["canWrite() function"]
    SpeedTest --> canSpeedtest["canSpeedtest() function"]
    ReadFiltered --> setupCanFilters["setupCanFilters() function"]
    ReadFiltered --> canRead
    ValTracker --> setupCanFilters
    ValTracker --> canValTracker["canValTracker() function"]
    PIDManager --> setupPID["setupPID() function"]
    PIDManager --> sendPidRequest["sendPidRequest() function"]
    PIDManager --> managePID["managePID() function"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:52-61](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:86-142]()

### Operation Mode Details

| Mode | Function | Purpose | Key Features |
|------|----------|---------|--------------|
| Read All | `canRead()` | Display all CAN traffic | Toggle ASCII/HEX display |
| Write | `canWrite()` | Send custom CAN messages | Configurable message frequency |
| Speed Test | `canSpeedtest()` | Measure CAN bus throughput | Reports messages/second |
| Read Filtered | `canRead()` + filters | Show specific message IDs | Configurable mask and filter |
| Value Tracker | `canValTracker()` | Monitor value changes | Tracks min/max values |
| PID Manager | `managePID()` | Vehicle diagnostics | Decodes standard OBD-II parameters |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-211]()

## Message Processing Flow

**CAN Message Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant Serial as "Serial Interface"
    participant Arduino as "CAN Commander"
    participant MCP2515 as "MCP2515 Controller"
    participant CAN as "CAN Bus"
    participant ECU as "Vehicle ECU"

    User->>Serial: Select mode (1-6)
    Serial->>Arduino: parseInt() processes selection
    Arduino->>MCP2515: Configure for selected mode
    
    alt MODE_READ_ALL or MODE_READ_FILTERED
        loop Each loop() iteration
            Arduino->>MCP2515: readMessage(&canMsg)
            MCP2515->>CAN: Monitor bus traffic
            CAN->>ECU: Existing vehicle traffic
            ECU->>CAN: Response messages
            CAN->>MCP2515: Receive CAN frames
            MCP2515->>Arduino: Return via canMsg structure
            Arduino->>Serial: Format and display data
            Serial->>User: View CAN messages
        end
    else MODE_WRITE
        User->>Serial: Input CAN ID, DLC, data bytes
        Serial->>Arduino: Store in canMsg structure
        User->>Serial: Set message frequency
        Serial->>Arduino: Store in messageFrequency
        loop At specified frequency
            Arduino->>MCP2515: sendMessage(&canMsg)
            MCP2515->>CAN: Transmit message
            CAN->>ECU: Deliver message
        end
    else MODE_PID_MANAGER
        User->>Serial: Select PID to monitor
        Serial->>Arduino: Store in pid variable
        loop Regular polling
            Arduino->>MCP2515: Send OBD-II request (0x7DF)
            MCP2515->>CAN: Transmit request
            CAN->>ECU: Deliver diagnostic request
            ECU->>CAN: Send parameter response
            CAN->>MCP2515: Receive response (0x7E8-0x7EF)
            MCP2515->>Arduino: Process in managePID()
            Arduino->>Serial: Display decoded value
            Serial->>User: View parameter reading
        end
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-284](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:480-513](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

## Key Features

### CAN Message Structure

The system uses the `can_frame` structure to represent CAN messages:

```
struct can_frame {
    uint32_t can_id;  // CAN identifier (11 or 29 bits)
    uint8_t can_dlc;  // Data Length Code (0-8 bytes)
    uint8_t data[8];  // Data bytes
};
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:49]()

### Message Filtering

The system supports hardware filtering via the MCP2515 chip to focus on specific CAN IDs:

```mermaid
graph TD
    setupFilters["setupCanFilters()"] --> ReadMask["Read mask in HEX"]
    ReadMask --> ReadFilter["Read filter in HEX"]
    ReadFilter --> ConfigureMasks["Configure MCP2515 masks"]
    ConfigureMasks --> ConfigureFilters["Configure MCP2515 filters"]
    
    ConfigureMasks --> Mask0["setFilterMask(MASK0)"]
    ConfigureMasks --> Mask1["setFilterMask(MASK1)"]
    
    ConfigureFilters --> Filter0["setFilter(RXF0)"]
    ConfigureFilters --> Filter1["setFilter(RXF1)"]
    ConfigureFilters --> Filter2["setFilter(RXF2)"]
    ConfigureFilters --> Filter3["setFilter(RXF3)"]
    ConfigureFilters --> Filter4["setFilter(RXF4)"]
    ConfigureFilters --> Filter5["setFilter(RXF5)"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:367-416]()

The filtering system uses:
- **Mask**: Determines which bits of the CAN ID are relevant for filtering
- **Filter**: Specifies the values those relevant bits should match

Example: A mask of `0x7FF` (check all 11 bits) and a filter of `0x201` will only show messages with ID `0x201`.

### Value Tracking

The Value Tracker mode (`canValTracker()`) monitors specific CAN IDs and detects value changes:

1. Establishes a baseline for the message data
2. Reports which bytes change and by how much
3. Tracks minimum and maximum values observed
4. Ideal for reverse engineering unknown CAN signals

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:287-365]()

### OBD-II Diagnostics

The PID Manager mode supports standard OBD-II Parameter IDs for vehicle diagnostics:

| PID (hex) | Description | Formula | Unit |
|-----------|-------------|---------|------|
| 0x05 | Coolant Temperature | A - 40 | °C |
| 0x0C | Engine RPM | ((A * 256) + B) / 4 | RPM |
| 0x0D | Vehicle Speed | A | km/h |
| 0x11 | Throttle Position | A * 100 / 255 | % |
| 0x04 | Engine Load | A * 100 / 255 | % |
| 0x2F | Fuel Level | A * 100 / 255 | % |
| 0x0F | Intake Air Temperature | A - 40 | °C |
| 0x33 | Barometric Pressure | A | kPa |
| 0xA6 | Odometer | (A<<24 \| B<<16 \| C<<8 \| D) / 10 | km |

*A, B, C, D refer to data bytes in the response message*

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:629-700]()

OBD-II requests follow a standard format:
```
ID: 0x7DF (Standard OBD-II request ID)
DLC: 8
Data[0]: 0x02 (Number of additional data bytes)
Data[1]: 0x01 (Service 01 - show current data)
Data[2]: PID code
Data[3-7]: Padding (0xCC)
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:591-614]()

## Usage Instructions

### Read All CAN Traffic
1. Select mode 1 at startup
2. Press 'a' to toggle between HEX and ASCII display modes
3. All CAN messages will be displayed with ID, DLC, and data bytes
4. Press 's' to stop and reset the device

### Write Custom CAN Messages
1. Select mode 2 at startup
2. Enter the CAN ID in hexadecimal (e.g., `201`)
3. Enter the DLC (1-8)
4. Enter each data byte in hexadecimal
5. Set message transmission frequency (messages per second)
6. Type 's' to stop transmission

### PID Manager for Diagnostics
1. Select mode 6 at startup
2. Select a PID from the displayed list or enter a custom PID
3. The system will continuously request and decode the parameter
4. Type 's' to stop and reset

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:86-142](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:480-513](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:548-588]()

## System Configuration

### Hardware Configuration
- Arduino platform with SPI support
- MCP2515 CAN controller (CS pin 9 default, or 10)
- 16 MHz crystal for the MCP2515
- Default 500 KBPS bitrate (configurable for different vehicle networks)

### Safety Features
- Watchdog timer implementation for system stability
- Different implementation for ESP32 vs AVR-based Arduinos
- Provides automatic reset in case of software lockups

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:10-16](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:70-76](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:222-230]()

## Integration with Other Tools

CAN Commander is the core component of the larger toolkit and can work alongside:

- [BitTracker](#3.1) for bit-level signal analysis on ESP32
- [DataReverseTool](#3.2) for more advanced reverse engineering
- [FetchAllUniqueCANID](#3.3) for discovering all active CAN IDs
- [Android BLE Interface](#4.1) for wireless control via mobile app

For hardware setup instructions, see the [Hardware Setup Guide](#6).

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:1-714]()

---

# Page: Reading CAN Traffic

# Reading CAN Traffic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)

</details>



## Purpose and Scope

This document explains how to use the CAN Commander tool for reading and interpreting messages from a CAN (Controller Area Network) bus. It covers selecting reading modes, interpreting CAN message output, and filtering messages. For information about writing CAN messages, see [Writing CAN Messages](#2.1.2), and for diagnostic PID management, see [PID Management](#2.1.3).

## Overview of CAN Reading Modes

CAN Commander provides two primary modes for reading CAN traffic:

1. **Read All Traffic (Mode 1)**: Captures and displays all CAN messages on the bus without filtering
2. **Read Filtered Traffic (Mode 4)**: Displays only CAN messages that match specific filter criteria

Both modes use the same underlying `canRead()` function but differ in how messages are filtered before display.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-188]()

## CAN Message Structure

Before reading CAN traffic, it's important to understand the structure of CAN messages:

```mermaid
graph LR
    subgraph "CAN_Message_Structure"
        ID["CAN ID (11 or 29 bits)"]
        DLC["Data Length Code (4 bits)"]
        DATA["Data Bytes (0-8 bytes)"]
    end
    
    ID --> DLC --> DATA
```

- **CAN ID**: Identifier that indicates the message type/priority (displayed in hexadecimal)
- **DLC**: Data Length Code, specifies the number of data bytes (0-8)
- **Data Bytes**: The actual message data (up to 8 bytes)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-285]()

## Starting CAN Traffic Reading

### Selecting Read All Mode

```mermaid
sequenceDiagram
    participant User
    participant Serial as "Serial Interface"
    participant Arduino as "CAN_Commander"
    participant MCP2515 as "MCP2515 Controller"
    participant CAN as "CAN Bus"
    
    User->>Serial: Input "1" to select mode
    Serial->>Arduino: MODE_READ_ALL
    Arduino->>MCP2515: setNormalMode()
    Arduino->>User: "CAN Read All Traffic selected."
    Arduino->>User: "Press 'a' to toggle ASCII mode"
    
    loop Until stopped with 's'
        CAN->>MCP2515: CAN messages
        MCP2515->>Arduino: readMessage(&canMsg)
        Arduino->>Serial: Print ID, DLC, Data
        User->>Serial: Optional: 'a' to toggle ASCII mode
        User->>Serial: Optional: 's' to stop execution
    end
```

To begin reading all CAN traffic:

1. Connect your hardware according to the [Hardware Setup Guide](#6)
2. When prompted for mode selection, enter `1`
3. The device will display all CAN messages in the following format:
   ```
   ID: [ID in HEX] DLC: [DLC] Data: [Data bytes]
   ```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:101-106](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:149-165]()

### Selecting Filtered Reading Mode

To read only specific CAN messages:

1. When prompted for mode selection, enter `4`
2. You will be asked to enter a Mask value in hexadecimal format
3. You will then be asked to enter a Filter value in hexadecimal format
4. The device will only display CAN messages that match your filter criteria

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:119-125](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:367-416]()

## Understanding CAN Message Output

### Display Format

CAN Commander outputs messages in the following format:

```
ID: 7DF DLC: 8 Data: 02 01 0C CC CC CC CC CC
```

Where:
- `ID: 7DF` - The CAN identifier in hexadecimal
- `DLC: 8` - Data Length Code indicating 8 bytes of data
- `Data: 02 01 0C CC CC CC CC CC` - The data bytes in hexadecimal

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:257-262]()

### ASCII vs Hexadecimal Display

CAN Commander can display data bytes in two formats:

| Format | Description | Use Case | Example Output |
|--------|-------------|----------|----------------|
| Hexadecimal | Default mode, shows raw byte values in hex | Analyzing raw protocol data | `Data: 02 01 0C CC CC CC CC CC` |
| ASCII | Shows printable characters, non-printable shown as '.' | Identifying text in CAN messages | `Data: ...text...` |

To toggle between display modes:
- Press `a` during message reading
- The system will confirm with "ASCII mode ON" or "ASCII mode OFF"

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:152-158](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:265-281]()

## CAN Message Filtering

### Setting Up Filters

```mermaid
graph TD
    subgraph "CAN_Message_Filtering"
        CAN["CAN Message Stream"]
        MASK["Mask (which bits to consider)"]
        FILTER["Filter (value to match)"]
        RESULT["Filtered Messages"]
    end
    
    CAN --> AND{{"Bitwise AND"}}
    MASK --> AND
    AND --> COMPARE{{"Compare"}}
    FILTER --> COMPARE
    COMPARE --> RESULT
```

Filtering works by applying a mask and filter to each incoming CAN ID:
1. The mask determines which bits of the CAN ID to consider (1 = consider, 0 = ignore)
2. The filter specifies the value those bits should match
3. Only messages where `(CAN_ID & MASK) == FILTER` pass through

For example:
- To view only messages with ID 0x201, set Mask=0x7FF and Filter=0x201
- To view all messages in a range (e.g., 0x200-0x20F), set Mask=0x7F0 and Filter=0x200

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:367-416]()

### Filter Input Process

When you select filtered reading mode, you'll be prompted to:

1. Enter a mask in hexadecimal (e.g., `7FF` for all bits)
2. Enter a filter in hexadecimal (e.g., `201` for ID 0x201)

The system will configure all six available hardware filters with the same values.

```
Setting Mask: 0x7FF
Setting Filter: 0x201
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:377-396](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:407-415]()

## Stopping Message Reading

To stop reading CAN messages and return to the mode selection:
1. Press `s` during message reading
2. The system will display "Stopping execution and resetting..."
3. The device will reset and return to the mode selection screen

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:247-252]()

## Implementation Details

### CAN Reading Function

```mermaid
flowchart TD
    START["canRead() function"] --> CHECK["Check for stop command"]
    CHECK --> |"If 's' pressed"| STOP["Reset device"]
    CHECK --> |"Otherwise"| READ["Read CAN message"]
    READ --> CHECK_OK["Check if message received"]
    CHECK_OK --> |"If message received"| PRINT["Print CAN ID and DLC"]
    PRINT --> FORMAT["Format data bytes based on mode"]
    FORMAT --> |"ASCII mode ON"| ASCII["Print as ASCII if printable, '.' if not"]
    FORMAT --> |"ASCII mode OFF"| HEX["Print as hexadecimal values"]
    ASCII --> END["Return"]
    HEX --> END
    CHECK_OK --> |"No message"| END
```

The core message reading functionality is implemented in the `canRead()` function which:
1. Checks if the stop command has been received
2. Attempts to read a message from the CAN controller
3. If a message is received, prints its ID, DLC, and data bytes
4. Formats the data according to the current display mode (ASCII or HEX)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-285]()

### MCP2515 CAN Controller Integration

CAN Commander uses the MCP2515 CAN controller connected via SPI for interfacing with the CAN bus. The controller:

1. Is configured during setup with `mcp2515.setBitrate(CAN_500KBPS, MCP_16MHZ)`
2. Is set to normal mode with `mcp2515.setNormalMode()`
3. Receives messages through `mcp2515.readMessage(&canMsg)`

The default bitrate is 500 kbps, which is common for high-speed CAN (HS-CAN). For medium-speed CAN (MS-CAN), this would need to be changed to 125 kbps.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:82-84](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:254-285]()

## Practical Examples

### Reading Diagnostic Data

To read OBD-II diagnostic data:
1. Set up CAN Commander to read all traffic (Mode 1)
2. Look for messages with ID 0x7DF (standard diagnostic request) and 0x7E8-0x7EF (responses)
3. For more structured diagnostic data, consider using the [PID Management](#2.1.3) mode

### Monitoring Specific Functions

To monitor specific vehicle functions (e.g., door locks, lights):
1. Capture all traffic while activating the function
2. Identify the relevant CAN IDs
3. Use filtered mode to focus on those specific IDs
4. For tracking value changes more precisely, see [Value Tracking and Filtering](#2.1.4)

## Troubleshooting

If you're not seeing any CAN messages:
1. Verify your hardware connections
2. Ensure the correct bitrate is set (default is 500 kbps for HS-CAN)
3. Check that the vehicle/device you're monitoring is active and sending CAN messages
4. Try toggling between ASCII and HEX mode with 'a' to see if messages are being received but not displayed correctly

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83]()

---

# Page: Writing CAN Messages

# Writing CAN Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)

</details>



This document explains how to use the CAN Commander to create and transmit custom CAN messages to a CAN bus. This functionality allows you to craft specific CAN frames with custom identifiers, data length codes, and payloads, then send them at configurable frequencies.

For information about interpreting received CAN messages, see [Reading CAN Traffic](#2.1.1).

## Selecting CAN Write Mode

The CAN Commander provides a dedicated mode for writing CAN messages. When the device starts up, it presents a mode selection menu:

```
Select mode:
1: CAN Read All Traffic
2: CAN Write
3: CAN Speedtest
4: CAN Read Filtered Traffic
5: Filter and Track CAN Values
6: Diagnostics and PID Manager
```

To access the CAN Write functionality, select option `2`.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:86-92](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:107-113]()

## Message Construction Process

After selecting the CAN Write mode, the system will guide you through preparing a custom CAN message through a series of prompts to define the message components.

CAN Message Construction Flowchart:
```mermaid
graph TD
    title["Message Construction Process"]
    start["MODE_WRITE Selected"] --> prepareFunction["prepareCanWrite() function"]
    prepareFunction --> enterID["Enter CAN ID (HEX)"]
    enterID --> enterDLC["Enter DLC (0-8)"]
    enterDLC --> dataLoop["For each byte i < DLC"]
    dataLoop --> enterByte["Enter data byte i (HEX)"]
    enterByte --> loopCheck{"More bytes?"}
    loopCheck -->|"Yes"| dataLoop
    loopCheck -->|"No"| ready["Message Ready"]
    ready --> sendMsg["Ready to send message"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:421-475]()

### CAN ID

The CAN ID (identifier) defines which devices on the bus should process the message. The prompt will ask:

```
Enter CAN ID in HEX:
```

Enter the ID in hexadecimal format (e.g., `7E0` for a standard OBD-II request). The CAN Commander supports both standard (11-bit) and extended (29-bit) CAN identifiers.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:435-443]()

### Data Length Code (DLC)

The DLC specifies how many data bytes the message contains (0-8). The prompt will ask:

```
Enter CAN DLC:
```

Enter the DLC as a decimal number.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:446-454]()

### Data Bytes

For each byte (up to the DLC value), you'll be prompted to enter the data in hexadecimal:

```
Enter DATA byte 0 in HEX:
Enter DATA byte 1 in HEX:
...
```

Once all data bytes are entered, the system will confirm that the custom message has been prepared.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:457-472]()

## CAN Message Structure

The CAN messages in the CAN Commander are represented using the `can_frame` structure:

```mermaid
classDiagram
    class "can_frame" {
        uint32_t can_id
        uint8_t can_dlc
        uint8_t data[8]
    }
```

- `can_id`: The CAN identifier (11-bit standard or 29-bit extended)
- `can_dlc`: Data Length Code (0-8 bytes)
- `data`: Array of data bytes (up to 8 bytes)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:49]()

## Setting Message Frequency

After preparing the message, the CAN Commander will prompt you to set the transmission frequency:

```
Enter CAN Write Speed (messages/s):
```

Enter a decimal number for the desired frequency (e.g., `10` for 10 messages per second).

The system calculates the appropriate delay between messages using:
```
int messageDelay = 1000 / messageFrequency;
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:482-495]()

## Message Transmission Process

CAN Write Message Transmission Flowchart:
```mermaid
graph TD
    start["canWrite() function"] --> frequency["Enter message frequency"]
    frequency --> calculate["Calculate delay = 1000/frequency"]
    calculate --> loop["Enter continuous sending loop"]
    loop --> send["mcp2515.sendMessage(&canMsg)"]
    send --> delay["delay(messageDelay)"]
    delay --> checkSerial{"Serial.available()?"}
    checkSerial -->|"No"| loop
    checkSerial -->|"Yes"| readCommand["Read command"]
    readCommand --> checkStop{"command == 's'?"}
    checkStop -->|"No"| loop
    checkStop -->|"Yes"| reset["resetDevice()"]
```

Once the frequency is set, the system will continuously:
1. Send the CAN message
2. Wait for the calculated delay period
3. Check if the stop command has been received
4. Repeat if no stop command is detected

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:496-512]()

## Stopping Transmission

To stop the continuous transmission of messages, send the character `s` through the serial connection. This will trigger the `resetDevice()` function, which uses the watchdog timer to reset the Arduino and return to the mode selection menu.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:504-510](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:222-230]()

## CAN Write In System Context

CAN Writer System Integration:
```mermaid
graph TD
    user["User"] <--> serial["Serial Interface"]
    serial <--> arduino["Arduino Controller"]
    arduino <--> mcp2515["MCP2515 CAN Controller"]
    mcp2515 <--> canbus["CAN Bus"]
    canbus <--> vehicle["Vehicle/ECU"]
    
    arduino --> currentMode["currentMode (MODE_WRITE)"]
    currentMode --> writeFunction["canWrite() function"]
    writeFunction --> canMsg["struct can_frame canMsg"]
    writeFunction --> sendMessage["mcp2515.sendMessage()"]
    sendMessage --> mcp2515
```

The CAN Write functionality is one of six operational modes in the CAN Commander system, represented by `MODE_WRITE` in the code's `enum Mode`. When this mode is active, the `canWrite()` function is called from the main loop, which repeatedly sends the prepared CAN message at the specified frequency.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:52-61](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:166-168]()

## Example Usage

Here's an example of writing a standard OBD-II diagnostic request for engine RPM (PID 0x0C):

1. Select mode `2` (CAN Write)
2. Enter CAN ID: `7DF` (standard OBD-II request ID)
3. Enter DLC: `8` (standard OBD-II request length)
4. Enter DATA bytes:
   - Byte 0: `02` (number of additional data bytes)
   - Byte 1: `01` (service 01 - current data)
   - Byte 2: `0C` (PID for engine RPM)
   - Bytes 3-7: `00` (padding bytes)
5. Enter message frequency: `5` (5 messages per second)

The system will then send this RPM request 5 times per second until you send the stop command `s`.

## Practical Applications

Common uses for the CAN Write functionality include:

| Application | Description | Example Message |
|-------------|-------------|----------------|
| ECU Testing | Send diagnostic queries to vehicle ECUs | ID: 7DF, Data: 02 01 0C 00 00 00 00 00 |
| Simulation | Simulate missing ECUs in a test environment | ID: 7E8, Data: 03 41 0C 0F A0 00 00 00 |
| Fuzzing | Test ECU resilience by sending various data patterns | ID: 7DF, Data: 02 01 FF 00 00 00 00 00 |
| Reverse Engineering | Replay captured messages to observe system response | ID: 620, Data: 10 A0 FF 00 00 00 00 00 |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:595-606]()

## Conclusion

The CAN Write feature provides a flexible way to construct and transmit custom CAN messages. This allows for both testing and interaction with CAN bus systems. By setting appropriate message frequencies, you can simulate normal bus traffic or perform rapid testing of device responses.

---

# Page: PID Management

# PID Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)

</details>



## Purpose and Scope

This document provides comprehensive information about the Parameter ID (PID) Management functionality within the CAN Commander tool. PID Management allows users to request and interpret diagnostic data from vehicle Electronic Control Units (ECUs) using standard OBD-II PIDs over the CAN bus. This feature is particularly useful for vehicle diagnostics, performance monitoring, and troubleshooting.

For general information about the CAN Commander tool, see [CAN Commander Overview](#1). For writing custom CAN messages, see [Writing CAN Messages](#2.1.2).

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:60]()

## PID Management Workflow

### Overview Diagram

```mermaid
sequenceDiagram
    participant "User" as user
    participant "CAN_Commander" as commander
    participant "MCP2515 Controller" as mcp
    participant "Vehicle ECU" as ecu
    
    user->>commander: Select MODE_PID_MANAGER (option 6)
    commander->>user: Display available PIDs
    user->>commander: Enter PID code (e.g., 0x0C for RPM)
    commander->>commander: setupPID() function
    
    loop Until stopped
        commander->>commander: sendPidRequest(pid)
        commander->>mcp: Send CAN frame with PID request
        mcp->>ecu: Transmit OBD-II request (ID: 0x7DF)
        ecu->>mcp: Respond with PID data (ID: 0x7E8-0x7EF)
        mcp->>commander: Return CAN message
        commander->>commander: managePID(pid)
        commander->>commander: Decode PID-specific data
        commander->>user: Display formatted parameter value
        
        Note over commander,user: User can press 's' to stop
    end
    
    user->>commander: Press 's' to stop execution
    commander->>commander: resetDevice()
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:132-136](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:200-211](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:548-588](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:591-614](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

## OBD-II PID System Architecture

```mermaid
graph TD
    subgraph "CAN_Commander.ino"
        MODE_PID_MANAGER["MODE_PID_MANAGER"]
        setupPID["setupPID()"]
        sendPidRequest["sendPidRequest(pid)"]
        managePID["managePID(pid)"]
        
        PID_DEFS["PID Definitions
        PID_ENGINE_RPM = 0x0C
        PID_VEHICLE_SPEED = 0x0D
        etc."]
    end
    
    subgraph "Hardware"
        MCP2515["MCP2515 CAN Controller"]
        CAN_BUS["CAN Bus"]
        ECU["Vehicle ECU"]
    end
    
    USER["User"]
    
    USER -->|"Selects option 6"| MODE_PID_MANAGER
    MODE_PID_MANAGER -->|"Initialize"| setupPID
    setupPID -->|"Returns selected PID"| pid
    
    loop["loop()"] -->|"When MODE_PID_MANAGER active"| sendPidRequest
    sendPidRequest -->|"Create CAN frame"| request
    request -->|"Send via"| MCP2515
    MCP2515 -->|"Transmit on"| CAN_BUS
    CAN_BUS -->|"Deliver to"| ECU
    
    ECU -->|"Response on"| CAN_BUS
    CAN_BUS -->|"Receive from"| MCP2515
    MCP2515 -->|"Read message"| managePID
    managePID -->|"Process & decode"| USER
    
    PID_DEFS -.->|"Reference"| managePID
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:60](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:591-614](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

## Supported PIDs

The CAN Commander supports numerous standard OBD-II PIDs for vehicle diagnostics. The primary PIDs are defined in the code and can be requested directly. Here's a table of the most commonly used PIDs:

| PID Code | Parameter | Unit | Description |
|----------|-----------|------|-------------|
| 0x05 | Coolant Temperature | °C | Engine coolant temperature |
| 0x0C | Engine RPM | RPM | Engine revolutions per minute |
| 0x0D | Vehicle Speed | km/h | Current vehicle speed |
| 0x11 | Throttle Position | % | Position of throttle pedal |
| 0x04 | Engine Load | % | Calculated engine load |
| 0x2F | Fuel Level | % | Fuel tank level input |
| 0x0F | Intake Air Temperature | °C | Intake manifold air temperature |
| 0x33 | Barometric Pressure | kPa | Barometric pressure |
| 0xA6 | Odometer | km/miles | Vehicle odometer reading |

Many additional PIDs are defined in the code for monitoring various vehicle systems including:
- Runtime and distance parameters
- Control module voltages
- Fuel system parameters
- Oxygen sensor readings
- Pressure readings (fuel, oil, etc.)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:558-568](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:629-700]()

## PID Request Format

```mermaid
graph TD
    subgraph "OBD-II PID Request Frame"
        ID["CAN ID: 0x7DF
        (Standard OBD-II request ID)"]
        DLC["Data Length Code: 8 bytes"]
        
        subgraph "Data Bytes"
            B0["Byte 0: 0x02
            (# of additional data bytes)"]
            B1["Byte 1: 0x01
            (Service 01 - show current data)"]
            B2["Byte 2: PID
            (Parameter ID code)"]
            B3_7["Bytes 3-7: 0xCC
            (Padding)"]
        end
    end
    
    FUNC["sendPidRequest(pid)"]
    MCP["mcp2515.sendMessage()"]
    
    FUNC -->|"Constructs"| ID
    FUNC -->|"Sets"| DLC
    FUNC -->|"Populates"| B0
    FUNC -->|"Populates"| B1
    FUNC -->|"Sets"| B2
    FUNC -->|"Pads with"| B3_7
    
    ID --> MCP
    DLC --> MCP
    B0 --> MCP
    B1 --> MCP
    B2 --> MCP
    B3_7 --> MCP
    
    MCP -->|"Transmits to CAN bus"| BUS["Vehicle CAN Bus"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:591-614]()

## PID Response Processing

When the vehicle ECU responds to a PID request, the response is processed by the `managePID()` function. The function validates that the response comes from an OBD-II compliant ECU (CAN IDs 0x7E8-0x7EF) and that it contains data for the requested PID. The function then applies the appropriate formula to decode the raw data into a human-readable value based on the specific PID type.

For example, for engine RPM (PID 0x0C), the formula is:
```
RPM = ((A * 256) + B) / 4
```
where A and B are the 3rd and 4th data bytes in the response.

The system handles each PID differently according to its data format specification as defined in the OBD-II standard.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:637-641]()

## PID Data Decoding Examples

```mermaid
flowchart LR
    subgraph "Response Format"
        CAN_ID["ECU Response
        CAN ID: 0x7E8-0x7EF"]
    end
    
    subgraph "Decode Process"
        direction TB
        
        RPM["PID_ENGINE_RPM (0x0C)
        Formula: ((byte[3] * 256) + byte[4]) / 4"]
        
        SPEED["PID_VEHICLE_SPEED (0x0D)
        Formula: byte[3]"]
        
        TEMP["PID_COOLANT_TEMP (0x05)
        Formula: byte[3] - 40"]
        
        THROTTLE["PID_THROTTLE_POSITION (0x11)
        Formula: byte[3] * 100 / 255"]
        
        ODOMETER["PID_ODOMETER (0xA6)
        Complex multi-byte formula"]
    end
    
    CAN_ID --> RPM
    CAN_ID --> SPEED
    CAN_ID --> TEMP
    CAN_ID --> THROTTLE
    CAN_ID --> ODOMETER
    
    RPM -->|"Output"| RPM_OUT["Engine RPM: X RPM"]
    SPEED -->|"Output"| SPEED_OUT["Vehicle Speed: X km/h"]
    TEMP -->|"Output"| TEMP_OUT["Coolant Temp: X °C"]
    THROTTLE -->|"Output"| THROTTLE_OUT["Throttle Position: X%"]
    ODOMETER -->|"Output"| ODO_OUT["Odometer: X km | X miles"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:629-699]()

## Using PID Management

### Step-by-Step Guide

1. **Access PID Manager Mode**:
   - Start the CAN Commander application
   - Select option 6 for "Diagnostics and PID Manager"

2. **Select a PID to Monitor**:
   - The system will display a list of common PIDs with their codes
   - Enter the hexadecimal code for the desired PID (e.g., `0x0C` for engine RPM)
   - You can also use code `0x00` to view all supported PIDs

3. **Monitoring PID Data**:
   - The system will continuously request the selected PID from the vehicle
   - Decoded data will be displayed with appropriate units
   - Data is refreshed automatically

4. **Stopping Monitoring**:
   - Press 's' to stop PID monitoring and reset the device

### Technical Implementation

The PID Management functionality is implemented through three main functions in the `CAN_Commander.ino` file:

1. **`setupPID()`** (Lines 548-588):
   - Displays available PIDs to the user
   - Accepts user input for PID selection
   - Parses the hexadecimal PID code

2. **`sendPidRequest()`** (Lines 591-614):
   - Constructs a properly formatted OBD-II PID request frame
   - Sets the standard OBD-II request ID (0x7DF)
   - Includes service code, PID, and appropriate padding
   - Sends the request through the MCP2515 CAN controller

3. **`managePID()`** (Lines 616-713):
   - Receives and filters CAN responses from the vehicle
   - Verifies responses are from an OBD-II ECU (IDs 0x7E8-0x7EF)
   - Applies PID-specific formulas to decode the raw data
   - Formats and displays the decoded values with appropriate units

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:548-713]()

## Common Issues and Troubleshooting

1. **No Response from Vehicle**:
   - Ensure the vehicle's ignition is turned on
   - Verify CAN bus speed setting (default is 500kbps for HS CAN)
   - Check physical connections to the OBD-II port

2. **Incorrect Values**:
   - Some vehicles may use non-standard PID implementations
   - Certain PIDs may not be supported by all vehicles
   - For undecoded PIDs, raw data is displayed for manual interpretation

3. **Communication Errors**:
   - The code includes a 3ms delay before sending PID requests to prevent CAN bus errors
   - This delay may need adjustment (1-5ms recommended, >8ms causes errors)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:608-610](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:701-708]()

## Extending PID Support

The CAN Commander can be extended to support additional PIDs by:

1. Adding new PID definitions at the top of the file
2. Implementing the appropriate decoding logic in the `managePID()` function

For custom or manufacturer-specific PIDs, you may need to:
- Research the specific data format and decoding formula
- Add support for additional OBD-II service modes beyond mode 01
- Implement custom filtering for non-standard ECU response IDs

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

---

# Page: Value Tracking and Filtering

# Value Tracking and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)

</details>



## Purpose and Scope

This document describes the Value Tracking and Filtering functionality of the CAN Commander system. This feature allows users to monitor specific CAN IDs and track changes in their data values. Value Tracking and Filtering combines two key capabilities:

1. **CAN Filtering**: Configuring the MCP2515 CAN controller to only process messages with specific IDs
2. **Value Tracking**: Monitoring and reporting changes in data bytes, tracking minimum and maximum values

For information about reading all CAN traffic without filtering, see [Reading CAN Traffic](#2.1.1). For details on writing custom CAN messages, see [Writing CAN Messages](#2.1.2).

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:54-60](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:91-92]()

## System Overview

The Value Tracking and Filtering system operates as a specialized mode within the CAN Commander tool. When enabled, it filters CAN messages based on user-defined criteria and continuously monitors data values for changes. The system detects and reports changes in real-time while maintaining records of minimum and maximum values observed.

Workflow for Value Tracking and Filtering:

```mermaid
flowchart TD
    Start["User selects Mode 5"] --> SetupFilters["setupCanFilters()
    Configure mask and filter"]
    SetupFilters --> ActivateMode["Set mode to MODE_VALTRACKER
    Set MCP2515 to normal mode"]
    ActivateMode --> MainLoop["Main program loop"]
    MainLoop --> ReadCAN["Read CAN message"]
    ReadCAN --> CheckValid{"Valid message
    received?"}
    CheckValid -- "No" --> MainLoop
    CheckValid -- "Yes" --> FirstRun{"First message?"}
    FirstRun -- "Yes" --> Store["Store initial values
    Set firstRun = false"]
    FirstRun -- "No" --> CompareID{"Same ID and DLC?"}
    CompareID -- "No" --> Reset["Reset tracking
    Set firstRun = true"]
    CompareID -- "Yes" --> CompareBytes["Compare each byte
    with previous values"]
    CompareBytes --> UpdateMinMax["Update min/max values
    if needed"]
    CompareBytes --> ReportChanges["Report changed bytes
    on Serial console"]
    Store --> MainLoop
    Reset --> MainLoop
    UpdateMinMax --> MainLoop
    ReportChanges --> MainLoop
    
    UserCommand["User input commands:
    'min', 'max', 's'"] --> ProcessCommand["Process command:
    Show min/max or stop"]
    ProcessCommand --> MainLoop
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:126-130](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:287-365]()

## CAN Filtering

CAN filtering allows the system to focus on specific CAN messages, reducing processing overhead and isolating relevant data. The CAN Commander uses the MCP2515 CAN controller's hardware filtering capabilities to implement this feature.

### Mask and Filter Concept

CAN filtering works by applying a mask and filter to incoming CAN IDs:

```mermaid
flowchart LR
    IncomingID["Incoming CAN ID"] --> MaskOperation["Bitwise AND with Mask"]
    MaskOperation --> CompareFilter["Compare with Filter"]
    CompareFilter --> Decision{"ID & Mask == Filter?"}
    Decision -- "Yes" --> Accept["Accept Message"]
    Decision -- "No" --> Reject["Reject Message"]
```

The formula used is: `if ((incoming_id & mask) == filter) then accept_message`

### Filter Configuration

When the user selects Value Tracking and Filtering mode, the system prompts for:

1. A mask in hexadecimal (e.g., 7FF for 11-bit CAN ID mask)
2. A filter in hexadecimal (e.g., 201 for a specific CAN ID)

The system then configures all six available filters of the MCP2515 to the same value.

#### Filter Examples

| Mask (Hex) | Filter (Hex) | Description |
|------------|--------------|-------------|
| 7FF        | 201          | Only accept ID 0x201 |
| 7F0        | 200          | Accept IDs 0x200-0x20F |
| 700        | 300          | Accept IDs 0x300-0x3FF |
| 000        | 000          | Accept all IDs (no filtering) |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:367-416]()

## Value Tracking System

The Value Tracker continuously monitors the filtered CAN messages for data changes.

### Tracking Process

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> FirstMessage
    
    FirstMessage --> Monitoring
    
    Monitoring --> CompareData
    CompareData --> DataChanged: Changes detected
    CompareData --> Monitoring: No changes
    
    DataChanged --> ReportChanges
    ReportChanges --> UpdateMinMax
    UpdateMinMax --> Monitoring
    
    Monitoring --> CommandProcessing: User command received
    CommandProcessing --> ShowMin: "min" command
    CommandProcessing --> ShowMax: "max" command
    CommandProcessing --> Stop: "s" command
    
    ShowMin --> Monitoring
    ShowMax --> Monitoring
    Stop --> [*]
```

### Data Structures

The Value Tracking system uses the following static variables to maintain state:

| Variable      | Type       | Purpose |
|---------------|------------|---------|
| `lastData`    | uint8_t[8] | Stores the previous message data bytes |
| `lastDlc`     | uint8_t    | Stores the previous data length code |
| `lastId`      | uint32_t   | Stores the previous CAN ID |
| `firstRun`    | bool       | Indicates if this is the first message received |
| `minValue`    | uint8_t    | Tracks the minimum value seen for any byte |
| `maxValue`    | uint8_t    | Tracks the maximum value seen for any byte |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:287-343]()

## User Interaction

### Mode Selection

Value Tracking and Filtering is selected as mode 5 from the CAN Commander's main menu:

```
5: Filter and Track CAN Values
```

### Filter Configuration

After selecting the mode, users are prompted to configure filters:

```
Enter Mask in HEX (e.g., 7FF for all bits):
```

Followed by:

```
Enter Filter in HEX (e.g., 201 for specific ID):
```

### Available Commands

During operation, the following commands are available:

| Command | Description |
|---------|-------------|
| `min`   | Display the minimum value observed |
| `max`   | Display the maximum value observed |
| `s`     | Stop execution and reset the device |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:91-92](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:344-364]()

## Implementation Details

### canValTracker Function

The `canValTracker()` function is the core of the Value Tracking system. It:

1. Reads CAN messages that pass through the filter
2. Compares each byte with the previously stored values
3. Reports changes with both hexadecimal and decimal representations
4. Updates minimum and maximum values when changes occur
5. Responds to user commands for querying min/max values

```mermaid
classDiagram
    class "canValTracker" {
        +static uint8_t lastData[8]
        +static uint8_t lastDlc
        +static uint32_t lastId
        +static bool firstRun
        +static uint8_t minValue
        +static uint8_t maxValue
        +Read CAN message()
        +Check first run()
        +Compare data()
        +Report changes()
        +Update min/max()
        +Process commands()
    }
    
    class "setupCanFilters" {
        +Read mask from user()
        +Read filter from user()
        +Configure MCP2515 masks()
        +Configure MCP2515 filters()
    }
    
    "canValTracker" ..> "setupCanFilters" : uses configuration from
```

The function provides detailed output when values change:

```
Byte 2 changed from 0x45 (69) to 0x46 (70)
```

This helps identify which specific data bytes are changing and by how much, making it easier to reverse-engineer the meaning of CAN data.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:287-365]()

### setupCanFilters Function

The `setupCanFilters()` function configures the MCP2515 CAN controller's hardware filters:

1. It prompts the user for a mask and filter in hexadecimal format
2. It configures both mask registers (MASK0 and MASK1) with the same value
3. It configures all six filter registers (RXF0-RXF5) with the same value
4. If mask is 0, it defaults to 2047 (0x7FF), which is a full 11-bit mask

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:367-416]()

## Use Cases and Examples

### Example 1: Tracking Throttle Position

1. Identify the CAN ID for throttle position (e.g., 0x201)
2. Set the mask to 0x7FF and filter to 0x201
3. Operate the throttle and observe the reported changes
4. The byte that changes with throttle movement is likely the throttle position

### Example 2: Finding Temperature Sensor Data

1. Set a wide filter to capture a range of IDs (e.g., mask: 0x700, filter: 0x600)
2. Let the vehicle warm up and observe which bytes show gradual increase
3. The gradually increasing bytes likely represent temperature data
4. Use the `min` and `max` commands to confirm the range of observed values

### Example 3: Monitoring Multiple Related IDs

1. Set a mask that only cares about certain bits (e.g., 0x7F0, filter: 0x200)
2. This accepts IDs 0x200-0x20F, which often belong to a related system
3. Observe patterns in data across these related IDs

## Troubleshooting

Common issues and solutions:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| No messages received | Incorrect filter/mask | Try looser filter (mask: 0x000) |
| Values changing too fast | High-frequency updates | Focus on specific byte with manual tracking |
| System resets too often | Filter too wide, buffer overflow | Use more specific filter |
| Inconsistent tracking | Multiple similar IDs | Ensure exact ID match with mask 0x7FF |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:287-365](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:367-416]()

## Integration with Other Features

Value Tracking and Filtering works alongside other CAN Commander features:

- It builds upon the [Reading CAN Traffic](#2.1.1) functionality by adding filtering
- Unlike the [PID Management](#2.1.3) feature, it works with any CAN IDs, not just OBD-II diagnostics
- It's particularly useful before using [Writing CAN Messages](#2.1.2) to identify messages to replicate

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:54-60]()

---

# Page: RP2040 CAN Controller

# RP2040 CAN Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino](ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino)

</details>



## Purpose and Scope

This document details the RP2040-specific CAN controller implementation and testing tools within the CAN Commander ecosystem. It focuses on the specialized testing module designed for the RP2040 microcontroller (the chip used in Raspberry Pi Pico and other compatible boards) when interfacing with CAN bus systems via the MCP2515 controller. For the main CAN Commander implementation, see [CAN Commander](#2.1).

## Hardware Architecture

The RP2040 CAN Controller implementation relies on a specific hardware configuration that enables microcontroller communication with CAN bus systems.

```mermaid
graph LR
    subgraph "RP2040_CAN_System"
        RP2040["RP2040 Microcontroller"]
        MCP2515["MCP2515 CAN Controller"]
        CAN_BUS["CAN Bus Interface"]
    end
    
    RP2040 --"SPI (CS:9)"---> MCP2515
    MCP2515 --> CAN_BUS
    CAN_BUS --> VEHICLE["Vehicle/External CAN Network"]
    
    subgraph "Serial_Connection"
        RP2040 <--"115200 baud"--> USER["User/PC Interface"]
    end
```

**Key Components:**
- **RP2040 Microcontroller**: Serves as the central processing unit
- **MCP2515 CAN Controller**: Handles CAN protocol encoding/decoding, connected via SPI
- **Serial Interface**: Provides user interaction at 115200 baud rate

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:1-27]()

## CAN Controller Test Tool

The CAN Controller Test tool provides a comprehensive framework for verifying and debugging CAN communications using the RP2040 platform.

### Operational Modes

The testing tool implements several operational modes to facilitate different testing scenarios:

```mermaid
stateDiagram-v2
    [*] --> MODE_NONE
    
    MODE_NONE --> MODE_READ_ALL: "Option 1"
    MODE_NONE --> MODE_WRITE: "Option 2"
    MODE_NONE --> MODE_SPEEDTEST: "Option 3"
    MODE_NONE --> MODE_READ_FILTERED: "Option 4"
    
    MODE_READ_ALL --> MODE_READ_ALL: "Toggle ASCII with 'a'"
    MODE_READ_FILTERED --> MODE_READ_FILTERED: "Toggle ASCII with 'a'"
    
    MODE_WRITE --> MESSAGE_CONFIG: "Set ID, DLC, Data"
    MESSAGE_CONFIG --> FREQUENCY_CONFIG: "Set messages/second"
    FREQUENCY_CONFIG --> TRANSMISSION: "Send repeatedly"
    
    state MODE_READ_ALL {
        [*] --> LISTEN
        LISTEN --> PROCESS: "Message received"
        PROCESS --> DISPLAY: "Format data"
        DISPLAY --> LISTEN
    }
    
    state MODE_READ_FILTERED {
        [*] --> SET_MASK: "Set filter mask"
        SET_MASK --> SET_FILTER: "Set filter value"
        SET_FILTER --> LISTEN_FILTERED: "Listen for matching IDs"
    }
```

The tool offers four primary operational modes:

1. **MODE_READ_ALL**: Monitors and displays all CAN traffic
2. **MODE_WRITE**: Sends custom CAN messages at user-defined intervals
3. **MODE_SPEEDTEST**: Measures CAN bus throughput in messages per second
4. **MODE_READ_FILTERED**: Monitors only specific CAN IDs using filtering

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:9-15](), [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:29-71]()

### Data Flow Architecture

```mermaid
graph TD
    subgraph "User_Interface"
        SerialInput["Serial Input"]
        SerialOutput["Serial Output"]
    end
    
    subgraph "RP2040_Controller"
        ModeSelect["modeSelect()"]
        CanRead["canRead()"]
        CanWrite["canWrite()"]
        CanSpeedTest["canSpeedtest()"]
        SetupFilters["setupCanFilters()"]
    end
    
    subgraph "MCP2515_Interface"
        SendMessage["mcp2515.sendMessage()"]
        ReadMessage["mcp2515.readMessage()"]
        SetFilters["mcp2515.setFilter()"]
        SetMask["mcp2515.setFilterMask()"]
    end
    
    SerialInput --> ModeSelect
    ModeSelect --> CanRead
    ModeSelect --> CanWrite
    ModeSelect --> CanSpeedTest
    ModeSelect --> SetupFilters
    
    CanRead --> ReadMessage
    ReadMessage --> SerialOutput
    
    CanWrite --> SendMessage
    SendMessage --> SerialOutput
    
    SetupFilters --> SetMask
    SetupFilters --> SetFilters
    
    CanSpeedTest --> ReadMessage
    CanSpeedTest --> SerialOutput
```

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:74-108]()

## Implementation Details

### Initialization and Configuration

The RP2040 CAN Controller is initialized with specific settings for optimal performance:

```
- Serial communication: 115200 baud
- CAN bitrate: 500 Kbps (configurable)
- MCP2515 crystal: 16 MHz
- CS pin: 9 (configurable, typically 10 for most implementations)
```

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:20-27]()

### Reading CAN Messages

The RP2040 CAN Controller supports two display modes for received CAN data:

| Mode | Description | How to Toggle |
|------|-------------|--------------|
| HEX Mode | Displays data bytes in hexadecimal format | Default mode |
| ASCII Mode | Converts printable bytes to ASCII characters | Press 'a' key |

The reading functionality is implemented in the `canRead()` function, which:
1. Checks for available messages using `mcp2515.readMessage()`
2. Extracts and displays CAN ID and DLC (Data Length Code)
3. Iterates through data bytes, formatting them according to the current display mode

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:110-138]()

### Message Filtering

The controller supports hardware-based filtering through mask and filter configuration:

1. **Mask**: Determines which bits in the CAN ID are relevant for filtering
2. **Filter**: Specifies the actual ID value to match against

The filter setup process:
1. User enters hexadecimal mask value (e.g., 0x7FF for standard IDs)
2. User enters hexadecimal filter value (e.g., 0x201 for a specific ID)
3. The controller configures all filter registers (RXF0-RXF5) and mask registers (MASK0-MASK1)

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:140-183]()

### Writing CAN Messages

The message writing process involves:

1. **Message Configuration**:
   - User defines CAN ID (hexadecimal)
   - User sets DLC (decimal, 0-8)
   - User enters data bytes (hexadecimal)

2. **Transmission Rate**:
   - User specifies message frequency (messages per second)
   - System calculates appropriate delay between transmissions

3. **Continuous Transmission**:
   - Messages are sent repeatedly at the configured rate

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:186-262]()

### Speed Testing

The speed test functionality:
1. Counts the number of received CAN messages
2. Reports throughput statistics every second
3. Provides real-time performance metrics in messages per second

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:265-279]()

## CAN Message Structure

The controller uses the standard `can_frame` structure to encapsulate CAN messages:

```mermaid
graph TD
    subgraph "CAN_Message_Structure"
        ID["can_id: Message Identifier"]
        DLC["can_dlc: Data Length Code (0-8)"]
        DATA["data[8]: Message Data Bytes"]
    end
    
    subgraph "Message_Types"
        STANDARD["Standard Frame (11-bit ID)"]
        EXTENDED["Extended Frame (29-bit ID)"]
    end
    
    ID --> STANDARD
    ID --> EXTENDED
    
    subgraph "Data_Representation"
        HEX["Hexadecimal Display"]
        ASCII["ASCII Character Display"]
    end
```

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:6]()

## Usage Guide

### Basic Operation Sequence

1. **Connection Setup**:
   - Connect RP2040 board to MCP2515 via SPI (CS on pin 9)
   - Connect MCP2515 to CAN bus (via transceiver if required)
   - Connect RP2040 to computer via Serial (USB)

2. **Tool Startup**:
   - Open serial terminal at 115200 baud
   - Select operational mode (1-4)

3. **Mode-Specific Operations**:
   - For Read modes: Monitor incoming messages, toggle ASCII with 'a'
   - For Write mode: Configure message parameters and transmission rate
   - For Filter mode: Set up mask and filter values
   - For Speed test: Observe message throughput statistics

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:20-71]()

## Integration in CAN Commander Ecosystem

The RP2040 CAN Controller testing tool is positioned as a specialized component within the broader CAN Commander framework:

```mermaid
graph TB
    subgraph "CAN_Commander_Ecosystem"
        CC["CAN Commander<br>Main Implementation"]
        RP["RP2040 CAN Controller<br>Specialized Testing"]
        ANAL["ESP32 Analysis Tools"]
        MOBILE["Mobile Interface"]
    end
    
    CC --> VEHICLE1["Vehicle CAN Systems"]
    RP --> VEHICLE2["Vehicle CAN Systems"]
    ANAL --> VEHICLE3["Vehicle CAN Systems"]
    
    subgraph "RP2040_Focus"
        TEST["CAN_Controller_Test.ino"]
        MCP["MCP2515 Interface"]
        MODES["Multiple Test Modes"]
    end
    
    RP --> TEST
    TEST --> MCP
    TEST --> MODES
```

While the main CAN Commander offers a full suite of interaction capabilities, the RP2040-specific component provides:

1. A lightweight testing platform using the RP2040 microcontroller
2. Focused functionality for basic CAN operations (read, write, filter, speed test)
3. A simplified interface for quick verification and debugging of CAN communications

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:1]()

## Limitations and Considerations

- The tool operates in a single mode at a time; switching modes requires restarting
- The write mode operates in an infinite loop with no built-in exit condition
- Default CAN bitrate is set to 500 Kbps for high-speed CAN networks; 125 Kbps is noted as an alternative for medium-speed networks
- Filtering configuration requires setting all filter registers, even when only one filter is needed

Sources: [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:26](), [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:257-261](), [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:173-182]()

---

# Page: ESP32 Environment

# ESP32 Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



## Purpose and Scope

This document describes the ESP32-based tools in the CAN Commander repository that are specifically designed for in-depth analysis and reverse engineering of CAN bus data. The ESP32 Environment complements the main [Arduino Environment](#2) by providing specialized utilities for detailed signal analysis rather than general CAN bus interaction.

The tools in this environment focus on:
- Bit-level analysis of CAN signals
- Automated detection of changing values
- Reverse engineering of unknown CAN messages
- Mapping and discovery of CAN IDs

Sources: [CANCommander/BitTracker.ino:1-5](), [CANCommander/DataReverseTool.ino:1-5](), [CANCommander/FetchAllUniqueCANID.ino:1-5]()

## Common Architecture

The ESP32 tools share a common architectural foundation:

```mermaid
flowchart TB
    subgraph "ESP32_Environment"
        ESP32["ESP32 Microcontroller"]
        CANLibrary["esp32_can Library"]
        SerialInterface["Serial Interface<br>115200 baud"]
        CANTransceiver["CAN Transceiver<br>GPIO 4(RX) & 5(TX)"]
    end
    
    ESP32 -- "initialize()" --> CANLibrary
    ESP32 -- "Serial.begin(115200)" --> SerialInterface
    CANLibrary -- "CAN0.setCANPins(4,5)" --> CANTransceiver
    CANTransceiver -- "CAN0.read(can_message)" --> CANBus["CAN Bus<br>500Kbps"]
    SerialInterface --> User["User/Analyst"]
```

ESP32 CAN Communication Setup Diagram

Sources: [CANCommander/BitTracker.ino:14-21](), [CANCommander/DataReverseTool.ino:99-111](), [CANCommander/FetchAllUniqueCANID.ino:11-18]()

### Common Technical Specifications

| Component | Configuration |
|-----------|---------------|
| Microcontroller | ESP32 |
| CAN Library | esp32_can |
| RX Pin | GPIO 4 |
| TX Pin | GPIO 5 |
| CAN Baud Rate | 500Kbps |
| Serial Baud Rate | 115200 |

Sources: [CANCommander/BitTracker.ino:18-20](), [CANCommander/DataReverseTool.ino:109-110](), [CANCommander/FetchAllUniqueCANID.ino:15-16]()

## ESP32 Tools Overview

The ESP32 Environment consists of three main tools, each designed for a specific analysis purpose:

```mermaid
graph LR
    subgraph "ESP32_Environment"
        BitTracker["BitTracker.ino<br>Bit-level analysis"]
        DataReverseTool["DataReverseTool.ino<br>Value change detection"]
        FetchAllUniqueCANID["FetchAllUniqueCANID.ino<br>CAN ID discovery"]
    end
    
    BitTracker --> CAN_ID_FILTER["CAN_ID_FILTER<br>0x273"]
    BitTracker --> PrintFrameBits["printFrameBits()"]
    
    DataReverseTool --> CalibrationPhase["calibrationPhase<br>10000ms"]
    DataReverseTool --> MonitoringPhase["monitoringPhase<br>20000ms"] 
    DataReverseTool --> ReadMode["readMode"]
    
    FetchAllUniqueCANID --> UniqueCANIds["std::set<uint32_t><br>uniqueCANIds"]
```

ESP32 Tools Structure Diagram

Sources: [CANCommander/BitTracker.ino:1-66](), [CANCommander/DataReverseTool.ino:1-255](), [CANCommander/FetchAllUniqueCANID.ino:1-50]()

## BitTracker

BitTracker is a specialized tool that focuses on monitoring a specific CAN ID and displaying its data in binary format, highlighting bit-level changes.

### Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant BitTracker as "BitTracker.ino"
    participant CANBus as "CAN Bus"
    
    Note over BitTracker: Define CAN_ID_FILTER (0x273)
    BitTracker->>CANBus: CAN0.watchFor(CAN_ID_FILTER)
    loop Every loop() cycle
        BitTracker->>CANBus: CAN0.read(can_message)
        CANBus->>BitTracker: can_message
        alt can_message.id == CAN_ID_FILTER
            alt isFirstFrame || !framesEqual(lastFrame, can_message)
                BitTracker->>BitTracker: lastReceivedFrame = can_message
                BitTracker->>BitTracker: printFrameBits(lastReceivedFrame)
                BitTracker->>User: Display binary representation
            end
        end
    end
```

BitTracker Operation Flow Diagram

Sources: [CANCommander/BitTracker.ino:23-37](), [CANCommander/BitTracker.ino:47-65]()

### Key Components

- **CAN_ID_FILTER**: Defines the specific CAN ID to monitor (default: 0x273)
- **framesEqual()**: Compares two CAN frames to detect changes
- **printFrameBits()**: Outputs binary representation of each byte
- **printByteInBinary()**: Converts a byte to its binary string representation

The tool only displays new frames when:
1. It's the first frame received, or
2. The new frame differs from the previous one

### Sample Output

When a new frame is detected:

```
New frame received:
Byte 0: 10110101
Byte 1: 00001111
Byte 2: 11110000
End of frame.
```

Sources: [CANCommander/BitTracker.ino:39-65]()

## DataReverseTool

DataReverseTool is the most complex tool in the ESP32 Environment, designed for reverse engineering CAN data through a methodical process of calibration, monitoring, and targeted reading.

### Operation Phases

```mermaid
stateDiagram-v2
    [*] --> Calibration
    Calibration --> Monitoring: After 10 seconds
    Monitoring --> [*]: After 20 seconds
    
    Calibration: Calibration Phase
    Calibration: - Blue LED ON
    Calibration: - Capture baseline values
    Calibration: - Identify stable signals
    
    Monitoring: Monitoring Phase
    Monitoring: - Green LED ON
    Monitoring: - Detect changes from baseline
    Monitoring: - Report meaningful changes
    
    ReadMode: Read Mode
    ReadMode: - User-specified CAN ID
    ReadMode: - User-specified bytes to read
    
    [*] --> ReadMode: User types 'r'
    Calibration --> Calibration: User types 'c'
    Monitoring --> Calibration: User types 'c'
    Monitoring --> Monitoring: User types 'm'
    ReadMode --> Calibration: User types 'c'
```

DataReverseTool Operation Phases Diagram

Sources: [CANCommander/DataReverseTool.ino:9-11](), [CANCommander/DataReverseTool.ino:35-116]()

### Internal Data Structure

```mermaid
classDiagram
    class CANData {
        uint32_t id
        uint8_t data[8]
        bool disqualifiedBytes[8]
        bool disqualified
    }
    
    class DataReverseTool {
        CANData canDataArray[80]
        int canDataCount
        bool calibrationComplete
        bool monitoringComplete
        bool readMode
        handleCalibration()
        handleMonitoring()
        handleReadMode()
    }
    
    DataReverseTool --> CANData: contains array of
```

DataReverseTool Data Structure Diagram

Sources: [CANCommander/DataReverseTool.ino:17-25]()

### Key Components and Functions

- **CANData Structure**: Stores CAN ID, data bytes, and tracking flags
- **Calibration Phase (10 seconds)**:
  - Builds baseline data
  - Identifies which bytes are stable vs. changing
  - Uses blue LED indicator
- **Monitoring Phase (20 seconds)**:
  - Detects and reports changes from baseline
  - Updates only when values change
  - Uses green LED indicator
- **Read Mode**:
  - User selects specific CAN ID to monitor
  - User selects specific bytes to display
  - Continuous display of filtered data

### User Controls

- Type '**c**' to restart calibration
- Type '**m**' to restart monitoring (after calibration)
- Type '**r**' to enter read mode

Sources: [CANCommander/DataReverseTool.ino:35-116](), [CANCommander/DataReverseTool.ino:172-236]()

## FetchAllUniqueCANID

This tool provides a straightforward way to discover all CAN IDs present on a network, serving as an initial reconnaissance tool.

### Operation Flow

```mermaid
flowchart TD
    Start["setup()"] --> InitCAN["Initialize CAN Bus"]
    InitCAN --> WatchAll["CAN0.watchFor()"]
    WatchAll --> ReadLoop["loop()"]
    
    ReadLoop --> ReadMessage["CAN0.read(can_message)"]
    ReadMessage --> Insert["uniqueCANIds.insert(can_message.id)"]
    Insert -- "New ID found" --> SetFlag["newIdsFound = true"]
    
    ReadLoop --> CheckPrint{"!printed || newIdsFound"}
    CheckPrint -- "Yes" --> CheckTime{"5 seconds passed?"}
    CheckTime -- "Yes" --> PrintIDs["Print all unique IDs"]
    PrintIDs --> ResetFlags["Reset flags"]
    
    CheckPrint -- "No" --> ReadLoop
    CheckTime -- "No" --> ReadLoop
    ResetFlags --> ReadLoop
```

FetchAllUniqueCANID Operation Flow Diagram

Sources: [CANCommander/FetchAllUniqueCANID.ino:11-49]()

### Key Components

- **std::set<uint32_t> uniqueCANIds**: Automatically stores unique CAN IDs
- **5-second timer**: Periodic display of all discovered IDs
- **newIdsFound flag**: Triggers an update when new IDs are discovered

### Sample Output

```
Unique CAN IDs:
0x123
0x145
0x173
0x200
0x273
0x420
0x7DF
```

Sources: [CANCommander/FetchAllUniqueCANID.ino:33-47]()

## Integration with Other CAN Commander Components

The ESP32 Environment tools complement other components in the CAN Commander ecosystem:

```mermaid
graph TD
    subgraph "CAN_Commander_Repository"
        ArduinoEnv["Arduino Environment<br>General CAN Bus Interaction"]
        ESP32Env["ESP32 Environment<br>Analysis Tools"]
        MobileEnv["Android Environment<br>Mobile Interface"]
    end
    
    subgraph "ESP32_Tools"
        BitTracker["BitTracker.ino<br>Bit-level analysis"]
        DataReverseTool["DataReverseTool.ino<br>Reverse engineering"]
        FetchAllUniqueCANID["FetchAllUniqueCANID.ino<br>ID discovery"]
    end
    
    ESP32Env --> ESP32_Tools
    
    ESP32_Tools <--> Vehicle["Vehicle CAN Bus"]
    ArduinoEnv <--> Vehicle
    ArduinoEnv <-- "BLE" --> MobileEnv
    
    ArduinoEnv -- "Complementary to" --> ESP32Env
```

CAN Commander Integration Diagram

Sources: [CANCommander/BitTracker.ino:1-66](), [CANCommander/DataReverseTool.ino:1-255](), [CANCommander/FetchAllUniqueCANID.ino:1-50]()

## Hardware Requirements

To use the ESP32 Environment tools, you'll need:

1. ESP32 microcontroller board
2. CAN transceiver module (connected to GPIO pins 4 & 5)
3. Connection to a CAN bus (typically through OBD-II port for vehicles)
4. Optional LEDs for DataReverseTool visual indicators (GPIO 26 & 27)

For detailed hardware setup instructions, see the [Hardware Setup Guide](#6).

Sources: [CANCommander/BitTracker.ino:18-19](), [CANCommander/DataReverseTool.ino:6-7](), [CANCommander/DataReverseTool.ino:109]()

## Conclusion

The ESP32 Environment provides specialized tools for in-depth analysis of CAN bus systems. While the [Arduino Environment](#2) offers general-purpose interaction with CAN networks, the ESP32 tools excel at detailed signal analysis and reverse engineering tasks. These tools are particularly valuable when working with unfamiliar CAN systems or when developing new functionality that requires bit-level understanding of CAN messages.

---

# Page: BitTracker

# BitTracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



## Purpose and Overview

BitTracker is an ESP32-based utility designed for bit-level analysis of CAN (Controller Area Network) bus messages. It focuses on monitoring a specific CAN ID and displaying the binary representation of each data byte, making it easier to identify how individual bits change in response to vehicle actions. This tool is particularly useful when reverse engineering CAN signals where understanding bit-level changes is important.

For more general CAN data reverse engineering, see [DataReverseTool](#3.2), and for discovering all unique CAN IDs on a bus, see [FetchAllUniqueCANID](#3.3).

Sources: [CANCommander/BitTracker.ino:1-6]()

## Features

- **CAN ID Filtering**: Focuses on a single CAN ID to reduce noise and streamline analysis
- **Change Detection**: Only displays messages that differ from the previously received message
- **Binary Visualization**: Shows each byte of CAN data in its binary form (1s and 0s)
- **Simplified Output**: Clear, human-readable output format optimized for bit-level analysis
- **ESP32 Compatible**: Runs on ESP32 microcontrollers with built-in CAN controllers

Sources: [CANCommander/BitTracker.ino:6-11](), [CANCommander/BitTracker.ino:27-36]()

## System Architecture

BitTracker follows a straightforward architecture centered around monitoring and analyzing specific CAN messages.

```mermaid
graph TD
    subgraph "ESP32 Microcontroller"
        A["setup()"] --> B["Initialize Serial"]
        B --> C["Initialize CAN Bus"]
        C --> D["Set Filter for CAN_ID_FILTER"]
        
        E["loop()"] --> F["Read CAN message"]
        F --> G["Check if ID matches filter"]
        G -->|"Yes"| H["Check if different from last frame"]
        H -->|"Yes"| I["printFrameBits()"]
        I --> J["printByteInBinary()"]
    end
    
    V["Vehicle CAN Bus"] --> F
    I --> S["Serial Output"]
```

Sources: [CANCommander/BitTracker.ino:14-21](), [CANCommander/BitTracker.ino:23-37]()

## Data Flow

The following diagram illustrates how data flows through the BitTracker system:

```mermaid
sequenceDiagram
    participant Vehicle as "Vehicle CAN Bus"
    participant ESP32 as "ESP32 (BitTracker)"
    participant Serial as "Serial Monitor"
    
    Note over ESP32: Initialize with CAN_ID_FILTER (0x273)
    
    loop Every loop iteration
        Vehicle->>ESP32: CAN message
        ESP32->>ESP32: Check if message ID = CAN_ID_FILTER
        alt ID matches filter
            ESP32->>ESP32: Check if different from last message
            alt Message is different
                ESP32->>ESP32: Update lastReceivedFrame
                ESP32->>Serial: Print binary representation
            end
        end
    end
```

Sources: [CANCommander/BitTracker.ino:23-37](), [CANCommander/BitTracker.ino:39-45]()

## Implementation Details

### Key Components

- **CAN Message Filtering**: BitTracker is configured to watch only for a specific CAN ID (default 0x273).
- **Frame Comparison**: The `framesEqual()` function compares CAN frames to detect changes.
- **Binary Output**: The `printByteInBinary()` function converts byte values to their binary representation.

### Core Functions

| Function | Purpose |
|----------|---------|
| `setup()` | Initializes serial communication and CAN bus with proper settings |
| `loop()` | Main program loop that reads CAN messages and processes them |
| `framesEqual()` | Compares two CAN frames to determine if they are identical |
| `printFrameBits()` | Formats and outputs the binary representation of a CAN frame |
| `printByteInBinary()` | Converts a byte to its binary string representation (8 bits) |

Sources: [CANCommander/BitTracker.ino:39-65]()

## Code Structure

```mermaid
classDiagram
    class BitTracker {
        +unsigned long lastPrintTime
        +const unsigned long printInterval
        +CAN_FRAME lastReceivedFrame
        +bool isFirstFrame
        +setup()
        +loop()
        +framesEqual()
        +printFrameBits()
        +printByteInBinary()
    }
    
    class CAN_FRAME {
        +uint32_t id
        +uint8_t length
        +union data
    }
    
    BitTracker --> CAN_FRAME : uses
```

Sources: [CANCommander/BitTracker.ino:1-65]()

## Configuration

The BitTracker tool can be configured by modifying a few key parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `CAN_ID_FILTER` | 0x273 | The CAN ID to monitor |
| `printInterval` | 0 | Minimum time between prints (0 = no delay) |
| CAN baud rate | 500000 | Speed of the CAN bus (typically 500Kbps for most vehicles) |
| CAN pins | GPIO 4 (RX), GPIO 5 (TX) | ESP32 pins connected to the CAN transceiver |

Sources: [CANCommander/BitTracker.ino:6-9](), [CANCommander/BitTracker.ino:18-20]()

## Usage Guide

### Hardware Setup

To use BitTracker, you'll need:
1. An ESP32 microcontroller
2. A CAN transceiver (such as SN65HVD230)
3. Physical connection to a vehicle's CAN bus or CAN test bench

Connect the CAN transceiver to GPIO pins 4 (RX) and 5 (TX) on the ESP32.

### Running BitTracker

1. Upload the BitTracker sketch to your ESP32
2. Connect to the target CAN bus
3. Open the Serial Monitor at 115200 baud
4. Observe the binary output of the filtered CAN messages

### Example Output

When BitTracker detects a change in the CAN message with the specified ID, it outputs something like:

```
New frame received:
Byte 0: 10110110
Byte 1: 00001111
Byte 2: 11110000
Byte 3: 01010101
Byte 4: 11001100
Byte 5: 00000001
Byte 6: 00010000
Byte 7: 10000000
End of frame.
```

This binary representation makes it easy to observe bit flips when interacting with vehicle controls.

Sources: [CANCommander/BitTracker.ino:47-65]()

## Customization

To monitor a different CAN ID, modify the `CAN_ID_FILTER` value in line 6 of the source code. For example, to monitor CAN ID 0x7A1 instead of 0x273:

```cpp
#define CAN_ID_FILTER 0x7A1
```

If you're experiencing too many updates, you can add a minimum time between prints by changing the `printInterval` value from 0 to a value in milliseconds.

Sources: [CANCommander/BitTracker.ino:6-9]()

## Integration with Other ESP32 CAN Tools

BitTracker complements the other ESP32-based CAN analysis tools in the CAN Commander toolkit:

- **BitTracker (this tool)**: For bit-level analysis of a specific CAN ID
- **DataReverseTool**: For identifying which CAN IDs/bytes change when performing specific vehicle actions
- **FetchAllUniqueCANID**: For discovering all active CAN IDs on the bus

These tools can be used together in a typical reverse engineering workflow:

1. Use **FetchAllUniqueCANID** to identify all CAN IDs on the bus
2. Use **DataReverseTool** to find which IDs/bytes change when performing specific actions
3. Use **BitTracker** to analyze the bit-level changes in those specific IDs/bytes

Sources: [CANCommander/BitTracker.ino:1-65](), [CANCommander/DataReverseTool.ino:1-10](), [CANCommander/FetchAllUniqueCANID.ino:1-10]()

---

# Page: DataReverseTool

# DataReverseTool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



## Purpose

The DataReverseTool is an ESP32-based utility designed for reverse engineering Controller Area Network (CAN) data. It helps identify which bytes in CAN messages change in response to specific vehicle actions, making it easier to isolate and understand the meaning of specific data fields within CAN messages.

Unlike the [BitTracker](#3.1) which focuses on bit-level analysis of known CAN IDs, or the [FetchAllUniqueCANID](#3.3) which discovers all CAN IDs on a bus, the DataReverseTool specializes in identifying which bytes within multiple CAN messages remain static and which change during vehicle operation.

Sources: [CANCommander/DataReverseTool.ino:1-5]()

## System Architecture

The DataReverseTool is built on the ESP32 platform and interfaces directly with a CAN bus. It uses the esp32_can library for communication and provides visual feedback through LED indicators as well as serial output.

```mermaid
graph TD
    subgraph "Hardware"
        ESP32["ESP32 Microcontroller"]
        CANBUS["CAN Bus"]
        BLUE_LED["Blue LED (Calibration)"]
        GREEN_LED["Green LED (Monitoring)"]
    end

    subgraph "DataReverseTool Software"
        CANInit["CAN Bus Initialization"]
        PhaseManager["Phase Manager"]
        CANDataArray["CANData Array Storage"]
        SerialInterface["Serial Command Interface"]
    end

    ESP32 <--> CANBUS
    ESP32 --> BLUE_LED
    ESP32 --> GREEN_LED
    ESP32 <--> SerialInterface

    CANInit --> PhaseManager
    PhaseManager --> CANDataArray
    SerialInterface --> PhaseManager

    class ESP32,CANBUS,PhaseManager,CANDataArray emphasized
```

The tool maintains an array of `CANData` structures, each representing a unique CAN ID and its associated data bytes. During operation, the tool tracks which bytes remain constant and which change, allowing it to identify potentially meaningful data fields.

Sources: [CANCommander/DataReverseTool.ino:4-29](), [CANCommander/DataReverseTool.ino:106-112]()

## Data Structures

The core data structure used by the DataReverseTool is the `CANData` struct, which stores information about each unique CAN ID encountered on the bus.

```mermaid
classDiagram
    class CANData {
        uint32_t id
        uint8_t data[8]
        bool disqualifiedBytes[8]
        bool disqualified
    }

    class DataReverseTool {
        CANData canDataArray[80]
        int canDataCount
        bool calibrationComplete
        bool monitoringComplete
        bool readMode
        void resetCalibration()
        void resetMonitoring()
        void startReadMode()
    }

    DataReverseTool --> "0..*" CANData : contains
```

Key components:
- `id`: The CAN message identifier
- `data`: Array storing the byte values of the message
- `disqualifiedBytes`: Tracks which bytes have been observed to change during calibration
- `disqualified`: Indicates if all bytes in the message have been disqualified

Sources: [CANCommander/DataReverseTool.ino:17-29]()

## Operational Phases

The DataReverseTool operates in three distinct phases:

```mermaid
stateDiagram-v2
    [*] --> Calibration
    Calibration --> Monitoring: Calibration time elapsed
    Calibration --> Calibration: Reset (c)
    Monitoring --> Monitoring: Reset (m)
    Monitoring --> [*]: Monitoring time elapsed
    
    Calibration --> ReadMode: User input (r)
    Monitoring --> ReadMode: User input (r)
    [*] --> ReadMode: User input (r)
    
    state Calibration {
        [*] --> CollectIDs
        CollectIDs --> TrackStableBytes
        TrackStableBytes --> IdentifyStaticData
    }
    
    state Monitoring {
        [*] --> WatchForChanges
        WatchForChanges --> ReportChanges
    }
    
    state ReadMode {
        [*] --> ConfigureFilter
        ConfigureFilter --> DisplayFilteredData
    }
```

### 1. Calibration Phase

During the calibration phase (default: 10 seconds), the tool:
1. Captures all CAN IDs on the bus
2. Tracks which bytes remain constant across multiple instances of the same ID
3. "Disqualifies" bytes that change, marking them as dynamic data
4. Uses the blue LED as an indicator that calibration is in progress

The calibration phase establishes a baseline of static data that will be monitored for changes in the subsequent monitoring phase.

Sources: [CANCommander/DataReverseTool.ino:9-10](), [CANCommander/DataReverseTool.ino:35-43](), [CANCommander/DataReverseTool.ino:130-193]()

### 2. Monitoring Phase

During the monitoring phase (default: 20 seconds), the tool:
1. Continues to observe CAN messages on the bus
2. Compares received data with the calibrated baseline
3. Reports any changes in previously-static bytes via serial output
4. Uses the green LED as an indicator that monitoring is in progress

This phase is critical for identifying which bytes change in response to specific vehicle actions, helping to reverse engineer the meaning of different data fields.

Sources: [CANCommander/DataReverseTool.ino:45-52](), [CANCommander/DataReverseTool.ino:204-236]()

### 3. Read Mode

The read mode allows the user to:
1. Specify a particular CAN ID to monitor
2. Select specific bytes to observe or monitor all bytes
3. View a continuous stream of filtered CAN data

This mode is particularly useful once you've identified CAN IDs and bytes of interest through the calibration and monitoring phases.

Sources: [CANCommander/DataReverseTool.ino:54-97](), [CANCommander/DataReverseTool.ino:238-254]()

## Workflow

The typical workflow for using the DataReverseTool involves:

```mermaid
graph TD
    Start["Start DataReverseTool"]
    Calibrate["Calibration Phase:
                Identify static bytes"]
    Vehicle1["Keep vehicle in static state
              (e.g., idling)"]
    Monitor["Monitoring Phase:
             Detect changes in static bytes"]
    Vehicle2["Perform specific action
              (e.g., press brake pedal)"]
    Analyze["Analyze reported changes"]
    Read["Read Mode:
          Focus on specific CAN ID"]
    
    Start --> Calibrate
    Calibrate --> Vehicle1
    Vehicle1 --> Monitor
    Monitor --> Vehicle2
    Vehicle2 --> Analyze
    Analyze --> Read
    
    Reset1["Reset Calibration (c)"]
    Reset2["Reset Monitoring (m)"]
    
    Analyze --> Reset1
    Analyze --> Reset2
    Reset1 --> Calibrate
    Reset2 --> Monitor
```

This iterative process allows users to gradually build an understanding of the vehicle's CAN messages by systematically testing different vehicle operations and observing which data bytes respond to each action.

Sources: [CANCommander/DataReverseTool.ino:113-116](), [CANCommander/DataReverseTool.ino:119-128]()

## Usage Guide

### Setup Requirements

1. ESP32 development board
2. CAN transceiver (connected to GPIO pins 4 and 5)
3. Connection to the vehicle's CAN bus
4. Serial connection to a computer (115200 baud)

Sources: [CANCommander/DataReverseTool.ino:109-111]()

### Commands

The tool accepts the following serial commands:

| Command | Description |
|---------|-------------|
| `c` | Start/restart the calibration phase |
| `m` | Start/restart the monitoring phase (only available after calibration) |
| `r` | Enter read mode (available at any time) |

In read mode, you'll be prompted to:
1. Enter the CAN ID to filter (in hexadecimal)
2. Specify which bytes to read (either "all" or specific byte positions 0-7)

Sources: [CANCommander/DataReverseTool.ino:113-116](), [CANCommander/DataReverseTool.ino:119-128]()

### Example Output

During calibration, the tool shows which CAN IDs have static bytes (non-disqualified):
```
--------- Calibration Complete ----------
7E8 11 22 33 XX XX 00 00 00
164 00 XX XX 45 XX 00 00 00
--------- Monitoring Phase Start ----------
```
Where `XX` indicates bytes that changed during calibration.

During monitoring, it reports changes to previously static bytes:
```
Change detected for ID: 7E8 Byte: 0 Old Value: 11 New Value: 12
Change detected for ID: 164 Byte: 3 Old Value: 45 New Value: 46
```

In read mode, it displays filtered data:
```
ID: 7E8 Data: 12 22 33 
```

Sources: [CANCommander/DataReverseTool.ino:177-193](), [CANCommander/DataReverseTool.ino:221-228](), [CANCommander/DataReverseTool.ino:242-252]()

## Implementation Details

### Disqualification Logic

The core of the DataReverseTool's functionality is its "disqualification" logic, which identifies and tracks bytes that change:

1. Each byte starts as "qualified" (assumed static)
2. If a byte changes from its initial non-zero value, it becomes "disqualified"
3. If all bytes in a CAN ID become disqualified, the entire CAN ID is marked as disqualified
4. Disqualified bytes are ignored during the monitoring phase

This approach helps filter out counter fields, timestamps, and other dynamic data that isn't directly related to vehicle state changes being tested.

Sources: [CANCommander/DataReverseTool.ino:148-169]()

### CAN Message Processing

The tool processes CAN messages differently depending on the current phase:

1. During calibration:
   - Captures all unique CAN IDs
   - Tracks which bytes remain static for each ID
   - Disqualifies bytes that change

2. During monitoring:
   - Only focuses on previously qualified bytes
   - Reports when a previously static byte changes
   - Updates the stored values

3. In read mode:
   - Filters for a specific CAN ID
   - Displays only the requested bytes

Sources: [CANCommander/DataReverseTool.ino:130-169](), [CANCommander/DataReverseTool.ino:204-236](), [CANCommander/DataReverseTool.ino:238-254]()

## Practical Application

The most effective use of the DataReverseTool involves:

1. **Starting with a static vehicle** (engine running but no other operations) during calibration
2. **Performing one specific action** during the monitoring phase (e.g., pressing the brake pedal)
3. **Noting which bytes change** in response to that action
4. **Using read mode** to continuously monitor those specific CAN IDs and bytes
5. **Repeating the process** with different vehicle operations to build a comprehensive understanding of the CAN messages

This methodical approach allows for systematically decoding the meaning of various CAN messages in the vehicle network.

Sources: [CANCommander/DataReverseTool.ino:1-255]()

---

# Page: FetchAllUniqueCANID

# FetchAllUniqueCANID

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



## Purpose

The FetchAllUniqueCANID tool is an ESP32-based CAN bus analyzer designed to discover and catalog all unique CAN IDs present on a vehicle's CAN bus. It serves as a reconnaissance tool that helps identify which CAN IDs are active on the network, providing a foundation for more targeted analysis with other tools like [BitTracker](#3.1) or [DataReverseTool](#3.2).

This tool is particularly useful in the early stages of CAN bus reverse engineering when you need to identify which message IDs are present before performing deeper analysis.

Sources: [CANCommander/FetchAllUniqueCANID.ino:1-3]()

## System Architecture

```mermaid
graph TD
    subgraph "FetchAllUniqueCANID System"
        ESP32["ESP32 Microcontroller"]
        CAN_CONTROLLER["ESP32 CAN Controller"]
        SET_STORAGE["std::set<uint32_t> uniqueCANIds"]
        SERIAL["Serial Output (115200 baud)"]
    end
    
    CAN_BUS["CAN Bus (500Kbps)"]
    USER["User/Developer"]
    
    CAN_BUS -->|"CAN Messages"| CAN_CONTROLLER
    CAN_CONTROLLER -->|"Read messages"| ESP32
    ESP32 -->|"Store unique IDs"| SET_STORAGE
    ESP32 -->|"Print IDs"| SERIAL
    SERIAL -->|"Display results"| USER
```

The FetchAllUniqueCANID system utilizes an ESP32 microcontroller with its built-in CAN controller to passively monitor a CAN bus. The unique feature of this tool is its use of the C++ STL `std::set` container to efficiently track unique CAN message IDs without duplicates.

Sources: [CANCommander/FetchAllUniqueCANID.ino:4-7]()

## Implementation Details

### Core Components

| Component | Description | Implementation |
|-----------|-------------|----------------|
| CAN Interface | Connects to and reads from the CAN bus | `esp32_can` library |
| Unique ID Storage | Stores discovered CAN IDs without duplicates | `std::set<uint32_t>` |
| Update Detection | Tracks whether new IDs have been found | Boolean flags |
| Reporting | Periodically outputs all discovered IDs | Serial output with 5-second intervals |

Sources: [CANCommander/FetchAllUniqueCANID.ino:4-10]()

### Initialization Process

```mermaid
sequenceDiagram
    participant "setup()" as SETUP
    participant "Serial" as SERIAL
    participant "CAN0" as CAN
    
    SETUP->>SERIAL: begin(115200)
    SETUP->>SERIAL: println("Initializing CAN Bus...")
    SETUP->>CAN: setCANPins(GPIO_NUM_4, GPIO_NUM_5)
    Note right of CAN: RX pin = GPIO_4<br>TX pin = GPIO_5
    SETUP->>CAN: begin(500000)
    Note right of CAN: 500Kbps baud rate
    SETUP->>CAN: watchFor()
    Note right of CAN: Monitor all CAN IDs
```

During initialization, the tool configures serial communication at 115200 baud, sets up the CAN controller with GPIO pins 4 (RX) and 5 (TX), and initializes the CAN bus at 500Kbps. The `watchFor()` call without parameters configures the controller to capture all CAN messages regardless of ID.

Sources: [CANCommander/FetchAllUniqueCANID.ino:11-18]()

### Message Processing Flow

```mermaid
flowchart TD
    START["loop() starts"] --> READ{"CAN0.read(can_message)"}
    
    READ -->|"Message Available"| INSERT["Insert can_message.id into uniqueCANIds set"]
    READ -->|"No Message"| CHECK_TIME
    
    INSERT --> CHECK_INSERT{"New ID inserted?"}
    CHECK_INSERT -->|"Yes"| SET_FLAG["Set newIdsFound = true"]
    CHECK_INSERT -->|"No"| CHECK_TIME
    
    SET_FLAG --> CHECK_TIME{"Time to print?<br>(5 seconds elapsed)"}
    
    CHECK_TIME -->|"Yes"| PRINT["Print all unique IDs"]
    CHECK_TIME -->|"No"| START
    
    PRINT --> RESET["Reset flags and timer"]
    RESET --> START
```

The main processing loop continuously polls the CAN bus for messages. When a message is received, its ID is added to the `uniqueCANIds` set. Since sets only store unique values, this automatically handles deduplication. The system prints the complete list of unique IDs every 5 seconds if any new IDs have been discovered.

Sources: [CANCommander/FetchAllUniqueCANID.ino:20-49]()

## Unique ID Collection Mechanism

The core data structure in FetchAllUniqueCANID is a C++ `std::set` container that automatically ensures each CAN ID is only stored once. When a CAN message is read, the tool attempts to insert its ID into the set:

```mermaid
graph TD
    READ["Read CAN message"] --> INSERT["uniqueCANIds.insert(can_message.id)"]
    INSERT --> CHECK{"result.second<br>(was insertion successful?)"}
    CHECK -->|"True"| NEW["New unique ID found<br>Set newIdsFound = true"]
    CHECK -->|"False"| CONTINUE["Continue<br>(ID already exists in set)"]
```

The `insert()` method of `std::set` returns a pair where the second element is a boolean indicating whether the insertion took place. This is used to detect when new IDs are found.

Sources: [CANCommander/FetchAllUniqueCANID.ino:24-31]()

## Output Format

The FetchAllUniqueCANID tool outputs the unique CAN IDs in hexadecimal format to the serial console. Each ID is preceded by "0x" to indicate hexadecimal notation:

```
Unique CAN IDs:
0x123
0x1A2
0x3B4
...
```

This simple output format makes it easy to copy the IDs for use in other analysis tools or for documentation purposes.

Sources: [CANCommander/FetchAllUniqueCANID.ino:38-43]()

## Periodic Reporting Logic

```mermaid
graph TD
    CHECK{"!printed || newIdsFound"} -->|"True"| TIME{"millis() - startTime > 5000"}
    CHECK -->|"False"| CONTINUE["Continue loop"]
    
    TIME -->|"True (5s elapsed)"| PRINT["Print all unique CAN IDs"]
    TIME -->|"False"| CONTINUE
    
    PRINT --> UPDATE_FLAGS["Set printed = true<br>Set newIdsFound = false"]
    UPDATE_FLAGS --> RESET["Reset startTime"]
```

The reporting system uses two key flags:
- `printed`: Indicates if the list has been printed at least once
- `newIdsFound`: Indicates if any new IDs have been discovered since the last print

The tool prints the complete list of unique IDs in two scenarios:
1. After the first 5 seconds of operation (when `printed` is false)
2. Whenever new IDs have been discovered and 5 seconds have elapsed since the last print

Sources: [CANCommander/FetchAllUniqueCANID.ino:33-48]()

## Usage Guide

To use FetchAllUniqueCANID:

1. Connect the ESP32 to the CAN bus:
   - Connect CAN H to GPIO pin 4
   - Connect CAN L to GPIO pin 5
   - Ensure proper ground connection

2. Upload the code to the ESP32 using the Arduino IDE

3. Open the Serial Monitor at 115200 baud to view the output

4. The tool will automatically begin collecting unique CAN IDs and print them every 5 seconds when new IDs are discovered

5. Let the tool run while various vehicle systems are operating to capture the widest range of CAN IDs

Sources: [CANCommander/FetchAllUniqueCANID.ino:11-18]()

## Integration with Other Tools

FetchAllUniqueCANID works best as a preliminary tool before using more targeted analysis:

```mermaid
flowchart LR
    FetchAllUniqueCANID["FetchAllUniqueCANID<br>(Discover all CAN IDs)"]
    BitTracker["BitTracker<br>(Analyze specific ID bit patterns)"]
    DataReverseTool["DataReverseTool<br>(Reverse engineer data meanings)"]
    
    FetchAllUniqueCANID -->|"Select interesting ID"| BitTracker
    FetchAllUniqueCANID -->|"Select ID for reverse engineering"| DataReverseTool
```

Typical workflow:
1. Use FetchAllUniqueCANID to catalog all active CAN IDs on the bus
2. Identify IDs of interest based on their frequency or timing
3. Use BitTracker to analyze the bit patterns of specific IDs
4. Use DataReverseTool to correlate CAN message changes with vehicle operations

Sources: [CANCommander/FetchAllUniqueCANID.ino](), [CANCommander/BitTracker.ino:1-7](), [CANCommander/DataReverseTool.ino:1-4]()

---

# Page: Android Environment

# Android Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidEnvironment/CANCommanderApp_BLE_Edition/.gitignore](AndroidEnvironment/CANCommanderApp_BLE_Edition/.gitignore)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/app.json](AndroidEnvironment/CANCommanderApp_BLE_Edition/app.json)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json](AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json)

</details>



## Purpose and Scope

This page documents the Android Environment component of the CAN Commander repository. The Android Environment provides a mobile interface for interacting with CAN bus systems through a Bluetooth Low Energy (BLE) connection to the Arduino-based CAN Commander. This enables remote monitoring and control of CAN bus communications using an Android smartphone. For information about the Arduino components that this application interfaces with, see [Arduino Environment](#2).

## Overview

The Android Environment consists of a React Native mobile application that connects to the Arduino CAN Commander via Bluetooth Low Energy. This allows users to perform CAN bus operations remotely from their Android device without needing direct access to the serial interface of the Arduino.

```mermaid
graph TD
    subgraph "Android Environment"
        AndroidApp["CANCommanderApp_BLE_Edition"]
        BLEManager["BLE Manager"]
        UI["User Interface"]
    end
    
    subgraph "Arduino Environment"
        Arduino["Arduino CAN Commander"]
        CANControl["CAN Bus Controller"]
    end
    
    Vehicle["Vehicle CAN Bus"]
    
    AndroidApp --- UI
    AndroidApp --- BLEManager
    BLEManager --- |"Bluetooth Connection"| Arduino
    Arduino --- CANControl
    CANControl --- Vehicle
```

*Diagram: Android Environment System Architecture*

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js]()

## Application Architecture

The Android application is built using React Native and Expo, making it cross-platform compatible with potential to extend to iOS. The application uses the react-native-ble-manager library to handle Bluetooth communication with the Arduino device.

```mermaid
classDiagram
    class App {
        -useState(): isScanning
        -useState(): isConnected
        -useState(): arduinoDevice
        +startScan()
        +connectToArduino()
        +toggleLED()
        +handleDiscoverPeripheral()
        +handleStopScan()
    }
    
    class BLEManager {
        +start()
        +scan()
        +connect()
        +write()
        +read()
    }
    
    class NativeEventEmitter {
        +addListener()
    }
    
    App --> BLEManager: uses
    App --> NativeEventEmitter: subscribes to
```

*Diagram: Android Application Component Structure*

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json]()

## Key Components

### BLE Communication Module

The Bluetooth Low Energy (BLE) communication is the core functionality of the Android application. It handles device discovery, connection establishment, and data transfer between the Android device and the Arduino CAN Commander.

The application specifically looks for a device named "HC-05" (a common Bluetooth module used with Arduino) as seen in [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:42-46]().

```mermaid
sequenceDiagram
    participant User
    participant AndroidApp
    participant BLEManager
    participant Arduino
    participant CANBus
    
    User->>AndroidApp: Press "Scan for Arduino"
    AndroidApp->>BLEManager: startScan()
    BLEManager-->>AndroidApp: BLE devices discovered
    AndroidApp->>AndroidApp: Filter for "HC-05" device
    AndroidApp->>BLEManager: connectToArduino(peripheral)
    BLEManager->>Arduino: Establish BLE connection
    Arduino-->>BLEManager: Connection confirmation
    BLEManager-->>AndroidApp: Update isConnected state
    
    User->>AndroidApp: Press "Toggle LED"
    AndroidApp->>BLEManager: write(command)
    BLEManager->>Arduino: Send command
    Arduino->>CANBus: Execute CAN operation
    CANBus-->>Arduino: Response data
    Arduino-->>BLEManager: Send response
    BLEManager-->>AndroidApp: Update UI with response
```

*Diagram: BLE Communication Flow*

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:41-96]()

### User Interface

The application provides a minimal user interface with key functionality:

1. Scan for Arduino devices
2. Display connection status
3. Control interface for CAN operations (currently a simplified LED toggle)

The interface is designed to be straightforward and focused on functionality rather than aesthetics, as evident from the simple container styling in [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:107-113]().

## Technical Implementation

### Dependencies

The application relies on several key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| expo | ~49.0.15 | React Native development framework |
| react | 18.2.0 | UI library |
| react-native | 0.72.6 | Mobile application framework |
| react-native-ble-manager | ^10.1.5 | Bluetooth Low Energy management |

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json:11-16]()

### Bluetooth Permissions

The application handles Android's permission requirements for Bluetooth scanning, which requires location permissions on Android 6.0 (API level 23) and above. This is implemented in [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:16-30]().

### Event Handling

The application uses React's `useEffect` hook to set up BLE event listeners and properly clean them up when the component unmounts:

1. `BleManagerDiscoverPeripheral` - Fired when a BLE device is discovered
2. `BleManagerStopScan` - Fired when the BLE scan completes

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:13-39]()

## Current Limitations and Future Development

The current implementation is in a prototype stage with several limitations:

1. The service and characteristic UUIDs for BLE communication are marked as "tbd" (to be determined) in the code
2. Only basic functionality is implemented (scanning and a placeholder LED toggle)
3. The UI is minimal and lacks comprehensive CAN bus control features

Future development should focus on:

1. Implementing full CAN bus reading and writing capabilities
2. Creating a more comprehensive UI for displaying CAN data
3. Adding configuration options for different CAN protocols
4. Implementing secure BLE pairing and data transfer

## Development and Testing

### Development Environment Setup

To set up the development environment for the Android application:

1. Install Node.js and npm
2. Install Expo CLI: `npm install -g expo-cli`
3. Install dependencies: `npm install`
4. Run the application: `npm start` or `expo start`

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json:5-9]()

### Building for Android

The application can be built for Android using Expo's build system, with configuration specified in [AndroidEnvironment/CANCommanderApp_BLE_Edition/app.json:20-25]().

## Integration with CAN Commander

The Android application is designed to interface with the Arduino CAN Commander, extending its functionality to a mobile platform. The primary integration point is through Bluetooth Low Energy, which allows the Android device to send commands to and receive data from the Arduino device.

This integration enables users to perform CAN bus operations remotely, which is particularly useful for automotive diagnostics, testing, and development where direct physical access to the Arduino device may be limited or inconvenient.

---

# Page: BLE Interface

# BLE Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json](AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json)

</details>



## Purpose and Scope

This document details the Bluetooth Low Energy (BLE) interface used in the CAN Commander system, which enables wireless communication between an Android device and the Arduino-based CAN Commander. The BLE interface allows users to remotely monitor and control CAN bus interactions without requiring a physical connection to the vehicle's diagnostic port.

For information about the overall Android Environment, see [Android Environment](#4).

## BLE Architecture Overview

The BLE interface consists of:
1. An Android application built with React Native
2. A Bluetooth module connected to the Arduino CAN Commander
3. A communication protocol for exchanging commands and data

```mermaid
graph TD
    subgraph "Android Device"
        app["CANCommanderApp_BLE_Edition"]
        bleManager["BLE Manager Library"]
    end
    
    subgraph "CAN Commander Hardware"
        btModule["Bluetooth Module (HC-05)"]
        arduino["Arduino with CAN Commander"]
        mcp2515["MCP2515 CAN Controller"]
    end
    
    subgraph "Vehicle"
        canBus["CAN Bus"]
        ecu["Vehicle ECUs"]
    end
    
    app --> bleManager
    bleManager <-->|"BLE Protocol"| btModule
    btModule --> arduino
    arduino --> mcp2515
    mcp2515 <--> canBus
    canBus <--> ecu
```

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:5-6](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:42-46]()

## Android Application Components

The Android application is built using React Native and handles BLE device discovery, connection management, and command transmission.

```mermaid
classDiagram
    class App {
        -isScanning: boolean
        -isConnected: boolean
        -arduinoDevice: object
        +startScan()
        +handleDiscoverPeripheral()
        +handleStopScan()
        +connectToArduino()
        +toggleLED()
    }
    
    class BleManager {
        +start()
        +scan()
        +connect()
        +write()
    }
    
    class BleEventEmitter {
        +addListener("BleManagerDiscoverPeripheral")
        +addListener("BleManagerStopScan")
    }
    
    App --> BleManager: uses
    App --> BleEventEmitter: subscribes to
```

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:3-6](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:8-11](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:32-38]()

## BLE Communication Flow

The communication process between the Android app and the CAN Commander follows a specific sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant App as "Android App"
    participant BLE as "BLE Manager"
    participant Arduino as "Arduino CAN Commander"
    participant CAN as "CAN Bus"
    
    User->>App: Open application
    App->>BLE: Initialize BleManager.start()
    App->>BLE: Request location permissions
    
    User->>App: Tap "Scan for Arduino"
    App->>BLE: BleManager.scan()
    Note over BLE: Scanning for 5 seconds
    
    BLE-->>App: Device discovery event
    App->>App: Filter for "HC-05" device
    App->>BLE: BleManager.connect()
    BLE-->>App: Connection established
    App->>User: Display "Connected to Arduino"
    
    User->>App: Tap "Toggle LED"
    App->>BLE: BleManager.write()
    BLE->>Arduino: Send command
    Arduino->>CAN: Process CAN command
    
    Note over App, Arduino: Response path not fully implemented
```

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:54-61](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:63-72](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:74-96]()

## Implementation Details

### Device Discovery

The application scans for BLE devices and specifically filters for devices named "HC-05":

```
BleManager.scan([], 5, true)  // Scan all services for 5 seconds with duplicates allowed
```

When a device is discovered, the `handleDiscoverPeripheral` function checks if the device name matches "HC-05" and automatically attempts to connect if there's a match.

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:41-47](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:54-61]()

### Permission Handling

The application requests location permissions on Android (required for BLE scanning):

| Permission | Purpose | Platform |
|------------|---------|----------|
| ACCESS_FINE_LOCATION | BLE scanning | Android 6.0+ |

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:16-30]()

### BLE Services and Characteristics

The application is designed to use specific BLE services and characteristics for communication, though these are currently marked as "to be determined" in the code:

| Function | Service UUID | Characteristic UUID | Status |
|----------|-------------|---------------------|--------|
| LED Toggle | "tbd" | "tbd" | Placeholder |

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:86-87]()

## User Interface

The Android application provides a minimal user interface with:
- A scan button that starts searching for Arduino devices
- A toggle LED button (disabled until connected)
- A connection status indicator

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:98-104]()

## Current Limitations

The current implementation has several limitations:

1. **Device Filtering**: Only devices named "HC-05" are recognized, which is typically associated with Bluetooth Classic modules, not BLE modules
2. **Limited Functionality**: Currently only supports toggling an LED as a proof of concept
3. **Undefined Service/Characteristic UUIDs**: Proper BLE service and characteristic UUIDs need to be defined
4. **One-way Communication**: The current implementation only demonstrates sending commands from app to Arduino, with no response handling

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:42-43](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:86-87]()

## Future Enhancements

Planned improvements to the BLE interface include:

1. **Complete BLE Service Definition**: Defining proper service and characteristic UUIDs following BLE standards
2. **Two-way Communication**: Implementing response handling from Arduino to Android
3. **CAN Command Interface**: Extending the interface to support all CAN Commander modes
4. **Real-time Data Display**: Showing live CAN bus data on the Android device
5. **Multiple Device Support**: Adding support for various BLE module types and multiple connections

## Development Requirements

To work on the BLE interface, you'll need:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| React Native | 0.72.6+ | App framework |
| react-native-ble-manager | 10.1.5+ | BLE communication |
| Android Studio | Latest | Android development |
| Arduino with BLE module | - | Testing |

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json:11-16]()

## Integration with CAN Commander

The BLE interface is intended to expose the core functionality of the CAN Commander through a wireless interface, allowing remote:
- Reading of CAN traffic
- Writing custom CAN messages
- Running diagnostic tests
- Monitoring specific CAN IDs or values

This integrates with the broader CAN Commander functionality covered in [CAN Commander](#2.1).

---

# Page: Flipper Zero Environment

# Flipper Zero Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)

</details>



This page documents the Flipper Zero integration within the CAN Commander toolkit. The Flipper Zero environment provides an alternative hardware platform for CAN bus interaction and analysis through custom firmware implementation. For information about other hardware platforms, see [Arduino Environment](#2) or [ESP32 Environment](#3).

## Overview

The Flipper Zero environment in CAN Commander is built around integrating the popular portable multi-tool device with CAN bus capabilities. This environment consists of a custom firmware implementation that enables the Flipper Zero to interact with vehicle CAN bus systems.

The primary component of this environment is the Xtreme-Firmware, which is included as a submodule in the repository. This custom firmware extends the standard Flipper Zero capabilities to include CAN bus communication features.

```mermaid
graph TB
    subgraph "Flipper Zero Environment"
        XtremeFirmware["Xtreme-Firmware Submodule"]
        CANApp["CAN Bus Application"]
        HardwareInterface["CAN Bus Hardware Interface"]
    end
    
    XtremeFirmware --> CANApp
    CANApp --> HardwareInterface
    HardwareInterface --> CANBus["CAN Bus"]
    CANBus --> VehicleECU["Vehicle ECU Systems"]
    
    User["User"] --> FlipperDevice["Flipper Zero Device"]
    FlipperDevice --> XtremeFirmware
```

**Diagram: Flipper Zero Environment Architecture**

Sources: [.gitmodules:1-3]()

## Integration with CAN Commander

The Flipper Zero environment represents one of the four hardware platforms in the CAN Commander ecosystem, providing a portable alternative to the Arduino and ESP32 environments. The integration allows for mobile CAN bus diagnostics and analysis using the Flipper Zero's compact form factor and user interface.

```mermaid
graph TB
    subgraph "CAN Commander Ecosystem"
        Arduino["Arduino Environment"]
        ESP32["ESP32 Environment"]
        Android["Android Environment"]
        Flipper["Flipper Zero Environment"]
    end
    
    subgraph "Flipper Zero Components"
        XtremeFirmware["Xtreme-Firmware"]
        CANInterface["CAN Interface Module"]
    end
    
    Flipper --> XtremeFirmware
    XtremeFirmware --> CANInterface
    CANInterface --> CANBus["CAN Bus"]
    
    Arduino --> CANBus
    ESP32 --> CANBus
    Android -.-> Arduino
    
    CANBus --> VehicleSystem["Vehicle Systems"]
```

**Diagram: Flipper Zero Position in CAN Commander Ecosystem**

Sources: [.gitmodules:1-3]()

## Xtreme-Firmware

The core of the Flipper Zero environment is the Xtreme-Firmware, a customized firmware that extends the capabilities of the standard Flipper Zero firmware. This firmware is included as a Git submodule in the CAN Commander repository.

### Repository Structure

The Xtreme-Firmware is maintained as a separate repository and included as a submodule in the following location:

| Component | Path | Repository URL |
|-----------|------|----------------|
| Xtreme-Firmware | FlipperZeroEnvironment/Xtreme-Firmware | https://github.com/MatthewKuKanich/Xtreme-Firmware.git |

Sources: [.gitmodules:1-3]()

## Hardware Requirements

To use the Flipper Zero for CAN bus interaction, additional hardware is typically required as the Flipper Zero does not natively include CAN bus transceivers. The integration likely requires:

1. Flipper Zero device
2. CAN bus transceiver module (such as MCP2515-based adapter)
3. GPIO connection between Flipper Zero and the CAN transceiver

```mermaid
graph LR
    subgraph "Hardware Setup"
        Flipper["Flipper Zero"]
        CANAdapter["CAN Bus Adapter"]
        OBDConnector["OBD-II Connector"]
    end
    
    Flipper -- "GPIO Pins" --> CANAdapter
    CANAdapter -- "CAN H/L" --> OBDConnector
    OBDConnector --> VehicleOBD["Vehicle OBD-II Port"]
```

**Diagram: Typical Hardware Connection for Flipper Zero CAN Setup**

Sources: [.gitmodules:1-3]()

## Setup and Usage

### Installing the Custom Firmware

To use the Flipper Zero environment for CAN bus interaction:

1. Clone the CAN Commander repository with submodules:
   ```
   git clone --recursive https://github.com/MatthewKuKanich/CAN_Commander.git
   ```

2. Navigate to the Flipper Zero environment directory:
   ```
   cd CAN_Commander/FlipperZeroEnvironment
   ```

3. Follow the Xtreme-Firmware installation instructions specific to Flipper Zero devices.

### Typical Workflow

```mermaid
sequenceDiagram
    participant User
    participant Flipper as "Flipper Zero"
    participant CAN as "CAN Bus"
    participant Vehicle as "Vehicle ECU"
    
    User->>Flipper: Launch CAN Application
    User->>Flipper: Configure CAN parameters
    Flipper->>CAN: Initialize connection
    User->>Flipper: Select operation mode
    
    alt Read Mode
        Flipper->>CAN: Listen for messages
        CAN->>Vehicle: Existing traffic
        Vehicle->>CAN: Response messages
        CAN->>Flipper: Receive messages
        Flipper->>User: Display CAN data
    else Write Mode
        User->>Flipper: Input CAN message details
        Flipper->>CAN: Send custom message
        CAN->>Vehicle: Deliver message
        Vehicle->>CAN: Response (if applicable)
        CAN->>Flipper: Receive response
        Flipper->>User: Display result
    end
```

**Diagram: Typical CAN Interaction Workflow with Flipper Zero**

Sources: [.gitmodules:1-3]()

## Comparison with Other Environments

| Feature | Flipper Zero | Arduino | ESP32 |
|---------|--------------|---------|-------|
| Form Factor | Compact handheld | Requires separate board | Requires separate board |
| User Interface | Built-in screen and buttons | Requires serial connection to PC | Requires serial connection to PC |
| Portability | High | Low-Medium | Medium |
| Processing Power | Limited | Moderate | High |
| Development Complexity | High (custom firmware) | Medium | Medium |
| Implementation Status | Experimental | Primary/Stable | Stable |

Sources: [.gitmodules:1-3]()

## Technical Limitations

The Flipper Zero environment appears to be in a less developed state compared to the Arduino and ESP32 environments in the CAN Commander ecosystem, as indicated by:

1. Its positioning in the repository structure
2. The limited documentation available
3. The nature of the connection to the CAN bus (shown as a dotted line in architectural diagrams)

The implementation likely faces technical challenges including:

- Limited processing power of the Flipper Zero compared to ESP32
- Memory constraints affecting the complexity of CAN analysis
- Need for additional hardware adapters for CAN bus connection

## Future Development

The inclusion of the Flipper Zero environment suggests ongoing development to extend CAN Commander capabilities to this portable platform. Further documentation may become available as the implementation matures.

For developers interested in contributing to this environment, examining the Xtreme-Firmware submodule code would be the starting point to understand the current implementation details and potential areas for enhancement.

## Related Pages

- [Arduino Environment](#2) - Primary environment for CAN Commander
- [ESP32 Environment](#3) - Alternative environment with advanced analysis tools
- [Hardware Setup Guide](#6) - General guidance on CAN hardware configuration

---

# Page: Hardware Setup Guide

# Hardware Setup Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)
- [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino](ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino)
- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



This guide covers the hardware setup required for using CAN Commander tools across different microcontroller platforms. It explains the necessary components, wiring, and connections to interface with Controller Area Network (CAN) buses in vehicles or other systems.

For information about the software configuration and usage instructions, see the [CAN Commander Overview](#1) and specific documentation for [Arduino Environment](#2) or [ESP32 Environment](#3).

## Supported Hardware Platforms

CAN Commander supports multiple hardware platforms, each with its own specific requirements:

| Platform | Controller | Default Pins | Required Libraries |
|----------|------------|--------------|-------------------|
| Arduino (AVR) | MCP2515 | CS: 9 or 10 | mcp2515, SPI |
| ESP32 | Built-in CAN | TX: GPIO 5, RX: GPIO 4 | esp32_can or ESP32 CAN |
| RP2040 (Raspberry Pi Pico) | MCP2515 | CS: 9 | mcp2515, SPI |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:50-50](), [CANCommander/BitTracker.ino:18-18](), [ArduinoEnvironment/code/RP2040/CAN_Controller_Testing/CAN_Controller_Test.ino:7-7]()

## MCP2515 CAN Controller Setup

The MCP2515 is a standalone CAN controller with SPI interface used in the Arduino and RP2040 implementations.

### Hardware Requirements

- Arduino (UNO, Nano, Mega, etc.) or RP2040 board
- MCP2515 CAN controller module (with TJA1050 or SN65HVD230 transceiver)
- Jumper wires
- Optional: 120Ω terminal resistor (if connecting directly to a CAN bus)

### Wiring Diagram

```mermaid
graph LR
    subgraph "Arduino/RP2040"
        MOSI["MOSI Pin"]
        MISO["MISO Pin"]
        SCK["SCK Pin"]
        CS["CS Pin (9/10)"]
        VCC["5V"]
        GND["GND"]
    end

    subgraph "MCP2515 Module"
        mMOSI["SI"]
        mMISO["SO"]
        mSCK["SCK"]
        mCS["CS"]
        mVCC["VCC"]
        mGND["GND"]
        mCANH["CANH"]
        mCANL["CANL"]
        mINT["INT"]
    end

    subgraph "CAN Bus"
        CANH["CANH"]
        CANL["CANL"]
    end

    MOSI --> mMOSI
    MISO --> mMISO
    SCK --> mSCK
    CS --> mCS
    VCC --> mVCC
    GND --> mGND
    
    mCANH --> CANH
    mCANL --> CANL
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:6-8](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:50-50]()

### Connection Details

1. **SPI Connections:**
   - Connect Arduino/RP2040 MOSI to MCP2515 SI
   - Connect Arduino/RP2040 MISO to MCP2515 SO
   - Connect Arduino/RP2040 SCK to MCP2515 SCK
   - Connect Arduino/RP2040 pin 9 (or 10) to MCP2515 CS

2. **Power Connections:**
   - Connect Arduino/RP2040 5V to MCP2515 VCC
   - Connect Arduino/RP2040 GND to MCP2515 GND

3. **CAN Bus Connections:**
   - Connect MCP2515 CANH to vehicle/system CANH
   - Connect MCP2515 CANL to vehicle/system CANL

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:82-83]()

## ESP32 Native CAN Setup

ESP32 has built-in CAN capabilities, eliminating the need for an external MCP2515 controller.

### Hardware Requirements

- ESP32 development board
- CAN transceiver (SN65HVD230, TJA1050, etc.)
- Jumper wires
- Optional: 120Ω terminal resistor (if connecting directly to a CAN bus)
- LEDs for BitTracker and DataReverseTool (optional)

### Wiring Diagram

```mermaid
graph LR
    subgraph "ESP32"
        GPIO4["GPIO 4 (RX)"]
        GPIO5["GPIO 5 (TX)"]
        GPIO26["GPIO 26 (Blue LED)"]
        GPIO27["GPIO 27 (Green LED)"]
        VCC["3.3V"]
        GND["GND"]
    end

    subgraph "CAN Transceiver"
        tRX["RX"]
        tTX["TX"]
        tVCC["VCC"]
        tGND["GND"]
        tCANH["CANH"]
        tCANL["CANL"]
    end

    subgraph "LEDs"
        BlueLED["Blue LED"]
        GreenLED["Green LED"]
        LEDGND["GND"]
    end

    subgraph "CAN Bus"
        CANH["CANH"]
        CANL["CANL"]
    end

    GPIO4 --> tRX
    GPIO5 --> tTX
    VCC --> tVCC
    GND --> tGND
    
    GPIO26 --> BlueLED
    GPIO27 --> GreenLED
    GND --> LEDGND
    
    tCANH --> CANH
    tCANL --> CANL
```

Sources: [CANCommander/BitTracker.ino:18-18](), [CANCommander/DataReverseTool.ino:6-7](), [CANCommander/DataReverseTool.ino:109-110]()

### Connection Details

1. **ESP32 to CAN Transceiver:**
   - Connect ESP32 GPIO 4 to CAN Transceiver RX
   - Connect ESP32 GPIO 5 to CAN Transceiver TX
   - Connect ESP32 3.3V to CAN Transceiver VCC
   - Connect ESP32 GND to CAN Transceiver GND

2. **LED Connections (for DataReverseTool):**
   - Connect ESP32 GPIO 26 to Blue LED (with appropriate resistor)
   - Connect ESP32 GPIO 27 to Green LED (with appropriate resistor)
   - Connect LED GND to ESP32 GND

3. **CAN Transceiver to CAN Bus:**
   - Connect CAN Transceiver CANH to vehicle/system CANH
   - Connect CAN Transceiver CANL to vehicle/system CANL

Sources: [CANCommander/DataReverseTool.ino:109-110](), [CANCommander/BitTracker.ino:18-18]()

## Bus Configuration

Both the MCP2515 and ESP32 implementations default to 500Kbps, which is standard for High-Speed CAN bus communication in most vehicles.

### CAN Bitrate Settings

```mermaid
graph TD
    subgraph "CAN_Commander"
        CommanderInit["Setup()"]
        SetBitrate["mcp2515.setBitrate(CAN_500KBPS, MCP_16MHZ)"]
        ConfigMode["mcp2515.setConfigMode()"]
        NormalMode["mcp2515.setNormalMode()"]
    end

    subgraph "ESP32 Tools"
        ESP32Init["Setup()"]
        SetPins["CAN0.setCANPins(GPIO_NUM_4, GPIO_NUM_5)"]
        SetBaud["CAN0.begin(500000)"]
    end

    CommanderInit --> SetBitrate
    SetBitrate --> ConfigMode
    ConfigMode --> NormalMode
    
    ESP32Init --> SetPins
    SetPins --> SetBaud
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83-83](), [CANCommander/BitTracker.ino:19-19](), [CANCommander/DataReverseTool.ino:110-110]()

For Medium-Speed CAN bus (used in some vehicle systems), the bitrate should be changed to 125Kbps:
- For Arduino/RP2040: Change `CAN_500KBPS` to `CAN_125KBPS`
- For ESP32: Change `500000` to `125000`

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83-83]()

## Connecting to Vehicle OBD-II Port

### OBD-II Pinout

```mermaid
graph LR
    subgraph "OBD-II Female Connector - Front View"
        1["1"] --- 2["2"]
        3["3"] --- 4["4"]
        5["5"] --- 6["6 (CANH)"]
        7["7"] --- 8["8"]
        9["9"] --- 10["10"]
        11["11"] --- 12["12"]
        13["13"] --- 14["14 (CANL)"]
        15["15"] --- 16["16 (Battery+)"]
    end
```

### Vehicle Connection Table

| OBD-II Pin | Function | Connect To |
|------------|----------|------------|
| 6 | CANH (High-Speed) | CAN Transceiver CANH |
| 14 | CANL (High-Speed) | CAN Transceiver CANL |
| 16 | Battery + (12V) | Optional: External power |
| 5 | Signal Ground | GND |
| 3+11 | Medium-Speed CANH/CANL | Used in some vehicles |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:82-83]()

### OBD-II Adapter Diagram

```mermaid
graph LR
    subgraph "OBD-II Port"
        HS_CANH["Pin 6 (HS CANH)"]
        HS_CANL["Pin 14 (HS CANL)"]
        MS_CANH["Pin 3 (MS CANH)"]
        MS_CANL["Pin 11 (MS CANL)"]
        BAT["Pin 16 (Battery+)"]
        GND["Pin 5 (Ground)"]
    end

    subgraph "CAN Commander Setup"
        iCANH["CANH"]
        iCANL["CANL"]
        iGND["GND"]
        iBitrate["setBitrate()"]
    end

    HS_CANH --> iCANH
    HS_CANL --> iCANL
    GND --> iGND
    
    MS_CANH -.- iCANH
    MS_CANL -.- iCANL
    
    MS_CANH -.-> MSConnection{{"Change Bitrate to 125Kbps"}}
    MSConnection -.-> iBitrate
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83-83]()

## Software Pin Configuration

### Arduino with MCP2515

```c
MCP2515 mcp2515(9); // CS pin 9 for this project, 10 for most Arduino boards
```

If your hardware uses pin 10 for the CS connection (common for many Arduino shields), you will need to change this value in the code.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:50-50]()

### ESP32 Pin Configuration

```c
CAN0.setCANPins(GPIO_NUM_4, GPIO_NUM_5); // First is RX Pin, Second is TX Pin
```

For ESP32, the software is configured to use GPIO 4 for RX and GPIO 5 for TX. These are the default pins recommended for all ESP32 CAN Commander tools.

Sources: [CANCommander/BitTracker.ino:18-18](), [CANCommander/DataReverseTool.ino:109-109](), [CANCommander/FetchAllUniqueCANID.ino:15-15]()

## PID Manager and Diagnostics

The CAN Commander includes OBD-II diagnostic capabilities to request and interpret Parameter IDs (PIDs) from vehicle ECUs. This requires properly connecting to the OBD-II port as described above.

### Diagnostic Request Format

```mermaid
graph LR
    subgraph "sendPidRequest Function"
        createFrame["Create Frame"]
        setID["Set ID: 0x7DF"]
        setDLC["Set DLC: 8"]
        setMode["Set Mode: 0x01"]
        setPID["Set PID"]
        sendMsg["Send Message"]
    end
    
    createFrame --> setID
    setID --> setDLC
    setDLC --> setMode
    setMode --> setPID
    setPID --> sendMsg
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:590-614]()

The diagnostic functions send properly formatted OBD-II requests (using CAN ID 0x7DF) and interpret the responses from vehicle ECUs (typically with IDs 0x7E8-0x7EF).

## Troubleshooting

### Common Hardware Issues

| Issue | Possible Causes | Solution |
|-------|----------------|----------|
| No CAN messages received | Incorrect wiring | Verify CANH/CANL connections |
| | Wrong bitrate | Confirm if vehicle uses 500Kbps (HS) or 125Kbps (MS) |
| | Missing terminal resistor | Add 120Ω resistor between CANH and CANL if needed |
| | CS pin mismatch | Verify CS pin configuration in code matches wiring |
| MCP2515 not responding | SPI wiring issues | Check all SPI connections (MOSI, MISO, SCK, CS) |
| | Power issues | Verify 5V and GND connections |
| CAN errors | Noise interference | Use twisted pair cables, keep wires short |
| | PID request timing | Adjust delay in sendPidRequest if errors occur |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:609-609]()

### Hardware Verification

Before connecting to a vehicle:

1. Test your setup by connecting two CAN Commander boards together:
   - Connect CANH to CANH
   - Connect CANL to CANL
   - Connect GND to GND
   - Add a 120Ω resistor between CANH and CANL at both ends
   - Configure one to send messages and the other to receive

2. Verify communication with a multimeter:
   - Properly functioning CAN bus should show ~2.5V when idle
   - CANH should be ~3.5V during transmission
   - CANL should be ~1.5V during transmission
   - Differential voltage should be ~2V during transmission

This hardware verification step is recommended to ensure your setup is working correctly before connecting to a vehicle's OBD-II port.

---

# Page: Vehicle Integration

# Vehicle Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)
- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



## Purpose and Scope

This page provides comprehensive guidance on integrating CAN Commander with various vehicle systems, connecting to the CAN bus network, and troubleshooting common vehicle-specific issues. It covers the practical aspects of setting up hardware connections and configuring CAN Commander for different vehicle protocols and manufacturers.

For general information about the CAN Commander tool itself, see [CAN Commander Overview](#1). For specific details on using CAN Commander's different modes, see [CAN Commander](#2.1).

## Hardware Requirements and Connections

### Required Hardware

To successfully integrate CAN Commander with vehicle systems, you'll need the following components:

1. Arduino board with CAN Commander firmware
2. MCP2515 CAN controller module
3. OBD-II to DB9 cable or custom CAN connector
4. Optional: Logic level converter (for 3.3V microcontrollers)

### Physical Connection

```mermaid
graph LR
    Vehicle["Vehicle OBD-II Port"] -- "OBD-II Cable" --> OBDII["OBD-II Adapter"]
    OBDII -- "CAN-H/CAN-L" --> MCP2515["MCP2515 CAN Controller"]
    MCP2515 -- "SPI Interface" --> Arduino["Arduino/ESP32 with CAN Commander"]
    
    subgraph "OBD-II Pinout"
        direction TB
        Pin1["Pin 1"] --- NC1["Not Used"]
        Pin2["Pin 2"] --- NC2["Not Used"]
        Pin3["Pin 3"] --- NC3["Not Used"]
        Pin4["Pin 4"] --- GROUND["Ground"]
        Pin5["Pin 5"] --- SGND["Signal Ground"]
        Pin6["Pin 6"] --- CANH["CAN-High (HS)"]
        Pin7["Pin 7"] --- NCK["K-Line (Optional)"]
        Pin8["Pin 8"] --- NC4["Not Used"]
        Pin9["Pin 9"] --- NC5["Not Used"]
        Pin10["Pin 10"] --- NC6["Not Used"]
        Pin11["Pin 11"] --- NC7["Not Used"]
        Pin12["Pin 12"] --- NC8["Not Used"]
        Pin13["Pin 13"] --- NC9["Not Used"]
        Pin14["Pin 14"] --- CANL["CAN-Low (HS)"]
        Pin15["Pin 15"] --- LLINE["L-Line (Optional)"]
        Pin16["Pin 16"] --- VBAT["Battery Voltage"]
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:82-83]()

### Hardware Setup Steps

1. Connect the MCP2515 CAN controller to your Arduino/ESP32:
   - CS → Pin 9 (configurable in the code)
   - MOSI, MISO, SCK → Arduino SPI pins
   - INT → Optional, for interrupt-driven operation
   - VCC → 5V or 3.3V (depending on your controller)
   - GND → Ground

2. Connect the MCP2515 to the vehicle's OBD-II port:
   - CAN-H → OBD-II Pin 6
   - CAN-L → OBD-II Pin 14
   - GND → OBD-II Pin 5

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:50]()

## CAN Bus Configuration

### Setting the Correct Baud Rate

Different vehicle systems use different CAN bus speeds. The most common are:

| CAN Bus Type | Speed | Common Usage |
|--------------|-------|--------------|
| High-Speed CAN (HS-CAN) | 500 Kbps | Engine, transmission, brakes, airbags |
| Medium-Speed CAN (MS-CAN) | 125 Kbps | Comfort systems, HVAC, interior lights |
| Low-Speed CAN (LS-CAN) | 33.3 Kbps | Body control, power windows, doors |

Configure the baud rate in CAN Commander using:

```mermaid
graph TD
    Start["Start"] --> Initialize["Initialize MCP2515"]
    Initialize --> SetBitrate["Set CAN Bus Bitrate"]
    SetBitrate --> CheckVehicle["Check Vehicle Bus Type"]
    CheckVehicle -- "High-Speed CAN" --> SetHS["Set to CAN_500KBPS"]
    CheckVehicle -- "Medium-Speed CAN" --> SetMS["Set to CAN_125KBPS"]
    CheckVehicle -- "Low-Speed CAN" --> SetLS["Set to CAN_33K3BPS"]
    SetHS --> SetMode["Set Normal Mode"]
    SetMS --> SetMode
    SetLS --> SetMode
    SetMode --> Ready["Ready for Communication"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83]()

## Vehicle Identification and Protocol Selection

### Identifying Vehicle Protocol

Before successful communication, you must identify which protocol and CAN bus speed your vehicle uses:

1. Try the default High-Speed CAN at 500 Kbps first
2. If unsuccessful, try Medium-Speed CAN at 125 Kbps
3. Use the `MODE_READ_ALL` mode to see if any messages are being received
4. Use the FetchAllUniqueCANID tool to identify active CAN IDs

```mermaid
sequenceDiagram
    participant User
    participant CANCommander as "CAN Commander"
    participant Vehicle as "Vehicle ECU"
    
    User->>CANCommander: Select MODE_READ_ALL
    CANCommander->>Vehicle: Listen for CAN messages
    Note over User,Vehicle: No messages? Try different baud rate
    
    User->>CANCommander: Set baud rate to 500 Kbps (HS-CAN)
    CANCommander->>Vehicle: Listen for CAN messages
    alt Messages received
        Vehicle->>CANCommander: CAN messages (HS-CAN)
        CANCommander->>User: Display received messages
    else No messages
        User->>CANCommander: Set baud rate to 125 Kbps (MS-CAN)
        CANCommander->>Vehicle: Listen for CAN messages
        Vehicle->>CANCommander: CAN messages (MS-CAN)
        CANCommander->>User: Display received messages
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:101-105](), [CANCommander/FetchAllUniqueCANID.ino:11-49]()

## OBD-II Diagnostics Integration

CAN Commander supports standard OBD-II diagnostic requests through the PID Manager mode. This allows querying specific vehicle parameters using standardized Parameter IDs (PIDs).

### Supported OBD-II PIDs

The system supports many standard OBD-II PIDs, including:

| PID (Hex) | Description | Formula | Units |
|-----------|-------------|---------|-------|
| 0x05 | Coolant Temperature | A - 40 | °C |
| 0x0C | Engine RPM | ((A * 256) + B) / 4 | RPM |
| 0x0D | Vehicle Speed | A | km/h |
| 0x11 | Throttle Position | A * 100 / 255 | % |
| 0x04 | Engine Load | A * 100 / 255 | % |
| 0x2F | Fuel Level | A * 100 / 255 | % |
| 0x0F | Intake Air Temperature | A - 40 | °C |
| 0xA6 | Odometer | ((A<<24 + B<<16 + C<<8 + D) / 10 | km |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44]()

### OBD-II Communication Flow

```mermaid
graph TD
    User["User"] --> SelectPID["Select PID to Monitor"]
    SelectPID --> SendRequest["sendPidRequest()"]
    SendRequest --> CreateFrame["Create CAN frame with PID"]
    CreateFrame --> SendFrame["Send to vehicle (ID: 0x7DF)"]
    SendFrame --> WaitResponse["Wait for response"]
    WaitResponse --> ProcessResponse["Process response (IDs: 0x7E8-0x7EF)"]
    ProcessResponse --> DecodeValue["Decode parameter value"]
    DecodeValue --> DisplayResult["Display result to user"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:590-614](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

### PID Request Implementation

CAN Commander sends OBD-II requests using a standard format:

1. CAN ID: 0x7DF (standard OBD-II request ID)
2. Data Length: 8 bytes
3. Data structure:
   - Byte 0: Number of additional data bytes (typically 0x02)
   - Byte 1: Service mode (0x01 for current data)
   - Byte 2: PID code
   - Bytes 3-7: Padding (0xCC)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:593-606]()

## Advanced Vehicle Integration Techniques

### Reverse Engineering Vehicle-Specific Parameters

For non-standard or manufacturer-specific parameters, CAN Commander includes tools to help reverse engineer the data:

1. **BitTracker**: Monitors a specific CAN ID and displays binary representation of data changes
2. **DataReverseTool**: Identifies which data bytes change during specific vehicle operations
3. **FetchAllUniqueCANID**: Identifies all active CAN IDs on the bus

```mermaid
graph LR
    subgraph "CAN Reverse Engineering Process"
        direction TB
        FetchIDs["FetchAllUniqueCANID\nIdentify all CAN IDs"] --> FilterID["Filter specific CAN ID"]
        FilterID --> CheckChanges["DataReverseTool\nIdentify changing bytes"]
        CheckChanges --> TrackBits["BitTracker\nTrack bit-level changes"]
        TrackBits --> CorrelateAction["Correlate with vehicle actions"]
        CorrelateAction --> DocumentFindings["Document findings"]
    end
```

Sources: [CANCommander/BitTracker.ino:1-65](), [CANCommander/DataReverseTool.ino:1-255](), [CANCommander/FetchAllUniqueCANID.ino:1-49]()

### Working with Vehicle-Specific CAN IDs

Different vehicle manufacturers use different CAN IDs for similar functions. The reverse engineering tools in CAN Commander can help identify these:

1. Start with `MODE_READ_ALL` to capture all CAN traffic
2. Use FetchAllUniqueCANID to get a list of active CAN IDs
3. Use DataReverseTool to identify which IDs change when performing specific actions
4. Document the CAN IDs and data formats for your specific vehicle

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-285](), [CANCommander/DataReverseTool.ino:97-254]()

## Troubleshooting Vehicle Integration

### Common Connection Issues

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| No CAN messages received | Wrong baud rate | Try different baud rates (500kbps, 125kbps) |
| | Poor physical connection | Check OBD-II connector pins and wiring |
| | CAN bus termination issues | Ensure proper termination resistors are in place |
| Intermittent communication | EMI/RFI interference | Use shielded cables, check for nearby interference sources |
| | Power supply issues | Ensure stable power supply to the Arduino and CAN controller |
| Watchdog resets | Communication timeouts | Check CAN bus activity, improve error handling |
| Incorrect data values | Formula mismatch | Verify calculation formulas for specific PIDs |
| | Manufacturer-specific PIDs | Some vehicles use non-standard implementations |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:69-76](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:222-230]()

### Vehicle Compatibility Matrix

Not all vehicles implement OBD-II in the same way. Here's a general compatibility guide:

| Vehicle Year | Protocol Support | Notes |
|--------------|-----------------|-------|
| Pre-2004 | Variable | May use older protocols (ISO, J1850, etc.) |
| 2004-2007 | CAN bus becoming standard | Some vehicles still used older protocols |
| 2008+ (US) | CAN bus mandatory | Should work with CAN Commander's OBD-II mode |
| 2010+ (EU) | CAN bus standard | Supports all OBD-II PIDs |

## Integration Examples

### Reading Engine Data

To read basic engine data from a vehicle:

1. Connect CAN Commander to the vehicle's OBD-II port
2. Set the appropriate baud rate (typically 500 Kbps for engine data)
3. Use MODE_PID_MANAGER to request specific parameters
4. Common PIDs for engine monitoring:
   - 0x0C: Engine RPM
   - 0x0D: Vehicle Speed
   - 0x05: Engine Coolant Temperature
   - 0x11: Throttle Position

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:548-588](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:629-642]()

### Tracking Vehicle Performance

For tracking vehicle performance metrics:

1. Use the PID Manager to monitor relevant parameters
2. Consider monitoring:
   - Engine RPM (PID 0x0C)
   - Vehicle Speed (PID 0x0D)
   - Engine Load (PID 0x04)
   - Intake Air Temperature (PID 0x0F)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

## Summary

This guide provides the essential information needed to successfully integrate CAN Commander with various vehicle systems. By understanding the CAN bus configurations, OBD-II protocols, and using the appropriate tools for your specific vehicle, you can effectively communicate with and monitor vehicle systems.

For more advanced usage, consider combining CAN Commander with the specialized analysis tools provided in the ESP32 environment, which offer deeper insights into vehicle-specific CAN messages.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:1-714]()

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)
- [CANCommander/BitTracker.ino](CANCommander/BitTracker.ino)
- [CANCommander/DataReverseTool.ino](CANCommander/DataReverseTool.ino)
- [CANCommander/FetchAllUniqueCANID.ino](CANCommander/FetchAllUniqueCANID.ino)

</details>



This guide provides developers with the information needed to extend, modify, or contribute to the CAN Commander toolkit. It covers the architecture, extension points, and development workflows for all environments within the repository. For user guides and operational instructions, see [CAN Commander Overview](#1).

## System Architecture

Before extending the CAN Commander system, it's important to understand its architecture and how different components interact.

```mermaid
graph TD
    subgraph "CAN_Commander Core"
        Main["main loop()"] --> ModeSwitcher["Mode Switching Logic"]
        ModeSwitcher --> Modes["Mode Handlers"]
        Modes --> CANInterface["MCP2515 Interface"]
        Modes --> SerialInterface["Serial Interface"]
    end
    
    subgraph "Modes"
        Modes --> MODE_READ_ALL["canRead()"]
        Modes --> MODE_WRITE["canWrite()"]
        Modes --> MODE_SPEEDTEST["canSpeedtest()"]
        Modes --> MODE_READ_FILTERED["canRead() with filters"]
        Modes --> MODE_VALTRACKER["canValTracker()"]
        Modes --> MODE_PID_MANAGER["managePID()"]
    end
    
    subgraph "Hardware Interface"
        CANInterface --> CANBus["CAN Bus"]
        SerialInterface --> User["User Input/Output"]
    end
    
    subgraph "Extension Points"
        AddMode["Add New Mode"]
        ExtendExistingMode["Extend Existing Mode"]
        AddProtocol["Add Protocol Support"]
        NewHardware["Support New Hardware"]
    end
    
    AddMode --> ModeSwitcher
    ExtendExistingMode --> Modes
    AddProtocol --> CANInterface
    NewHardware --> CANInterface
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:52-61](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-215]()

## Development Environment Setup

### Prerequisites

- Arduino IDE (1.8.x or later)
- ESP32 Board Support Package (for ESP32 tools)
- React Native environment (for Android app)
- Basic knowledge of C/C++ and embedded systems
- MCP2515 CAN Controller library

### Board-Specific Configurations

```mermaid
flowchart LR
    subgraph "Development Environments"
        Arduino["Arduino IDE"] --> ArduinoUno["Arduino Uno/Nano"]
        Arduino --> RP2040["Raspberry Pi Pico (RP2040)"]
        PlatformIO["PlatformIO"] --> ESP32["ESP32"]
        AndroidStudio["Android Studio"] --> BLEApp["Android BLE App"]
    end
    
    subgraph "Hardware Configurations"
        ArduinoUno --> MCP2515["MCP2515 CAN Controller"]
        RP2040 --> MCP2515
        ESP32 --> NativeCANController["Native CAN Controller"]
    end
    
    subgraph "Libraries"
        ArduinoUno --> SPI["SPI Library"]
        RP2040 --> SPI
        ESP32 --> ESP32CAN["esp32_can Library"]
        MCP2515 --> mcp2515Lib["mcp2515 Library"]
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:6-14](), [CANCommander/BitTracker.ino:4](), [CANCommander/DataReverseTool.ino:4]()

## Extending CAN Commander with New Modes

The core of CAN Commander is built around a mode system. Adding a new mode is one of the most common ways to extend functionality.

### Mode Structure

```mermaid
classDiagram
    class Mode {
        <<enum>>
        MODE_NONE
        MODE_READ_ALL
        MODE_READ_FILTERED
        MODE_WRITE
        MODE_SPEEDTEST
        MODE_VALTRACKER
        MODE_PID_MANAGER
        MODE_YOUR_NEW_MODE
    }
    
    class setup {
        initialize hardware
        prompt for mode selection
        set initial mode
    }
    
    class loop {
        check for mode change
        execute current mode
        reset watchdog
    }
    
    setup --> Mode : sets
    loop --> Mode : uses
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:52-61](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:67-143](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-215]()

### Steps to Add a New Mode

1. Add a new mode to the `Mode` enum
2. Create a handler function for your mode
3. Update the mode selection in `setup()`
4. Add your mode case to the switch statement in `loop()`
5. Implement your mode's functionality

Example code to add a new mode (placeholder references, not actual code):

1. Add to the Mode enum:
   ```cpp
   enum Mode
   {
     MODE_NONE,
     MODE_READ_ALL,
     MODE_READ_FILTERED,
     MODE_WRITE,
     MODE_SPEEDTEST,
     MODE_VALTRACKER,
     MODE_PID_MANAGER,
     MODE_YOUR_NEW_MODE  // Add your new mode here
   };
   ```

2. Create a handler function:
   ```cpp
   void yourNewModeHandler() {
     // Your implementation here
   }
   ```

3. Update setup() to include your mode in the menu:
   ```cpp
   Serial.println("7: Your New Mode Description");
   
   // In the switch statement
   case 7:
     currentMode = MODE_YOUR_NEW_MODE;
     Serial.println("Your New Mode selected.");
     mcp2515.setNormalMode();
     break;
   ```

4. Add to the switch in loop():
   ```cpp
   case MODE_YOUR_NEW_MODE:
     yourNewModeHandler();
     break;
   ```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:86-142](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-215]()

## Data Flow Architecture

Understanding the data flow is crucial for extending CAN Commander functionality.

```mermaid
sequenceDiagram
    participant User
    participant SerialInterface
    participant ModeHandler
    participant MCP2515
    participant CANBus
    
    User->>SerialInterface: Select Mode
    SerialInterface->>ModeHandler: Set currentMode
    loop Every loop() execution
        ModeHandler->>MCP2515: Read/Write CAN Messages
        MCP2515->>CANBus: Transmit/Receive
        MCP2515->>ModeHandler: Return Message Data
        ModeHandler->>SerialInterface: Format & Display Results
        SerialInterface->>User: Show Output
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:145-215](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:245-285]()

## ESP32 Tools Extension

The ESP32 environment contains specialized analysis tools that can also be extended.

### BitTracker Tool

BitTracker monitors a specific CAN ID and displays binary representations of its data bytes. To customize:

1. Modify the `CAN_ID_FILTER` definition to track a different CAN ID
2. Adjust the display format in `printFrameBits()` and `printByteInBinary()`
3. Add additional analysis or filtering logic

Sources: [CANCommander/BitTracker.ino:1-65]()

### DataReverseTool Extension

The DataReverseTool helps with reverse engineering CAN data through calibration and monitoring phases.

```mermaid
stateDiagram-v2
    [*] --> Calibration
    Calibration --> Monitoring: after calibrationTime
    Monitoring --> ReadMode: user selects 'r'
    Monitoring --> [*]: after monitoringTime
    ReadMode --> [*]: user selects 'c'
    
    Calibration: Calibration Phase
    Calibration: - Collect baseline data
    Calibration: - Identify stable values
    
    Monitoring: Monitoring Phase
    Monitoring: - Detect value changes
    Monitoring: - Report variations
    
    ReadMode: Read Mode
    ReadMode: - Filter specific CAN ID
    ReadMode: - Monitor selected bytes
```

To extend:
1. Modify the phase durations (`calibrationTime` and `monitoringTime`)
2. Add new analysis algorithms to detect patterns
3. Implement additional visualization methods
4. Add export functionality for captured data

Sources: [CANCommander/DataReverseTool.ino:1-255]()

## Android App Extension

The Android BLE application can be extended to add new functionality for remote CAN bus interaction.

### Current Architecture

```mermaid
flowchart TD
    subgraph "Android App"
        App["App.js"] --> BLEManager["BleManager"]
        BLEManager --> DiscoveryHandler["handleDiscoverPeripheral()"]
        BLEManager --> ConnectionHandler["connectToArduino()"]
        ConnectionHandler --> CommandHandler["toggleLED() / Other Commands"]
    end
    
    subgraph "Arduino Device"
        BLEModule["HC-05 Module"] --> ArduinoController["CAN Commander"]
        ArduinoController --> MCP2515["MCP2515 CAN Controller"]
    end
    
    BLEManager --- BLEModule
```

Extension opportunities:
1. Add comprehensive UI for all CAN Commander modes
2. Implement real-time data visualization
3. Add support for configuration saving and loading
4. Implement batch command sending

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:1-116]()

## Cross-Environment Compatibility

When extending CAN Commander, maintain compatibility across environments:

| Feature | Arduino | ESP32 | Android | Flipper Zero |
|---------|---------|-------|---------|--------------|
| CAN Speed | 125/500 Kbps | 500 Kbps | Via BLE | TBD |
| Hardware | MCP2515 | Native CAN | N/A | Custom |
| Filtering | Software/Hardware | Software | N/A | TBD |
| Real-time Capability | Limited | Better | UI only | TBD |
| Extend By | Adding Modes | Adding Analysis | UI Features | Custom Apps |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:83](), [CANCommander/BitTracker.ino:19](), [CANCommander/DataReverseTool.ino:110]()

## Watchdog Timer Usage

The system uses watchdog timers for stability. When extending, ensure proper watchdog handling:

```mermaid
flowchart LR
    setup["setup()"] --> InitWDT["Initialize Watchdog Timer"]
    loop["loop()"] --> ResetWDT["Reset Watchdog Timer"]
    ErrorHandler["Error Condition"] --> TriggerReset["Trigger Reset via resetDevice()"]
    
    subgraph "Platform Specific"
        InitWDT --> ESP32WDT["ESP32: esp_task_wdt_init()"]
        InitWDT --> AVRWDT["AVR: wdt_disable()"]
        ResetWDT --> ESP32Reset["ESP32: esp_task_wdt_reset()"]
        TriggerReset --> ESP32Trigger["ESP32: esp_task_wdt_init(1, true)"]
        TriggerReset --> AVRTrigger["AVR: wdt_enable(WDTO_15MS)"]
    end
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:10-16](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:70-76](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:217-219](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:222-230]()

## PID Manager Extension

The PID Manager module can be extended to support additional diagnostic parameters:

1. Add new PIDs to the definitions at the top of the file
2. Implement the corresponding parsing logic in `managePID()`
3. Update the PID selection menu in `setupPID()`

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:18-44](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:548-587](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:616-713]()

## Best Practices for Extension

1. **Modularity**: Keep new functionality in separate functions
2. **Memory Efficiency**: Be mindful of memory constraints on Arduino platforms
3. **Error Handling**: Implement proper error checks and recovery mechanisms
4. **Documentation**: Add clear comments using Doxygen-style format
5. **Consistent Style**: Follow the existing code style and naming conventions
6. **Testing**: Test on actual hardware before submitting changes

## Contributing to the Project

1. Fork the repository
2. Create a new branch for your feature
3. Develop and test your changes
4. Submit a pull request with a clear description of the changes
5. Update documentation to reflect your changes

## Conclusion

The CAN Commander provides multiple extension points across its environments. By understanding the architecture and following the extension guidelines, developers can add new features while maintaining compatibility and stability.