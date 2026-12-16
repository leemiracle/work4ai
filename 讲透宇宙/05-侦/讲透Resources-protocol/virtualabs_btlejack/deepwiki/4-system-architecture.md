<!-- source: DeepWiki mcp.deepwiki.com · repo virtualabs/btlejack · page 4 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/__init__.py](btlejack/__init__.py)

</details>



This document provides a detailed overview of BTLEjack's internal architecture, explaining the core components and their interactions. It focuses on how the software components are organized, how commands flow through the system, and how BLE packets are processed.

For information about hardware integration and specific device setup, see [Hardware Integration](#5). For details on core functionality like sniffing, jamming, and hijacking, see [Core Functionality](#3).

## 1. High-Level Architecture Overview

BTLEjack follows a layered architecture design that separates concerns between user interaction, business logic, hardware abstraction, and raw hardware communication.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface\n(btlejack/__init__.py)"]
        UI["UI Classes\n(btlejack/ui.py)"]
    end
    
    subgraph "Supervisor Layer"
        AAS["AccessAddressSniffer"]
        CR["ConnectionRecovery"]
        CS["ConnectionSniffer"]
    end
    
    subgraph "Interface Layer"
        AI["AbstractInterface"]
        SSI["SingleSnifferInterface"]
        MSI["MultiSnifferInterface"]
    end
    
    subgraph "Link Layer"
        Link["Serial Link"]
        PR["Packet Registry"]
    end
    
    subgraph "Hardware Layer"
        MB["Micro:Bit Firmware"]
    end
    
    CLI --> UI
    UI --> AAS & CR & CS
    AAS & CR & CS --> AI
    AI --> SSI & MSI
    SSI & MSI --> Link
    Link --> PR
    Link --> MB
```

Sources: [btlejack/__init__.py:48-85](), [README.rst:1-45]()

The architecture consists of the following layers:

1. **User Interface Layer**: Handles user commands through CLI and provides feedback
2. **Supervisor Layer**: Implements the core business logic for different operations
3. **Interface Layer**: Abstracts hardware interaction for single or multiple sniffers
4. **Link Layer**: Manages serial communication with hardware devices
5. **Hardware Layer**: Firmware running on BBC Micro:Bit devices

## 2. Core Components

BTLEjack's functionality is implemented through several key components that work together to provide its features.

```mermaid
classDiagram
    class Supervisor {
        +process_packets()
        +on_packet_received()
        +send_packet()
        +on_ll_packet()
    }
    
    class AccessAddressSniffer {
        +on_access_address()
    }
    
    class ConnectionRecovery {
        +on_crc()
        +on_chm()
        +on_hopinterval()
        +on_hopincrement()
        +jam()
        +hijack()
    }
    
    class ConnectionSniffer {
        +on_connection()
        +sniff()
    }
    
    class AbstractInterface {
        +reset()
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +recover_prng()
        +sniff_connection()
    }
    
    class SingleSnifferInterface {
        +get_version()
        +send_packet()
        +read_packet()
    }
    
    class MultiSnifferInterface {
        +connect_device()
        +get_free_interface()
        +enable_jamming()
        +enable_hijacking()
    }
    
    class Link {
        +write()
        +read()
        +wait_packet()
        +reset()
    }
    
    class PacketRegistry {
        +register()
        +decode()
    }
    
    class BtlejackSession {
        +find_connection()
        +save()
        +load()
        +clear()
    }
    
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
    
    ConnectionRecovery --> AbstractInterface : uses
    ConnectionSniffer --> AbstractInterface : uses
    AccessAddressSniffer --> AbstractInterface : uses
    
    SingleSnifferInterface --> Link : uses
    MultiSnifferInterface --> SingleSnifferInterface : contains
    
    ConnectionRecovery --> BtlejackSession : uses
```

Sources: [btlejack/__init__.py:48-85](), [btlejack/__init__.py:268-277]()

### 2.1 Supervisor Classes

Supervisor classes implement the main business logic and operations of BTLEjack:

1. **AccessAddressSniffer**: Scans for active BLE connections by detecting access addresses
2. **ConnectionRecovery**: Follows existing connections, recovers connection parameters, and performs jamming or hijacking
3. **ConnectionSniffer**: Monitors for new connection events and captures connection parameters

Each supervisor maintains its state and responds to packets received from the hardware.

Sources: [btlejack/__init__.py:296-371]()

### 2.2 Interface Classes

Interface classes abstract the hardware interaction:

1. **AbstractInterface**: Defines the common interface for hardware interaction
2. **SingleSnifferInterface**: Manages communication with a single sniffer device
3. **MultiSnifferInterface**: Coordinates multiple sniffer devices for more efficient operation

The interface classes translate high-level commands into low-level instructions for the hardware.

Sources: [btlejack/__init__.py:12-29]()

### 2.3 Link and Packet Handling

1. **Link**: Manages the serial communication with the hardware
2. **PacketRegistry**: Handles packet encoding/decoding between the host and hardware
3. **BtlejackSession**: Maintains a cache of connection parameters for quick reconnection

Sources: [btlejack/__init__.py:268-277](), [btlejack/link.py]()

## 3. Command Flow

The command flow within BTLEjack shows how user commands are processed through the system:

```mermaid
flowchart TD
    Start["User Command\n(btlejack CLI)"] --> Parser["Command Parser\n(__init__.py:48-198)"]
    Parser --> Mode{"Operation Mode\n(__init__.py:199-375)"}
    
    Mode -->|"--scan-connections"| ScanAA["AccessAddressSniffer\n(ui.py:CLIAccessAddressSniffer)"]
    Mode -->|"--follow"| ConnRecovery["ConnectionRecovery\n(ui.py:CLIConnectionRecovery)"]
    Mode -->|"--connreq"| ConnSniff["ConnectionSniffer\n(ui.py:CLIConnectionSniffer)"]
    
    ScanAA --> Scan["scan_access_addresses()\n(Interface)"]
    
    ConnRecovery --> RecoverCRC["recover_crcinit()\n(Interface)"]
    RecoverCRC --> RecoverCHM["recover_chm()\n(Interface)"]
    RecoverCHM --> RecoverHop["recover_hop()\n(Interface)"]
    RecoverHop --> BLE5Check{"BLE 5?"}
    BLE5Check -->|"Yes"| RecoverPRNG["recover_prng()\n(Interface)"]
    BLE5Check -->|"No"| Mode2
    RecoverPRNG --> Mode2{"Next Action"}
    
    Mode2 -->|"--jamming"| Jam["jam()\n(ConnectionRecovery)"]
    Mode2 -->|"--hijack"| Hijack["hijack()\n(ConnectionRecovery)"]
    Mode2 -->|"Default"| Sniff["process_packets()\n(Supervisor)"]
    
    ConnSniff --> Sniff2["sniff_connection()\n(Interface)"]
    
    Sniff & Jam & Hijack --> PcapExport["PCAP Export\n(pcap.py)"]
```

Sources: [btlejack/__init__.py:48-198](), [btlejack/__init__.py:199-375](), [btlejack/__init__.py:385-396]()

### 3.1 Command Parsing

The command parsing process begins in the `main()` function in [btlejack/__init__.py](), which:

1. Parses command-line arguments using ArgumentParser
2. Determines the operation mode based on the provided options
3. Creates the appropriate supervisor instance
4. Sets up PCAP output if requested
5. Starts the packet processing loop

Sources: [btlejack/__init__.py:48-375]()

### 3.2 Operation Modes

BTLEjack supports three main operation modes:

1. **Scanning Access Addresses**: Using the `--scan-connections` option to find active BLE connections
2. **Following Connections**: Using the `--follow` option to track and analyze existing connections
3. **Connection Sniffing**: Using the `--connreq` option to capture new connection establishments

Each mode creates a corresponding CLI supervisor that manages the operation.

Sources: [btlejack/__init__.py:75-94](), [btlejack/__init__.py:296-371]()

### 3.3 Connection Parameter Recovery

When following a connection, BTLEjack recovers the connection parameters in sequence:

1. CRCInit value recovery
2. Channel Map recovery
3. Hop interval and hop increment recovery
4. For BLE 5: PRNG counter recovery (CSA #2)

These parameters allow BTLEjack to synchronize with the connection and capture packets.

Sources: [btlejack/__init__.py:302-346](), [README.rst:95-112]()

### 3.4 Actions on Connections

After synchronization, BTLEjack can perform several actions on the connection:

1. **Passive Sniffing**: Capturing and analyzing packets without interference
2. **Jamming**: Disrupting the connection using the `--jamming` option
3. **Hijacking**: Taking control of the connection using the `--hijack` option, enabling interactive commands

Sources: [btlejack/__init__.py:147-163](), [README.rst:148-188]()

## 4. Data Flow

The data flow diagram illustrates how BLE packets are captured, processed, and exported within BTLEjack:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI\n(btlejack/__init__.py)"
    participant Supervisor as "Supervisor\n(ui.py)"
    participant Interface as "Interface"
    participant Link as "Link"
    participant Hardware as "Micro:Bit"
    participant PCAP as "PCAP Writer\n(pcap.py)"
    
    User->>CLI: Command (e.g., follow)
    CLI->>Supervisor: Create supervisor
    Supervisor->>Interface: Initialize interface
    Interface->>Link: Send commands
    Link->>Hardware: Serial communication
    
    Hardware-->>Link: BLE packets
    Link-->>Interface: Decoded packets
    Interface-->>Supervisor: Parameter notifications
    
    alt Packet Export Enabled
        Supervisor->>PCAP: Write packets
        PCAP-->>User: PCAP file or FIFO
    end
    
    alt Hijacking Mode
        User->>Supervisor: Interactive commands
        Supervisor->>Interface: send_packet()
        Interface->>Link: Send commands
        Link->>Hardware: Forward to BLE device
    end
```

Sources: [btlejack/__init__.py:377-396](), [README.rst:260-315]()

### 4.1 Packet Capture Process

1. Commands from user are parsed by the CLI and dispatched to the appropriate supervisor
2. Supervisor initializes the interface(s) and sends commands
3. Interface translates commands and sends them through the link to the hardware
4. Hardware (Micro:Bit) captures BLE packets from the air
5. Captured packets flow back through the link to the interface
6. Interface notifies the supervisor of received packets
7. Supervisor processes packets and updates its state

Sources: [btlejack/__init__.py:385-396]()

### 4.2 PCAP Export

BTLEjack supports exporting captured packets to PCAP files or FIFOs for analysis with tools like Wireshark:

1. **PCAP File Export**: Writes packets to a file in various formats (DLT_BLUETOOTH_LE_LL_WITH_PHDR, DLT_NORDIC_BLE, DLT_BLUETOOTH_LE_LL)
2. **FIFO Export**: Writes packets to a named pipe for real-time analysis with Wireshark

Sources: [btlejack/__init__.py:280-293](), [README.rst:260-315]()

### 4.3 Interactive Mode

In hijacking mode, BTLEjack provides an interactive prompt for sending commands to the hijacked device:

1. **discover**: Enumerate services and characteristics
2. **write**: Write data to a specific characteristic
3. **read**: Read data from a specific characteristic
4. **ll**: Send raw link-layer packets

Sources: [README.rst:189-258]()

## 5. BLE 5 Support

BTLEjack includes support for Bluetooth Low Energy 5, with some limitations:

```mermaid
graph TD
    BLE5["BLE 5 Support"] --> PHY["Supported PHY:\n1Mbps Uncoded"]
    BLE5 --> CSA2["Channel Selection Algorithm #2"]
    BLE5 --> Limitations["Limitations:\nNo channel map updates"]
    
    CSA2 --> PRNGRecovery["PRNG Counter Recovery"]
    
    PRNGRecovery --> Synchronization["Connection Synchronization"]
    
    Synchronization --> Operations["Operations:\nSniff, Jam\n(Hijack limited)"]
```

Sources: [README.rst:320-388]()

### 5.1 BLE 5 Detection and Handling

BTLEjack automatically detects BLE 5 connections with CSA #2 when capturing new connections. For existing connections, users must specify the `-5` option to indicate a BLE 5 connection.

The connection recovery process for BLE 5 includes an additional step: recovering the PRNG counter value used by CSA #2 for channel selection.

Sources: [btlejack/__init__.py:62-69](), [README.rst:329-366]()

## 6. Session Management

BTLEjack maintains a connection cache to store previously recovered connection parameters:

```mermaid
graph TD
    Session["BtlejackSession\n(session.py)"] --> Cache["Connection Cache"]
    Cache --> Find["find_connection(aa)"]
    Cache --> Save["save()"]
    Cache --> Load["load()"]
    Cache --> Clear["clear()"]
    
    Find --> Parameters["Connection Parameters:\nCRCInit, Channel Map,\nHop Interval, etc."]
    
    CLI["CLI\n(__init__.py)"] --> Session
```

Sources: [btlejack/__init__.py:268-328](), [README.rst:287-299]()

The session management provides:

1. **Connection Caching**: Stores parameters of previous connections for faster reconnection
2. **Parameter Persistence**: Saves parameters to disk for use across sessions
3. **Quick Recovery**: Allows following a connection without rediscovering all parameters

Sources: [btlejack/__init__.py:268-328]()

## Summary

BTLEjack's architecture is designed for flexibility and extensibility, with clear separation of concerns between different layers. The layered approach allows the system to be extended with new features or hardware support without major redesign.

The core workflow revolves around capturing BLE packets, recovering connection parameters, and then performing passive (sniffing) or active (jamming, hijacking) operations. The modular design enables components to be reused across different operation modes while maintaining specialized functionality where needed.

---

