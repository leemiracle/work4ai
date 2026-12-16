<!-- source: DeepWiki mcp.deepwiki.com · repo CaringCaribou/caringcaribou · page 1 Overview · fetched 2026-11-16 -->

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

