# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Caring Caribou is an automotive security exploration tool designed for security testing, diagnostics, and analysis of Controller Area Network (CAN) bus systems in vehicles. This page provides a high-level overview of the Caring Caribou system, its architecture, and its core components.

For installation instructions, see [Installation](#2). For detailed usage information, see [Command Line Interface](#3).

## Purpose and Scope

Caring Caribou serves as a zero-knowledge security testing tool that can be deployed on any CAN network to discover automotive Electronic Control Units (ECUs), identify supported services, and find potential vulnerabilities. It provides a modular framework for various security testing and diagnostics tasks including:

- Diagnostic communication with ECUs using various protocols (UDS, XCP, DoIP)
- CAN traffic monitoring and analysis
- Message transmission and replay
- Security testing through fuzzing and enumeration techniques

The tool was initially developed as part of the HEAVENS (HEAling Vulnerabilities to ENhance Software Security and Safety) research project but continues as a standalone project for automotive security researchers and professionals.

Sources: [README.md:1-6]()

## System Architecture

Caring Caribou follows a modular architecture centered around a main entry point that dynamically loads modules based on user commands. The system is organized in layers, from the command-line interface down to the CAN bus interaction.

### Architecture Diagram

```mermaid
graph TD
    User(["User"]) --> |"Command-line arguments"| CC["caringcaribou.py"]
    CC --> |"Loads requested module"| ML["Module Loader"]
    ML --> |"Instantiates"| M["Selected Module"]
    M --> |"Uses"| Utils["Utility Layer"]
    Utils --> |"Communicates through"| CAN["CAN Interface"]
    CAN --> |"Connects to"| Vehicle["Vehicle CAN Bus"]
    
    subgraph "Module Layer"
        M
    end
    
    subgraph "Utility Layer"
        Utils --> CanActions["can_actions.py<br>CAN abstraction"]
        Utils --> ISOTP["iso15765_2.py<br>ISO-TP transport"]
        Utils --> UDS["iso14229_1.py<br>UDS protocol"]
        Utils --> Common["common.py<br>Helper functions"]
    end
```

The architecture consists of several key layers:

1. **Command Interface**: The entry point `caringcaribou.py` that processes user commands
2. **Module Layer**: Dynamically loaded modules that implement specific functionalities
3. **Utility Layer**: Shared code providing protocol implementations and helper functions
4. **CAN Interface**: Hardware abstraction for communicating with the vehicle CAN bus

Sources: [README.md:33-38]()

### Module System

At the core of Caring Caribou is its extensible module system. Each module is a Python file with a `module_main(args)` function that serves as the entry point. Modules are loaded dynamically based on the command provided by the user.

```mermaid
graph TD
    CC["caringcaribou.py"] --> |"Loads module"| ML["Module Loader"]
    
    ML --> UDS["uds<br>Diagnostic Services"]
    ML --> Fuzzer["fuzzer<br>CAN Fuzzing"]
    ML --> UDS_Fuzz["uds_fuzz<br>UDS Fuzzing"]
    ML --> Dump["dump<br>Traffic Capture"]
    ML --> Send["send<br>Message Transmission"]
    ML --> Listener["listener<br>Traffic Analysis"]
    ML --> DOIP["doip<br>Diagnostics over IP"]
    ML --> XCP["xcp<br>Calibration Protocol"]
    ML --> DCM["dcm<br>(Deprecated)"]
    ML --> Test["test<br>Test Suite"]
```

Sources: [README.md:40-115]()

## Core Components

Caring Caribou consists of several core components that work together to provide its functionality:

### Main Script

The `caringcaribou.py` script serves as the main entry point and command dispatcher. It processes command-line arguments, sets up the CAN interface, and dynamically loads the requested module.

### Modules

Modules implement specific functionalities and are located in the `caringcaribou/modules` directory. Each module can be invoked independently through the command-line interface.

| Module | Purpose |
|--------|---------|
| dump | Captures and records CAN traffic |
| send | Sends CAN messages manually or replays captured traffic |
| listener | Identifies unique arbitration IDs on the CAN bus |
| fuzzer | Performs various fuzzing techniques on CAN messages |
| uds | Implements Unified Diagnostic Services for ECU testing |
| uds_fuzz | Focuses on fuzzing UDS services |
| doip | Implements Diagnostic communication over Internet Protocol |
| xcp | Supports Universal Measurement and Calibration Protocol |
| dcm | Deprecated diagnostic module (replaced by UDS) |
| test | Runs the automated test suite |

Sources: [README.md:40-114]()

### Utilities

The utility layer provides shared functionality used across multiple modules:

| Utility | Purpose |
|---------|---------|
| can_actions.py | Abstracts CAN bus access and provides common operations |
| iso15765_2.py | Implements ISO-TP transport protocol for multi-frame messages |
| iso14229_1.py | Implements UDS protocol for diagnostic services |
| common.py | Provides common functions and type converters |
| constants.py | Defines constant values used throughout the codebase |

Sources: [README.md:115-131]()

## Protocol Implementation

Caring Caribou implements a layered approach to automotive protocols, allowing it to interact with various diagnostic and communication systems.

### Protocol Stack

```mermaid
graph TD
    Apps["Application Layer"] --> |"Uses"| UDS["iso14229_1.py<br>UDS Protocol"]
    UDS --> |"Uses"| ISOTP["iso15765_2.py<br>ISO-TP Transport"]
    ISOTP --> |"Uses"| CAN["can_actions.py<br>CAN Bus Interface"]
    CAN --> |"Uses"| HW["Hardware Interface<br>socketcan, etc."]
    
    subgraph "Protocol Stack"
        UDS
        ISOTP
        CAN
        HW
    end
    
    UDSMod["UDS Module"] --> Apps
    DOIPMod["DoIP Module"] --> Apps
    XCPMod["XCP Module"] --> Apps
    FuzzMod["Fuzzer Module"] --> Apps
```

This layered protocol implementation enables Caring Caribou to:
1. Send and receive raw CAN frames using `can_actions.py`
2. Handle multi-frame messages via ISO-TP in `iso15765_2.py`
3. Implement UDS diagnostic services in `iso14229_1.py`
4. Provide high-level diagnostic functionality in modules like `uds`, `doip`, and `xcp`

Sources: [README.md:127-131]()

## Command Execution Flow

The following diagram shows how a command flows through the Caring Caribou system:

```mermaid
sequenceDiagram
    actor User
    participant CC as caringcaribou.py
    participant ML as Module Loader
    participant Mod as Specific Module
    participant Utils as Utility Functions
    participant CAN as CAN Interface
    
    User->>CC: caringcaribou [options] module [args]
    CC->>CC: Parse arguments
    CC->>CC: Set up CAN interface
    CC->>ML: Load requested module
    ML->>CC: Return loaded module
    CC->>Mod: Call module_main(args)
    
    Mod->>Utils: Use utility functions
    Utils->>CAN: Interact with CAN bus
    CAN-->>Utils: Return CAN messages
    Utils-->>Mod: Process and return data
    Mod-->>User: Display results
```

This execution flow allows for a clean separation between the user interface, module logic, and hardware interaction layers.

Sources: [README.md:14-31]()

## Module Categories

Caring Caribou modules can be grouped into functional categories based on their purpose:

```mermaid
graph LR
    subgraph "Information Gathering"
        Dump["dump module"]
        Listener["listener module"]
    end
    
    subgraph "Message Transmission"
        Send["send module"]
    end
    
    subgraph "Fuzzing and Testing"
        Fuzzer["fuzzer module"]
        UDS_Fuzz["uds_fuzz module"]
    end
    
    subgraph "Diagnostic Protocols"
        UDS["uds module"]
        DOIP["doip module"]
        XCP["xcp module"]
        DCM["dcm module<br>(deprecated)"]
    end
    
    subgraph "System"
        Test["test module"]
    end
```

For detailed information on each module, see [Module Reference](#4).

Sources: [README.md:40-114]()

## Extension Mechanism

Caring Caribou's modular architecture makes it easy to extend with new functionality. New modules can be added by:

1. Creating a Python file with a `module_main(args)` function in the `caringcaribou/modules` directory
2. Adding the module to `setup.py` under the `caringcaribou.modules` entry point
3. Running `python setup.py install` to update the installed package

A template for new modules is available in `caringcaribou/modules/module_template.py`.

Sources: [README.md:141-149]()

## Hardware and Software Requirements

### Hardware Requirements
- A CAN bus interface supported by the Linux kernel

### Software Requirements
- Python 3.7 or higher
- python-can library
- Modern Linux kernel with CAN support

Sources: [README.md:133-139]()

For more detailed information on system architecture and components, see [System Architecture](#1.1). For key automotive security and CAN bus concepts, see [Key Concepts](#1.2).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [caringcaribou/caringcaribou.py](caringcaribou/caringcaribou.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document describes the architectural foundation of Caring Caribou, explaining its modular design, component interactions, and data flow. It covers the core framework components, module system, and protocol implementation hierarchy. For information about installation instructions, see [Installation](#2).

## 1. Core Architecture Overview

Caring Caribou is built as a modular automotive security exploration tool with a clear separation between its core framework and the functional modules. The architecture follows a plugin-based design that allows for easy extension with new functionality.

```mermaid
graph TD
    User(["User"])---|"CLI Commands"| CC["caringcaribou.py<br>Main Entry Point"]
    CC---|"load_module()"| ModLoader["Module Loader"]
    ModLoader---|"Import"| Modules["Functional Modules"]
    
    subgraph "Core Framework"
        CC
        ModLoader
    end
    
    subgraph "Modules"
        Modules
    end
    
    subgraph "Utils"
        CanActions["can_actions.py<br>CAN Interface Abstraction"]
        ISO14229["iso14229_1.py<br>UDS Protocol"]
        ISO15765["iso15765_2.py<br>ISO-TP Protocol"]
        Common["common.py<br>Helper Functions"]
        Constants["constants.py<br>Global Constants"]
    end
    
    Modules-->Utils
    Modules-->CAN[("CAN Bus")]
```

Sources: [caringcaribou/caringcaribou.py:104-121](), [setup.py:37-54](), [README.md:33-36]()

## 2. Module System

The module system is the core architectural concept in Caring Caribou. Each functional capability is implemented as a separate, self-contained module that follows a common interface pattern.

### 2.1 Module Organization

```mermaid
graph TD
    subgraph "Core Framework"
        CC["caringcaribou.py"]
    end
    
    subgraph "Module Registration"
        EP["Entry Points<br>in setup.py"]
    end
    
    subgraph "Module Implementations"
        UDS["uds.py"]
        XCP["xcp.py"]
        Fuzzer["fuzzer.py"]
        Dump["dump.py"]
        Send["send.py"]
        Listener["listener.py"]
        UDS_Fuzz["uds_fuzz.py"]
        DOIP["doip.py"]
        DCM["dcm.py<br>(deprecated)"]
        Test["test.py"]
    end
    
    CC-->EP
    EP-->UDS
    EP-->XCP
    EP-->Fuzzer
    EP-->Dump
    EP-->Send
    EP-->Listener
    EP-->UDS_Fuzz
    EP-->DOIP
    EP-->DCM
    EP-->Test
```

Sources: [setup.py:37-54](), [pyproject.toml:30-43](), [README.md:41-114]()

### 2.2 Module Loading Mechanism

Modules are dynamically loaded based on user commands. When a user runs the tool with a specific module name, the system:

1. Parses the command line arguments
2. Identifies the requested module
3. Dynamically imports the module using Python's import mechanism
4. Passes control to the module's `module_main()` function

```mermaid
sequenceDiagram
    participant User
    participant CaringCaribou as caringcaribou.py
    participant ModuleLoader as Module Loader
    participant Module as Specific Module
    
    User->>CaringCaribou: caringcaribou [module] [args]
    CaringCaribou->>CaringCaribou: parse_arguments()
    CaringCaribou->>ModuleLoader: load_module(module_name)
    ModuleLoader->>ModuleLoader: available_modules_dict()
    ModuleLoader->>Module: importlib.import_module()
    ModuleLoader-->>CaringCaribou: return loaded module
    CaringCaribou->>Module: module_main(args)
    Module-->>User: Execute functionality
```

Sources: [caringcaribou/caringcaribou.py:55-121](), [caringcaribou/caringcaribou.py:123-159]()

## 3. Protocol Implementation Hierarchy

Caring Caribou implements automotive protocols in a layered approach, providing abstractions at different levels.

```mermaid
graph TD
    subgraph "Protocol Layers"
        direction TB
        CAN["CAN Bus Interface"]-->CanActions["can_actions.py<br>Low-level CAN Access"]
        CanActions-->ISOTP["iso15765_2.py<br>ISO-TP (Transport Layer)"]
        ISOTP-->UDS["iso14229_1.py<br>UDS (Diagnostic Layer)"]
    end
    
    subgraph "Diagnostic Modules"
        UDSMod["UDS Module"]
        DOIPMod["DoIP Module"]
        DCMMod["DCM Module<br>(deprecated)"]
    end
    
    subgraph "Raw CAN Modules"
        XCPMod["XCP Module"]
        Fuzzer["Fuzzer Module"]
        Dump["Dump Module"]
        Send["Send Module"]
        Listen["Listener Module"]
    end
    
    UDS-->UDSMod
    UDS-->DOIPMod
    UDS-->DCMMod
    
    CanActions-->XCPMod
    CanActions-->Fuzzer
    CanActions-->Dump
    CanActions-->Send
    CanActions-->Listen
```

Sources: [README.md:115-131]()

### 3.1 CAN Interface Layer

The lowest level of the protocol stack is the CAN interface layer, implemented in `can_actions.py`. This provides an abstraction over the physical CAN bus interface, allowing higher-level components to send and receive CAN messages without dealing with hardware-specific details.

### 3.2 Transport Layer (ISO-TP)

The transport layer, implemented in `iso15765_2.py`, provides the ISO 15765-2 (ISO-TP) protocol functionality. This protocol enables sending messages longer than 8 bytes over CAN by splitting them into multiple frames and handling reassembly.

### 3.3 Diagnostic Layer (UDS)

The diagnostic layer, implemented in `iso14229_1.py`, provides the ISO 14229-1 (UDS) protocol functionality. This protocol defines diagnostic services for communicating with automotive ECUs (Electronic Control Units).

## 4. Module Functional Categories

Caring Caribou's modules can be categorized based on their functionality:

```mermaid
graph LR
    subgraph "Information Gathering"
        Dump["dump.py<br>Traffic Capture"]
        Listener["listener.py<br>ID Enumeration"]
    end
    
    subgraph "Message Transmission"
        Send["send.py<br>Message Sending"]
    end
    
    subgraph "Security Testing"
        Fuzzer["fuzzer.py<br>Generic Fuzzing"]
        UDS_Fuzz["uds_fuzz.py<br>UDS Fuzzing"]
    end
    
    subgraph "Diagnostic Protocols"
        UDS["uds.py<br>UDS Implementation"]
        DOIP["doip.py<br>DoIP Implementation"]
        XCP["xcp.py<br>XCP Implementation"]
        DCM["dcm.py<br>Legacy Diagnostics"]
    end
    
    subgraph "System"
        Test["test.py<br>Test Framework"]
    end
```

Sources: [README.md:41-114]()

### 4.1 Information Gathering Modules

These modules focus on passive collection and analysis of CAN traffic:
- **dump**: Captures and logs CAN bus traffic
- **listener**: Identifies and lists active CAN IDs on the bus

### 4.2 Message Transmission Modules

These modules allow sending CAN messages:
- **send**: Sends raw CAN messages or replays captured traffic

### 4.3 Security Testing Modules

These modules are designed for fuzzing and security assessment:
- **fuzzer**: Implements various fuzzing strategies for CAN messages
- **uds_fuzz**: Specialized fuzzing for UDS services and parameters

### 4.4 Diagnostic Protocol Modules

These modules implement automotive diagnostic protocols:
- **uds**: Implements Unified Diagnostic Services (ISO 14229-1)
- **doip**: Implements Diagnostics over IP (ISO 13400-2)
- **xcp**: Implements Universal Measurement and Calibration Protocol
- **dcm**: Legacy diagnostic communication module (deprecated)

## 5. Command Execution Flow

The following diagram illustrates how a command flows through the system from user input to execution:

```mermaid
flowchart TD
    UserInput["User Input:<br>caringcaribou [options] module [args]"]-->ParseArgs["Parse Arguments<br>parse_arguments()"]
    ParseArgs-->SetInterface["Set Interface<br>(if specified)"]
    SetInterface-->LoadModule["Load Module<br>load_module()"]
    LoadModule-->ModuleExecution["Execute Module<br>module_main()"]
    
    ModuleExecution-->UtilsUsage["Use Utility Functions<br>can_actions, iso14229_1, etc."]
    UtilsUsage-->CANInteraction["CAN Bus Interaction"]
    
    CANInteraction-->Results["Process Results"]
    Results-->UserOutput["Output to User"]
```

Sources: [caringcaribou/caringcaribou.py:123-154]()

## 6. Module Extension Mechanism

Caring Caribou is designed to be extensible, allowing developers to add new modules for additional functionality.

### 6.1 Module Creation Process

To add a new module:

1. Create a Python file with a `module_main(args)` function in the `caringcaribou/modules` directory
2. Add an entry point in `setup.py` under `caringcaribou.modules`
3. Install the updated package

```mermaid
graph TD
    subgraph "Development Process"
        CreateFile["1. Create Module File<br>with module_main()"]
        UpdateSetup["2. Add Entry in setup.py"]
        InstallPackage["3. Run python setup.py install"]
        UseModule["4. Use New Module"]
    end
    
    CreateFile-->UpdateSetup
    UpdateSetup-->InstallPackage
    InstallPackage-->UseModule
```

Sources: [README.md:141-149]()

## 7. Common Utility Components

The `utils` directory contains shared components used by multiple modules:

| Component       | File             | Purpose                                                     |
|-----------------|------------------|-------------------------------------------------------------|
| CAN Actions     | can_actions.py   | Abstraction for CAN bus access and message handling         |
| ISO-TP          | iso15765_2.py    | Implementation of the ISO-TP transport protocol             |
| UDS             | iso14229_1.py    | Implementation of UDS diagnostic services                   |
| Common Utilities| common.py        | Shared helper functions and type converters                 |
| Constants       | constants.py     | Global constant definitions                                 |

Sources: [README.md:115-131]()

## 8. System Requirements

Caring Caribou has the following requirements:

### 8.1 Hardware Requirements
- CAN bus interface hardware (compatible with Linux SocketCAN)

### 8.2 Software Requirements
- Python 3.7 or higher
- python-can library
- Linux kernel with CAN support

Sources: [README.md:133-139]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [caringcaribou/modules/uds.py](caringcaribou/modules/uds.py)
- [caringcaribou/utils/iso14229_1.py](caringcaribou/utils/iso14229_1.py)

</details>



This page explains the essential terminology and concepts used throughout Caring Caribou. Understanding these concepts is necessary to effectively use the tool for automotive security exploration and diagnostics.

For information about the overall system architecture, see [System Architecture](#1.1). For details on specific module implementations, see [Module Reference](#4).

## CAN Bus Fundamentals

Controller Area Network (CAN) is the primary communication protocol used in modern vehicles. Caring Caribou is designed to interact with CAN buses for security testing and diagnostics.

### Arbitration IDs

Every message on a CAN bus is identified by an **Arbitration ID** (also called CAN ID), which serves multiple purposes:
- Uniquely identifies the message type
- Determines message priority (lower IDs have higher priority)
- Controls which ECUs will process the message

In automotive diagnostics, Arbitration IDs typically come in pairs:
- **Client/Request Arbitration ID**: Used when sending requests to an ECU
- **Server/Response Arbitration ID**: Used by the ECU when responding to requests

```mermaid
graph LR
    A["Client<br>(Caring Caribou)"] -->|"Request using<br>Client Arb ID"| B["ECU<br>(Server)"]
    B -->|"Response using<br>Server Arb ID"| A
```

Caring Caribou supports both standard (11-bit) and extended (29-bit) arbitration IDs, defined as constants in the code:

```
ARBITRATION_ID_MIN = 0x000
ARBITRATION_ID_MAX = 0x7FF (standard format)
ARBITRATION_ID_MAX_EXTENDED = 0x1FFFFFFF (extended format)
```

Sources: [caringcaribou/modules/uds.py:9-10]()

### CAN Message Structure

A standard CAN message consists of:
- Arbitration ID: Identifies the message type (11 or 29 bits)
- Data Length Code (DLC): Number of data bytes (0-8)
- Data Field: Up to 8 bytes of data payload
- Additional control fields (CRC, ACK, etc.)

For messages longer than 8 bytes (common in diagnostics), transport protocols such as ISO-TP are used to segment and reassemble the data.

## Diagnostic Protocol Hierarchy

Caring Caribou implements a layered approach to vehicle diagnostics, with each layer building on the one below it.

```mermaid
graph TD
    CAN["CAN Bus Interface"] --> CanActions["can_actions.py<br>Low-level CAN operations"]
    CanActions --> ISOTP["iso15765_2.py<br>ISO-TP Transport Protocol"]
    ISOTP --> UDS["iso14229_1.py<br>UDS Protocol Implementation"]
    
    UDS --> DiagnosticModules["Diagnostic Modules"]
    DiagnosticModules --> UDSModule["UDS Module"]
    DiagnosticModules --> DoIPModule["DoIP Module"]
    DiagnosticModules --> XCPModule["XCP Module"]
    
    CanActions --> DirectModules["Direct CAN Modules"]
    DirectModules --> FuzzerModule["Fuzzer Module"]
    DirectModules --> DumpModule["Dump Module"]
    DirectModules --> SendModule["Send Module"]
    DirectModules --> ListenerModule["Listener Module"]
```

Sources: [caringcaribou/utils/iso14229_1.py:221-564](), [README.md:116-131]()

### ISO 15765-2 (ISO-TP)

ISO-TP is a transport protocol that allows sending messages longer than 8 bytes over CAN by:
- Segmenting long messages into multiple CAN frames
- Reassembling these frames at the receiving end
- Handling flow control between sender and receiver

Caring Caribou implements ISO-TP in `iso15765_2.py`, which provides the foundation for higher-level diagnostic protocols.

Sources: [README.md:130-131]()

### ISO 14229-1 (UDS)

Unified Diagnostic Services (UDS) is a standardized protocol that defines services for vehicle diagnostics. In Caring Caribou, UDS is implemented in `iso14229_1.py` and provides the following capabilities:

- Reading and writing data by identifier
- Accessing ECU memory
- Controlling diagnostic sessions
- Securing access to protected functions
- Resetting ECUs
- Maintaining diagnostic connections

Sources: [caringcaribou/utils/iso14229_1.py:221-564](), [README.md:127-128]()

## Diagnostic Services

UDS organizes functionality into services, each identified by a Service ID (SID).

### Key UDS Services

```mermaid
graph TD
    UDS["UDS Services"] --> DSC["DiagnosticSessionControl<br>0x10"]
    UDS --> ER["ECUReset<br>0x11"]
    UDS --> RDBI["ReadDataByIdentifier<br>0x22"]
    UDS --> RMBA["ReadMemoryByAddress<br>0x23"]
    UDS --> SA["SecurityAccess<br>0x27"]
    UDS --> WDBI["WriteDataByIdentifier<br>0x2E"]
    UDS --> WMBA["WriteMemoryByAddress<br>0x3D"]
    UDS --> TP["TesterPresent<br>0x3E"]
    
    classDef default font-family:monospace;
```

Sources: [caringcaribou/utils/iso14229_1.py:74-103](), [caringcaribou/modules/uds.py:14-44]()

Caring Caribou defines these service IDs in the `ServiceID` class and provides human-readable names in the `UDS_SERVICE_NAMES` dictionary.

### Response Handling

When a service is requested, the ECU responds in one of two ways:

1. **Positive Response**: Service ID + 0x40 (e.g., response to 0x22 begins with 0x62)
2. **Negative Response**: Begins with 0x7F, followed by the requested service ID and a Negative Response Code (NRC)

```mermaid
graph LR
    subgraph "Request Message"
        SID["Service ID<br>(e.g., 0x22)"] --- Parameters["Service Parameters<br>(e.g., Data Identifier 0x1234)"]
    end
    
    subgraph "Positive Response"
        SIDPOS["Service ID + 0x40<br>(e.g., 0x62)"] --- ResponseData["Response Data<br>(e.g., DID value)"]
    end
    
    subgraph "Negative Response"
        NR["0x7F"] --- ReqSID["Requested Service ID<br>(e.g., 0x22)"] --- NRC["Negative Response Code<br>(e.g., 0x31: Request Out of Range)"]
    end
    
    Request["Request"] --> |"ECU processes"| Response["Response"]
    Response --> |"Success"| PosResponse["Positive Response"]
    Response --> |"Failure"| NegResponse["Negative Response"]
```

Sources: [caringcaribou/utils/iso14229_1.py:296-319](), [caringcaribou/modules/uds.py:144-154]()

### Negative Response Codes

Caring Caribou defines common negative response codes in the `NegativeResponseCodes` class:

| Code  | Name                                     | Meaning                                      |
|-------|-----------------------------------------|---------------------------------------------|
| 0x11  | SERVICE_NOT_SUPPORTED                   | The requested service is not implemented     |
| 0x12  | SUB_FUNCTION_NOT_SUPPORTED             | The requested sub-function is not supported  |
| 0x13  | INCORRECT_MESSAGE_LENGTH_OR_INVALID_FORMAT | The request format was invalid              |
| 0x22  | CONDITIONS_NOT_CORRECT                 | Current conditions prevent execution         |
| 0x33  | SECURITY_ACCESS_DENIED                 | Security access required but not granted     |
| 0x35  | INVALID_KEY                            | Security key is incorrect                    |
| 0x78  | REQUEST_CORRECTLY_RECEIVED_RESPONSE_PENDING | Response will be sent later                 |

Sources: [caringcaribou/utils/iso14229_1.py:12-71](), [caringcaribou/modules/uds.py:47-93]()

## Diagnostic Sessions

Diagnostic sessions define the operational context for diagnostic communication. Different sessions provide access to different services.

### Session Types

The `DiagnosticSessionControl` service (0x10) allows switching between different session types:

| Session Type | Value | Description |
|--------------|-------|-------------|
| DEFAULT_SESSION | 0x01 | Basic diagnostic capabilities |
| PROGRAMMING_SESSION | 0x02 | Used for ECU programming/flashing |
| EXTENDED_DIAGNOSTIC_SESSION | 0x03 | Advanced diagnostic functions |
| SAFETY_SYSTEM_DIAGNOSTIC_SESSION | 0x04 | Safety-critical systems diagnostics |

Many services and functions are only available in specific session types, and the availability varies by manufacturer and ECU.

Sources: [caringcaribou/utils/iso14229_1.py:119-132]()

## Security Access Mechanism

Many sensitive operations (like writing to memory or accessing protected functions) require security access. UDS implements a challenge-response mechanism for authentication.

### Seed-Key Exchange

```mermaid
sequenceDiagram
    participant Client as "Caring Caribou"
    participant ECU as "ECU"
    
    Client->>ECU: Request Seed (0x27, Level N)
    Note right of ECU: Generate random seed
    ECU->>Client: Seed Value (0x67, Level N, Seed)
    Note left of Client: Calculate key from seed<br>using secret algorithm
    Client->>ECU: Send Key (0x27, Level N+1, Key)
    
    alt Key Valid
        ECU->>Client: Positive Response (0x67, Level N+1)
        Note over Client,ECU: Security Access Granted
    else Key Invalid
        ECU->>Client: Negative Response (0x7F, 0x27, 0x35)
        Note over Client,ECU: Access Denied
    end
```

The security levels are defined in pairs:
- Odd numbers (0x01, 0x03, etc.) are used for requesting seeds
- Even numbers (0x02, 0x04, etc.) are used for sending the corresponding key

Caring Caribou can evaluate security seed randomness through the `security_seed` command and the `uds_fuzz` module.

Sources: [caringcaribou/utils/iso14229_1.py:150-205](), [caringcaribou/modules/uds.py:702-752]()

## Discovery and Enumeration

A key feature of Caring Caribou is its ability to discover and enumerate diagnostic capabilities.

### UDS Discovery

The `discovery` command scans for ECUs supporting diagnostic services by sending session control messages to different arbitration IDs and analyzing responses.

```mermaid
graph TD
    Start["Start Discovery"] --> DefineCAN["Define CAN ID Range<br>min_id to max_id"]
    DefineCAN --> SendDSC["Send DiagnosticSessionControl<br>to each potential CAN ID"]
    SendDSC --> CheckResponse["Check for valid responses"]
    CheckResponse --> Verify["Verify response<br>(optional)"]
    Verify --> Output["Output client/server ID pairs"]
```

Sources: [caringcaribou/modules/uds.py:157-324]()

### Service and Sub-function Discovery

Once a diagnostic-capable ECU is identified, Caring Caribou can:

1. Enumerate supported services using the `services` command
2. Discover supported sub-functions for specific services using the `subservices` command
3. Dump Data Identifiers (DIDs) using the `dump_dids` command
4. Read memory using the `read_mem` command

This enumeration helps identify potential security vulnerabilities and diagnostic capabilities.

Sources: [caringcaribou/modules/uds.py:359-417](), [caringcaribou/modules/uds.py:435-501](), [caringcaribou/modules/uds.py:1068-1144]()

## Maintaining Diagnostic Connection

Many ECUs require a periodic signal to maintain an active diagnostic session.

### Tester Present

The `TesterPresent` service (0x3E) tells the ECU that the diagnostic tool is still connected. Caring Caribou can send these messages automatically using the `testerpresent` command.

Without TesterPresent messages, most ECUs will time out an active diagnostic session and revert to the default session after a period of inactivity.

Sources: [caringcaribou/modules/uds.py:543-600]()

## Integration with Other Diagnostic Protocols

While UDS is the primary focus, Caring Caribou also supports other diagnostic protocols:

### XCP (Universal Measurement and Calibration Protocol)

Used for calibration, measurement, and memory access. The `xcp` module provides:
- ECU discovery
- Information retrieval
- Memory dumping

### DoIP (Diagnostics over Internet Protocol)

A diagnostic protocol that operates over Ethernet networks instead of directly on CAN. The `doip` module provides similar functionality to the UDS module but over TCP/IP.

Sources: [README.md:99-105](), [README.md:88-98]()

## Fuzzing and Security Testing

Caring Caribou includes several modules for security testing:

### General CAN Fuzzing

The `fuzzer` module can:
- Send random CAN messages
- Brute force all possible messages matching a bit mask
- Mutate specific parts of a message
- Replay and identify messages causing specific events

### UDS-specific Fuzzing

The `uds_fuzz` module focuses on UDS security testing:
- Seed randomness evaluation
- Delay fuzzing for weak randomness implementations

These tools help identify potential vulnerabilities in the ECU's implementation of diagnostic services.

Sources: [README.md:58-65](), [README.md:81-86]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/howtoinstall.md](documentation/howtoinstall.md)

</details>



This document provides instructions for installing and configuring Caring Caribou, an automotive security testing tool for CAN bus networks. It covers the required dependencies, operating system preparation, and configuration of the CAN interface necessary to use the tool.

For troubleshooting installation issues, see the [Troubleshooting](#2.1) page.

## Installation Methods

There are two primary methods to install Caring Caribou:

```mermaid
graph TD
    A["Caring Caribou Installation"] --> B["Method 1: setup.py Install"]
    A --> C["Method 2: Manual Installation"]
    
    B --> D["Installs:<br>- caringcaribou package<br>- python-can dependency"]
    
    C --> E["1. CAN Interface Setup"]
    C --> F["2. Python-Can Installation"]
    C --> G["3. Python-Can Configuration"]
```

*Diagram: Caring Caribou Installation Methods Overview*

Sources: [documentation/howtoinstall.md:3-6]()

## Installing with setup.py

The most straightforward installation method uses the provided setup script:

1. Clone the repository or download the source code
2. Navigate to the root directory of Caring Caribou
3. Run the following command:

```
python setup.py install
```

This installs Caring Caribou and its dependencies (including python-can). After installation, you still need to configure your CAN interface as described in the Configuration section below.

Sources: [documentation/howtoinstall.md:3-6]()

## Manual Installation

### Linux Installation

Setting up Caring Caribou on Linux involves configuring the USB-to-CAN device and installing Python-Can.

#### USB-to-CAN Setup

```mermaid
graph TD
    A["USB-to-CAN Setup Process"] --> B["1. Install Linux<br>with kernel ≥ 3.4"]
    B --> C["2. Connect USB-to-CAN<br>device to computer"]
    C --> D["3. Load CAN module<br>sudo modprobe can"]
    D --> E["4. Configure CAN interface<br>sudo ip link set can0 up type can bitrate 500000"]
    E --> F["5. can0 becomes available<br>as network interface"]
```

*Diagram: USB-to-CAN Device Setup Workflow*

Follow these steps to set up the USB-to-CAN interface:

1. Ensure you have a Linux distribution with kernel version 3.4 or newer (e.g., Ubuntu)
2. Connect your USB-to-CAN device to a USB port (PEAK PCAN-USB is recommended)
3. Load the CAN kernel module (required after each reboot):
   ```
   sudo modprobe can
   ```
4. Set up the CAN device (required after each reboot):
   ```
   sudo ip link set can0 up type can bitrate 500000
   ```
   **Note:** The bitrate may differ between CAN buses. Adjust accordingly based on your vehicle's specifications.
5. The CAN interface `can0` should now appear as a normal network interface

Sources: [documentation/howtoinstall.md:8-26]()

#### Installing Python-Can

```mermaid
graph TD
    A["Python-Can Installation"] --> B["1. Install pip<br>package manager"]
    B --> C["2. Install python-can<br>pip install python-can"]
    C --> D["3. Verify installation<br>import can in Python console"]
```

*Diagram: Python-Can Installation Process*

To install and verify Python-Can:

1. Install pip (Python package manager) if not already available
2. Install Python-Can by running:
   ```
   pip install python-can
   ```
3. Verify the installation by running Python and importing the can module:
   ```python
   $ python
   >>> import can
   >>> 
   ```
   If no error occurs, the installation is successful.

Sources: [documentation/howtoinstall.md:28-42]()

### Windows Installation

For Windows, the recommended approach is to use a virtual machine with Linux:

1. Install a VM hypervisor such as VMware Player or VirtualBox
2. Create a Linux virtual machine
3. Follow the Linux installation steps outlined above

Direct Windows installation is not officially supported in the documentation.

Sources: [documentation/howtoinstall.md:59-61]()

## Configuration

After installation, you need to configure Python-Can to use your CAN interface:

1. Create or edit the Python-Can configuration file at `~/.canrc`
2. Add the following content to specify the socketcan interface:
   ```
   [default]
   interface = socketcan
   channel = can0
   ```

This configuration tells Python-Can to use the socketcan driver with the can0 interface, which will be used by all Caring Caribou modules.

Sources: [documentation/howtoinstall.md:44-51]()

## Installation Verification

To verify that Caring Caribou is correctly installed and configured, run:

```
caringcaribou dump
```

If CAN packets are displayed, the installation was successful and your system is properly communicating with the CAN bus.

Sources: [documentation/howtoinstall.md:52-57]()

## System Integration Architecture

The following diagram illustrates how the installed components integrate with the Caring Caribou system architecture:

```mermaid
graph TD
    User([User]) --> CC["caringcaribou.py<br>(Main Entry Point)"]
    CC --> ML["ModuleLoader"]
    ML --> Modules["UDS/DoIP/XCP/Fuzzer/etc.<br>(Tool Modules)"]
    
    Modules --> CA["can_actions.py<br>(CAN Abstraction)"]
    CA --> PC["python-can Library<br>(import can)"]
    PC --> SI["SocketCAN Interface<br>(~/.canrc: interface=socketcan,<br>channel=can0)"]
    SI --> LK["Linux Kernel CAN<br>(modprobe can)"]
    LK --> HW["USB-to-CAN Hardware<br>(e.g., PEAK PCAN-USB)"]
    HW --> VCB["Vehicle CAN Bus"]
```

*Diagram: Caring Caribou System Integration Architecture*

This installation establishes a complete communication path from the Caring Caribou application to the vehicle's CAN bus. The diagram shows how the installed components relate to the codebase structure:

1. User interacts with `caringcaribou.py` (main script)
2. The ModuleLoader dynamically loads the requested module
3. Modules use `can_actions.py` for standardized CAN communication
4. `can_actions.py` uses the Python-Can library we installed
5. Python-Can uses the SocketCAN interface configured in `~/.canrc`
6. SocketCAN communicates with the Linux kernel CAN drivers
7. The kernel drivers communicate with the hardware device
8. The hardware device connects to the vehicle's CAN bus

Sources: [documentation/howtoinstall.md]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/doip.md](documentation/doip.md)
- [documentation/howtoinstall.md](documentation/howtoinstall.md)
- [documentation/troubleshooting.md](documentation/troubleshooting.md)

</details>



This page provides solutions to common installation and configuration issues encountered when setting up and using Caring Caribou. For information about installation procedures, see [Installation](#2).

## Common Issues

### Missing python-can Module

#### Symptoms
When running `caringcaribou`, you receive the following error:
```
Traceback (most recent call last):
  File "caringcaribou", line 5, in <module>
    import can
ImportError: No module named can
```

#### Solution
Install the python-can module using pip:
```
pip install python-can
```

If you're using Python 3 specifically, you may need to use:
```
pip3 install python-can
```

Sources: [documentation/troubleshooting.md:48-58]()

### Missing Default Configuration File for python-can

#### Symptoms
Running Caring Caribou with the interface specified via `-i` produces this error:
```
NotImplementedError: Invalid CAN Bus Type - None
```

#### Solution
Create a `.canrc` configuration file in your home directory with the following content:
```
[default]
interface = socketcan
channel = can0
```

For more information about python-can configuration, visit the [python-can documentation](https://python-can.readthedocs.io/en/master/configuration.html).

Sources: [documentation/troubleshooting.md:6-22]()

### Inactive CAN Interface

#### Symptoms
When attempting to run a module with an interface specified through `-i`, you see:
```
IOError: [Errno 19] No such device. This might be caused by an invalid or inactive CAN interface.
```

#### Solution
You need to activate your CAN interface. This must be done after each system reboot.

For physical CAN interfaces (the bit rate may need adjustment for your specific CAN bus):
```
sudo modprobe can
sudo ip link set can0 up type can bitrate 500000
```

For virtual CAN interfaces (useful for testing):
```
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set vcan0 up
```

Sources: [documentation/troubleshooting.md:24-46](), [documentation/howtoinstall.md:17-24]()

### DoIP Module Dependencies Missing

#### Symptoms
When trying to use the DoIP module, you encounter errors related to missing modules.

#### Solution
The DoIP module requires additional packages that support Python 3.6+. Install them with:
```
pip install doipclient udsoncan
```

If your system uses Python 2 as the default interpreter, you may need to use:
```
pip3 install doipclient udsoncan
```

And make sure to run Caring Caribou using Python 3:
```
python3 caringcaribou.py doip [options]
```

Sources: [documentation/doip.md:1-4]()

## Troubleshooting Flowchart

Below is a diagnostic flowchart to help identify and resolve common issues:

```mermaid
flowchart TD
    Start["Start Troubleshooting"] --> Run["Run caringcaribou command"]
    Run --> Error{"Error encountered?"}
    
    Error -- "Import Error: No module named can" --> MissingCan["Missing python-can module"]
    MissingCan --> InstallCan["Run: pip install python-can"]
    InstallCan --> Run
    
    Error -- "Invalid CAN Bus Type - None" --> MissingConfig["Missing .canrc configuration"]
    MissingConfig --> CreateConfig["Create ~/.canrc file with\ninterface and channel settings"]
    CreateConfig --> Run
    
    Error -- "No such device" --> InactiveCAN["Inactive CAN interface"]
    InactiveCAN --> SetupCAN["Set up CAN interface:\nsudo ip link set canX up\ntype can bitrate XXXXXX"]
    SetupCAN --> Run
    
    Error -- "DoIP module errors" --> MissingDoIP["Missing DoIP dependencies"]
    MissingDoIP --> InstallDoIP["Run: pip install doipclient udsoncan"]
    InstallDoIP --> Run
    
    Error -- "Other error" --> CheckDocs["Check documentation for\nspecific module requirements"]
    CheckDocs --> Run
    
    Error -- "No" --> Success["Caring Caribou running successfully"]
```

Sources: [documentation/troubleshooting.md:1-59](), [documentation/doip.md:1-4]()

## System Component Interactions

This diagram shows how the CAN interface configuration relates to Caring Caribou's components:

```mermaid
graph TD
    User(["User"]) --> CLI["caringcaribou.py\nCommand Line Interface"]
    
    CLI --> ModuleLoader["Module Loader"]
    
    ModuleLoader --> Modules["Functional Modules\n(UDS, Fuzzer, DoIP, etc.)"]
    
    Modules --> Utils["Utility Layer\n(can_actions.py, iso14229_1.py, etc.)"]
    
    Utils --> PythonCAN["python-can Library"]
    
    PythonCAN --> CANRCConfig[".canrc Configuration\nDefines interface and channel"]
    
    CANRCConfig --> CANInterface["CAN Interface\n(e.g., socketcan, can0)"]
    
    CANInterface --> Hardware["Physical/Virtual\nCAN Hardware"]
    
    subgraph "Common Issues"
        Issue1["Missing python-can\n(Import Error)"]
        Issue2["Missing .canrc\n(Invalid CAN Bus Type)"]
        Issue3["Inactive Interface\n(No such device)"]
    end
    
    Issue1 -.-> PythonCAN
    Issue2 -.-> CANRCConfig
    Issue3 -.-> CANInterface
```

Sources: [documentation/troubleshooting.md:1-59](), [documentation/howtoinstall.md:4-57]()

## Environment Setup Verification

The following table shows the recommended verification steps to ensure your environment is correctly set up:

| Verification Step | Command | Expected Outcome |
|-------------------|---------|------------------|
| Check python-can installation | `python -c "import can; print('Success')"` | Prints "Success" |
| Verify CAN interface status | `ip link show can0` | Shows "UP" if active |
| Check .canrc configuration | `cat ~/.canrc` | Shows interface and channel settings |
| Test basic functionality | `caringcaribou dump` | Displays CAN traffic if everything is working |

Sources: [documentation/howtoinstall.md:52-57](), [documentation/troubleshooting.md:1-59]()

## Additional Troubleshooting Tips

### Linux Permissions

If you encounter permission issues when accessing the CAN interface, ensure your user has the necessary permissions:

```
sudo usermod -a -G dialout $USER
```

You may need to log out and log back in for these changes to take effect.

### Windows Users

The simplest solution for Windows users is to use a virtual machine with Linux installed. This avoids compatibility issues with CAN hardware on Windows.

```
1. Install a VM hypervisor (VMware Player or VirtualBox)
2. Install a Linux distribution (Ubuntu recommended)
3. Follow the Linux installation instructions
```

Sources: [documentation/howtoinstall.md:59-61]()

### Hardware Compatibility

Caring Caribou has been tested with the following CAN hardware:
- PEAK PCAN-USB
- Other socketcan-compatible interfaces

If using different hardware, ensure it is compatible with socketcan or adjust your configuration accordingly.

Sources: [documentation/howtoinstall.md:14]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [caringcaribou/caringcaribou.py](caringcaribou/caringcaribou.py)
- [documentation/howtouse.md](documentation/howtouse.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document explains how to use the command line interface (CLI) of Caring Caribou, a modular automotive security exploration tool. It covers the command structure, options, module system, and execution flow. For specific module functionality, refer to the [Module Reference](#4).

## Command Structure

Caring Caribou uses a modular command structure where each functional capability is implemented as a separate module. The basic command structure is:

```
caringcaribou [options] module [module_args]
```

Where:
- `[options]` are global options that apply to all modules
- `module` is the name of the module to run
- `[module_args]` are arguments specific to the selected module

### Command Structure Diagram

```mermaid
flowchart LR
    A["caringcaribou"] --> B["[options]"]
    A --> C["module"]
    C --> D["[module_args]"]
    
    B -- "Examples" --> E["-i can0\n-h/--help"]
    C -- "Examples" --> F["uds\ndump\nfuzzer\nlistener"]
    D -- "Examples" --> G["discovery -min 0x100\nservices 0x7e0 0x7e8"]
```

Sources: [caringcaribou/caringcaribou.py:85-102](), [documentation/howtouse.md:8-34]()

## Global Options

The following global options can be used with any module:

| Option | Description |
|--------|-------------|
| `-i INTERFACE` | Force a specific CAN interface (e.g., 'can0', 'vcan0') |
| `-h, --help` | Display help information |

### Interface Selection

The `-i` option allows you to specify which CAN interface to use for communication. If not specified, Caring Caribou will use the default interface configured in the `.canrc` file.

Example:
```
caringcaribou -i vcan0 uds discovery
```

Sources: [caringcaribou/caringcaribou.py:94-96](), [documentation/howtouse.md:93-98]()

## Module System

Caring Caribou is built on a modular architecture where each module provides specific functionality. Modules are dynamically loaded at runtime based on the command provided.

### Available Modules

The following modules are available in Caring Caribou:

| Module | Description |
|--------|-------------|
| `dcm` | Deprecated diagnostic module (replaced by `uds`) |
| `doip` | Diagnostics over IP module |
| `dump` | CAN traffic capture module |
| `fuzzer` | CAN fuzzing module |
| `listener` | CAN bus monitoring module |
| `send` | Raw CAN message transmission module |
| `test` | System testing module |
| `uds` | Unified Diagnostic Services module |
| `uds_fuzz` | UDS-specific fuzzing module |
| `xcp` | Universal Measurement and Calibration Protocol module |

To see a list of all available modules, run:
```
caringcaribou -h
```

Sources: [caringcaribou/caringcaribou.py:55-67](), [pyproject.toml:33-43](), [setup.py:42-53]()

### Module Loading Mechanism

```mermaid
flowchart TD
    A["caringcaribou.py:main()"] --> B["parse_arguments()"]
    B --> C["Get module name"]
    C --> D["available_modules_dict()"]
    D --> E["load_module(module_name)"]
    E --> F["importlib.import_module(full_module_name)"]
    F --> G["cc_mod.module_main(module_args)"]
    
    H["Module Search Path"] --> D
    
    H -- "Registered in" --> I["pyproject.toml\nsetup.py"]
    
    subgraph "Module Execution"
        G
    end
```

Sources: [caringcaribou/caringcaribou.py:104-120](), [caringcaribou/caringcaribou.py:123-154]()

## Command Execution Flow

When you run a Caring Caribou command, the following sequence of operations occurs:

```mermaid
sequenceDiagram
    participant User
    participant CC as "caringcaribou.py"
    participant Parser as "parse_arguments()"
    participant ModuleLoader as "load_module()"
    participant Module
    participant CAN as "CAN Interface"
    
    User->>CC: caringcaribou [options] module [module_args]
    CC->>Parser: Parse command line arguments
    Parser-->>CC: Return parsed arguments
    
    alt Interface specified
        CC->>CC: Set can_actions.DEFAULT_INTERFACE
    end
    
    CC->>ModuleLoader: Load specified module
    ModuleLoader-->>CC: Return loaded module
    
    CC->>Module: Execute module_main(module_args)
    
    Module->>CAN: Interact with CAN bus
    CAN-->>Module: Return CAN messages
    
    Module-->>CC: Return results
    CC-->>User: Display output
```

Sources: [caringcaribou/caringcaribou.py:123-154]()

## Using the Help System

Each module has its own help information that can be accessed by adding the `-h` or `--help` flag after the module name:

```
caringcaribou module -h
```

For subcommands within modules, you can request help for the specific subcommand:

```
caringcaribou module subcommand -h
```

Example:
```
caringcaribou send -h
caringcaribou send message -h
```

Sources: [documentation/howtouse.md:36-91]()

## Module Argument Structure

Most modules follow a command pattern where the module name is followed by a subcommand and then subcommand-specific options:

```
caringcaribou module subcommand [options]
```

Example:
```
caringcaribou uds discovery -min 0x100 -max 0x200
caringcaribou send message 0x7a0#c0.ff.ee.00.11.22.33.44
```

Sources: [documentation/howtouse.md:62-67](), [documentation/howtouse.md:80-91]()

## Error Handling

Caring Caribou includes error handling for common issues:

| Error Type | Possible Cause | Solution |
|------------|----------------|----------|
| `CanInterfaceNotImplementedError` | Missing `.canrc` configuration file | Create a proper `.canrc` file in your home directory |
| `CanError` | Issue with CAN interface | Check CAN interface status and configuration |
| `IOError` with "No such device" | Invalid or inactive CAN interface | Ensure the specified interface exists and is up |

Sources: [caringcaribou/caringcaribou.py:140-152]()

## Setting Up a Virtual CAN Bus

For testing without physical hardware, you can use a virtual CAN bus:

```
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set vcan0 up
```

You can then use this virtual interface with Caring Caribou:

```
caringcaribou -i vcan0 listener
```

Sources: [documentation/howtouse.md:100-106]()

## Example Usage Scenarios

### Basic Reconnaissance

1. Identify active arbitration IDs:
   ```
   caringcaribou listener
   ```

2. Discover UDS-enabled ECUs:
   ```
   caringcaribou uds discovery -min 0x100
   ```

3. Scan for supported services on a specific ECU:
   ```
   caringcaribou uds services 0x7e0 0x7e8
   ```

4. Discover XCP-enabled ECUs:
   ```
   caringcaribou xcp discovery -min 0x100
   ```

Sources: [documentation/howtouse.md:121-251]()

## Configuration File

Caring Caribou uses python-can's configuration system. If you encounter an error about missing interface configuration, create a `.canrc` file in your home directory:

```
[default]
interface = socketcan
channel = can0
```

Replace `socketcan` and `can0` with your interface type and channel name if different.

Sources: [caringcaribou/caringcaribou.py:45-52]()

---

# Page: Module Reference

# Module Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of all available modules in Caring Caribou, explaining their purpose, functionality, and integration within the system architecture. It serves as a reference guide for understanding the capabilities provided by each module and their role in the overall system. For detailed documentation on individual modules, refer to their dedicated pages linked throughout this document.

## Module System Architecture

Caring Caribou employs a modular architecture that allows for easy extension and customization. The system's main entry point is `caringcaribou.py`, which dynamically loads modules from the `caringcaribou/modules` directory.

```mermaid
graph TD
    subgraph "Module System"
        CC["caringcaribou.py<br>Main Entry Point"]
        ML["Module Loader"]
        
        CC --> ML
        
        ML --> MOD1["UDS Module<br>(uds.py)"]
        ML --> MOD2["Fuzzer Module<br>(fuzzer.py)"]
        ML --> MOD3["UDS Fuzzer Module<br>(uds_fuzz.py)"]
        ML --> MOD4["Dump Module<br>(dump.py)"]
        ML --> MOD5["Send Module<br>(send.py)"]
        ML --> MOD6["DoIP Module<br>(doip.py)"]
        ML --> MOD7["XCP Module<br>(xcp.py)"]
        ML --> MOD8["DCM Module<br>(dcm.py)"]
        ML --> MOD9["Listener Module<br>(listener.py)"]
        ML --> MOD10["Test Module<br>(test.py)"]
    end
    
    subgraph "Utilities"
        UTIL1["can_actions.py"]
        UTIL2["iso14229_1.py"]
        UTIL3["iso15765_2.py"]
        UTIL4["common.py"]
        UTIL5["constants.py"]
    end
    
    MOD1 --> UTIL1
    MOD1 --> UTIL2
    MOD2 --> UTIL1
    MOD3 --> UTIL1
    MOD3 --> UTIL2
    MOD4 --> UTIL1
    MOD5 --> UTIL1
    MOD6 --> UTIL1
    MOD6 --> UTIL2
    MOD7 --> UTIL1
    MOD8 --> UTIL1
    MOD8 --> UTIL2
    MOD9 --> UTIL1
    
    UTIL2 --> UTIL3
```

Sources: [README.md:33-38]()

## Module Integration with CAN Interface

Each module interacts with the CAN bus through a common interface provided by the utilities. The following diagram illustrates how modules interface with the CAN bus:

```mermaid
graph TD
    subgraph "Modules"
        M1["UDS Module"]
        M2["Fuzzer Module"]
        M3["UDS Fuzzer Module"]
        M4["Dump Module"]
        M5["Send Module"]
        M6["DoIP Module"]
        M7["XCP Module"]
        M8["DCM Module"]
        M9["Listener Module"]
    end
    
    subgraph "Utility Layer"
        CA["can_actions.py<br>CAN Bus Interface"]
        ISO1["iso14229_1.py<br>UDS Protocol"]
        ISO2["iso15765_2.py<br>ISO-TP Protocol"]
    end
    
    CAN["Physical CAN Bus"]
    
    M1 --> ISO1
    M3 --> ISO1
    M6 --> ISO1
    M8 --> ISO1
    
    ISO1 --> ISO2
    ISO2 --> CA
    
    M2 --> CA
    M4 --> CA
    M5 --> CA
    M7 --> CA
    M9 --> CA
    
    CA --> CAN
```

Sources: [README.md:115-131]()

## Module Execution Flow

When a user invokes a Caring Caribou command, the following sequence occurs:

```mermaid
sequenceDiagram
    actor User
    participant Main as "caringcaribou.py"
    participant ML as "Module Loader"
    participant Module as "Specific Module"
    participant Utils as "Utility Functions"
    participant CAN as "CAN Interface"
    
    User->>Main: caringcaribou [options] module [args]
    Main->>Main: Parse arguments
    Main->>Main: Configure interface
    Main->>ML: Load module
    ML->>Main: Return loaded module
    Main->>Module: Call module_main(args)
    
    Module->>Utils: Use shared utilities
    Utils->>CAN: Interact with CAN bus
    CAN-->>Utils: Return CAN messages
    Utils-->>Module: Process data
    Module-->>Main: Return results
    Main-->>User: Display output
```

Sources: [README.md:33-38]()

## Module Categories

Caring Caribou modules can be categorized by their primary functionality:

| Category | Modules | Purpose |
|----------|---------|---------|
| Information Gathering | Dump, Listener | Capture and analyze CAN traffic |
| Message Transmission | Send | Send raw CAN messages or replay captured traffic |
| Security Testing | Fuzzer, UDS Fuzzer | Generate test cases to identify vulnerabilities |
| Diagnostic Protocols | UDS, DoIP, XCP, DCM (deprecated) | Interact with automotive diagnostic services |
| System Testing | Test | Run automated test suites |

Sources: [README.md:40-114]()

## Available Modules

### UDS Module

The Universal Diagnostic Services (UDS) module provides functionality for discovering and interacting with ECUs supporting ISO 14229-1 diagnostic services.

**Key capabilities:**
- ECU discovery
- Service and subservice enumeration
- ECU reset
- Session management (tester present)
- Security access (seed/key exchange)
- Data identifier (DID) dumping
- Memory reading
- Automated diagnostic scanning

For detailed documentation, see [UDS Module](#4.1).

Sources: [README.md:67-79]()

### Fuzzer Module

The Fuzzer module provides various methods for CAN bus fuzzing, which can be used to identify potential vulnerabilities.

**Key capabilities:**
- Random message generation
- Brute force message generation
- Message mutation
- Fuzzing session replay
- Event identification

For detailed documentation, see [Fuzzer Module](#4.2).

Sources: [README.md:58-65]()

### UDS Fuzzer Module

Specialized fuzzing module for UDS security testing, focusing on security seed randomness evaluation.

**Key capabilities:**
- Security seed randomness fuzzing
- Delay fuzzing for weak randomness implementations

For detailed documentation, see [UDS Fuzzer Module](#4.3).

Sources: [README.md:81-86]()

### Dump Module

The Dump module captures CAN traffic and outputs it to the terminal or a file for analysis.

**Key capabilities:**
- Raw CAN traffic monitoring
- Traffic logging and file output

For detailed documentation, see [Dump Module](#4.4).

Sources: [README.md:43-46]()

### Send Module

The Send module allows for manual transmission of CAN messages from the command line or replay of previously captured traffic.

**Key capabilities:**
- Raw message transmission
- Dump file replay

For detailed documentation, see [Send Module](#4.5).

Sources: [README.md:48-51]()

### DoIP Module

The Diagnostics over Internet Protocol (DoIP) module implements ISO 13400-2 services, allowing diagnostic communication over IP networks.

**Key capabilities:**
- ECU discovery
- Service enumeration
- ECU reset
- Security seed requests
- Session management (tester present)
- DID dumping
- Security seed randomness fuzzing

For detailed documentation, see [DoIP Module](#4.6).

Sources: [README.md:88-98]()

### XCP Module

The Universal Measurement and Calibration Protocol (XCP) module provides functionality for interacting with ECUs supporting the XCP protocol.

**Key capabilities:**
- ECU discovery
- Basic information retrieval
- Memory dumping

For detailed documentation, see [XCP Module](#4.7).

Sources: [README.md:100-105]()

### DCM Module (Deprecated)

The Diagnostics Control Module provides legacy diagnostic functionality. This module has been replaced by the UDS module.

For detailed documentation, see [DCM Module](#4.8).

Sources: [README.md:107-110]()

### Listener Module

The Listener module lists all distinct arbitration IDs being used on the CAN bus, helping to identify active ECUs and message patterns.

For more information, see [Listener module](#4.9).

Sources: [README.md:53-56]()

### Test Module

The Test module runs automated test suites for Caring Caribou, useful for development and validation.

Sources: [README.md:112-114]()

## Module Dependency Structure

The following diagram illustrates the dependency structure between modules and utility components:

```mermaid
graph TD
    subgraph "Diagnostic Protocol Modules"
        UDS["UDS Module"]
        DOIP["DoIP Module"]
        XCP["XCP Module"]
        DCM["DCM Module<br>(deprecated)"]
    end
    
    subgraph "Testing Modules"
        FUZZER["Fuzzer Module"]
        UDS_FUZZER["UDS Fuzzer Module"]
    end
    
    subgraph "Data Handling Modules"
        DUMP["Dump Module"]
        SEND["Send Module"]
        LISTENER["Listener Module"]
    end
    
    subgraph "Core Utilities"
        CAN_ACTIONS["can_actions.py"]
        ISO14229["iso14229_1.py"]
        ISO15765["iso15765_2.py"]
        COMMON["common.py"]
        CONSTANTS["constants.py"]
    end
    
    UDS --> ISO14229
    DOIP --> ISO14229
    DCM --> ISO14229
    UDS_FUZZER --> ISO14229
    
    ISO14229 --> ISO15765
    ISO15765 --> CAN_ACTIONS
    
    UDS --> CAN_ACTIONS
    DOIP --> CAN_ACTIONS
    XCP --> CAN_ACTIONS
    FUZZER --> CAN_ACTIONS
    UDS_FUZZER --> CAN_ACTIONS
    DUMP --> CAN_ACTIONS
    SEND --> CAN_ACTIONS
    LISTENER --> CAN_ACTIONS
    DCM --> CAN_ACTIONS
    
    ISO14229 --> COMMON
    ISO15765 --> COMMON
    CAN_ACTIONS --> COMMON
    
    ISO14229 --> CONSTANTS
    ISO15765 --> CONSTANTS
    CAN_ACTIONS --> CONSTANTS
```

Sources: [README.md:115-131]()

## Module Command Structure

Each module in Caring Caribou follows a similar command structure pattern, with module-specific subcommands and options:

```mermaid
graph LR
    ROOT["caringcaribou"]
    
    ROOT --> UDS["uds"]
    ROOT --> FUZZER["fuzzer"]
    ROOT --> UDS_FUZZER["uds_fuzz"]
    ROOT --> DUMP["dump"]
    ROOT --> SEND["send"]
    ROOT --> DOIP["doip"]
    ROOT --> XCP["xcp"]
    ROOT --> DCM["dcm"]
    ROOT --> LISTENER["listener"]
    ROOT --> TEST["test"]
    
    UDS --> UDS_DISC["discovery"]
    UDS --> UDS_SERV["services"]
    UDS --> UDS_SUBS["subservices"]
    UDS --> UDS_RESET["ecu_reset"]
    UDS --> UDS_TP["testerpresent"]
    UDS --> UDS_SEC["security_seed"]
    UDS --> UDS_DID["dump_dids"]
    UDS --> UDS_MEM["read_mem"]
    UDS --> UDS_AUTO["auto"]
    
    FUZZER --> FZ_RAND["random"]
    FUZZER --> FZ_BRUTE["brute"]
    FUZZER --> FZ_MUT["mutate"]
    FUZZER --> FZ_REP["replay"]
    FUZZER --> FZ_ID["identify"]
    
    SEND --> SEND_MSG["message"]
    SEND --> SEND_FILE["file"]
```

Sources: [README.md:18-30]()

## Extending with New Modules

Caring Caribou is designed to be easily extended with new modules. The process involves:

1. Creating a Python file with a `module_main(args)` function in the `caringcaribou/modules` directory
2. Adding an entry in `setup.py` under `caringcaribou.modules`
3. Installing the updated package

A template for new modules is available at `caringcaribou/modules/module_template.py`.

Sources: [README.md:141-150]()

---

# Page: UDS Module

# UDS Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [caringcaribou/modules/uds.py](caringcaribou/modules/uds.py)
- [caringcaribou/tests/mock/mock_ecu_uds.py](caringcaribou/tests/mock/mock_ecu_uds.py)
- [caringcaribou/tests/test_module_uds.py](caringcaribou/tests/test_module_uds.py)
- [caringcaribou/utils/iso14229_1.py](caringcaribou/utils/iso14229_1.py)
- [documentation/uds.md](documentation/uds.md)

</details>



The UDS Module provides comprehensive functionality for interacting with automotive ECUs (Electronic Control Units) through the Unified Diagnostic Services (UDS) protocol, standardized as ISO-14229. This module enables security researchers and automotive engineers to discover, interrogate, and communicate with ECUs on a vehicle's CAN bus using diagnostics services.

## 1. Purpose and Scope

The UDS Module is designed to:
- Discover ECUs responding to diagnostic requests
- Identify supported diagnostic services and subservices
- Execute various diagnostic operations (ECU reset, security access, etc.)
- Read diagnostic data and memory from ECUs
- Perform automated scanning of UDS-compatible systems

For related diagnostic protocol implementations, see [DoIP Module](#4.6) and [XCP Module](#4.7).

Sources: [caringcaribou/modules/uds.py:1-1445](), [documentation/uds.md:1-411]()

## 2. UDS Protocol Overview

The UDS protocol follows a client-server model: a client (diagnostic tool) initiates requests to a server (ECU) on a specified arbitration ID, and the server responds on its own arbitration ID. Communication is handled through the ISO-TP transport protocol layer which fragments and reassembles messages that exceed the 8-byte CAN frame limit.

```mermaid
sequenceDiagram
    participant "Client (Tool)" as Client
    participant "Server (ECU)" as ECU
    
    Client->>ECU: Request (Service ID + Parameters)
    Note right of Client: Sent to ECU's request arbitration ID
    ECU->>Client: Response (Service ID + 0x40 + Data/NRC)
    Note left of ECU: Sent to tool's response arbitration ID
```

Title: UDS Communication Flow

Sources: [caringcaribou/utils/iso14229_1.py:221-294](), [documentation/uds.md:5-6]()

## 3. UDS Module Architecture

The UDS module integrates with lower-level protocol implementations and provides various diagnostic functionalities:

```mermaid
graph TD
    subgraph "UDS Module Components"
        Discovery["Discovery<br>uds_discovery()"]
        Services["Service Discovery<br>service_discovery()"]
        SubServices["Subservice Discovery<br>sub_discovery()"]
        Reset["ECU Reset<br>ecu_reset()"]
        TesterPresent["Tester Present<br>tester_present()"]
        SecurityAccess["Security Access<br>request_seed()/send_key()"]
        DumpDIDs["Dump DIDs<br>dump_dids()"]
        ReadMem["Read Memory<br>read_memory()"]
        Auto["Auto Scan<br>auto_wrapper()"]
    end
    
    subgraph "Protocol Implementations"
        ISO14229["ISO-14229-1<br>(UDS Protocol)"]
        ISO15765["ISO-15765-2<br>(ISO-TP Protocol)"]
    end
    
    subgraph "Hardware Interface"
        CanActions["can_actions.py"]
        CANBus["CAN Bus Interface"]
    end
    
    Discovery --> ISO14229
    Services --> ISO14229
    SubServices --> ISO14229
    Reset --> ISO14229
    TesterPresent --> ISO14229
    SecurityAccess --> ISO14229
    DumpDIDs --> ISO14229
    ReadMem --> ISO14229
    Auto --> Discovery
    Auto --> Services
    Auto --> DumpDIDs
    
    ISO14229 --> ISO15765
    ISO15765 --> CanActions
    CanActions --> CANBus
```

Title: UDS Module Architecture and Dependencies

Sources: [caringcaribou/modules/uds.py:117-324](), [caringcaribou/modules/uds.py:327-595](), [caringcaribou/utils/iso14229_1.py:221-294]()

## 4. Core Functionality

### 4.1 Discovery (`uds_discovery`)

The discovery functionality scans arbitration IDs to find ECUs that respond to diagnostic requests:

- Sends Diagnostic Session Control requests to a range of arbitration IDs
- Listens for valid responses
- Optionally verifies discovered IDs by resending requests
- Returns a list of arbitration ID pairs (request and response) for communicating with discovered ECUs

```python
# Usage: Find ECUs responding to diagnostic requests
arb_id_pairs = uds_discovery(min_id=0x100, max_id=0x7FF)
```

Sources: [caringcaribou/modules/uds.py:157-324](), [caringcaribou/modules/uds.py:327-357]()

### 4.2 Service Discovery (`service_discovery`)

Scans for supported UDS services on a specified ECU:

- Sends requests for each possible service ID (0x00-0xFF)
- Identifies services supported by the ECU based on positive responses
- Also identifies services that return negative responses other than "service not supported"

```python
# Usage: Find services supported by an ECU
supported_services = service_discovery(arb_id_request=0x7E0, arb_id_response=0x7E8)
```

Sources: [caringcaribou/modules/uds.py:359-417](), [caringcaribou/modules/uds.py:420-432]()

### 4.3 Subservice Discovery (`sub_discovery`)

Identifies supported subservices for a specific service:

- First establishes an appropriate diagnostic session
- Sends requests for each possible subfunction (0x00-0xFF)
- Returns lists of supported subfunctions and their status codes

```python
# Usage: Find supported subfunctions for a service
subfunctions, status = sub_discovery(arb_id_request=0x7E0, arb_id_response=0x7E8, 
                                    diagnostic=0x03, service=0x10)
```

Sources: [caringcaribou/modules/uds.py:435-501](), [caringcaribou/modules/uds.py:504-526]()

### 4.4 ECU Reset (`ecu_reset`)

Requests an ECU to perform a reset operation:

- Supports various reset types (hard reset, key off/on, soft reset)
- Handles response processing and interpretation
- Returns the full response for further analysis

```python
# Usage: Request an ECU to perform a hard reset
response = ecu_reset(arb_id_request=0x7E0, arb_id_response=0x7E8, reset_type=0x01)
```

Sources: [caringcaribou/modules/uds.py:603-699](), [caringcaribou/utils/iso14229_1.py:508-523]()

### 4.5 Tester Present (`tester_present`)

Sends periodic Tester Present messages to keep a diagnostic session active:

- Configurable message timing
- Optional duration limit
- Support for suppressing positive responses

```python
# Usage: Keep diagnostic session active
tester_present(arb_id_request=0x7E0, delay=0.5, duration=None, suppress_positive_response=True)
```

Sources: [caringcaribou/modules/uds.py:543-600](), [caringcaribou/utils/iso14229_1.py:207-210]()

### 4.6 Security Access

The security access functions implement the seed-key exchange mechanism for accessing protected services:

- `request_seed`: Requests a seed value from the ECU for a specific security level
- `send_key`: Sends a calculated key based on the received seed

```python
# Usage: Perform security access
seed_response = request_seed(arb_id_request=0x7E0, arb_id_response=0x7E8, level=0x01)
key_response = send_key(arb_id_request=0x7E0, arb_id_response=0x7E8, level=0x02, key=[0x11, 0x22, 0x33, 0x44])
```

Sources: [caringcaribou/modules/uds.py:702-847](), [caringcaribou/utils/iso14229_1.py:525-563]()

### 4.7 Dump DIDs (`dump_dids`)

Scans and retrieves values from Data Identifiers (DIDs):

- Scans a configurable range of DIDs (default: 0x0000-0xFFFF)
- Records positive responses with the associated values
- Used to identify supported DIDs and extract their data

This function is not explicitly shown in the provided code snippets, but is referenced in the documentation and tests.

Sources: [caringcaribou/modules/uds.py:850-860](), [documentation/uds.md:247-319]()

### 4.8 Read Memory (`read_memory`)

Reads memory directly from an ECU:

- Specifies memory address and length
- Configurable address and size formats
- Returns the memory content

This function is referenced in the tests but not fully visible in the provided code snippets.

Sources: [caringcaribou/tests/test_module_uds.py:223-248](), [documentation/uds.md:5-17]()

### 4.9 Automated Scan (`auto_wrapper`)

Performs a comprehensive automated scan by combining multiple diagnostics operations:

1. Discovers ECUs responding to diagnostics
2. Identifies supported services for each ECU
3. Dumps available DIDs
4. Enumerates diagnostic session control subfunctions

```python
# This is executed when running the 'auto' command from the CLI
auto_wrapper(args)  # args contains scan parameters
```

Sources: [caringcaribou/modules/uds.py:862-1445]()

## 5. UDS Services Reference

The module supports a comprehensive set of UDS services defined in the ISO-14229-1 standard:

| Service ID | Service Name | Description |
|------------|--------------|-------------|
| 0x10 | DIAGNOSTIC_SESSION_CONTROL | Establishes diagnostic sessions |
| 0x11 | ECU_RESET | Requests ECU restart |
| 0x14 | CLEAR_DIAGNOSTIC_INFORMATION | Clears diagnostic trouble codes |
| 0x19 | READ_DTC_INFORMATION | Reads diagnostic trouble codes |
| 0x22 | READ_DATA_BY_IDENTIFIER | Reads data using identifiers |
| 0x23 | READ_MEMORY_BY_ADDRESS | Reads memory directly |
| 0x27 | SECURITY_ACCESS | Seed-key exchange for protected functions |
| 0x2E | WRITE_DATA_BY_IDENTIFIER | Writes data using identifiers |
| 0x2F | INPUT_OUTPUT_CONTROL_BY_IDENTIFIER | Controls I/O operations |
| 0x31 | ROUTINE_CONTROL | Controls ECU routines |
| 0x3E | TESTER_PRESENT | Keeps session active |
| 0x7F | NEGATIVE_RESPONSE | Indicates errors |

This is a subset of the full list of supported services defined in the module.

Sources: [caringcaribou/modules/uds.py:14-45](), [caringcaribou/utils/iso14229_1.py:74-103]()

## 6. Negative Response Handling

UDS protocol defines standardized negative response codes (NRCs) to indicate error conditions. The module provides functions to process and interpret these responses:

```mermaid
flowchart TD
    Response["UDS Response"] --> IsNegative{"Is Negative<br>Response?"}
    IsNegative -->|Yes| NRC["Get NRC<br>(response[2])"]
    IsNegative -->|No| Process["Process<br>Positive Response"]
    
    NRC --> PrintNRC["Print NRC Name<br>from NRC_NAMES"]
```

Title: Negative Response Processing Flow

The module includes a comprehensive dictionary of NRC codes and their human-readable names, making error interpretation easier.

```python
# Example of processing a response
if Iso14229_1.is_negative_response(response):
    print_negative_response_code(response[2])
```

Sources: [caringcaribou/modules/uds.py:117-141](), [caringcaribou/modules/uds.py:47-90](), [caringcaribou/utils/iso14229_1.py:12-71]()

## 7. Integration with Lower-Level Protocols

The UDS module relies on the ISO-14229-1 and ISO-15765-2 (ISO-TP) protocol implementations for its functionality:

```mermaid
graph TD
    UDSModule["UDS Module<br>caringcaribou/modules/uds.py"] --> Iso14229["Iso14229_1<br>ISO-14229-1 Implementation"]
    Iso14229 --> IsoTp["IsoTp<br>ISO-15765-2 Implementation"]
    IsoTp --> CanActions["can_actions.py<br>CAN Interface"]
    CanActions --> CANHardware["CAN Hardware"]
    
    subgraph "Protocol Stack"
        Iso14229
        IsoTp
        CanActions
    end
```

Title: UDS Protocol Stack Integration

- The UDS module creates instances of `Iso14229_1` class for protocol handling
- `Iso14229_1` uses `IsoTp` for transport layer communications
- `IsoTp` uses the CAN interface provided by `can_actions.py`

Sources: [caringcaribou/modules/uds.py:7-12](), [caringcaribou/utils/iso14229_1.py:221-294]()

## 8. Command-Line Usage Examples

The UDS module exposes its functionality through a command-line interface:

### 8.1 Discovery

```bash
caringcaribou uds discovery
caringcaribou uds discovery -blacklist 0x123 0x456
caringcaribou uds discovery -autoblacklist 10
```

### 8.2 Service Discovery

```bash
caringcaribou uds services 0x733 0x633
```

### 8.3 Subservice Discovery

```bash
caringcaribou uds subservices 0x3 0x10 0x733 0x633
```

### 8.4 ECU Reset

```bash
caringcaribou uds ecu_reset 1 0x733 0x633
```

### 8.5 Tester Present

```bash
caringcaribou uds testerpresent 0x733
caringcaribou uds testerpresent 0x733 -d 1.0 -dur 60 -spr
```

### 8.6 Security Seed Collection

```bash
caringcaribou uds security_seed 0x3 0x1 0x733 0x633 -r 1 -d 0.5
```

### 8.7 DID Dumping

```bash
caringcaribou uds dump_dids 0x733 0x633
caringcaribou uds dump_dids 0x733 0x633 --min_did 0x6300 --max_did 0x6fff -t 0.1
```

### 8.8 Memory Reading

```bash
caringcaribou uds read_mem 0x733 0x633 --start_addr 0x0 --mem_length 0x1000 --mem_size 0x100 --outfile memory_0_1000_100
```

### 8.9 Automated Scan

```bash
caringcaribou uds auto
caringcaribou uds auto -min 0x100 -max 0x7FF --min_did 0x0000 --max_did 0x00FF
```

Sources: [documentation/uds.md:20-52](), [documentation/uds.md:54-106](), [documentation/uds.md:166-189](), [documentation/uds.md:190-227](), [documentation/uds.md:247-319](), [documentation/uds.md:324-380](), [documentation/uds.md:386-410]()

## 9. Key Implementation Details

### 9.1 Service Request/Response Pattern

The UDS protocol uses a consistent pattern for service requests and responses:

1. Requests contain a service ID followed by parameters
2. Positive responses use the service ID + 0x40 (e.g., 0x10 → 0x50)
3. Negative responses use 0x7F followed by the original service ID and an NRC

```python
# Example of a positive response check
@staticmethod
def is_positive_response(response: list[int]) -> bool:
    return response is not None and len(response) >= 2 and response[0] != Constants.NR_SI
```

Sources: [caringcaribou/utils/iso14229_1.py:295-306](), [caringcaribou/utils/iso14229_1.py:234-252]()

### 9.2 Session Handling

The module supports different diagnostic session types:
- DEFAULT_SESSION (0x01)
- PROGRAMMING_SESSION (0x02)
- EXTENDED_DIAGNOSTIC_SESSION (0x03)
- SAFETY_SYSTEM_DIAGNOSTIC_SESSION (0x04)
- Manufacturer-specific sessions (0x40-0x5F)
- Supplier-specific sessions (0x60-0x7E)

```python
def extended_session(arb_id_request, arb_id_response, session_type):
    with IsoTp(arb_id_request=arb_id_request,
              arb_id_response=arb_id_response) as tp:
        tp.set_filter_single_arbitration_id(arb_id_response)
        with Iso14229_1(tp) as uds:
            response = uds.diagnostic_session_control(session_type)
            return response
```

Sources: [caringcaribou/modules/uds.py:755-762](), [caringcaribou/utils/iso14229_1.py:115-132](), [caringcaribou/utils/iso14229_1.py:489-506]()

### 9.3 Security Access Implementation

The security access mechanism involves a seed-key exchange process:

```mermaid
sequenceDiagram
    participant Client as "Client (Tool)"
    participant ECU as "ECU"
    
    Client->>ECU: Security Access - Request Seed (Level)
    ECU->>Client: Seed Value
    Note right of Client: Calculate Key from Seed
    Client->>ECU: Security Access - Send Key (Level+1, Key)
    ECU->>Client: Access Granted/Denied
```

Title: Security Access Seed-Key Exchange Process

The module implements this with `request_seed` and `send_key` functions, following the pattern defined in the UDS standard (ISO-14229-1).

Sources: [caringcaribou/modules/uds.py:765-847](), [caringcaribou/utils/iso14229_1.py:150-206](), [caringcaribou/utils/iso14229_1.py:525-563]()

## 10. Conclusion

The UDS Module provides a comprehensive implementation of the ISO-14229-1 (UDS) protocol, enabling automotive security researchers and engineers to interact with ECUs for diagnostics and security testing. It offers a wide range of functionalities, from basic discovery to advanced operations like security access and memory manipulation, all accessible through a user-friendly command-line interface.

Sources: [caringcaribou/modules/uds.py:1-1445](), [documentation/uds.md:1-411]()

---

# Page: Fuzzer Module

# Fuzzer Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/fuzzer.md](documentation/fuzzer.md)

</details>



The Fuzzer Module provides multiple methods for testing CAN bus systems through various fuzzing techniques. It allows security researchers to identify potential vulnerabilities in automotive networks by sending manipulated CAN messages and observing system behavior. For UDS-specific fuzzing capabilities, see [UDS Fuzzer Module](#4.3).

## Overview

The Fuzzer module is a core component of Caring Caribou designed for security testing of automotive CAN networks. It provides five distinct fuzzing modes, each with different approaches to message generation and manipulation:

```mermaid
graph TD
    subgraph "Fuzzer Module"
        Fuzzer["Fuzzer Main"]
        Fuzzer --> Random["Random Mode<br>Generate random payloads"]
        Fuzzer --> Brute["Brute Force Mode<br>Try all possible values for selected nibbles"]
        Fuzzer --> Mutate["Mutate Mode<br>Randomize selected nibbles"]
        Fuzzer --> Replay["Replay Mode<br>Replay previous logs"]
        Fuzzer --> Identify["Identify Mode<br>Find specific message causing an effect"]
    end
    
    Fuzzer --> CanActions["can_actions.py<br>CAN Interface"]
    CanActions --> CANBus["CAN Bus"]
```

Sources: [documentation/fuzzer.md:1-9]()

## Fuzzing Modes

### Random Mode

The Random fuzzer generates CAN messages with random arbitration IDs and payloads within specified length constraints. This approach provides wide coverage but with less precision than other modes.

**Key features:**
- Configurable payload length range (min/max)
- Deterministic randomness via seed value
- Optional logging to file

```mermaid
flowchart TD
    Start["Start Random Fuzzing"] --> SetParams["Set Parameters:<br>- Min/Max length<br>- Random seed<br>- Logging options"]
    SetParams --> GenerateID["Generate Random<br>Arbitration ID"]
    GenerateID --> GenerateLength["Determine Random<br>Payload Length"]
    GenerateLength --> GeneratePayload["Generate Random<br>Payload"]
    GeneratePayload --> SendMessage["Send CAN Message"]
    SendMessage --> Log["Log Message (if enabled)"]
    Log --> Delay["Delay (if configured)"]
    Delay --> CheckStop["Continue?"]
    CheckStop -->|"Yes"| GenerateID
    CheckStop -->|"No"| End["End Fuzzing"]
```

Sources: [documentation/fuzzer.md:3, 9, 40]()

### Brute Force Mode

The Brute Force mode systematically tries all possible values for selected nibbles in a given message. This approach is highly targeted and useful for testing specific message fields.

**Key features:**
- Specified base arbitration ID
- Specified base payload
- Selectable nibble positions to brute force

```mermaid
flowchart TD
    Start["Start Brute Force"] --> BaseMsg["Set Base Message:<br>ID: 0x123<br>Payload: 12ab..78"]
    BaseMsg --> IdentifyNibbles["Identify Nibble<br>Positions to Brute Force"]
    IdentifyNibbles --> InitCounter["Initialize Counter"]
    InitCounter --> GenerateVariant["Generate Message Variant<br>Based on Counter Value"]
    GenerateVariant --> SendMessage["Send CAN Message"]
    SendMessage --> IncrementCounter["Increment Counter"]
    IncrementCounter --> CheckComplete["All Combinations Tried?"]
    CheckComplete -->|"No"| GenerateVariant
    CheckComplete -->|"Yes"| End["End Fuzzing"]
```

Sources: [documentation/fuzzer.md:4, 42]()

### Mutate Mode

The Mutate mode alters selected parts of a pre-defined message by randomizing specific nibbles in either the arbitration ID, the payload, or both.

**Key features:**
- Specified base arbitration ID with masks
- Specified base payload with masks
- Configurable random seed
- Positions to mutate marked with dots (e.g., `7f..` for ID)

```mermaid
flowchart TD
    Start["Start Mutation"] --> SetBase["Set Base Message:<br>ID: 7f..<br>Payload: 12ab...."]
    SetBase --> SetSeed["Set Random Seed"]
    SetSeed --> IdentifyMasks["Identify Nibbles to Mutate<br>(Positions with dots)"]
    IdentifyMasks --> GenerateVariant["Generate Mutated Message"]
    GenerateVariant --> SendMessage["Send CAN Message"]
    SendMessage --> Delay["Delay (if configured)"]
    Delay --> CheckStop["Continue?"]
    CheckStop -->|"Yes"| GenerateVariant
    CheckStop -->|"No"| End["End Fuzzing"]
```

Sources: [documentation/fuzzer.md:5, 43]()

### Replay Mode

The Replay mode allows for repeating a previously recorded fuzzing session by reading and sending messages from a log file.

**Key features:**
- Reads messages from a specified log file
- Preserves timing between messages (optional)
- Useful for reproducing discovered issues

```mermaid
flowchart TD
    Start["Start Replay"] --> OpenLog["Open Log File"]
    OpenLog --> ReadEntry["Read Next Log Entry"]
    ReadEntry --> ParseMessage["Parse CAN Message"]
    ParseMessage --> SendMessage["Send CAN Message"]
    SendMessage --> Delay["Apply Original Timing Delay"]
    Delay --> CheckMoreEntries["More Entries?"]
    CheckMoreEntries -->|"Yes"| ReadEntry
    CheckMoreEntries -->|"No"| End["End Replay"]
```

Sources: [documentation/fuzzer.md:6, 44]()

### Identify Mode

The Identify mode is an interactive extension of Replay mode that helps researchers pinpoint specific messages causing observed effects, by stepping through messages one at a time with user confirmation.

**Key features:**
- Interactive replay of log file
- User input after each message
- Helps isolate causal messages

```mermaid
flowchart TD
    Start["Start Identify Mode"] --> OpenLog["Open Log File"]
    OpenLog --> ReadEntry["Read Next Log Entry"]
    ReadEntry --> DisplayMessage["Display Message Details"]
    DisplayMessage --> SendMessage["Send CAN Message"]
    SendMessage --> UserPrompt["Prompt User:<br>Effect Observed?"]
    UserPrompt -->|"Yes"| MarkMessage["Mark Message as Causal"]
    UserPrompt -->|"No"| CheckContinue["Continue?"]
    MarkMessage --> CheckContinue
    CheckContinue -->|"Yes"| ReadEntry
    CheckContinue -->|"No"| ReportFindings["Report Identified Messages"]
    ReportFindings --> End["End Identify Mode"]
```

Sources: [documentation/fuzzer.md:7, 44]()

## Command Line Interface

The fuzzer module is accessed through the Caring Caribou command line interface with the `fuzzer` command followed by the specific mode and its arguments.

### Common Structure

```
caringcaribou fuzzer {mode} [mode-specific options]
```

### Mode-Specific Usage

1. **Random Mode**
   ```
   caringcaribou fuzzer random [-min MIN_LEN] [-max MAX_LEN] [-seed SEED] [-f LOGFILE]
   ```

2. **Brute Force Mode**
   ```
   caringcaribou fuzzer brute ARB_ID PAYLOAD
   ```
   Where `ARB_ID` is the base arbitration ID and `PAYLOAD` is the base payload with dots representing nibbles to brute force.

3. **Mutate Mode**
   ```
   caringcaribou fuzzer mutate ARB_ID PAYLOAD [-seed SEED] [-f LOGFILE]
   ```
   Where `ARB_ID` and `PAYLOAD` can contain dots to mark positions to be randomized.

4. **Replay Mode**
   ```
   caringcaribou fuzzer replay LOGFILE
   ```

5. **Identify Mode**
   ```
   caringcaribou fuzzer identify LOGFILE
   ```

### Help Commands
- General module help: `caringcaribou fuzzer -h`
- Mode-specific help: `caringcaribou fuzzer <mode> -h`

Sources: [documentation/fuzzer.md:11-45]()

## Integration with System Architecture

The Fuzzer Module fits into the Caring Caribou architecture as a testing tool that directly interfaces with the CAN bus through the `can_actions.py` utility. It operates independently of the diagnostic protocol modules (UDS, DoIP, XCP) and complements the UDS Fuzzer module, which provides more targeted diagnostic protocol-specific fuzzing.

```mermaid
graph TD
    User([User]) --> CC[caringcaribou.py]
    CC --> ModuleLoader[Module Loader]
    
    ModuleLoader --> Fuzzer["Fuzzer Module<br>Generic CAN fuzzing"]
    ModuleLoader --> UDS_Fuzz["UDS Fuzzer Module<br>Protocol-specific fuzzing"]
    ModuleLoader --> OtherModules["Other Modules"]
    
    Fuzzer --> CanActions["can_actions.py"]
    UDS_Fuzz --> ISO14229["iso14229_1.py<br>(UDS Protocol)"]
    ISO14229 --> ISO15765["iso15765_2.py<br>(ISO-TP)"]
    ISO15765 --> CanActions
    
    CanActions --> CAN["CAN Bus Interface"]
    CAN --> ECUs["Vehicle ECUs"]
```

Sources: System Architecture diagrams provided

## Use Cases and Examples

### Example 1: Random Fuzzing with Logging
```
caringcaribou fuzzer random -min 4 -max 8 -seed 0xabc123 -f session1.log
```
This command will:
- Generate random CAN messages with payloads between 4 and 8 bytes
- Use the seed value 0xabc123 for reproducibility
- Log all sent messages to session1.log

### Example 2: Brute Forcing Specific Nibbles
```
caringcaribou fuzzer brute 0x123 12ab..78
```
This command will:
- Use the fixed arbitration ID 0x123
- Create variations of the payload 12ab..78 by trying all possible values (0-F) for the two dot positions

### Example 3: Mutating Selected Payload Positions
```
caringcaribou fuzzer mutate 7f.. 12ab....
```
This command will:
- Randomize the last two nibbles of the arbitration ID 7f..
- Randomize the last four nibbles of the payload 12ab....

### Example 4: Replaying a Previous Session
```
caringcaribou fuzzer replay session1.log
```
This command will replay all the messages recorded in session1.log.

### Example 5: Identifying Causal Messages
```
caringcaribou fuzzer identify session1.log
```
This command will interactively replay session1.log, asking for user input after each message to identify which messages cause specific effects.

Sources: [documentation/fuzzer.md:37-45]()

## Best Practices and Considerations

1. **Safety Considerations**:
   - Always perform fuzzing in a controlled environment, ideally on a test bench
   - Be aware that fuzzing can cause unexpected vehicle behavior or component damage
   - Have a plan to recover or reset systems if issues occur

2. **Efficiency Tips**:
   - Start with targeted fuzzing (brute, mutate) before random fuzzing
   - Use replay mode to reproduce and verify findings
   - When using identify mode, take notes of system behavior for each message

3. **Integration with Other Tools**:
   - Consider capturing network traffic with the Dump Module while fuzzing
   - Use insights from UDS Module discovery to inform your fuzzing targets

4. **Performance Considerations**:
   - Brute force mode can generate very high message volumes
   - Consider adding delay between messages to avoid CAN bus overload
   - Monitor system behavior for anomalies that might indicate vulnerabilities

Sources: System Architecture diagrams and module descriptions

---

# Page: UDS Fuzzer Module

# UDS Fuzzer Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [caringcaribou/modules/dump.py](caringcaribou/modules/dump.py)
- [caringcaribou/modules/uds_fuzz.py](caringcaribou/modules/uds_fuzz.py)
- [documentation/dump.md](documentation/dump.md)
- [documentation/send.md](documentation/send.md)
- [documentation/uds_fuzz.md](documentation/uds_fuzz.md)
- [documentation/xcp.md](documentation/xcp.md)

</details>



## Purpose and Scope

The UDS Fuzzer module is a specialized security testing tool designed to identify vulnerabilities in automotive ECUs (Electronic Control Units) that implement the UDS (Unified Diagnostic Services) protocol. In particular, this module focuses on exposing weaknesses in the Security Access service implementation, which ECUs use to authenticate diagnostic sessions before allowing access to sensitive operations like memory writing or ECU reprogramming.

Unlike the general [Fuzzer Module](#4.2) which performs broader CAN message fuzzing, this module specifically targets UDS protocol security mechanisms, particularly the seed/key authentication process. The UDS Fuzzer module specializes in detecting and exploiting weak random number generators used in the seed generation process of ECUs.

Sources: [caringcaribou/modules/uds_fuzz.py:1-27](), [documentation/uds_fuzz.md:1-9]()

## Core Capabilities

The UDS Fuzzer module provides two distinct operating modes, each addressing a different aspect of UDS Security Access vulnerabilities:

1. **Seed Randomness Fuzzer** - Tests if an ECU generates predictable security seeds due to weak randomization
2. **Delay Fuzzer** - Attempts to determine the exact timing required to obtain a specific seed from an ECU with weak randomization

Both modes exploit a common vulnerability in automotive systems: using predictable sources such as system timers for random number generation, rather than proper entropy sources.

Sources: [caringcaribou/modules/uds_fuzz.py:33-113](), [caringcaribou/modules/uds_fuzz.py:115-197](), [documentation/uds_fuzz.md:10-13]()

## Module Architecture

The UDS Fuzzer is integrated into the Caring Caribou framework, interacting with the UDS module and the underlying CAN communication layers.

### UDS Fuzzer Position in System Architecture

```mermaid
graph TD
    User([User]) --> |"Execute command"| CC["caringcaribou.py"]
    CC --> |"Load module"| UDS_Fuzz["UDS Fuzzer Module<br/>(uds_fuzz.py)"]
    
    UDS_Fuzz --> |"Calls UDS functions"| UDS["UDS Module<br/>(ECU reset, sessions,<br/>security access)"]
    UDS_Fuzz --> |"Analyzes response"| Response["Response Handling<br/>(Seed collection, duplication detection)"]
    
    UDS --> |"Uses UDS protocol"| ISO14229["iso14229_1.py<br/>(UDS Protocol Implementation)"]
    ISO14229 --> |"Transport protocol"| ISO15765["iso15765_2.py<br/>(ISO-TP Protocol)"]
    ISO15765 --> |"CAN communication"| CanActions["can_actions.py<br/>(CAN Bus Interface)"]
    
    Response --> |"Display results"| Results["Results Output<br/>(Seed lists, duplicates)"]
```

Sources: [caringcaribou/modules/uds_fuzz.py:1-9](), [caringcaribou/modules/uds_fuzz.py:320-326]()

### Command Execution Flow

```mermaid
sequenceDiagram
    actor User
    participant UDS_Fuzz as UDS Fuzzer Module
    participant UDS as UDS Module
    participant ISO14229 as UDS Protocol (iso14229_1.py)
    participant CAN as CAN Interface
    
    User->>UDS_Fuzz: Execute fuzzing command
    UDS_Fuzz->>UDS_Fuzz: Parse arguments
    
    alt Seed Randomness Fuzzing
        loop For specified iterations
            UDS_Fuzz->>UDS: ECU Reset (ecu_reset)
            UDS->>CAN: Send reset message
            UDS_Fuzz->>UDS: Extended session (extended_session)
            UDS->>CAN: Send session control
            UDS_Fuzz->>UDS: Request seed (request_seed)
            UDS->>CAN: Send security access request
            CAN-->>UDS: ECU response
            UDS-->>UDS_Fuzz: Seed value
            UDS_Fuzz->>UDS_Fuzz: Add seed to collection
        end
        UDS_Fuzz->>UDS_Fuzz: Find duplicate seeds
        UDS_Fuzz-->>User: Display results
    else Delay Fuzzing
        loop Until target seed found
            UDS_Fuzz->>UDS: ECU Reset (ecu_reset)
            UDS->>CAN: Send reset message
            UDS_Fuzz->>UDS_Fuzz: Wait for delay period
            UDS_Fuzz->>UDS: Extended session (extended_session)
            UDS->>CAN: Send session control
            UDS_Fuzz->>UDS: Request seed (request_seed)
            UDS->>CAN: Send security access request
            CAN-->>UDS: ECU response
            UDS-->>UDS_Fuzz: Seed value
            UDS_Fuzz->>UDS_Fuzz: Compare with target seed
            UDS_Fuzz->>UDS_Fuzz: Increase delay for next iteration
        end
        UDS_Fuzz-->>User: Display matching delay value
    end
```

Sources: [caringcaribou/modules/uds_fuzz.py:33-113](), [caringcaribou/modules/uds_fuzz.py:115-197]()

## Operational Modes

### Seed Randomness Fuzzer

The Seed Randomness Fuzzer is designed to test whether an ECU's security seed generation algorithm lacks sufficient entropy. It does this by:

1. Repeatedly resetting the ECU
2. Following a user-defined sequence of diagnostic commands
3. Requesting security access seeds
4. Collecting and analyzing the obtained seeds for duplicates

If duplicate seeds are found, it indicates the ECU is using a weak random number generation mechanism that may be vulnerable to replay or prediction attacks.

```mermaid
graph TD
    Start([Start]) --> Config["Configure Parameters<br/>(Source ID, Destination ID,<br/>Session Sequence, Reset Type)"]
    Config --> FirstReset["Initial ECU Reset"]
    FirstReset --> Delay["Wait for Reset Delay"]
    
    Delay --> |"For each iteration"| IterationStart["Start Iteration"]
    
    IterationStart --> ResetCheck{"Reset Method = 1?"}
    ResetCheck -->|"Yes"| PerformReset["ECU Reset"]
    ResetCheck -->|"No"| SessionSequence
    PerformReset --> WaitReset["Wait Reset Delay"]
    
    WaitReset --> SessionSequence["Process Session Sequence<br/>(Extended Session, Request Seed)"]
    SessionSequence --> SeedCheck{"Valid Seed<br/>Received?"}
    SeedCheck -->|"Yes"| StoreSeed["Add Seed to Collection"]
    SeedCheck -->|"No"| NextIteration
    
    StoreSeed --> DisplayProgress["Update Progress Display"]
    DisplayProgress --> NextIteration["Next Iteration"]
    
    NextIteration --> |"More iterations?"| IterationStart
    NextIteration --> |"Done"| AnalyzeDuplicates["Find Duplicate Seeds"]
    
    AnalyzeDuplicates --> DisplayResults["Display All Seeds<br/>and Duplicates"]
    DisplayResults --> End([End])
```

Sources: [caringcaribou/modules/uds_fuzz.py:33-113](), [documentation/uds_fuzz.md:40-82]()

### Delay Fuzzer

The Delay Fuzzer attempts to find the exact timing needed to obtain a specific target seed from an ECU with weak randomization. This is particularly useful when you already have a valid seed/key pair and want to reproduce the specific seed to reuse the known key. It operates by:

1. Resetting the ECU
2. Waiting for a specific delay period
3. Following a user-defined sequence of diagnostic commands
4. Requesting a security access seed
5. Comparing the received seed with the target seed
6. If not matched, incrementing the delay and trying again

This functionality allows for bypassing the security access mechanism of vulnerable ECUs without knowing the actual key generation algorithm.

```mermaid
graph TD
    Start([Start]) --> Config["Configure Parameters<br/>(Source ID, Destination ID,<br/>Session Sequence, Target Seed)"]
    Config --> Loop["Start Main Loop"]
    
    Loop --> Reset["ECU Reset"]
    Reset --> Wait["Wait for Current Delay"]
    Wait --> SessionSequence["Process Session Sequence<br/>(Extended Session, Request Seed)"]
    
    SessionSequence --> SeedCheck{"Valid Seed<br/>Received?"}
    SeedCheck -->|"Yes"| CompareTarget["Compare with Target Seed"]
    SeedCheck -->|"No"| NextLoop
    
    CompareTarget --> MatchCheck{"Seed Matches<br/>Target?"}
    MatchCheck -->|"Yes"| FoundDelay["Display Matching Delay"]
    MatchCheck -->|"No"| NextLoop["Increment Delay"]
    
    NextLoop --> Loop
    
    FoundDelay --> End([End])
```

Sources: [caringcaribou/modules/uds_fuzz.py:115-197](), [documentation/uds_fuzz.md:84-120]()

## Configuration Parameters

Both fuzzing modes share several common parameters and also have mode-specific options. Below are the key configuration parameters:

### Common Parameters

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `stype` | Session sequence | Defines the sequence of UDS commands needed to reach and test the security access service |
| `src` | Source arbitration ID | CAN ID used for sending messages to the ECU |
| `dst` | Destination arbitration ID | CAN ID on which to listen for ECU responses |
| `-r`/`--reset` | Reset type | Defines the ECU reset method (default: hardReset) |
| `-d`/`--delay` | Delay time | Wait period between reset and seed request |

### Seed Randomness Fuzzer Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-t`/`--iter` | Number of iterations | 1000 |
| `-id`/`--inter_delay` | Delay between messages | 0.1 seconds |
| `-m`/`--reset_method` | Reset method timing | 1 (before each seed request) |

### Delay Fuzzer Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| `target` | Target seed value | Yes |

Sources: [caringcaribou/modules/uds_fuzz.py:211-317](), [documentation/uds_fuzz.md:45-82](), [documentation/uds_fuzz.md:92-120]()

## Session Sequence Format

The `stype` parameter is critical for both fuzzing modes as it defines the exact sequence of UDS commands needed to access the security seed. This sequence is specific to each ECU and must be correctly specified.

The format uses a series of 4-digit hexadecimal values, where each value represents a UDS service ID and its parameters:

For example, the sequence `1003110210052705` breaks down as:
1. `1003` - Diagnostic Session Control (service 0x10) with parameter 0x03 (extended session)
2. `1102` - ECU Reset (service 0x11) with parameter 0x02 (reset type)
3. `1005` - Diagnostic Session Control (service 0x10) with parameter 0x05 (programming session)
4. `2705` - Security Access Seed Request (service 0x27) with parameter 0x05 (level 5)

The UDS Fuzzer parses this sequence and executes each command in order before attempting to request a security seed.

Sources: [caringcaribou/modules/uds_fuzz.py:33-97](), [caringcaribou/modules/uds_fuzz.py:115-178](), [caringcaribou/modules/uds_fuzz.py:199-208]()

## Usage Examples

### Seed Randomness Fuzzer

To test an ECU for weak seed randomization:

```
caringcaribou uds_fuzz seed_randomness_fuzzer 100311022701 0x733 0x633 -d 4 -r 1 -id 0.2 -m 1 -t 1000
```

This command:
- Uses the session sequence `100311022701`
- Communicates with the ECU using arbitration IDs 0x733 (transmit) and 0x633 (receive)
- Waits 4 seconds after each reset
- Uses hard reset (type 1)
- Waits 0.2 seconds between messages
- Performs reset before each seed request
- Performs 1000 iterations

### Delay Fuzzer

To find the exact delay needed to obtain a specific seed:

```
caringcaribou uds_fuzz delay_fuzzer 100311022701 41414141414141 0x733 0x633 -d 0.05 -r 1
```

This command:
- Uses the session sequence `100311022701`
- Tries to match the target seed `41414141414141`
- Communicates with the ECU using arbitration IDs 0x733 (transmit) and 0x633 (receive)
- Starts with a delay of 0.05 seconds, incrementing by 0.001 with each iteration
- Uses hard reset (type 1)

Sources: [documentation/uds_fuzz.md:36-38](), [caringcaribou/modules/uds_fuzz.py:211-317]()

## Interpreting Results

### Seed Randomness Fuzzer Results

When the Seed Randomness Fuzzer completes, it displays:
1. A list of all captured seeds
2. A list of any duplicate seeds found

Presence of duplicates indicates vulnerability. A large number of duplicates suggests a highly predictable seed generation algorithm. For secure ECUs, you should expect no duplicates even after thousands of iterations.

Example output with duplicates found:
```
Security Access Seeds captured:
412A6F8B45C7
7894E31D5F23
412A6F8B45C7
88A245CD6F32
7894E31D5F23

Duplicates found: 
{'412A6F8B45C7', '7894E31D5F23'}
```

### Delay Fuzzer Results

The Delay Fuzzer outputs the delay value that produces the target seed when found:

```
Seed received: 41414141414141	(Total captured: 27, Delay used: 0.084)

Target seed found with delay: 0.084
```

This indicates that requesting a seed 0.084 seconds after resetting the ECU will reliably produce the target seed, allowing for reuse of a known key.

Sources: [caringcaribou/modules/uds_fuzz.py:107-112](), [caringcaribou/modules/uds_fuzz.py:157-164](), [caringcaribou/modules/uds_fuzz.py:192-196]()

## Security Implications

The vulnerabilities detected by this module have significant security implications:

1. Weak seed randomization allows attackers to predict future seeds or force the ECU to generate known seeds
2. With a single valid seed/key pair, an attacker can repeatedly access protected functions by timing their seed requests
3. These weaknesses effectively bypass the security access mechanism, potentially allowing unauthorized access to:
   - ECU reprogramming functions
   - Parameter modifications
   - Sensitive diagnostic operations

This module helps security researchers and automotive manufacturers identify such vulnerabilities before they can be exploited in production vehicles.

Sources: [documentation/uds_fuzz.md:2-8]()

## Technical Implementation Details

The UDS Fuzzer module leverages several core functions from the UDS module:

1. `ecu_reset` - Sends reset commands to the ECU
2. `extended_session` - Establishes diagnostic sessions
3. `request_seed` - Requests security access seeds
4. `process_negative_response` - Handles UDS negative responses

The module implements utility functions including:
- `find_duplicates` - Identifies duplicate entries in a seed collection
- `str_to_hex` - Parses the session sequence format

The module operates with predefined constants for timing and behavior:
- `DELAY_SECSEED_RESET` (0.011s) - Default delay for seed reset
- `DELAY_FUZZ_RESET` (3.901s) - Default delay for fuzzing reset
- `DEFAULT_SEED_MAX` (2^16) - Maximum size for random seeds

Sources: [caringcaribou/modules/uds_fuzz.py:6-23](), [caringcaribou/modules/uds_fuzz.py:26-30](), [caringcaribou/modules/uds_fuzz.py:199-208]()

---

# Page: Dump Module

# Dump Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [caringcaribou/modules/dump.py](caringcaribou/modules/dump.py)
- [caringcaribou/modules/uds_fuzz.py](caringcaribou/modules/uds_fuzz.py)
- [documentation/dump.md](documentation/dump.md)
- [documentation/send.md](documentation/send.md)
- [documentation/uds_fuzz.md](documentation/uds_fuzz.md)
- [documentation/xcp.md](documentation/xcp.md)

</details>



## Overview

The Dump Module is a core component of Caring Caribou designed for capturing and recording CAN bus traffic. It provides functionality to monitor, filter, and save CAN messages for analysis and further use. This module is particularly useful for diagnosing communication patterns, identifying active arbitration IDs, and collecting data for replay or testing purposes.

For sending captured messages back to the CAN bus, see [Send Module](#4.5).

Sources: [caringcaribou/modules/dump.py:1-131]()

## Key Features

- **Traffic Monitoring**: Capture all CAN messages or filter by specific arbitration IDs
- **Output Formatting**: Display in standard format or candump format for compatibility with other tools
- **File Output**: Save captured traffic to a file with timestamping
- **Separation Markers**: Insert separation lines after specified periods of inactivity on the bus
- **Whitelist Filtering**: Capture only messages with specific arbitration IDs

Sources: [caringcaribou/modules/dump.py:9-44](), [documentation/dump.md:1-40]()

## Module Architecture

```mermaid
graph TD
    User([User]) -->|"dump command\nwith options"| CommandParser["parse_args()"]
    CommandParser -->|"parsed\narguments"| MainWrapper["module_main()"]
    
    MainWrapper -->|"file output"| FileHandler["write_line_to_file()"]
    MainWrapper -->|"stdout output"| StdoutHandler["print()"]
    
    MainWrapper --> InitiateDump["initiate_dump()"]
    
    InitiateDump -->|"connects to\nCAN interface"| CanWrap["CanActions"]
    CanWrap -->|"CAN messages"| MessageFilter["Message Filter\n(whitelist)"]
    
    MessageFilter -->|"filtered\nmessages"| FormatFunc["format_func()\n(str or candump format)"]
    FormatFunc --> SeparatorHandler["Separator Handler"]
    
    SeparatorHandler -->|"formatted\nmessages"| Handler["handler()\n(FileHandler or StdoutHandler)"]
    
    Handler --> Output[("Output\n(File or Console)")]
```

The Dump Module's architecture revolves around the `initiate_dump()` function, which establishes a connection to the CAN bus and processes incoming messages according to user-specified parameters. Depending on the command-line arguments, messages can be filtered, formatted, and output to either the console or a file.

Sources: [caringcaribou/modules/dump.py:9-44](), [caringcaribou/modules/dump.py:96-130]()

## Message Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Main as "module_main()"
    participant CANBus as "CAN Bus"
    participant Filter as "Message Filter"
    participant Format as "Message Formatter"
    participant Output as "Output Handler"
    
    User->>Main: Execute dump command with options
    Main->>CANBus: Connect and start listening
    
    loop For each CAN message
        CANBus->>Filter: Receive message
        alt Whitelist specified
            Filter->>Filter: Check if arbitration ID is in whitelist
        end
        
        Filter->>Format: Pass filtered message
        
        alt candump_format enabled
            Format->>Format: Convert to candump format
        else
            Format->>Format: Convert to standard format
        end
        
        Format->>Output: Pass formatted message
        
        alt separator_enabled && inactivity period > threshold
            Output->>Output: Insert separator line
        end
        
        alt output to file
            Output->>Output: Write to file
        else
            Output->>User: Display on console
        end
    end
```

This diagram illustrates how messages flow through the Dump Module from the CAN bus to the output destination, showing the filtering, formatting, and separation processes.

Sources: [caringcaribou/modules/dump.py:9-44]()

## Command-Line Usage

The Dump Module can be invoked with the following syntax:

```
caringcaribou dump [-h] [-f F] [-c] [-s SEC] [W ...]
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `-h, --help` | Show help message and exit |
| `-f F, --file F` | Write output to file F (default: stdout) |
| `-c` | Output in candump format |
| `-s SEC` | Print separating line after SEC silent seconds |
| `W` | Arbitration ID(s) to whitelist (hexadecimal or decimal) |

### Examples

1. **Basic usage (dump all traffic to console)**:
   ```
   caringcaribou dump
   ```

2. **Output to file**:
   ```
   caringcaribou dump -f output.txt
   ```

3. **Filter by arbitration ID**:
   ```
   caringcaribou dump 0x733 0x734
   ```

4. **Add separators after periods of inactivity**:
   ```
   caringcaribou dump -s 1.0
   ```

5. **Output in candump format to a file with filtering**:
   ```
   caringcaribou dump -c -f output.txt 0x733 0x734
   ```

Sources: [documentation/dump.md:1-40](), [caringcaribou/modules/dump.py:46-79]()

## Output Formats

### Standard Format

The standard output format displays the following information for each CAN message:

```
Timestamp: <unix_timestamp>  ID: <arb_id>  S <direction>  DL: <data_length>  <data_bytes>  Channel: <channel>
```

Example:
```
Timestamp: 1724010989.242758  ID: 00a7  S Rx  DL: 8  b7 fc dc 73 fd 3d f7 1c  Channel: can0
```

### Candump Format

The candump format is compatible with the Linux candump utility and follows this pattern:

```
(<timestamp>) <interface> <arb_id>#<data_bytes>
```

Example:
```
(1724010816.236653) can0 0A7#a7185d74fd45171d
```

Sources: [documentation/dump.md:47-67](), [documentation/dump.md:157-172]()

## File Output

When outputting to a file, the Dump Module includes a header with metadata:

```
# Caring Caribou dump file
# <timestamp>
# <command_line_arguments>
```

This is followed by the captured messages in the specified format. The module also provides a real-time count of messages written to the file on the console.

Sources: [caringcaribou/modules/dump.py:82-93](), [caringcaribou/modules/dump.py:112-127]()

## Message Filtering

The Dump Module allows filtering messages by arbitration ID using a whitelist. Only messages with arbitration IDs specified in the whitelist will be captured and displayed/saved.

```mermaid
graph LR
    CANBus[("CAN Bus\nAll Messages")] --> Filter["Message Filter"]
    Filter -->|"Arbitration ID\nin whitelist"| Accept["Accepted Messages"]
    Filter -->|"Arbitration ID\nnot in whitelist"| Discard["Discarded Messages"]
    Accept --> Output["Output Handler"]
```

If no whitelist is specified, all messages on the CAN bus are captured.

Sources: [caringcaribou/modules/dump.py:40-43]()

## Separator Functionality

The separator feature inserts a line in the output after a specified period of inactivity on the CAN bus. This helps to visually group related message bursts and identify gaps in communication.

The separator line includes a count of messages since the last separator:

```
--- Count: <message_count>
```

This feature is particularly useful for identifying distinct communication patterns or events on the CAN bus.

Sources: [caringcaribou/modules/dump.py:33-38](), [documentation/dump.md:102-139]()

## Integration with Other Modules

The Dump Module works seamlessly with other Caring Caribou modules, particularly the Send Module. Messages captured and saved in candump format can be replayed using the Send Module's file functionality.

Workflow example:

1. Capture messages with the Dump Module in candump format:
   ```
   caringcaribou dump -c -f captured_traffic.txt
   ```

2. Replay the captured messages using the Send Module:
   ```
   caringcaribou send file captured_traffic.txt
   ```

This enables advanced scenarios such as recording normal traffic and replaying it for testing, or capturing specific message sequences for analysis and reproduction.

Sources: [documentation/dump.md:95-116]()

## Use Cases

### Diagnostic Exploration
Capture all messages on the CAN bus to identify active arbitration IDs and communication patterns.

### Targeted Analysis
Filter traffic to focus on specific ECUs or functions by their arbitration IDs.

### Communication Recording
Save communication sessions for later replay, analysis, or documentation.

### Testing and Development
Create test cases by recording specific sequences of CAN messages.

Sources: [documentation/dump.md:32-139]()

---

# Page: Send Module

# Send Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/dump.md](documentation/dump.md)
- [documentation/send.md](documentation/send.md)
- [documentation/uds_fuzz.md](documentation/uds_fuzz.md)
- [documentation/xcp.md](documentation/xcp.md)

</details>



## Purpose and Overview

The Send Module is a raw message transmission component in Caring Caribou that enables direct sending of CAN messages to a vehicle's bus. Unlike protocol-specific modules such as [UDS Module](#4.1) or [XCP Module](#4.7), the Send Module operates at the raw CAN frame level, allowing users to transmit arbitrary messages without protocol encapsulation.

This module serves two primary use cases:
1. Sending individual messages specified via command line
2. Replaying CAN traffic previously captured in candump format

The Send Module is ideal for testing ECU responses to specific messages, replaying previously captured CAN traffic, or sending custom message sequences.

Sources: documentation/send.md:12-15

## Architecture

The Send Module fits into the Caring Caribou architecture as shown in the following diagram:

```mermaid
graph TD
    User([User]) --> CC["caringcaribou.py"]
    CC --> ModuleLoader{"Module Loader"}
    
    ModuleLoader --> SendMod["Send Module"]
    ModuleLoader --> OtherMods["Other Modules"]
    
    SendMod -->|"Uses"| CanActions["can_actions.py"]
    CanActions -->|"Interfaces with"| CANBus["CAN Bus Hardware"]
    
    subgraph "Message Flow"
        CLI["Command Line Interface"] --> Parser["Message Parser"]
        Parser --> Transmitter["Message Transmitter"]
    end
```

The Send Module is categorized under "Message Transmission" in the functional categorization of Caring Caribou modules and directly leverages the `can_actions.py` utility for CAN bus communication.

Sources: documentation/send.md:1-28

## Command Structure

The Send Module's command structure follows the standard Caring Caribou pattern with module-specific subcommands:

```mermaid
graph LR
    CC["caringcaribou"] --> Send["send"]
    Send --> Message["message (individual messages)"]
    Send --> File["file (replay from file)"]
    
    Message --> MsgOpts["Options:
    --delay / -d: Seconds between messages
    --loop / -l: Loop message sequence
    --pad / -p: Pad messages to 8 bytes"]
    
    File --> FileOpts["Options:
    --delay / -d: Override timestamps
    --loop / -l: Loop sequence"]
```

Sources: documentation/send.md:11-28

## Subcommands

### Message Subcommand

The `message` subcommand transmits individual CAN messages specified directly in the command line.

```
caringcaribou send message [--delay D] [--loop] [--pad] msg [msg ...]
```

#### Options
- `--delay D, -d D`: Delay between messages in seconds
- `--loop, -l`: Loop message sequence (re-send over and over)
- `--pad, -p`: Automatically pad messages to 8 bytes length

#### Message Format
Messages follow the format `ARB_ID#DATA` where:
- `ARB_ID` is the arbitration ID (interpreted as hex if it starts with 0x, decimal otherwise)
- `DATA` consists of 1-8 bytes written in hex and separated by dots (e.g., `c0.ff.ee`)

Sources: documentation/send.md:30-50

### File Subcommand

The `file` subcommand reads messages from a file in candump format and transmits them to the CAN bus.

```
caringcaribou send file [--delay D] [--loop] filename
```

#### Options
- `--delay D, -d D`: Delay between messages in seconds (overrides timestamps in file)
- `--loop, -l`: Loop message sequence (re-send over and over)

#### File Format
The file must contain messages in candump format, which can be generated using the [Dump Module](#4.4) with the `-c` option.

Sources: documentation/send.md:75-95

## Workflow

The Send Module operates according to this basic workflow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Send as "Send Module"
    participant CAN as "CAN Bus"
    
    alt Message mode
        User->>Send: "caringcaribou send message [options] ARB_ID#DATA..."
        Send->>Send: "Parse messages"
        loop For each message (loop if -l option specified)
            Send->>CAN: "Transmit CAN frame"
            Note over Send,CAN: "Wait if delay (-d) specified"
        end
    else File mode
        User->>Send: "caringcaribou send file [options] filename"
        Send->>Send: "Read and parse file content"
        loop For each message in file (loop if -l option specified)
            Send->>CAN: "Transmit CAN frame"
            Note over Send,CAN: "Wait based on timestamps or delay (-d)"
        end
    end
```

Sources: documentation/send.md:52-72, documentation/send.md:96-116

## Usage Examples

### Sending Individual Messages

#### Basic Message Sending

```
caringcaribou send message 0x7a0#c0.ff.ee.00.11.22.33.44
```

This command sends a single CAN message with arbitration ID `0x7a0` and payload `c0 ff ee 00 11 22 33 44`.

#### Multiple Messages with Delay

```
caringcaribou send message -d 0.5 123#de.ad.be.ef 124#01.23.45
```

This sends two messages (ID `123` with data `de ad be ef` and ID `124` with data `01 23 45`) with a 0.5-second delay between them.

#### Padded Messages in a Loop

```
caringcaribou send message --pad -d 1 -l 0x07e0#c0.ff.ee
```

This sends a message with ID `0x07e0` and data `c0 ff ee`, padded to 8 bytes (`c0 ff ee 00 00 00 00 00`), in a continuous loop with a 1-second delay between transmissions.

Sources: documentation/send.md:52-72

### Replaying Messages from File

```
caringcaribou send file -d 1 -l output_filtered2.txt
```

This command reads CAN messages from `output_filtered2.txt` (in candump format), transmits them with a 1-second delay between messages, and loops the sequence.

Sources: documentation/send.md:96-116

## Integration with Other Modules

The Send Module complements other Caring Caribou modules, particularly the [Dump Module](#4.4). A common workflow involves:

1. Capturing CAN traffic using the Dump Module with candump format output:
   ```
   caringcaribou dump -c -f can_dump.txt
   ```

2. Replaying the captured traffic using the Send Module:
   ```
   caringcaribou send file can_dump.txt
   ```

This workflow enables recording and replaying CAN traffic for analysis, testing, or demonstration purposes.

Sources: documentation/dump.md:32-45, documentation/send.md:96-116

## Message Format Compatibility

The Send Module is compatible with the candump format used by the Dump Module, enabling seamless capture and replay workflows. The candump format follows this pattern:

```
(timestamp) can_interface ARB_ID#DATA
```

Example:
```
(1724010816.236653) can0 0A7#a7185d74fd45171d
```

When reading from a file, the Send Module parses this format to extract the arbitration ID and data bytes for transmission.

Sources: documentation/send.md:95, documentation/dump.md:141-172

## Summary

The Send Module provides a straightforward way to transmit raw CAN messages, either individually or from a file. Its flexibility allows for testing ECU responses, replaying captured traffic, and creating custom message sequences. Combined with other Caring Caribou modules like the Dump Module, it creates a powerful toolkit for automotive network analysis and testing.

---

# Page: DoIP Module

# DoIP Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/doip.md](documentation/doip.md)
- [documentation/troubleshooting.md](documentation/troubleshooting.md)

</details>



## Introduction

The DoIP (Diagnostic communication over Internet Protocol) module enables interaction with automotive systems using the ISO 13400-2 standard for diagnostic communication over IP networks. It primarily implements UDSonIP (ISO 14229-5) functionality within Caring Caribou, allowing users to perform diagnostic operations, security testing, and enumeration of automotive Electronic Control Units (ECUs) over IP networks rather than traditional CAN bus interfaces.

For information about standard CAN-based UDS diagnostics, see the [UDS Module](#4.1).

## Architecture and Dependencies

The DoIP module extends Caring Caribou's diagnostic capabilities to IP networks while leveraging the core UDS protocol implementation. 

```mermaid
graph TD
    User["User"] --> CC["caringcaribou.py"]
    CC --> ModuleLoader["Module Loader"]
    ModuleLoader --> DoIP["DoIP Module"]
    
    DoIP --> DoIPClient["doipclient (external)"]
    DoIP --> UDSonCAN["udsoncan (external)"]
    DoIP --> ISO14229["iso14229_1.py<br>UDS Protocol"]
    
    ISO14229 --> ISO15765["iso15765_2.py<br>ISO-TP Protocol"]
    ISO15765 --> CanActions["can_actions.py"]
    CanActions --> Network["IP Network"]
    
    Network --> ECU["Target ECU"]
```

Sources: [documentation/doip.md:1-4]()

### Prerequisites

The DoIP module has specific dependencies beyond the core Caring Caribou requirements:

- Python 3.6 or higher (required by the external packages)
- External packages:
  - `doipclient` - Client implementation for DoIP
  - `udsoncan` - UDS on CAN implementation

These packages must be installed separately:

```bash
pip install doipclient udsoncan
```

**Note:** If your system uses Python 2 as the default interpreter, you may need to use `pip3` or `python3 -m pip` instead, and ensure you run Caring Caribou with `python3`.

Sources: [documentation/doip.md:4]()

## Protocol Overview

The DoIP module implements diagnostic services following a client-server model:

```mermaid
sequenceDiagram
    participant Client as "Client (Caring Caribou)"
    participant Server as "Server (ECU)"
    
    Client->>Server: Diagnostic Request (specified address)
    Server->>Client: Diagnostic Response (different address)
    
    note over Client,Server: Communication occurs over IP network<br>rather than traditional CAN bus
```

Sources: [documentation/doip.md:6]()

## Supported Modes

The DoIP module provides several diagnostic and security testing capabilities through the following modes:

| Mode | Description |
|------|-------------|
| `discovery` | Scan for arbitration IDs where ECUs listen and respond to diagnostics requests |
| `services` | Scan for diagnostics services supported by an ECU |
| `ecu_reset` | Reset an ECU using different reset types |
| `security_seed` | Request security seeds from an ECU |
| `dump_dids` | Dump data identifiers using the read_data_by_identifier UDS service |
| `testerpresent` | Force an elevated diagnostics session against an ECU to stay active |
| `seed_randomness_fuzzer` | ECUReset method fuzzing for seed randomness evaluation |

Sources: [documentation/doip.md:8-15]()

### Discovery Mode

The Discovery mode scans for arbitration IDs where ECUs respond to UDS requests. This is typically the first step in interacting with an unknown system, as it identifies the request and response IDs needed for further diagnostics.

```mermaid
graph LR
    CC["Caring Caribou"] -->|"Send UDS requests to<br>various arbitration IDs"| Net["IP Network"]
    Net --> ECUs["ECUs"]
    ECUs -->|"Responses from<br>active ECUs"| Net
    Net --> CC
    CC -->|"Display request/response ID pairs"| User["User"]
```

Key parameters:
- `-min` / `-max`: Define the range of arbitration IDs to scan
- `-b` / `--blacklist`: Specify IDs to exclude from scan
- `-ab` / `--autoblacklist`: Automatically detect and blacklist false positives
- `-d` / `--delay`: Control delay between messages

Sources: [documentation/doip.md:52-77]()

### Services Mode

The Services mode scans an ECU for supported diagnostic services by sending requests for each potential service ID and analyzing the responses.

```mermaid
graph TD
    CC["Caring Caribou"] -->|"Service ID<br>Requests"| ECU["Target ECU<br>(src/dst pair)"]
    ECU -->|"Response<br>(supported/unsupported)"| CC
    CC -->|"List of<br>supported services"| User["User"]
```

Key parameters:
- `src`: Arbitration ID to transmit requests to
- `dst`: Arbitration ID to listen for responses from
- `-t` / `--timeout`: Time to wait for response

Sources: [documentation/doip.md:79-100]()

### ECU Reset Mode

The ECU Reset mode sends a reset request to an ECU, causing it to restart according to the specified reset type.

```mermaid
graph LR
    CC["Caring Caribou"] -->|"ECU Reset Request<br>(with specified type)"| ECU["Target ECU<br>(src/dst pair)"]
    ECU -->|"Reset Confirmation<br>(and restart)"| CC
```

Reset types:
1. Hard reset
2. Key off/on reset
3. Soft reset
4. Enable rapid power shutdown
5. Disable rapid power shutdown

Parameters:
- `type`: Reset type (1-5)
- `src`: Arbitration ID to transmit to
- `dst`: Arbitration ID to listen to

Sources: [documentation/doip.md:102-125]()

### Tester Present Mode

The Tester Present mode continuously sends Tester Present messages to maintain an elevated diagnostic session with an ECU, preventing automatic timeout and session closure.

```mermaid
sequenceDiagram
    participant CC as "Caring Caribou"
    participant ECU as "Target ECU"
    
    note over CC,ECU: ECU already in elevated session
    
    loop Every D seconds
        CC->>ECU: TesterPresent message
        ECU->>CC: TesterPresent response
    end
    
    note over CC,ECU: Session remains elevated
```

Key parameters:
- `src`: Arbitration ID to transmit to
- `dst`: Arbitration ID to listen to
- `-d` / `--delay`: Interval between TesterPresent messages
- `-dur` / `--duration`: Total duration to run before stopping

Sources: [documentation/doip.md:127-153]()

### Dump DIDs Mode

The Dump DIDs mode scans a range of Data Identifiers (DIDs) and retrieves their values from an ECU, providing insight into available diagnostic data.

```mermaid
graph TD
    CC["Caring Caribou"] -->|"ReadDataByIdentifier<br>requests for DID range"| ECU["Target ECU<br>(src/dst pair)"]
    ECU -->|"DID values<br>for supported DIDs"| CC
    CC -->|"Display DIDs<br>and their values"| User["User"]
```

Key parameters:
- `src`: Arbitration ID to transmit to
- `dst`: Arbitration ID to listen to
- `-t` / `--timeout`: Wait time for response
- `--min_did`: Minimum DID to scan (default: 0x0000)
- `--max_did`: Maximum DID to scan (default: 0xFFFF)

Sources: [documentation/doip.md:155-178]()

### Seed Randomness Fuzzer Mode

The Seed Randomness Fuzzer mode tests ECU security by checking for duplicate security seeds after resets, which could indicate weak random number generation based on system timers.

```mermaid
graph TD
    Start["Start Test"] --> Loop["Loop for specified iterations"]
    Loop --> Reset["Perform ECU Reset (hard reset by default)"]
    Reset --> Wait["Wait specified delay"]
    Wait --> Request["Request security seed"]
    Request --> Analyze["Analyze seed response"]
    Analyze -->|"More iterations"| Loop
    Analyze -->|"Test complete"| Results["Report duplicate seeds (if any)"]
    
    subgraph "Analysis"
        Duplicate["Duplicate seeds indicate<br>weak random number generation"]
        Secure["Unique seeds indicate<br>stronger security implementation"]
    end
```

Key parameters:
- `stype`: Session type (1=default, 2=programming, 3=extended, 4=safety)
- `level`: Security level to request seed for
- `src`: Arbitration ID to transmit to
- `dst`: Arbitration ID to listen to
- `-t` / `--iter`: Number of iterations
- `-r` / `--reset`: Reset type between requests
- `-m` / `--reset_method`: When to perform resets
- `-d` / `--delay`: Wait time between reset and seed request

Sources: [documentation/doip.md:180-214]()

## Usage Examples

Here are some examples of using the DoIP module for various diagnostic tasks:

### Basic Discovery
```
caringcaribou doip discovery
```

### Discovery with Blacklisting
```
caringcaribou doip discovery -blacklist 0x123 0x456
```

### Auto-Blacklisting Before Discovery
```
caringcaribou doip discovery -autoblacklist 10
```

### Service Discovery
```
caringcaribou doip services 0x733 0x633
```

### ECU Reset
```
caringcaribou doip ecu_reset 1 0x733 0x633
```

### Tester Present
```
caringcaribou doip testerpresent 0x733 0x633
```

### Security Seed Request
```
caringcaribou doip security_seed 0x3 0x1 0x733 0x633 -r 1 -d 0.5
```

### Dump DIDs
```
caringcaribou doip dump_dids 0x733 0x633
```

### Dump DIDs with Range
```
caringcaribou doip dump_dids 0x733 0x633 --min_did 0x6300 --max_did 0x6fff -t 0.1
```

### Seed Randomness Testing
```
caringcaribou doip seed_randomness_fuzzer 2 2 0x733 0x633 -m 1 -t 10 -d 50 -id 4
```

Sources: [documentation/doip.md:39-49]()

## Troubleshooting

When working with the DoIP module, you might encounter these common issues:

1. **Python Version Mismatch**: The required packages only support Python 3.6+. Ensure you're using Python 3 when running Caring Caribou with this module.

2. **Missing Dependencies**: If you see import errors related to `doipclient` or `udsoncan`, install them using:
   ```
   pip3 install doipclient udsoncan
   ```

3. **Network Configuration**: Ensure your IP networking is properly configured to communicate with the target ECUs.

For general Caring Caribou troubleshooting, see the [Troubleshooting](#2.1) page.

Sources: [documentation/troubleshooting.md:1-58](), [documentation/doip.md:4]()

---

# Page: XCP Module

# XCP Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/dump.md](documentation/dump.md)
- [documentation/send.md](documentation/send.md)
- [documentation/uds_fuzz.md](documentation/uds_fuzz.md)
- [documentation/xcp.md](documentation/xcp.md)

</details>



## Purpose and Scope

The XCP Module in Caring Caribou enables interaction with automotive ECUs that support the XCP (Universal Measurement and Calibration Protocol) standard. This module provides functionality for discovering XCP-capable ECUs on a CAN network, retrieving information from them, and extracting memory contents. XCP is widely used in automotive development for ECU calibration, measurement, and diagnostics.

Sources: [documentation/xcp.md:1-23]()

## Module Overview

The XCP module operates directly on the CAN bus layer without requiring transport protocols like ISO-TP that are used by other diagnostic modules (such as UDS). This allows for direct memory access capabilities on ECUs that support the XCP protocol.

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command Line Interface"]
    end

    subgraph "XCP Module Components"
        XCP_Module["XCP Module"]
        Discovery["Discovery Command"]
        Info["Info Command"]
        Dump["Dump Command"]
    end

    subgraph "Utilities"
        CanActions["can_actions.py"]
    end

    CLI --> XCP_Module
    XCP_Module --> Discovery
    XCP_Module --> Info
    XCP_Module --> Dump
    
    Discovery --> CanActions
    Info --> CanActions
    Dump --> CanActions
    
    CanActions --> CAN["CAN Bus Interface"]
    CAN --> ECU["XCP-capable ECU"]
```

Sources: [documentation/xcp.md:1-23]()

## XCP Commands

The XCP module provides three primary commands, each with specific functionality:

| Command | Purpose | Key Parameters |
|---------|---------|---------------|
| discovery | Identifies ECUs that support XCP on the CAN bus | Optional min/max arbitration ID range |
| info | Retrieves information from an XCP-capable ECU | Source and destination arbitration IDs |
| dump | Extracts memory contents from an XCP-capable ECU | Source and destination arbitration IDs, memory address, length |

Sources: [documentation/xcp.md:9-15]()

### Discovery Command

The discovery command scans the CAN bus for ECUs that respond to XCP connect commands. It provides options to limit the scan range for better performance.

```
caringcaribou xcp discovery [-min MIN] [-max MAX]
```

Where:
- `-min MIN`: Optional minimum arbitration ID to scan (defaults to 0x000)
- `-max MAX`: Optional maximum arbitration ID to scan (defaults to 0x7FF)

```mermaid
sequenceDiagram
    participant User
    participant XCP_Module as "XCP Module"
    participant CAN_Bus as "CAN Bus"
    participant ECUs as "ECUs"
    
    User->>XCP_Module: "xcp discovery" command
    XCP_Module->>XCP_Module: Set scan range (default or user-specified)
    loop For each arbitration ID in range
        XCP_Module->>CAN_Bus: Send XCP CONNECT command
        CAN_Bus->>ECUs: Broadcast command
        ECUs-->>CAN_Bus: XCP-capable ECUs respond
        CAN_Bus-->>XCP_Module: Collect responses
    end
    XCP_Module->>User: Display discovered XCP-capable ECUs
```

Sources: [documentation/xcp.md:25-39]()

### Info Command

The info command connects to a specific XCP-capable ECU and retrieves detailed information about its capabilities.

```
caringcaribou xcp info src dst
```

Where:
- `src`: Arbitration ID to transmit from
- `dst`: Arbitration ID to listen to

This command will typically display information such as:
- Protocol version
- Transport layer info
- Available resources
- Communication mode
- Maximum data length

Sources: [documentation/xcp.md:41-58]()

### Dump Command

The dump command allows extracting memory contents from an XCP-capable ECU, which can be useful for analyzing firmware or calibration data.

```
caringcaribou xcp dump [-f F] src dst start length
```

Where:
- `src`: Arbitration ID to transmit from
- `dst`: Arbitration ID to listen to
- `start`: Start address for memory dump
- `length`: Number of bytes to dump
- `-f F`: Optional file path to save the dumped data

```mermaid
sequenceDiagram
    participant User
    participant XCP_Module as "XCP Module"
    participant ECU as "XCP-capable ECU"
    
    User->>XCP_Module: "xcp dump" command with parameters
    XCP_Module->>ECU: Send XCP CONNECT command
    ECU-->>XCP_Module: Connect positive response
    
    XCP_Module->>ECU: Send SET_MTA command (Memory Transfer Address)
    ECU-->>XCP_Module: Positive response
    
    loop Until all requested bytes are read
        XCP_Module->>ECU: Send UPLOAD command
        ECU-->>XCP_Module: Return memory contents
        XCP_Module->>XCP_Module: Store data
    end
    
    alt If output file specified
        XCP_Module->>File: Write data to specified file
    else
        XCP_Module->>User: Display data (hex format)
    end
```

Sources: [documentation/xcp.md:60-80]()

## Implementation Architecture

The XCP module implementation follows a command-based architecture that interacts directly with the CAN bus through the common `can_actions.py` utility.

```mermaid
graph TD
    subgraph "XCP Module Implementation"
        XCP_Main["XCP Module Main"]
        Discovery_Impl["discovery() Implementation"]
        Info_Impl["info() Implementation"]
        Dump_Impl["dump() Implementation"]
        XCP_Connect["XCP Connect Handler"]
        XCP_Upload["XCP Upload Handler"]
        XCP_SetMTA["XCP Set MTA Handler"]
    end
    
    subgraph "CAN Interface"
        CanActions["can_actions.py"]
        CANSend["send_single_message()"]
        CANRecv["simple_filter_response()"]
    end
    
    XCP_Main --> Discovery_Impl
    XCP_Main --> Info_Impl
    XCP_Main --> Dump_Impl
    
    Discovery_Impl --> XCP_Connect
    Info_Impl --> XCP_Connect
    Dump_Impl --> XCP_Connect
    Dump_Impl --> XCP_SetMTA
    Dump_Impl --> XCP_Upload
    
    XCP_Connect --> CANSend
    XCP_Connect --> CANRecv
    XCP_SetMTA --> CANSend
    XCP_SetMTA --> CANRecv
    XCP_Upload --> CANSend
    XCP_Upload --> CANRecv
```

Sources: [documentation/xcp.md:1-81]()

## Practical Examples

### Discovering XCP-Capable ECUs

To scan the entire standard 11-bit CAN ID range for XCP-capable ECUs:

```
caringcaribou xcp discovery
```

To scan a limited range for better performance:

```
caringcaribou xcp discovery -min 0x600 -max 0x7FF
```

### Retrieving ECU Information

Once you've discovered an XCP-capable ECU (for example, at arbitration ID 0x554 responding to ID 0x555), you can retrieve its information:

```
caringcaribou xcp info 0x555 0x554
```

### Dumping Memory

To extract a bootloader section starting at memory address 0x1FFFB000 with length 0x4800 bytes:

```
caringcaribou xcp dump 0x3e8 0x3e9 0x1fffb000 0x4800 -f bootloader.hex
```

Sources: [documentation/xcp.md:19-23]()

## Security Implications

The XCP protocol provides powerful capabilities that can be used both for legitimate purposes and for potentially unauthorized access. Some security implications include:

1. **Direct Memory Access**: XCP allows direct reading and (potentially) writing to ECU memory
2. **No Authentication**: Many implementations lack strong authentication mechanisms
3. **Firmware Extraction**: Makes reverse engineering of ECU firmware possible
4. **Calibration Modification**: Allows potential modification of ECU calibration parameters

When using this module, be aware of the ethical and legal considerations of interacting with automotive systems.

## Related Modules

For diagnostic services using the UDS protocol, see the [UDS Module](#4.1).
For more general CAN message capture, see the [Dump Module](#4.4).
For sending raw CAN messages, see the [Send Module](#4.5).

Sources: [documentation/xcp.md:1-81](), [documentation/dump.md:1-139](), [documentation/send.md:1-116]()

---

# Page: DCM Module (Deprecated)

# DCM Module (Deprecated)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/dcm.md](documentation/dcm.md)

</details>



## Purpose and Scope

The DCM (Diagnostic Communication Manager) module is a deprecated diagnostic tool within Caring Caribou for interacting with vehicle ECUs using diagnostic communication protocols. This module provides functionality for ECU discovery, service identification, subfunction testing, and diagnostic trouble code (DTC) operations. 

**Note:** This module has been replaced by the [UDS Module](#4.1), which offers enhanced capabilities and better conformance to the Unified Diagnostic Services standard. The DCM module is maintained only for legacy compatibility reasons.

## Overview

The DCM module provides basic diagnostic communication capabilities for automotive security testing. It enables users to discover ECUs on the CAN bus, identify supported diagnostic services, test specific subfunctions, and interact with diagnostic trouble codes.

```mermaid
graph TD
    subgraph "DCM Module Architecture"
        User(["User"])
        CLI["Command Line Interface"]
        DCM["DCM Module"]
        
        subgraph "DCM Subcommands"
            Discovery["discovery<br>Find ECUs"]
            Services["services<br>Find supported services"]
            Subfunc["subfunc<br>Test subfunctions"]
            DTC["dtc<br>Read/Clear DTCs"]
        end
        
        ISO14229["iso14229_1.py<br>(UDS Protocol)"]
        ISO15765["iso15765_2.py<br>(ISO-TP)"]
        CanActions["can_actions.py"]
        CANBus["CAN Bus"]
    end
    
    User --> CLI
    CLI --> DCM
    DCM --> Discovery
    DCM --> Services
    DCM --> Subfunc
    DCM --> DTC
    
    Discovery --> ISO14229
    Services --> ISO14229
    Subfunc --> ISO14229
    DTC --> ISO14229
    
    ISO14229 --> ISO15765
    ISO15765 --> CanActions
    CanActions --> CANBus
```

Sources: [documentation/dcm.md:1-28]()

## Command-Line Interface

The DCM module is accessed through the Caring Caribou command-line interface with the following structure:

```
caringcaribou dcm [subcommand] [options]
```

Available subcommands:
- `discovery`: Find ECUs on the CAN bus
- `services`: Discover supported diagnostic services on a specific ECU
- `subfunc`: Test specific subfunctions within a service
- `dtc`: Read or clear Diagnostic Trouble Codes

Example usage:
```
caringcaribou dcm discovery
caringcaribou dcm services 0x733 0x633
caringcaribou dcm subfunc 0x733 0x633 0x22 2 3
caringcaribou dcm dtc 0x7df 0x7e8
```

Sources: [documentation/dcm.md:4-28]()

## Module Functionality

The DCM module is designed to work with diagnostic protocols used in automotive systems, particularly focusing on the UDS (ISO 14229) protocol. As shown in the diagram below, the module follows a specific workflow for handling diagnostic requests and responses.

```mermaid
sequenceDiagram
    participant User
    participant DCM as DCM Module
    participant UDS as ISO14229 (UDS)
    participant TP as ISO15765 (ISO-TP)
    participant CAN as CAN Bus
    participant ECU as Target ECU

    User->>DCM: Execute command
    
    alt discovery command
        DCM->>DCM: Generate tester present messages
        DCM->>UDS: Format UDS message
        UDS->>TP: Segment message
        TP->>CAN: Send CAN frames
        CAN->>ECU: Transmit to ECUs
        ECU->>CAN: Send responses
        CAN->>TP: Receive frames
        TP->>UDS: Reassemble message
        UDS->>DCM: Parse response
        DCM->>User: Display discovered ECUs
    else services command
        DCM->>UDS: Format service inquiry messages
        UDS->>TP: Segment messages
        TP->>CAN: Send to specified ECU
        CAN->>ECU: Transmit to target ECU
        ECU->>CAN: Send service support responses
        CAN->>TP: Receive frames
        TP->>UDS: Reassemble messages
        UDS->>DCM: Parse responses
        DCM->>User: Display supported services
    else subfunc or dtc command
        DCM->>UDS: Format specific diagnostic request
        UDS->>TP: Segment message
        TP->>CAN: Send to specified ECU
        CAN->>ECU: Transmit to target ECU
        ECU->>CAN: Send diagnostic response
        CAN->>TP: Receive frames
        TP->>UDS: Reassemble message
        UDS->>DCM: Parse response
        DCM->>User: Display results
    end
```

Sources: [documentation/dcm.md:1-115]()

## Subcommands

### Discovery Subcommand

The `discovery` subcommand scans the CAN bus for ECUs that respond to diagnostic requests. It sends tester present messages to various arbitration IDs and looks for responses.

```
caringcaribou dcm discovery [-min MIN] [-max MAX] [-nostop] [-blacklist B [B ...]] [-autoblacklist N]
```

Options:
- `-min MIN`: Minimum arbitration ID to scan (default is minimum allowed ID)
- `-max MAX`: Maximum arbitration ID to scan (default is maximum allowed ID)
- `-nostop`: Continue scanning until the end of range instead of stopping after finding ECUs
- `-blacklist B [B ...]`: Arbitration IDs to ignore during scanning
- `-autoblacklist N`: Scan for interfering signals for N seconds and blacklist matching arbitration IDs

Sources: [documentation/dcm.md:30-51]()

### Services Subcommand

The `services` subcommand identifies which diagnostic services are supported by a specific ECU.

```
caringcaribou dcm services src dst
```

Arguments:
- `src`: Arbitration ID to transmit from
- `dst`: Arbitration ID to listen to (the target ECU)

This command will attempt to send requests for each possible service ID to the ECU and report which ones are supported based on the responses.

Sources: [documentation/dcm.md:53-71]()

### Subfunc Subcommand

The `subfunc` subcommand tests specific subfunctions within a diagnostic service.

```
caringcaribou dcm subfunc [-show] src dst service i [i ...]
```

Arguments:
- `src`: Arbitration ID to transmit from
- `dst`: Arbitration ID to listen to (the target ECU)
- `service`: Service ID (e.g., 0x22 for Read DID)
- `i`: Sub-function indices to test

Options:
- `-show`: Show data in the terminal

This command allows for testing various subfunctions of a specific service, such as different data identifiers within the Read DID service.

Sources: [documentation/dcm.md:73-94]()

### DTC Subcommand

The `dtc` subcommand reads or clears Diagnostic Trouble Codes (DTCs) from an ECU.

```
caringcaribou dcm dtc [-clear] src dst
```

Arguments:
- `src`: Arbitration ID to transmit from
- `dst`: Arbitration ID to listen to (the target ECU)

Options:
- `-clear`: Clear DTCs and Malfunction Indicator Lamp (MIL)

This command allows for reading the current DTCs stored in an ECU or clearing them.

Sources: [documentation/dcm.md:96-115]()

## Relationship to UDS Module

The DCM module has been deprecated in favor of the UDS module, which provides more comprehensive and standards-compliant diagnostic capabilities. The following diagram shows the functional overlap and differences between the two modules:

```mermaid
graph TD
    subgraph "Diagnostic Capabilities"
        subgraph "DCM Module"
            DCM_Discovery["Discovery"]
            DCM_Services["Services"]
            DCM_Subfunc["Subfunctions"]
            DCM_DTC["DTC Operations"]
        end
        
        subgraph "UDS Module"
            UDS_Discovery["Discovery"]
            UDS_Services["Services"]
            UDS_Subfunc["Subservices"]
            UDS_DTC["DTC Operations"]
            UDS_ECUReset["ECU Reset"]
            UDS_TesterPresent["Tester Present"]
            UDS_Security["Security Access"]
            UDS_DID["DID Operations"]
            UDS_Memory["Memory Operations"]
            UDS_Auto["Automated Scans"]
        end
    end
    
    DCM_Discovery -.Replaced by.-> UDS_Discovery
    DCM_Services -.Replaced by.-> UDS_Services
    DCM_Subfunc -.Replaced by.-> UDS_Subfunc
    DCM_DTC -.Replaced by.-> UDS_DTC
```

As shown in the diagram, the UDS module provides all the functionality of the DCM module, plus additional capabilities not available in DCM:
- ECU Reset operations
- Tester Present functionality
- Security Access (seed/key)
- Enhanced DID operations
- Memory Read/Write operations
- Automated diagnostic scans

Sources: [documentation/dcm.md:1-3]()

## Migration from DCM to UDS

Users are encouraged to migrate from the DCM module to the UDS module. The following table shows the equivalent commands in both modules:

| DCM Command | UDS Equivalent | Notes |
|-------------|----------------|-------|
| `dcm discovery` | `uds discovery` | UDS provides more features like customizable discovery patterns |
| `dcm services` | `uds services` | UDS includes improved service identification and reporting |
| `dcm subfunc` | `uds discovery subfunc` | UDS offers better subfunction organization and more detailed results |
| `dcm dtc` | `uds dtc` | UDS provides enhanced DTC handling capabilities |

While the DCM module continues to be supported for legacy reasons, all new development and feature enhancements are directed to the UDS module. For comprehensive information about the UDS module's capabilities, please refer to the [UDS Module documentation](#4.1).

Sources: [documentation/dcm.md:1-3]()

---

# Page: Utilities Reference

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

# Page: CAN Actions

# CAN Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [caringcaribou/utils/can_actions.py](caringcaribou/utils/can_actions.py)
- [caringcaribou/utils/constants.py](caringcaribou/utils/constants.py)

</details>



## Purpose and Scope

This document describes the CAN Actions utility, which provides a foundation for CAN bus interaction within Caring Caribou. The CAN Actions API handles low-level CAN communications, offering functions for sending and receiving CAN messages, managing message listeners, and performing bruteforce operations.

CAN Actions serves as the core communication layer that higher-level diagnostic protocols (like [ISO-TP](#5.3) and [UDS](#5.2)) depend on. It abstracts away the details of the physical CAN interface, providing a consistent API for all modules in the system.

## Position in System Architecture

CAN Actions serves as the foundation for all CAN bus communication in Caring Caribou:

```mermaid
graph TD
    subgraph "Application Modules"
        UDS["UDS Module"]
        XCP["XCP Module"]
        Fuzzer["Fuzzer Module"]
        Dump["Dump Module"]
        Send["Send Module"]
        Listener["Listener Module"]
        UDS_Fuzz["UDS Fuzzer Module"]
        DOIP["DoIP Module"]
    end
    
    subgraph "Protocol Layers"
        ISO15765["iso15765_2.py<br>ISO-TP Protocol"]
        ISO14229["iso14229_1.py<br>UDS Protocol"]
    end
    
    subgraph "Core CAN Utilities"
        CanActions["can_actions.py<br>CanActions class"]
    end
    
    CANBus["CAN Bus Hardware Interface"]
    
    UDS --> ISO14229
    UDS_Fuzz --> ISO14229
    DOIP --> ISO14229
    
    ISO14229 --> ISO15765
    ISO15765 --> CanActions
    
    XCP --> CanActions
    Fuzzer --> CanActions
    Dump --> CanActions
    Send --> CanActions
    Listener --> CanActions
    
    CanActions --> CANBus
```

Sources: [caringcaribou/utils/can_actions.py:63-216]()

## Core Components

The CAN Actions utility consists of two main components:

```mermaid
classDiagram
    class CanActions {
        +bus
        +arb_id
        +bruteforce_running
        +notifier
        +__init__(arb_id, notifier_enabled)
        +send(data, arb_id, is_extended, is_error, is_remote, is_fd)
        +enable_notifier()
        +disable_notifier()
        +add_listener(listener)
        +clear_listeners()
        +set_listener(listener)
        +bruteforce_arbitration_id(data, callback, min_id, max_id, callback_end)
        +bruteforce_data(data, bruteforce_index, callback, min_value, max_value, callback_end)
        +bruteforce_data_new(data, bruteforce_indices, callback, min_value, max_value, callback_done)
        +send_single_message_with_callback(data, callback)
        +bruteforce_stop()
    }
    
    class auto_blacklist {
        <<function>>
        +auto_blacklist(bus, duration, classifier_function, print_results)
    }
```

Sources: [caringcaribou/utils/can_actions.py:16-216]()

### The `auto_blacklist` Function

The `auto_blacklist` function is a standalone utility that helps identify and blacklist CAN arbitration IDs based on a user-defined classifier function. This is useful when you need to filter out irrelevant messages during testing or analysis.

**Function Signature:**
```
auto_blacklist(bus, duration, classifier_function, print_results) -> set
```

**Parameters:**
- `bus` - The CAN bus instance to listen on
- `duration` - How long to scan for messages (in seconds)
- `classifier_function` - Function that returns True if a message should be blacklisted
- `print_results` - Whether to print progress and results to stdout

**Returns:**
- A set of arbitration IDs that matched the classifier criteria

Sources: [caringcaribou/utils/can_actions.py:16-61]()

### The `CanActions` Class

The `CanActions` class provides the core functionality for interacting with a CAN bus. It handles:

1. CAN bus initialization
2. Message sending and receiving
3. Listener management for message callbacks
4. Various bruteforce operations (for discovering arbitration IDs and testing message data)

Sources: [caringcaribou/utils/can_actions.py:64-216]()

## Initialization and Bus Management

### Creating a CanActions Instance

The `CanActions` class initializes a connection to the CAN bus and sets up the foundation for message handling:

```python
# Initialize with default arbitration ID
can_actions = CanActions(arb_id=0x123)

# Initialize without a default arbitration ID (must specify ID when sending)
can_actions = CanActions() 

# Initialize with notifier disabled (no message callbacks)
can_actions = CanActions(notifier_enabled=False)
```

The class supports the context manager protocol, allowing it to be used with the `with` statement:

```python
with CanActions(arb_id=0x123) as ca:
    ca.send([0x01, 0x02, 0x03])
    # Bus is automatically shut down when exiting the context
```

Sources: [caringcaribou/utils/can_actions.py:66-86]()

## Sending CAN Messages

The `send` method is used to transmit CAN messages on the bus:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant CA as "CanActions"
    participant CAN as "CAN Bus"
    
    User->>CA: send(data, arb_id, is_extended, ...)
    Note over CA: Check data length
    Note over CA: Set arbitration ID (default<br>or specified)
    Note over CA: Determine if extended<br>format required
    CA->>CA: Create can.Message
    CA->>CAN: bus.send(msg)
```

**Method Signature:**
```
send(data, arb_id=None, is_extended=None, is_error=False, is_remote=False, is_fd=False)
```

**Parameters:**
- `data` - List of bytes to send (up to 8 bytes, or more for CAN FD)
- `arb_id` - Arbitration ID (uses default if None)
- `is_extended` - Whether to use extended ID format (automatically determined if None)
- `is_error` - Whether the message is an error frame
- `is_remote` - Whether the message is a remote frame
- `is_fd` - Whether to use CAN FD format (flexible data rate)

**Key Features:**
- Automatically uses extended format (29-bit) when necessary
- Handles CAN FD messages with larger payloads when supported by the bus
- Falls back to default arbitration ID if none is specified

Sources: [caringcaribou/utils/can_actions.py:107-129]()

## Listener Management

The `CanActions` class provides a notification system for receiving CAN messages through callback listeners:

```mermaid
flowchart TD
    subgraph "CAN Actions"
        CA["CanActions Instance"]
        N["Notifier"]
        L1["Listener 1"]
        L2["Listener 2"]
        L3["Listener 3"]
    end
    
    CANBus["CAN Bus"]
    
    CANBus -- "Incoming Messages" --> N
    N --> L1
    N --> L2
    N --> L3
    
    CA -- "enable_notifier()" --> N
    CA -- "add_listener()" --> N
    CA -- "set_listener()" --> N
    CA -- "clear_listeners()" --> N
    CA -- "disable_notifier()" --> N
```

### Key Methods:

- `enable_notifier()` - Creates a notifier for handling message callbacks
- `disable_notifier()` - Gracefully stops the notifier and clears listeners
- `add_listener(listener)` - Adds a listener to receive message callbacks
- `clear_listeners()` - Removes all listeners
- `set_listener(listener)` - Replaces all listeners with a single one

**Example Usage:**
```python
def message_handler(msg):
    print(f"Received: {msg}")

with CanActions() as ca:
    # Set up a single listener
    ca.set_listener(message_handler)
    
    # Or add multiple listeners
    ca.add_listener(message_handler)
    ca.add_listener(another_handler)
```

Sources: [caringcaribou/utils/can_actions.py:88-105]()

## Bruteforce Capabilities

The `CanActions` class provides several methods for bruteforcing different aspects of CAN messages:

### 1. Bruteforce Arbitration ID

Tests a range of arbitration IDs with a fixed data payload, calling a callback function with each response:

```python
def response_handler(arb_id):
    def handle_msg(msg):
        if msg.data == [0x7F, 0x10, 0x78]:
            print(f"Found response at ID: 0x{arb_id:x}")
    return handle_msg

ca.bruteforce_arbitration_id(
    data=[0x10, 0x01],
    callback=response_handler,
    min_id=0x100,
    max_id=0x200
)
```

**Method Signature:**
```
bruteforce_arbitration_id(data, callback, min_id, max_id, callback_end=None)
```

Sources: [caringcaribou/utils/can_actions.py:131-166]()

### 2. Bruteforce Data Values

Tests different values at a specific position in the data payload:

```python
def response_handler(value):
    def handle_msg(msg):
        if msg.data[0] == 0x50:
            print(f"Found working value: 0x{value:02x}")
    return handle_msg

ca.bruteforce_data(
    data=[0x00, 0x01, 0x02], 
    bruteforce_index=0,
    callback=response_handler,
    min_value=0,
    max_value=255
)
```

**Method Signature:**
```
bruteforce_data(data, bruteforce_index, callback, min_value=0, max_value=255, callback_end=None)
```

Sources: [caringcaribou/utils/can_actions.py:167-180]()

### 3. Advanced Multi-Position Bruteforce

Tests all combinations of values at multiple positions in the data payload:

```python
def response_handler(values):
    def handle_msg(msg):
        if msg.data[0] == 0x50:
            print(f"Found working values: {values}")
    return handle_msg

ca.bruteforce_data_new(
    data=[0x00, 0x00, 0x00, 0x00],
    bruteforce_indices=[1, 2],
    callback=response_handler
)
```

**Method Signature:**
```
bruteforce_data_new(data, bruteforce_indices, callback, min_value=0, max_value=255, callback_done=None)
```

Sources: [caringcaribou/utils/can_actions.py:182-210]()

### Stopping Bruteforce Operations

All bruteforce operations can be stopped by calling:

```python
ca.bruteforce_stop()
```

This sets the internal `bruteforce_running` flag to `False`, causing the bruteforce loop to exit at the next iteration.

Sources: [caringcaribou/utils/can_actions.py:215-216]()

## Sending Single Messages with Callback

For simple request-response interactions, the `send_single_message_with_callback` method provides a convenient shortcut:

```python
def response_handler(msg):
    print(f"Response received: {msg.data}")

ca.send_single_message_with_callback([0x10, 0x01], response_handler)
```

**Method Signature:**
```
send_single_message_with_callback(data, callback)
```

This method sets up a listener for the callback, sends the message, and lets the callback handle any responses.

Sources: [caringcaribou/utils/can_actions.py:211-213]()

## Constants and Limitations

The `can_actions.py` module uses several constants defined in `constants.py`:

| Constant | Value | Description |
|----------|-------|-------------|
| `ARBITRATION_ID_MIN` | 0x0 | Minimum valid arbitration ID |
| `ARBITRATION_ID_MAX` | 0x7FF | Maximum standard-format arbitration ID (11-bit) |
| `ARBITRATION_ID_MAX_EXTENDED` | 0x1FFFFFFF | Maximum extended-format arbitration ID (29-bit) |
| `BYTE_MIN` | 0x00 | Minimum byte value |
| `BYTE_MAX` | 0xFF | Maximum byte value |
| `MAX_MESSAGE_LENGTH` | 0x8 | Maximum CAN message length (8 bytes for standard CAN) |

Sources: [caringcaribou/utils/constants.py:2-9]()

## Default Settings

Several default settings control the behavior of the CAN Actions utility:

| Setting | Value | Description |
|---------|-------|-------------|
| `MESSAGE_DELAY` | 0.1 | Default delay (seconds) between sending messages in bruteforce operations |
| `DELAY_STEP` | 0.02 | Time increment for the delay in `bruteforce_data_new` |
| `NOTIFIER_STOP_DURATION` | 0.5 | Duration to wait when stopping the notifier to prevent threading issues |
| `DEFAULT_INTERFACE` | None | Global CAN interface setting (typically maps to "can0") |

Sources: [caringcaribou/utils/can_actions.py:7-13]()

---

# Page: ISO 14229-1 (UDS Protocol)

# ISO 14229-1 (UDS Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [caringcaribou/modules/uds.py](caringcaribou/modules/uds.py)
- [caringcaribou/utils/iso14229_1.py](caringcaribou/utils/iso14229_1.py)

</details>



## Purpose and Scope

This document covers the implementation of the ISO 14229-1 Unified Diagnostic Services (UDS) protocol in Caring Caribou. The UDS protocol is an automotive diagnostic communication standard that defines data formats and communication requirements for diagnostic services in vehicle electronic control units (ECUs). This implementation provides the core functionality for interacting with ECUs using the UDS protocol over the ISO-TP transport layer. For information about the ISO-TP transport layer implementation, see [ISO 15765-2 (ISO-TP)](#5.3).

Sources: [caringcaribou/utils/iso14229_1.py:1-591]()

## UDS Protocol Overview

The Unified Diagnostic Services (UDS) protocol defines a client-server communication model where a diagnostic tool (client) sends requests to an ECU (server), which then processes these requests and sends back responses. The communication typically occurs over a CAN bus using the ISO-TP transport protocol to handle message segmentation.

```mermaid
sequenceDiagram
    participant "Client (Diagnostic Tool)" as Client
    participant "CAN Bus" as CAN
    participant "Server (ECU)" as ECU
    
    Client->>CAN: UDS Request (Service ID + Parameters)
    Note over CAN: ISO-TP handles message segmentation
    CAN->>ECU: UDS Request
    
    alt Positive Response
        ECU->>CAN: Positive Response (Service ID + 0x40 + Data)
        CAN->>Client: Positive Response
    else Negative Response
        ECU->>CAN: Negative Response (0x7F + Service ID + NRC)
        CAN->>Client: Negative Response
    end
```

Sources: [caringcaribou/utils/iso14229_1.py:221-320]()

## Protocol Implementation Architecture

The Caring Caribou UDS implementation consists of classes for message handling, service definitions, and response processing. The `Iso14229_1` class provides the primary interface for UDS operations.

```mermaid
classDiagram
    class Iso14229_1 {
        +send_request()
        +receive_response()
        +diagnostic_session_control()
        +ecu_reset()
        +security_access_request_seed()
        +security_access_send_key()
        +read_data_by_identifier()
        +write_data_by_identifier()
        +read_memory_by_address()
        +is_positive_response()
        +is_negative_response()
    }
    
    class ServiceID {
        +DIAGNOSTIC_SESSION_CONTROL
        +ECU_RESET
        +READ_DATA_BY_IDENTIFIER
        +WRITE_DATA_BY_IDENTIFIER
        +SECURITY_ACCESS
        +TESTER_PRESENT
        +READ_MEMORY_BY_ADDRESS
        +WRITE_MEMORY_BY_ADDRESS
    }
    
    class NegativeResponseCodes {
        +POSITIVE_RESPONSE
        +SERVICE_NOT_SUPPORTED
        +SUB_FUNCTION_NOT_SUPPORTED
        +SECURITY_ACCESS_DENIED
        +INVALID_KEY
    }
    
    class Services {
        +DiagnosticSessionControl
        +EcuReset
        +SecurityAccess
        +TesterPresent
    }
    
    Iso14229_1 --> ServiceID : uses
    Iso14229_1 --> NegativeResponseCodes : handles
    Iso14229_1 --> Services : implements
```

Sources: [caringcaribou/utils/iso14229_1.py:74-104](), [caringcaribou/utils/iso14229_1.py:12-71](), [caringcaribou/utils/iso14229_1.py:111-211](), [caringcaribou/utils/iso14229_1.py:221-590]()

## Service IDs and Negative Response Codes

The UDS protocol defines various service IDs for different diagnostic operations and negative response codes (NRCs) for error conditions.

### Service IDs

| Service ID | Name | Description |
|------------|------|-------------|
| 0x10 | DIAGNOSTIC_SESSION_CONTROL | Control the diagnostic session type |
| 0x11 | ECU_RESET | Reset the ECU |
| 0x14 | CLEAR_DIAGNOSTIC_INFORMATION | Clear diagnostic information |
| 0x22 | READ_DATA_BY_IDENTIFIER | Read data using a data identifier |
| 0x23 | READ_MEMORY_BY_ADDRESS | Read memory at a specific address |
| 0x27 | SECURITY_ACCESS | Request seed or send key for security access |
| 0x2E | WRITE_DATA_BY_IDENTIFIER | Write data using a data identifier |
| 0x3D | WRITE_MEMORY_BY_ADDRESS | Write memory at a specific address |
| 0x3E | TESTER_PRESENT | Keep the diagnostic session active |

Sources: [caringcaribou/utils/iso14229_1.py:74-104](), [caringcaribou/modules/uds.py:14-45]()

### Negative Response Codes

| NRC | Name | Description |
|-----|------|-------------|
| 0x10 | GENERAL_REJECT | General rejection |
| 0x11 | SERVICE_NOT_SUPPORTED | Service not supported |
| 0x12 | SUB_FUNCTION_NOT_SUPPORTED | Sub-function not supported |
| 0x13 | INCORRECT_MESSAGE_LENGTH_OR_INVALID_FORMAT | Incorrect message length or format |
| 0x33 | SECURITY_ACCESS_DENIED | Security access denied |
| 0x35 | INVALID_KEY | Invalid key provided for security access |
| 0x78 | REQUEST_CORRECTLY_RECEIVED_RESPONSE_PENDING | Request received, response pending |
| 0x7E | SUB_FUNCTION_NOT_SUPPORTED_IN_ACTIVE_SESSION | Sub-function not supported in active session |
| 0x7F | SERVICE_NOT_SUPPORTED_IN_ACTIVE_SESSION | Service not supported in active session |

Sources: [caringcaribou/utils/iso14229_1.py:12-71](), [caringcaribou/modules/uds.py:47-89]()

## UDS Message Format

UDS messages follow a specific format for requests and responses:

### Request Format

```
[Service ID] [Sub-function (optional)] [Parameters (optional)]
```

### Positive Response Format

```
[Service ID + 0x40] [Sub-function (optional)] [Response Data (optional)]
```

### Negative Response Format

```
[0x7F] [Request Service ID] [Negative Response Code]
```

The following diagram illustrates the relationship between requests and responses:

```mermaid
graph TD
    subgraph "Request"
        R_SI["Service ID (SI)"]
        R_SF["Sub-function (optional)"]
        R_DATA["Parameters (optional)"]
    end
    
    subgraph "Positive Response"
        PR_SI["Service ID + 0x40"]
        PR_SF["Sub-function (optional)"]
        PR_DATA["Response Data (optional)"]
    end
    
    subgraph "Negative Response"
        NR_SI["0x7F (NR_SI)"]
        NR_RSI["Request Service ID"]
        NR_CODE["Negative Response Code (NRC)"]
    end
    
    R_SI -->|"Success"| PR_SI
    R_SI -->|"Failure"| NR_SI
    R_SI -->|"Copied to"| NR_RSI
```

Sources: [caringcaribou/utils/iso14229_1.py:295-320](), [caringcaribou/utils/iso14229_1.py:233-252]()

## Core UDS Services Implementation

### Diagnostic Session Control

The Diagnostic Session Control service (0x10) defines the diagnostic environment by setting the session type, which determines which diagnostic services are available.

```mermaid
graph TD
    DSC["DiagnosticSessionControl (0x10)"]
    
    subgraph "Session Types"
        DEFAULT["DEFAULT_SESSION (0x01)"]
        PROGRAMMING["PROGRAMMING_SESSION (0x02)"]
        EXTENDED["EXTENDED_DIAGNOSTIC_SESSION (0x03)"]
        SAFETY["SAFETY_SYSTEM_DIAGNOSTIC_SESSION (0x04)"]
        OEM["VEHICLE_MANUFACTURER_SESSION (0x40-0x5F)"]
        SUPPLIER["SYSTEM_SUPPLIER_SESSION (0x60-0x7E)"]
    end
    
    DSC --> DEFAULT
    DSC --> PROGRAMMING
    DSC --> EXTENDED
    DSC --> SAFETY
    DSC --> OEM
    DSC --> SUPPLIER
```

Sources: [caringcaribou/utils/iso14229_1.py:115-132](), [caringcaribou/utils/iso14229_1.py:489-506]()

### ECU Reset

The ECU Reset service (0x11) allows resetting the ECU with different reset types.

```mermaid
graph TD
    ECU_RESET["ECU Reset (0x11)"]
    
    subgraph "Reset Types"
        HARD["HARD_RESET (0x01)"]
        KEY_OFF_ON["KEY_OFF_ON_RESET (0x02)"]
        SOFT["SOFT_RESET (0x03)"]
        ENABLE_RPD["ENABLE_RAPID_POWER_SHUTDOWN (0x04)"]
        DISABLE_RPD["DISABLE_RAPID_POWER_SHUTDOWN (0x05)"]
    end
    
    ECU_RESET --> HARD
    ECU_RESET --> KEY_OFF_ON
    ECU_RESET --> SOFT
    ECU_RESET --> ENABLE_RPD
    ECU_RESET --> DISABLE_RPD
```

Sources: [caringcaribou/utils/iso14229_1.py:134-148](), [caringcaribou/utils/iso14229_1.py:508-523]()

### Security Access

The Security Access service (0x27) implements a challenge-response mechanism for accessing protected functions. It uses a request seed/send key procedure.

```mermaid
sequenceDiagram
    participant Client
    participant ECU
    
    Client->>ECU: Security Access - Request Seed (0x27, level)
    ECU->>Client: Seed (0x67, level, seed_data)
    Client->>ECU: Security Access - Send Key (0x27, level+1, key_data)
    
    alt Valid Key
        ECU->>Client: Positive Response (0x67, level+1)
    else Invalid Key
        ECU->>Client: Negative Response (0x7F, 0x27, 0x35)
    end
```

Sources: [caringcaribou/utils/iso14229_1.py:150-206](), [caringcaribou/utils/iso14229_1.py:525-563]()

### Data Identifier Operations

Services for reading and writing data using identifiers (DIDs).

```mermaid
graph TD
    READ_DID["ReadDataByIdentifier (0x22)"]
    WRITE_DID["WriteDataByIdentifier (0x2E)"]
    
    READ_DID --> DID1["Specific DID (e.g. 0x1234)"]
    WRITE_DID --> DID2["Specific DID (e.g. 0x1234)"]
    
    DID1 --> DATA1["Response Data"]
    DID2 --> DATA2["Write Data"]
```

Sources: [caringcaribou/utils/iso14229_1.py:321-339](), [caringcaribou/utils/iso14229_1.py:410-429]()

### Memory Operations

Services for reading and writing memory by address.

```mermaid
graph TD
    READ_MEM["ReadMemoryByAddress (0x23)"]
    WRITE_MEM["WriteMemoryByAddress (0x3D)"]
    
    READ_MEM --> MEM_ADDR1["Memory Address + Size"]
    WRITE_MEM --> MEM_ADDR2["Memory Address + Size + Data"]
    
    MEM_ADDR1 --> MEM_DATA1["Memory Contents"]
    MEM_ADDR2 --> MEM_DATA2["Write Data to Memory"]
```

Sources: [caringcaribou/utils/iso14229_1.py:341-372](), [caringcaribou/utils/iso14229_1.py:374-408]()

## Using the UDS Implementation

The `Iso14229_1` class works with the ISO-TP transport layer to send and receive UDS messages. Here's the general usage pattern:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant UDS as "Iso14229_1"
    participant TP as "IsoTp"
    participant CAN as "CAN Bus"
    
    App->>TP: Create IsoTp(arb_id_request, arb_id_response)
    App->>UDS: Create Iso14229_1(tp)
    App->>UDS: Call service method (e.g., read_data_by_identifier)
    UDS->>TP: send_request(data)
    TP->>CAN: Send ISO-TP frames
    CAN-->>TP: Receive ISO-TP frames
    UDS->>TP: indication(wait_window)
    TP-->>UDS: Return assembled message
    UDS-->>App: Return response data
```

Sources: [caringcaribou/utils/iso14229_1.py:221-294](), [caringcaribou/modules/uds.py:528-540]()

### Response Handling

The UDS implementation provides methods to check if a response is positive or negative:

```python
def is_positive_response(response):
    return response is not None and len(response) >= 2 and response[0] != Constants.NR_SI

def is_negative_response(response):
    return response is not None and len(response) == 3 and response[0] == Constants.NR_SI
```

Sources: [caringcaribou/utils/iso14229_1.py:295-320]()

### Example: Security Access Flow

The security access procedure typically involves:

1. Entering a diagnostic session
2. Requesting a seed
3. Computing a key based on the seed
4. Sending the key

```mermaid
flowchart TD
    A["Start"] --> B["Enter Diagnostic Session"]
    B --> C["Request Seed"]
    C --> D["Compute Key from Seed"]
    D --> E["Send Key"]
    
    E --> F{"Access Granted?"}
    F -->|"Yes"| G["Perform Protected Operations"]
    F -->|"No"| H["Handle Access Denial"]
    
    G --> I["End"]
    H --> I
```

Sources: [caringcaribou/modules/uds.py:702-753]()

## High-Level UDS Operations

The UDS module in Caring Caribou provides several high-level operations:

### Service Discovery

Discovers supported UDS services on a target ECU by sending requests for different service IDs and analyzing responses.

```mermaid
flowchart TD
    A["Start Service Discovery"] --> B["For each potential service ID"]
    B --> C["Send UDS request"]
    C --> D{"Response received?"}
    D -->|"Yes"| E{"Positive response or<br>meaningful negative response?"}
    D -->|"No"| B
    E -->|"Yes"| F["Add to supported services"]
    E -->|"No"| B
    F --> B
    B --> G["End Discovery"]
```

Sources: [caringcaribou/modules/uds.py:359-417]()

### UDS Discovery

Scans for ECUs supporting diagnostic services by sending diagnostic session control messages to different arbitration IDs.

```mermaid
flowchart TD
    A["Start UDS Discovery"] --> B["For each potential client ID"]
    B --> C["Send Diagnostic Session Control"]
    C --> D{"Valid response received?"}
    D -->|"Yes"| E{"Verify response"}
    D -->|"No"| B
    E -->|"Valid"| F["Add to found ECUs"]
    E -->|"Invalid"| B
    F --> B
    B --> G["End Discovery"]
```

Sources: [caringcaribou/modules/uds.py:157-324]()

### ECU Reset

Sends an ECU Reset request with the specified reset type.

```mermaid
flowchart TD
    A["ECU Reset Request"] --> B["Send ECU Reset with type"]
    B --> C{"Response received?"}
    C -->|"Yes"| D{"Positive response?"}
    C -->|"No"| E["No response"]
    D -->|"Yes"| F["Reset successful"]
    D -->|"No"| G["Process negative response"]
    E --> H["End"]
    F --> H
    G --> H
```

Sources: [caringcaribou/modules/uds.py:603-699]()

### Reading DIDs and Memory

Allows reading data by identifier (DID) or from memory addresses.

```mermaid
flowchart TD
    A["Start Reading"] --> B{"Reading DIDs or Memory?"}
    B -->|"DIDs"| C["For each DID in range"]
    B -->|"Memory"| D["For each address in range"]
    
    C --> E["Send ReadDataByIdentifier"]
    D --> F["Send ReadMemoryByAddress"]
    
    E --> G{"Positive response?"}
    F --> H{"Positive response?"}
    
    G -->|"Yes"| I["Store DID and data"]
    G -->|"No"| C
    
    H -->|"Yes"| J["Store address and data"]
    H -->|"No"| D
    
    I --> C
    J --> D
    
    C --> K["End Reading"]
    D --> K
```

Sources: [caringcaribou/modules/uds.py:1068-1144](), [caringcaribou/modules/uds.py:1168-1248]()

## Conclusion

The ISO 14229-1 (UDS) implementation in Caring Caribou provides a comprehensive interface for performing diagnostic operations on automotive ECUs. It handles the complexities of the UDS protocol, including service requests, response processing, and error handling. This implementation is used by various modules in Caring Caribou to perform tasks such as service discovery, security testing, and diagnostic operations.

---

# Page: ISO 15765-2 (ISO-TP)

# ISO 15765-2 (ISO-TP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the ISO 15765-2 (ISO-TP) transport protocol implementation within Caring Caribou. ISO-TP is a transport layer protocol that enables the transmission of messages longer than 8 bytes over CAN by segmenting them into multiple frames. It serves as a critical middleware between the low-level CAN communication and higher-level diagnostic protocols such as ISO 14229-1 (UDS). For information about the UDS protocol implementation, see [ISO 14229-1 (UDS Protocol)](#5.2).

Sources: [README.md:130-131]()

## Overview of ISO-TP

ISO-TP (ISO 15765-2) solves a fundamental limitation of the CAN protocol - the 8-byte maximum data length. It provides a standardized way to:

1. Segment large messages into multiple CAN frames
2. Reassemble received frames into complete messages
3. Control the flow of multi-frame transmissions
4. Handle addressing between network participants

In Caring Caribou, ISO-TP is implemented in the `iso15765_2.py` utility file and provides the foundation for higher-level diagnostic protocols like UDS.

Sources: [README.md:130-131]()

## Position in the Protocol Stack

ISO-TP occupies a critical middle layer in the Caring Caribou protocol stack:

```mermaid
flowchart TD
    subgraph "Protocol Stack"
        direction TB
        UDS["iso14229_1.py (UDS)"]
        ISOTP["iso15765_2.py (ISO-TP)"]
        CAN["can_actions.py (CAN)"]
        
        UDS --> ISOTP
        ISOTP --> CAN
        CAN --> CANBUS["Physical CAN Bus"]
    end
    
    subgraph "Modules Using ISO-TP"
        UDSMod["UDS Module"]
        UDSFuzz["UDS Fuzzer Module"]
        DoIP["DoIP Module"]
        
        UDSMod --> UDS
        UDSFuzz --> UDS
        DoIP --> UDS
    end
```

**Diagram: ISO-TP Protocol Stack Position**

Sources: [README.md:127-131]()

## ISO-TP Frame Types

ISO-TP defines four different frame types to handle message transmission:

```mermaid
flowchart LR
    subgraph "ISO-TP Frame Types"
        SF["Single Frame (SF)"]
        FF["First Frame (FF)"]
        CF["Consecutive Frame (CF)"]
        FC["Flow Control (FC)"]
    end
    
    subgraph "Usage"
        SF --> |"Messages ≤ 7 bytes"| Complete["Complete message in one frame"]
        FF --> |"First frame of messages > 7 bytes"| Multi["Multi-frame message"]
        CF --> |"Subsequent frames"| Multi
        FC --> |"Sent by receiver"| FlowCtrl["Controls transmission pace"]
    end
```

**Diagram: ISO-TP Frame Types and Usage**

Sources: [README.md:130-131]()

## ISO-TP Communication Flow

Below is the typical message flow for a multi-frame ISO-TP transmission:

```mermaid
sequenceDiagram
    participant Sender
    participant Receiver
    
    Note over Sender,Receiver: Multi-frame message transmission
    
    Sender->>Receiver: First Frame (FF) - Contains first segment and total length
    Receiver->>Sender: Flow Control (FC) - Contains BlockSize and SeparationTime
    Sender->>Receiver: Consecutive Frame (CF) #0
    Sender->>Receiver: Consecutive Frame (CF) #1
    Sender->>Receiver: Consecutive Frame (CF) #n
    Note over Receiver: Reassembles complete message
    
    Note over Sender,Receiver: Single frame message transmission
    
    Sender->>Receiver: Single Frame (SF) - Complete message
    Note over Receiver: Processes complete message
```

**Diagram: ISO-TP Message Flow**

Sources: [README.md:130-131]()

## Implementation in Caring Caribou

The ISO-TP implementation in Caring Caribou is contained in the `iso15765_2.py` file. This implementation likely includes classes and functions for:

- Sending and receiving ISO-TP messages
- Message fragmentation and reassembly
- Flow control handling
- Timeout management
- Error detection and handling

The implementation bridges between the raw CAN bus access provided by `can_actions.py` and the higher-level ISO 14229-1 (UDS) implementation in `iso14229_1.py`.

Sources: [README.md:130-131]()

## Key Features of ISO-TP

| Feature | Description |
|---------|-------------|
| Multi-frame messaging | Enables transmission of messages larger than 8 bytes over CAN |
| Flow control | Manages the pacing of consecutive frames to prevent buffer overflows |
| Addressing schemes | Supports various addressing formats (normal, extended, etc.) |
| Error handling | Detects and handles timeouts and other transmission errors |
| Segmentation | Automatically segments outgoing messages and reassembles incoming messages |

Sources: [README.md:130-131]()

## Interaction with Can Actions

```mermaid
flowchart TD
    subgraph "ISO-TP Implementation"
        ISOTPSender["ISO-TP Sender Functions"]
        ISOTPReceiver["ISO-TP Receiver Functions"]
    end
    
    subgraph "CAN Actions Interface"
        SendCAN["send_single_message_with_callback()"]
        RecvCAN["notifier / listener"]
    end
    
    ISOTPSender --> SendCAN
    RecvCAN --> ISOTPReceiver
    
    SendCAN --> CANBUS["CAN Bus"]
    CANBUS --> RecvCAN
```

**Diagram: ISO-TP Integration with Can Actions**

Sources: [README.md:118-119](), [README.md:130-131]()

## Usage by Higher-Level Protocols

The primary consumers of the ISO-TP functionality are:

1. **ISO 14229-1 (UDS)** - Uses ISO-TP to transmit and receive diagnostic messages
2. **DoIP Module** - Uses ISO-TP (via UDS) for diagnostic communication
3. **UDS Fuzzer** - Relies on ISO-TP for sending fuzzed diagnostic messages

These higher-level components leverage ISO-TP's ability to handle larger payloads, which is essential for diagnostic services that often require transferring significant amounts of data.

Sources: [README.md:127-131]()

## Technical Considerations

When working with ISO-TP in Caring Caribou, keep in mind:

- Timeout values are critical for reliable operation
- Different ECUs may implement variations of the standard
- Flow control parameters affect transmission speed and reliability
- ISO-TP adds some overhead to CAN communication

The implementation in Caring Caribou aims to be robust against these challenges while providing a clean interface for higher-level protocols.

Sources: [README.md:130-131]()

## Conclusion

The ISO 15765-2 (ISO-TP) implementation in Caring Caribou serves as an essential bridge between raw CAN communication and diagnostic protocols. By handling the complexities of message segmentation, reassembly, and flow control, it enables the development of more sophisticated diagnostic and security testing tools without requiring developers to deal with the intricacies of CAN frame management.

Sources: [README.md:130-131]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [caringcaribou/caringcaribou.py](caringcaribou/caringcaribou.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This guide provides comprehensive information for developers who want to extend or modify Caring Caribou. It outlines the system architecture from a developer's perspective, explains how to create new modules, and provides best practices for contributing to the project. For information about using existing modules, see [Command Line Interface](#3) and [Module Reference](#4).

## Architecture Overview

Caring Caribou follows a modular architecture that makes it easy to extend with new functionality. The system is organized around a central entry point that dynamically loads and executes modules based on user commands.

```mermaid
graph TD
    User([User]) --> |"caringcaribou [module] [args]"| CLI["caringcaribou.py<br>Main Entry Point"]
    CLI --> |"load_module()"| ModuleLoader["Module Loading System"]
    ModuleLoader --> |"import"| Module["Module Implementation<br>module_main()"]
    Module --> |"uses"| Utils["Utility Libraries"]
    Utils --> |"interfaces with"| CAN["CAN Bus Hardware"]
    
    subgraph "Module System"
        ModuleLoader
        Module
    end
    
    subgraph "Utility Layer"
        Utils
    end
```

Sources: [caringcaribou/caringcaribou.py:104-121](), [README.md:33-38]()

### Code Organization

The Caring Caribou codebase is organized into several key directories:

| Directory | Purpose |
|-----------|---------|
| `caringcaribou/` | Root package directory |
| `caringcaribou/modules/` | Contains all module implementations |
| `caringcaribou/utils/` | Contains shared utilities used by modules |
| `caringcaribou/tests/` | Contains automated test suites |

Sources: [README.md:33-38]()

### Main Execution Flow

When a user runs Caring Caribou, the following execution flow occurs:

```mermaid
sequenceDiagram
    actor User
    participant Main as "caringcaribou.py"
    participant ModLoader as "load_module()"
    participant Module as "Specific Module"
    participant Utils as "Utility Functions"
    
    User->>Main: caringcaribou [options] module [args]
    Main->>Main: parse_arguments()
    Main->>Main: show_script_header()
    Main->>Main: Set interface if specified
    Main->>ModLoader: load_module(module_name)
    ModLoader->>Main: Return loaded module
    Main->>Module: module_main(args)
    Module->>Utils: Call utility functions
    Utils-->>Module: Return results
    Module-->>Main: Return control
    Main-->>User: Display output
```

Sources: [caringcaribou/caringcaribou.py:123-154]()

## Creating New Modules

### Module Requirements

Every Caring Caribou module must:
1. Reside in the `caringcaribou/modules/` directory
2. Implement a `module_main(args)` function that serves as the entry point
3. Be registered in the project's entry points

### Step-by-Step Module Creation

1. **Create a new module file**
   - Create a Python file in the `caringcaribou/modules/` directory
   - Implement the `module_main(args)` function

2. **Register the module**
   - Add an entry point in `setup.py` under `caringcaribou.modules`
   - Also add it to `pyproject.toml` if applicable

3. **Reinstall the package**
   - Run `python setup.py install`
   - Or use your preferred installation method

4. **Verify installation**
   - Run `caringcaribou --help` to check if your module appears in the module list

### Module Template

A template file is available at `caringcaribou/modules/module_template.py` which provides a starting point for new modules.

Basic module structure:

```
def module_main(args):
    """
    Module main function that will be called when running the module.
    
    :param args: List of command line arguments
    """
    # Parse arguments specific to this module
    # Initialize CAN connection if needed
    # Implement core functionality
    # Clean up resources
```

Sources: [README.md:141-149](), [setup.py:37-54](), [pyproject.toml:30-43]()

## Module Registration System

Caring Caribou uses Python's entry points system to dynamically discover and load modules. This allows for a clean separation between the core framework and individual modules.

```mermaid
graph TD
    Setup["setup.py/pyproject.toml<br>Entry Points Configuration"] --> |"defines"| EntryPoints["caringcaribou.modules<br>Entry Points"]
    
    EntryPoints --> |"registers"| UdsModule["uds = caringcaribou.modules.uds"]
    EntryPoints --> |"registers"| FuzzerModule["fuzzer = caringcaribou.modules.fuzzer"]
    EntryPoints --> |"registers"| CustomModule["my_module = caringcaribou.modules.my_module"]
    
    CC["caringcaribou.py"] --> |"discovers via"| EntryPoints
    CC --> |"loads"| ModuleImplementation["Module Implementation"]
    
    UdsModule --> ModuleImplementation
    FuzzerModule --> ModuleImplementation
    CustomModule --> ModuleImplementation
```

Sources: [caringcaribou/caringcaribou.py:55-67](), [setup.py:37-54](), [pyproject.toml:30-43]()

## Utility Libraries

Caring Caribou provides several utility libraries that modules can leverage for common functionality:

### can_actions.py

Provides abstraction for CAN bus access and operations:
- Connection management
- Message sending and receiving
- Bruteforce engines

### iso15765_2.py

Implementation of the ISO-TP transport protocol (ISO-15765-2):
- Enables sending messages longer than 8 bytes
- Handles message segmentation and reassembly

### iso14229_1.py

Implementation of the UDS protocol (ISO-14229-1):
- Defines UDS service IDs and structures
- Provides functions for creating and parsing UDS messages

### common.py

Provides shared functions used across modules:
- Type converters
- Formatting helpers
- Other common utilities

### constants.py

Defines constants used throughout the codebase:
- Service IDs
- Error codes
- Configuration values

Sources: [README.md:115-131]()

## Module Architecture Patterns

Most Caring Caribou modules follow a similar architecture pattern:

```mermaid
classDiagram
    class ModuleMain {
        +module_main(args)
    }
    
    class ArgumentParser {
        +parse_args()
        +setup_subparsers()
    }
    
    class CoreFunctionality {
        +execute_function1()
        +execute_function2()
    }
    
    class CanInterface {
        +connect()
        +send_message()
        +receive_message()
    }
    
    ModuleMain --> ArgumentParser: uses
    ModuleMain --> CoreFunctionality: dispatches to
    CoreFunctionality --> CanInterface: interfaces with
```

A typical module will:
1. Parse module-specific arguments
2. Set up CAN interface connections
3. Execute core functionality
4. Clean up resources

Sources: [caringcaribou/caringcaribou.py:85-102](), [README.md:141-149]()

## Testing Your Module

Caring Caribou includes a test module that can be used to verify functionality:

1. Create tests for your module in the `caringcaribou/tests/` directory
2. Run tests using the test module: `caringcaribou test`

## Best Practices

### Code Style
- Follow PEP 8 Python style guidelines
- Document functions with docstrings
- Include type hints where appropriate

### Error Handling
- Catch exceptions specific to your module
- Allow global error handlers to catch general exceptions
- Provide useful error messages

### Resource Management
- Close CAN connections when done
- Handle KeyboardInterrupt gracefully
- Clean up temporary files or resources

### Command Line Interface
- Provide helpful usage examples
- Implement meaningful --help output
- Follow the existing pattern for subcommands

## Conclusion

This development guide covers the essentials for extending Caring Caribou with new modules. For more specific information about creating particular types of modules, refer to [Creating New Modules](#6.1).

Sources: [README.md:33-38](), [caringcaribou/caringcaribou.py:85-121](), [setup.py:37-54](), [pyproject.toml:30-43]()

---

# Page: Creating New Modules

# Creating New Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [caringcaribou/caringcaribou.py](caringcaribou/caringcaribou.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide on how to extend Caring Caribou by creating custom modules. It covers the module system architecture, required file structure, implementation details, and the registration process. For information about the existing modules and their functionalities, see [Module Reference](#4).

## Module System Architecture

The Caring Caribou module system is designed to be easily extensible. A module is a Python file that implements specific functionality and integrates with the command-line interface through a standardized mechanism.

```mermaid
graph TD
    User([User]) -- "caringcaribou module [args]" --> CC["caringcaribou.py"]
    CC --> Parser["parse_arguments()"]
    Parser --> ModuleLoader["load_module()"]
    ModuleLoader -- "imports" --> ModuleRegistry["available_modules_dict()"]
    ModuleRegistry -- "returns module name" --> ModuleLoader
    ModuleLoader -- "import module" --> LoadedModule["Loaded Module"]
    CC -- "module_main(args)" --> LoadedModule
    LoadedModule -- "uses" --> Utils["Utilities (can_actions, etc)"]
    Utils -- "interacts with" --> CANBus["CAN Bus"]
```

Sources: [caringcaribou/caringcaribou.py:105-120](), [caringcaribou/caringcaribou.py:55-67]()

## Module Loading Process

When a user runs a Caring Caribou command, the following sequence occurs:

```mermaid
sequenceDiagram
    actor User
    participant CC as caringcaribou.py
    participant Registry as Module Registry
    participant Module as Module File
    
    User->>CC: caringcaribou module_name [args]
    CC->>CC: parse_arguments()
    CC->>Registry: available_modules_dict()
    Registry-->>CC: modules dictionary
    CC->>CC: load_module(module_name)
    CC->>Module: import module
    Module-->>CC: module loaded
    CC->>Module: module_main(args)
    Module->>Module: process arguments
    Module->>Module: execute functionality
    Module-->>CC: execution complete
    CC-->>User: display results
```

Sources: [caringcaribou/caringcaribou.py:123-154]()

## Required Module Structure

Every module in Caring Caribou must follow a specific structure:

```mermaid
graph TD
    ModuleFile["my_module.py"] --> EntryFunction["module_main(args)"]
    EntryFunction --> ArgParser["Argument Parser"]
    ArgParser --> Functionality["Module Functionality"]
    Functionality --> CanOperations["CAN Operations"]
    CanOperations -- "uses" --> CanActions["can_actions.py"]
```

The key component is the `module_main(args)` function, which serves as the entry point for your module and receives the command-line arguments.

Sources: [README.md:141-149]()

## Step-by-Step Guide to Creating a Module

### 1. Create the Module File

Create a new Python file in the `caringcaribou/modules` directory. The filename will determine how users invoke your module.

For example, if you create `my_module.py`, users will run it with:
```
caringcaribou my_module [args]
```

### 2. Implement the Module Entry Point

Your module must implement a `module_main(args)` function that serves as the entry point:

```python
def module_main(args):
    """
    Main entry point for the module.
    
    :param args: List of command line arguments
    """
    # Module implementation here
```

### 3. Implement Argument Parsing

Your module should parse its own arguments using `argparse`:

```python
def module_main(args):
    parser = argparse.ArgumentParser(prog="caringcaribou my_module",
                                     description="My module description")
    parser.add_argument("-a", "--arg", help="An argument for my module")
    
    # Parse arguments
    parsed_args = parser.parse_args(args)
    
    # Use parsed_args to control your module's behavior
```

### 4. Implement Module Functionality

Implement the specific functionality of your module, typically using the utilities provided by Caring Caribou:

```python
def module_main(args):
    # Parse arguments (as shown above)
    
    # Implement functionality
    with can_actions.CanActions() as can_wrap:
        # Your CAN operations here
        can_wrap.send_single_message(arbitration_id, data)
        # Process responses, etc.
```

### 5. Register Your Module

Add an entry for your module in both `setup.py` and `pyproject.toml`:

In `setup.py`:
```python
entry_points={
    "caringcaribou.modules": [
        # Existing modules...
        "my_module = caringcaribou.modules.my_module",
    ]
}
```

In `pyproject.toml`:
```toml
[project.entry-points."caringcaribou.modules"]
# Existing modules...
my_module = "caringcaribou.modules.my_module"
```

Sources: [setup.py:42-53](), [pyproject.toml:33-43]()

### 6. Install and Test

Install your module by running:
```
python setup.py install
```

Verify that your module is available:
```
caringcaribou --help
```

Your module should be listed in the "available modules" section.

Sources: [README.md:146-148]()

## Common Module Patterns

Most Caring Caribou modules follow common patterns that you can adapt for your own modules.

### Subcommand Pattern

Many modules use subparsers to provide different commands:

```python
def module_main(args):
    parser = argparse.ArgumentParser(prog="caringcaribou my_module")
    subparsers = parser.add_subparsers(dest="command")
    
    # Add subcommand parsers
    parser_action1 = subparsers.add_parser("action1", help="Perform action 1")
    parser_action2 = subparsers.add_parser("action2", help="Perform action 2")
    
    # Parse arguments
    parsed_args = parser.parse_args(args)
    
    # Handle commands
    if parsed_args.command == "action1":
        do_action1()
    elif parsed_args.command == "action2":
        do_action2()
    else:
        parser.print_help()
```

### CAN Operations Pattern

Most modules interact with the CAN bus using the `can_actions` utility:

```python
def do_can_operation():
    with can_actions.CanActions() as can_wrap:
        # Send a message
        can_wrap.send_single_message(arbitration_id, data)
        
        # Receive messages
        message = can_wrap.bus.recv(timeout=1.0)
        # Process message
```

## Integration with Existing Utilities

Caring Caribou provides several utilities that your module can leverage:

| Utility | Purpose |
|---------|---------|
| `can_actions.py` | Abstractions for CAN bus operations |
| `common.py` | Common utility functions and type converters |
| `constants.py` | Constant definitions |
| `iso14229_1.py` | UDS protocol implementation (ISO-14229-1) |
| `iso15765_2.py` | ISO-TP transport protocol implementation (ISO-15765-2) |

Sources: [README.md:116-131]()

## Complete Module Example

Here is a comprehensive example of a module that discovers ECUs responding to a specific CAN ID:

```python
#!/usr/bin/env python
# ecu_finder.py

import argparse
import time
from caringcaribou.utils import can_actions

def discover_ecus(send_id, recv_id, data):
    """
    Discover ECUs by sending a message and listening for responses.
    """
    discovered_ecus = []
    
    with can_actions.CanActions() as can_wrap:
        # Send the discovery message
        can_wrap.send_single_message(send_id, data)
        
        # Listen for responses
        start_time = time.time()
        while time.time() - start_time < 1.0:  # Listen for 1 second
            message = can_wrap.bus.recv(timeout=0.1)
            if message and message.arbitration_id == recv_id:
                # Extract ECU ID from the message
                ecu_id = message.data[0]
                if ecu_id not in discovered_ecus:
                    discovered_ecus.append(ecu_id)
    
    return discovered_ecus

def module_main(args):
    """
    Main entry point for the ECU finder module.
    """
    parser = argparse.ArgumentParser(prog="caringcaribou ecu_finder",
                                     description="Discover ECUs on the CAN bus")
    parser.add_argument("--send-id", type=int, default=0x7DF,
                        help="Arbitration ID to send to (default: 0x7DF)")
    parser.add_argument("--recv-id", type=int, default=0x7E8,
                        help="Arbitration ID to listen for (default: 0x7E8)")
    parser.add_argument("--data", type=str, default="0102030405060708",
                        help="Data to send in hex format (default: 0102030405060708)")
    
    # Parse arguments
    parsed_args = parser.parse_args(args)
    
    # Convert hex string to byte array
    data = [int(parsed_args.data[i:i+2], 16) 
            for i in range(0, len(parsed_args.data), 2)]
    
    print("Discovering ECUs...")
    ecus = discover_ecus(parsed_args.send_id, parsed_args.recv_id, data)
    
    if ecus:
        print(f"Discovered {len(ecus)} ECUs: {', '.join(hex(ecu) for ecu in ecus)}")
    else:
        print("No ECUs discovered. Try different arbitration IDs or data.")
```

## Best Practices

When creating new modules, follow these best practices:

1. **Structure**: Follow the existing module structure for consistency.
2. **Documentation**: Include clear docstrings and help messages.
3. **Error Handling**: Add appropriate error handling and graceful exit on keyboard interruption.
4. **Utility Usage**: Use the provided utilities (`can_actions`, etc.) rather than reimplementing functionality.
5. **Argument Validation**: Validate input arguments to prevent errors during execution.
6. **Progress Feedback**: Provide feedback for long-running operations.
7. **Output Formatting**: Format output in a clear and consistent manner.

## Module Testing

It's recommended to test your module thoroughly before deploying it:

1. Test the module's help output:
   ```
   caringcaribou my_module --help
   ```

2. Test with invalid arguments to ensure proper error handling:
   ```
   caringcaribou my_module --invalid-arg
   ```

3. Test the module's functionality with a test CAN setup before using it on a real vehicle.

## Registration Architecture

This diagram illustrates how modules are registered and discovered by Caring Caribou:

```mermaid
graph TD
    SetupPy["setup.py"] -- "defines" --> EntryPoints["entry_points"]
    PyprojectToml["pyproject.toml"] -- "defines" --> ProjectEntryPoints["project.entry-points"]
    EntryPoints --> ModuleRegistry["caringcaribou.modules registry"]
    ProjectEntryPoints --> ModuleRegistry
    
    ModuleRegistry -- "maps module names to" --> ModulesPkg["caringcaribou.modules package"]
    ModulesPkg -- "contains" --> UdsModule["uds.py"]
    ModulesPkg -- "contains" --> XcpModule["xcp.py"]
    ModulesPkg -- "contains" --> CustomModule["my_module.py"]
    
    Caringcaribou["caringcaribou.py"] -- "queries" --> ModuleRegistry
    Caringcaribou -- "loads" --> CustomModule
```

Sources: [setup.py:42-53](), [pyproject.toml:33-43](), [caringcaribou/caringcaribou.py:55-67]()

## Summary

Creating new modules for Caring Caribou involves:

1. Creating a Python file in the `caringcaribou/modules` directory
2. Implementing the `module_main(args)` function
3. Registering the module in `setup.py` and `pyproject.toml`
4. Installing and testing the module

By following this guide, you can extend Caring Caribou with custom functionality to meet your specific automotive security research needs.