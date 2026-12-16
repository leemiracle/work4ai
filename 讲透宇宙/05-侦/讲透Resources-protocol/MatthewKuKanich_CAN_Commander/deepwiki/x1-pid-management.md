<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · extra page PID Management · fetched 2026-11-16 -->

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

