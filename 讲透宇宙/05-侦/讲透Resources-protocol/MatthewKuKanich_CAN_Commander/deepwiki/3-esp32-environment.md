<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · page 3 ESP32 Environment · fetched 2026-11-16 -->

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

