<!-- source: DeepWiki mcp.deepwiki.com · repo CaringCaribou/caringcaribou · page 5 Utilities Reference · fetched 2026-11-16 -->

# Utilities Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Introduction

This document provides comprehensive details about the utility components in the Caring Caribou framework that form the foundation for all module operations. These utilities provide abstractions for CAN bus interactions, protocol implementations, and common helper functions used across different modules.

For information about specific modules that use these utilities, see [Module Reference](#4). For development guidance on creating new modules that leverage these utilities, see [Development Guide](#6).

Sources: [README.md:115-132]()

## Utilities Architecture

The utilities in Caring Caribou are organized in a layered architecture, providing different levels of abstraction for CAN communication and automotive diagnostic protocols.

```mermaid
graph TD
    subgraph "Modules"
        UDS["uds module"]
        DOIP["doip module"]
        XCP["xcp module"] 
        Fuzzer["fuzzer module"]
        Dump["dump module"]
        Send["send module"]
        Listener["listener module"]
        UDS_Fuzz["uds_fuzz module"]
    end

    subgraph "Utilities"
        CA["can_actions.py"]
        ISO15765["iso15765_2.py<br>ISO-TP Protocol"]
        ISO14229["iso14229_1.py<br>UDS Protocol"]
        Common["common.py"]
        Constants["constants.py"]
    end

    UDS --> ISO14229
    DOIP --> ISO14229
    UDS_Fuzz --> ISO14229
    
    ISO14229 --> ISO15765
    ISO15765 --> CA
    
    XCP --> CA
    Fuzzer --> CA
    Dump --> CA
    Send --> CA
    Listener --> CA
    
    CA --> Common
    CA --> Constants
    ISO14229 --> Common
    ISO14229 --> Constants
    ISO15765 --> Common
    ISO15765 --> Constants
```

Sources: [README.md:115-132]()

## Utility Dependencies and Data Flow

The following diagram illustrates how data flows through the utility components during protocol operations:

```mermaid
sequenceDiagram
    participant Module as "Module (e.g., uds)"
    participant ISO14229 as "iso14229_1.py (UDS)"
    participant ISO15765 as "iso15765_2.py (ISO-TP)"
    participant CanActions as "can_actions.py"
    participant CAN as "CAN Bus"
    
    Module->>ISO14229: Create UDS request
    ISO14229->>ISO15765: Fragment UDS message
    ISO15765->>CanActions: Send ISO-TP frames
    CanActions->>CAN: Transmit CAN frames
    
    CAN-->>CanActions: Receive CAN frames
    CanActions-->>ISO15765: Assemble ISO-TP frames
    ISO15765-->>ISO14229: Parse ISO-TP payload
    ISO14229-->>Module: Return UDS response
```

Sources: [README.md:115-132]()

## Core Utilities

### can_actions.py

The `can_actions.py` utility provides a comprehensive abstraction layer for CAN bus operations. It handles the low-level details of CAN communication, allowing modules to focus on their specific functionality rather than CAN bus implementation details.

Key features include:
- Interface setup and configuration
- Sending and receiving CAN messages
- Message filtering and arbitration ID handling
- Bruteforce engines for CAN message discovery
- Callback mechanisms for message handling

#### Interfaces

`can_actions.py` supports multiple CAN interfaces through its wrapper around python-can, abstracting away the differences between hardware interfaces.

| Interface Type | Description |
|----------------|-------------|
| Vector | Support for Vector CAN hardware |
| Kvaser | Support for Kvaser CAN hardware |
| SocketCAN | Linux native CAN socket support |
| Virtual | Virtual CAN for testing |

#### Key Classes and Functions

- `CanActions`: Main class for CAN bus interaction
- `insert_message_length`: Helper to create valid CAN messages with proper length
- `pad_data`: Adds padding to CAN data to meet required length
- `bruteforce_worker`: Worker function for parallelized bruteforce operations
- `callback_wrapper`: Support for attaching callback functions to received messages

Sources: [README.md:118-119]()

### common.py

The `common.py` utility provides various helper functions and type converters used across the codebase. It serves as a collection of general-purpose utilities that don't fit into the more specialized categories.

Key features include:
- Type conversion utilities (e.g., hex to bytes, bytes to int)
- String formatting helpers
- Timing and delay functions
- Data parsing utilities
- Configuration management

#### Key Functions

| Function | Purpose |
|----------|---------|
| `parse_int_dec_or_hex` | Parse integers from decimal or hexadecimal input |
| `int_from_byte_string` | Convert byte string to integer |
| `hex_str_to_int` | Convert hex string to integer value |
| `format_timestamp` | Format timestamp for logging |
| `str_to_bytes_utf8` | Convert UTF-8 string to bytes |

Sources: [README.md:121-122]()

### constants.py

The `constants.py` file defines constant values used throughout the Caring Caribou codebase. This centralized approach ensures consistency across modules and makes it easier to modify values that might need to change.

Key constants include:
- Protocol identifiers
- Service IDs
- Status codes
- Timeout values
- Message formats
- Error definitions

Sources: [README.md:124-125]()

## Protocol Implementations

### iso14229_1.py (UDS Protocol)

The `iso14229_1.py` utility implements the ISO-14229-1 standard for Unified Diagnostic Services (UDS). This protocol is widely used in automotive diagnostics and is a critical component for many of Caring Caribou's modules.

```mermaid
graph TD
    subgraph "iso14229_1.py"
        Services["UDS Services"]
        Session["Session Management"]
        DiagReq["Diagnostic Requests"]
        DiagResp["Diagnostic Responses"]
        Security["Security Access"]
    end

    Services --> DiagReq
    Session --> DiagReq
    Security --> DiagReq
    DiagReq --> ISO15765["iso15765_2.py<br>ISO-TP Protocol"]
    ISO15765 --> DiagResp
    DiagResp --> Services
    DiagResp --> Session
    DiagResp --> Security
```

#### Key Components

- **UDSInterface**: Main class for UDS communication
- **Session Management**: Handling of diagnostic sessions (default, programming, extended)
- **Service Implementations**: Functions for each UDS service (e.g., DiagnosticSessionControl, ECUReset)
- **Response Handling**: Parsing and validation of UDS responses
- **Security Access**: Implementation of seed/key exchange for secure access

#### UDS Services

| Service ID | Name | Purpose |
|------------|------|---------|
| 0x10 | DiagnosticSessionControl | Change and control diagnostic sessions |
| 0x11 | ECUReset | Reset an ECU |
| 0x14 | ClearDiagnosticInformation | Clear diagnostic trouble codes |
| 0x22 | ReadDataByIdentifier | Read data from ECU by identifier |
| 0x23 | ReadMemoryByAddress | Read ECU memory by address |
| 0x27 | SecurityAccess | Perform seed/key exchange for secure access |
| 0x28 | CommunicationControl | Control communication channels |
| 0x3E | TesterPresent | Keep diagnostic session active |
| 0x85 | ControlDTCSetting | Enable/disable DTC setting |

Sources: [README.md:127-128]()

### iso15765_2.py (ISO-TP)

The `iso15765_2.py` utility implements the ISO-15765-2 standard, also known as ISO-TP (Transport Protocol). This transport layer protocol enables sending messages longer than 8 bytes over CAN by splitting them into multiple frames.

```mermaid
graph TD
    subgraph "iso15765_2.py"
        SF["Single Frame<br>(≤7 bytes)"]
        FF["First Frame<br>(>7 bytes)"]
        CF["Consecutive Frame"]
        FC["Flow Control"]
    end

    Request["Request from<br>iso14229_1.py"] --> MessageHandler
    MessageHandler["Message Handler"] --> SF
    MessageHandler --> FF
    
    FF --> FC
    FC --> CF
    
    SF --> CanActions["can_actions.py"]
    CF --> CanActions
    FC --> CanActions
    
    CanActions --> Receiver["Response Receiver"]
    Receiver --> Response["Response to<br>iso14229_1.py"]
```

#### Key Components

- **IsoTp**: Main class for ISO-TP protocol handling
- **Frame Types**: Implementation of different ISO-TP frame types (Single Frame, First Frame, Consecutive Frame, Flow Control)
- **Segmentation**: Breaking large messages into segments for transmission
- **Reassembly**: Combining received segments back into complete messages
- **Flow Control**: Handling of flow control to manage transmission rate

#### Frame Format

| Frame Type | Format |
|------------|--------|
| Single Frame | [N(0-7)][data] |
| First Frame | [0][N(8-4095)][data] |
| Consecutive Frame | [index][data] |
| Flow Control | [FC][BS][ST] |

Where:
- N: Data length
- FC: Flow control flag
- BS: Block size
- ST: Separation time

Sources: [README.md:130-131]()

## Utility Usage Patterns

The following diagram shows how modules typically utilize the utility components:

```mermaid
graph TD
    subgraph "Module Layer"
        M1["UDS Module"]
        M2["XCP Module"]
        M3["Other Modules"]
    end
    
    subgraph "Protocol Layer"
        P1["iso14229_1.py<br>(UDS Protocol)"]
        P2["Custom Protocol<br>Implementation"]
    end
    
    subgraph "Transport Layer"
        T["iso15765_2.py<br>(ISO-TP Protocol)"]
    end
    
    subgraph "CAN Layer"
        C["can_actions.py"]
    end
    
    subgraph "Helper Layer"
        H1["common.py"]
        H2["constants.py"]
    end
    
    M1 --> P1
    M2 --> P2
    M3 --> C
    
    P1 --> T
    P2 --> T
    T --> C
    
    C --> H1
    C --> H2
    P1 --> H1
    P1 --> H2
```

This layered architecture provides several advantages:
1. **Modularity**: Each layer has a clear responsibility
2. **Reusability**: Lower layers can be used by multiple higher layers
3. **Abstraction**: Modules can work at the appropriate level of abstraction
4. **Extensibility**: New protocols can be added while reusing existing transport and CAN layers

Sources: [README.md:115-132]()

## Summary

The utility components form the backbone of Caring Caribou, providing essential functionality for CAN communication and automotive diagnostic protocols. They are designed with a layered architecture that promotes reusability and separation of concerns.

For detailed information about specific utilities, refer to the respective pages:
- [CAN Actions](#5.1)
- [ISO 14229-1 (UDS Protocol)](#5.2)
- [ISO 15765-2 (ISO-TP)](#5.3)

Sources: [README.md:115-132]()

---

