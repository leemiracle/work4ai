<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · extra page Reading CAN Traffic · fetched 2026-11-16 -->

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

