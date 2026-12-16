<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 7 Protocol Support · fetched 2026-11-16 -->

# Protocol Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bus_protocols/isotp_handler.cpp](bus_protocols/isotp_handler.cpp)
- [bus_protocols/isotp_handler.h](bus_protocols/isotp_handler.h)
- [bus_protocols/isotp_message.h](bus_protocols/isotp_message.h)
- [bus_protocols/uds_handler.cpp](bus_protocols/uds_handler.cpp)
- [bus_protocols/uds_handler.h](bus_protocols/uds_handler.h)
- [can_trigger_structs.h](can_trigger_structs.h)
- [framesenderobject.cpp](framesenderobject.cpp)
- [framesenderobject.h](framesenderobject.h)
- [framesenderwindow.cpp](framesenderwindow.cpp)
- [framesenderwindow.h](framesenderwindow.h)
- [main.cpp](main.cpp)
- [mainsettingsdialog.h](mainsettingsdialog.h)
- [re/isotp_interpreterwindow.cpp](re/isotp_interpreterwindow.cpp)
- [re/isotp_interpreterwindow.h](re/isotp_interpreterwindow.h)
- [re/udsscanwindow.cpp](re/udsscanwindow.cpp)
- [re/udsscanwindow.h](re/udsscanwindow.h)
- [ui/framesenderwindow.ui](ui/framesenderwindow.ui)
- [ui/isotp_interpreterwindow.ui](ui/isotp_interpreterwindow.ui)
- [ui/mainwindow.ui](ui/mainwindow.ui)
- [ui/udsscanwindow.ui](ui/udsscanwindow.ui)

</details>



This page documents the higher-level protocol support in SavvyCAN, which builds upon the basic CAN frame handling to provide analysis and interaction with automotive protocols. SavvyCAN supports ISO-TP (ISO 15765-2) for sending messages larger than 8 bytes, UDS (Unified Diagnostic Services) for diagnostic communication, and features a powerful Frame Sender for automated frame transmission.

## Protocol Hierarchy

SavvyCAN's protocol support is organized in a layered architecture, where higher-level protocols build upon lower-level ones.

```mermaid
graph TD
    subgraph "Protocol Layers"
        rawCAN["CAN Frames"]
        isoTP["ISO-TP (ISO 15765-2)"]
        uds["UDS (ISO 14229)"]
        frameSender["Frame Sender"]
        
        rawCAN --> isoTP
        isoTP --> uds
        rawCAN --> frameSender
    end
    
    subgraph "SavvyCAN Components"
        isotpHandler["ISOTP_HANDLER"]
        udsHandler["UDS_HANDLER"]
        frameSenderWin["FrameSenderWindow"]
        isotpWindow["ISOTP_InterpreterWindow"]
        udsScanner["UDSScanWindow"]
        
        isotpHandler --- isoTP
        udsHandler --- uds
        frameSenderWin --- frameSender
        isotpWindow --- isoTP
        udsScanner --- uds
    end
```

Sources: [re/isotp_interpreterwindow.cpp:1-45](). [bus_protocols/uds_handler.cpp:1-18](), [framesenderwindow.cpp:1-25]()

## ISO-TP Protocol Support

ISO-TP (ISO 15765-2) is a transport protocol that allows sending messages larger than the 8-byte limit of standard CAN frames by splitting them into multiple frames and reassembling them at the receiver.

### ISO-TP Message Types and Flow

```mermaid
graph TD
    subgraph "ISO-TP Message Types"
        SF["Single Frame (SF)"]
        FF["First Frame (FF)"]
        CF["Consecutive Frame (CF)"]
        FC["Flow Control (FC)"]
    end
    
    subgraph "Message Flow"
        Sender["Sender"] 
        Receiver["Receiver"]
        
        Sender -->|"Single Frame (≤7 bytes)"| Receiver
        
        Sender -->|"First Frame (>7 bytes)"| Receiver
        Receiver -->|"Flow Control"| Sender
        Sender -->|"Consecutive Frames"| Receiver
    end
```

The `ISOTP_HANDLER` class manages ISO-TP message processing, handling four frame types:

| Frame Type | Purpose | Format |
|------------|---------|--------|
| Single Frame (SF) | Complete message in one frame (≤7 bytes) | [0] = 0x0N (N = length) |
| First Frame (FF) | First frame of multi-frame message | [0] = 0x1N, [1] = length |
| Consecutive Frame (CF) | Subsequent frames in sequence | [0] = 0x2N (N = sequence number) |
| Flow Control (FC) | Controls multi-frame transmission | [0] = 0x3N (N = control type) |

Sources: [bus_protocols/isotp_handler.cpp:18-203]()

### ISO-TP Handler Implementation

The `ISOTP_HANDLER` class provides:

1. **Reception:** Processes incoming CAN frames and reassembles ISO-TP messages
2. **Transmission:** Splits large messages into appropriate ISO-TP frames
3. **Configuration options:**
   - Extended addressing mode
   - Flow control settings
   - Processing filters

```mermaid
classDiagram
    class ISOTP_HANDLER {
        -messageBuffer: QHash~uint32_t, ISOTP_MESSAGE~
        -sendingFrames: QList~CANFrame~
        -useExtendedAddressing: bool
        -waitingForFlow: bool
        +setExtendedAddressing(mode: bool)
        +setReception(mode: bool)
        +sendISOTPFrame(bus: int, ID: int, data: QByteArray)
        +setProcessAll(state: bool)
        +setFlowCtrl(state: bool)
        -processFrame(frame: const CANFrame&)
        -checkNeedFlush(ID: uint64_t)
    }
    
    class ISOTP_MESSAGE {
        +reportedLength: int
        +lastSequence: int
        +isMultiframe: bool
    }
    
    ISOTP_HANDLER ..> ISOTP_MESSAGE : creates/processes
```

Sources: [bus_protocols/isotp_handler.h:13-56](), [bus_protocols/isotp_handler.cpp:4-404](), [bus_protocols/isotp_message.h:1-18]()

### Using the ISO-TP Interpreter

The ISO-TP Interpreter window (`ISOTP_InterpreterWindow` class) provides a user interface for:

1. Viewing ISO-TP messages extracted from CAN frames
2. Filtering messages by ID
3. Viewing detailed information about each message
4. Saving ISO-TP messages to a file

The interpreter can process both live CAN traffic and previously captured frames.

Sources: [re/isotp_interpreterwindow.cpp:7-364](), [ui/isotp_interpreterwindow.ui:1-132]()

## UDS Protocol Support

Unified Diagnostic Services (UDS, ISO 14229) is a diagnostic protocol built on top of ISO-TP that standardizes diagnostic communication with automotive ECUs.

### UDS Message Structure

```mermaid
graph TD
    subgraph "UDS Message Structure"
        ISO-TP["ISO-TP Frame"]
        service["Service ID (1 byte)"]
        subfunction["Sub-function (optional)"]
        parameters["Parameters (optional)"]
        
        ISO-TP --> service
        service --> subfunction
        subfunction --> parameters
    end
    
    subgraph "Response Types"
        positive["Positive Response (0x40 + Service ID)"]
        negative["Negative Response (0x7F)"]
    end
```

### UDS Services

SavvyCAN supports a wide range of UDS services, including:

| Service ID | Name | Description |
|------------|------|-------------|
| 0x10 | Diagnostic Session Control | Switches the ECU to different diagnostic sessions |
| 0x11 | ECU Reset | Requests reset of an ECU |
| 0x14 | Clear Diagnostic Trouble Codes | Clears stored DTCs |
| 0x19 | Read Diagnostic Trouble Codes | Reads stored DTCs |
| 0x22 | Read Data By Identifier | Reads data values from an ECU |
| 0x23 | Read Memory By Address | Reads memory from specific address |
| 0x27 | Security Access | Authenticates with the ECU |
| 0x28 | Communication Control | Controls ECU communication |
| 0x2E | Write Data By Identifier | Writes data to an ECU |
| 0x2F | Input/Output Control | Controls I/O operations |
| 0x31 | Routine Control | Controls execution of ECU routines |
| 0x3E | Tester Present | Keeps diagnostic session active |

Sources: [bus_protocols/uds_handler.cpp:43-94]()

### UDS Handler Implementation

The `UDS_HANDLER` class builds on the ISO-TP handler and provides:

1. Conversion of ISO-TP messages to UDS messages
2. Interpretation of UDS service and response codes
3. Detailed analysis of UDS message content
4. Support for sending UDS requests

```mermaid
classDiagram
    class UDS_HANDLER {
        -isoHandler: ISOTP_HANDLER*
        +tryISOtoUDS(msg: ISOTP_MESSAGE, result: bool*): UDS_MESSAGE
        +sendUDSFrame(msg: const UDS_MESSAGE&)
        +getServiceShortDesc(service: int): QString
        +getDetailedMessageAnalysis(msg: const UDS_MESSAGE&): QString
    }
    
    class UDS_MESSAGE {
        +service: int
        +subFunc: int
        +subFuncLen: int
        +isErrorReply: bool
    }
    
    class ISOTP_HANDLER {
    }
    
    UDS_HANDLER --> ISOTP_HANDLER : uses
    UDS_HANDLER ..> UDS_MESSAGE : creates/processes
    UDS_MESSAGE --|> ISOTP_MESSAGE : extends
```

Sources: [bus_protocols/uds_handler.h:84-125](), [bus_protocols/uds_handler.cpp:164-354]()

### UDS Scanner

The UDS Scanner feature (`UDSScanWindow` class) allows automated testing of ECU diagnostic capabilities:

1. Scan for UDS services across multiple ECU IDs
2. Test various subfunctions for supported services
3. Save and load scan configurations
4. Detailed reporting of responses

The scanner supports various scan types:

- Tester Present
- Session Control
- Communication Control
- ECU Reset
- Read/Clear DTCs
- Security Access
- Read by ID/Address
- I/O Control
- Routine Control
- Custom UDS

Sources: [re/udsscanwindow.cpp:10-42](), [re/udsscanwindow.h:13-28](), [ui/udsscanwindow.ui:1-645]()

## Frame Sender

The Frame Sender provides a powerful system for sending custom CAN frames with sophisticated triggering and modification capabilities.

### Frame Sender Architecture

```mermaid
graph TD
    subgraph "Frame Sender Components"
        UI["FrameSenderWindow"]
        sendData["FrameSendData"]
        triggers["Triggers"]
        modifiers["Modifiers"]
        CANConManager["CANConManager"]
    end
    
    UI -->|"configures"| sendData
    sendData -->|"contains"| triggers
    sendData -->|"contains"| modifiers
    sendData -->|"sends via"| CANConManager
    CANConManager -->|"to CAN bus"| Bus["CAN Bus"]
    Bus -->|"responses"| CANConManager
    CANConManager -->|"triggers"| triggers
```

Sources: [framesenderwindow.cpp:19-52](), [framesenderwindow.h:19-31]()

### Triggering System

The Frame Sender uses a flexible triggering system that can initiate frame transmission based on various conditions:

| Trigger Type | Description | Example |
|--------------|-------------|---------|
| Time-based | Send at regular intervals | `100MS` (every 100ms) |
| Count-based | Send a specific number of times | `5X` (send 5 times) |
| ID-based | Send when specific ID is received | `ID0x123` (when ID 0x123 is seen) |
| Bus-based | Only trigger on specific bus | `BUS1` (only on CAN bus 1) |
| Signal-based | Trigger on signal values | `SIG[EngineSpeed;1200]` (when EngineSpeed = 1200) |
| Combined | Multiple conditions | `ID0x123 100MS 5X` (when ID 0x123 seen, send every 100ms, 5 times) |

Frame triggers are processed in the `handleTick()` method, which checks each enabled trigger and sends frames when conditions are met.

Sources: [framesenderwindow.cpp:522-573](), [can_trigger_structs.h:9-34]()

### Modifiers System

The modifier system allows dynamic modification of frame data before sending:

```mermaid
graph LR
    subgraph "Modifier Processing"
        original["Original Frame"]
        operation["Modifier Operations"]
        modified["Modified Frame"]
        
        original --> operation
        operation --> modified
    end
    
    subgraph "Operation Types"
        math["Mathematical (+ - * / %)"]
        logical["Logical (& | ^)"]
    end
    
    subgraph "Operand Sources"
        const["Constants"]
        frameData["Other Frame Data"]
        self["Self Reference"]
    end
```

Modifiers consist of operations like:
- `D0=D0+1` (increment byte 0)
- `D1=ID:0x123:D2` (copy byte 2 from frame 0x123 to byte 1)
- `D3=D1&0xF0` (bitwise AND)
- `[SignalName]=45` (set signal to specific value)

The modification process is handled in the `doModifiers()` method, which applies configured operations to frame data before sending.

Sources: [framesenderwindow.cpp:580-636](), [can_trigger_structs.h:36-83]()

### Frame Definition Storage

Frame definitions can be saved to and loaded from files with a `.fsd` (Frame Sender Definition) extension. Each frame definition includes:
- Frame ID, bus, and length
- Data payload
- Extended/Remote frame flags
- Trigger configurations
- Modifier settings

This allows creating and sharing complex frame sending scenarios.

Sources: [framesenderwindow.cpp:298-394]()

## Protocol Integration

The protocol systems are integrated into SavvyCAN's UI through specialized windows:

- **ISO-TP Interpreter Window** - Accessible from the "RE Tools" menu as "ISO-TP Decoder"
- **UDS Scanner** - Accessible from the "Send Frames" menu as "UDS Scanner"
- **Frame Sender** - Accessible from the "Send Frames" menu as "Custom"

The protocol handlers can be combined, for example:
- The UDS Scanner uses the UDS Handler for sending and receiving UDS messages
- The UDS Handler uses the ISO-TP Handler for transport
- The ISO-TP Interpreter can pass messages to the UDS Handler for higher-level analysis

```mermaid
graph TD
    mainwindow["MainWindow"]
    canframem["CANFrameModel"]
    canConman["CANConManager"]
    
    mainwindow --> isotpwin["ISOTP_InterpreterWindow"]
    mainwindow --> udswin["UDSScanWindow"]
    mainwindow --> fswin["FrameSenderWindow"]
    
    isotpwin --> isotphand["ISOTP_HANDLER"]
    isotpwin --> udshand["UDS_HANDLER"]
    udswin --> udshand
    fswin --> canConman
    
    udshand --> isotphand
    isotphand --> canConman
    canConman --> canframem
    
    canframem -->|"frames"| isotphand
    canframem -->|"frames"| fswin
```

Sources: [ui/mainwindow.ui:399-417](), [re/isotp_interpreterwindow.cpp:14-26](), [re/udsscanwindow.cpp:26-40](), [bus_protocols/uds_handler.cpp:177-183]()

## Conclusion

SavvyCAN's protocol support provides a comprehensive toolkit for working with automotive diagnostic protocols. By layering higher-level protocols (UDS) on transport protocols (ISO-TP) on the basic CAN protocol, it enables sophisticated diagnosis, testing, and simulation of automotive networks.

These protocol handlers make SavvyCAN suitable for advanced automotive tasks such as:

1. ECU diagnostics and troubleshooting
2. Reverse engineering vehicle networks
3. Testing ECU responses to diagnostic requests
4. Simulating ECUs in a development environment

Users can start with the basic ISO-TP Interpreter to examine message structure, then progress to UDS scanning to discover available services, and finally use the Frame Sender to create custom test sequences.

---

