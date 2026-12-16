<!-- source: DeepWiki mcp.deepwiki.com · repo CaringCaribou/caringcaribou · page 4 Module Reference · fetched 2026-11-16 -->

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

