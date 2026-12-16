<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · extra page Value Tracking and Filtering · fetched 2026-11-16 -->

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

