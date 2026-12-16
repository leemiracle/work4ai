<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · page 2 Arduino Environment · fetched 2026-11-16 -->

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

