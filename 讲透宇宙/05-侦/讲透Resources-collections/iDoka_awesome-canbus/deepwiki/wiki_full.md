# Page: Overview of Awesome CAN Bus

# Overview of Awesome CAN Bus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [license](license)
- [media/can_logo.png](media/can_logo.png)

</details>



The Awesome CAN Bus repository is a comprehensive curated collection of tools, hardware, and resources for Controller Area Network (CAN) bus technologies. It serves as a central reference point for developers, researchers, and hobbyists working with CAN bus, particularly those focused on automotive systems and reverse engineering.

For information about the CAN bus protocol stack and specific protocols, see [CAN Bus Protocol Stack](#2).

## Purpose and Scope

The Awesome CAN Bus repository aims to:

1. Collect and organize high-quality resources related to CAN bus technology
2. Support reverse engineering efforts for automotive and industrial systems using CAN
3. Provide a starting point for both beginners and experienced professionals
4. Facilitate knowledge sharing within the automotive security community

The repository is maintained as an "awesome list" - a specific format for curated resource collections that meet quality standards defined by the awesome.re community.

Sources: [README.md:1-37]()

## Repository Structure

```mermaid
graph TD
    subgraph "Core Content"
        README["README.md"] --- LOGO["media/can_logo.png"]
    end
    
    subgraph "Contribution Management"
        CONTRIBUTING["contributing.md"]
        COC["code-of-conduct.md"]
    end
    
    subgraph "Repository Configuration"
        LICENSE["license - CC0 1.0"]
    end
    
    README --- CONTRIBUTING
    CONTRIBUTING --- COC
```

Sources: [README.md:1-8](), [license:1-41]()

## Content Organization

The repository is primarily organized into six main categories, each containing numerous subcategories focused on specific aspects of CAN bus technology.

```mermaid
graph TD
    ROOT["Awesome CAN Bus"] --> HACKING["Hacking & Reverse Engineering Tools"]
    ROOT --> TEST["Test Equipment & Simulators"]
    ROOT --> PROTOCOLS["Protocols"]
    ROOT --> UTILS["Utilities"]
    ROOT --> DB["CAN Databases"]
    ROOT --> HW["Hardware"]
    
    PROTOCOLS --> OBD["OBD-II Tools"]
    PROTOCOLS --> UDS["UDS"]
    PROTOCOLS --> ISOTP["ISO-TP"]
    PROTOCOLS --> J1939["J1939 Tools"]
    PROTOCOLS --> J2534["J2534 Tools"]
    
    UTILS --> COMMON["Common"]
    UTILS --> LINUX["Linux Related"]
    UTILS --> GUI["GUI Tools"]
    UTILS --> PYTHON["Python Tools"]
    UTILS --> CANIP["CAN-over-IP"]
    UTILS --> OTHER["Other Utils"]
    UTILS --> LIB["Libraries"]
    UTILS --> EXAMPLES["Examples"]
    
    DB --> FORMATS["Formats (DBC, KCD)"]
    DB --> CONVERTERS["Converters and Parsers"]
    DB --> DBC["DBC only"]
    
    HW --> ARM["ARM"]
    HW --> ARDUINO["Arduino"]
    HW --> ESP["Espressif (ESP8266/32)"]
    HW --> SBC["SBC"]
    HW --> OTHER_HW["Others HW"]
    HW --> HW_TOOLS["Hardware related tools"]
```

Sources: [README.md:39-68]()

## CAN Bus Protocol Stack

To understand the organization of resources in the repository, it's helpful to understand the layered architecture of CAN bus protocols. The resources in the repository are categorized to align with this stack.

```mermaid
graph TD
    A["Physical Layer - CAN Hardware"] --> B["Data Link Layer - CAN Protocol (ISO 11898)"]
    B --> C1["Transport Layer - ISO-TP (ISO 15765-2)"]
    B --> C2["Transport Layer - J1939"]
    C1 --> D1["Application Layer - UDS (ISO 14229)"]
    C1 --> D2["Application Layer - OBD-II"]
    C2 --> D3["Application Layer - J1939 Higher Protocols"]
    D1 --> E1["Diagnostic Tools"]
    D2 --> E2["Scan Tools"]
    D3 --> E3["Heavy Vehicle Tools"]
```

Sources: [README.md:107-164]()

## Key Resource Categories

### Hacking and Reverse Engineering Tools

This category includes tools specifically designed for reverse engineering CAN bus systems, particularly in automotive contexts.

| Tool | Description |
|------|-------------|
| CarHackingTools | Collection of common car hacking tools and scripts |
| Caring Caribou | A friendly car security exploration tool for the CAN bus |
| CAN_Reverse_Engineering | Automated payload reverse engineering pipeline for CAN |
| carhacking | Car hacking scripts and docs collection |
| CANalyzat0r | Security analysis toolkit for proprietary car protocols |
| CANToolz | Black-box CAN network analysis framework |
| UDSim | Unified Diagnostic Services simulator and fuzzer |
| can-explorer | A CAN bus visualization tool to aid in reverse engineering |

Sources: [README.md:72-97]()

### Test Equipment and Simulators

Tools for testing and simulating CAN bus environments:

| Tool | Description |
|------|-------------|
| ECU-simulator | Simulates vehicle diagnostic services supporting UDS and ISO-TP protocols |
| ELM327-emulator | Emulator for testing software interfacing with OBDII via ELM327 adapter |

Sources: [README.md:100-104]()

### Protocol-Specific Tools

The repository categorizes tools based on specific protocols they support:

| Protocol | Description | Example Tools |
|----------|-------------|---------------|
| OBD-II | Automotive on-board diagnostics standard | DDT4All, freediag, OBD2-Scantool |
| UDS (ISO 14229) | Unified Diagnostic Services for vehicle diagnostics | python-UDSonCAN, uds-c, iso14229 |
| ISO-TP (ISO 15765-2) | Transport protocol for CAN | isotp-c, python-can-IsoTP, aioisotp |
| J1939 | Heavy-duty vehicle protocol | J1939-Framework, python-j1939, TruckDevil |
| J2534 | API for vehicle diagnostic services | j2534-tcp, SharpWrap2534, gocanflasher |

Sources: [README.md:109-163]()

### Utilities and Software Libraries

A variety of software tools for working with CAN bus data:

| Category | Examples |
|----------|----------|
| Common | cantools, BUSMASTER, CANiBUS |
| Linux related | Linux CAN Utils, SocketCAN, can-isotp |
| GUI Tools | SavvyCAN, CANdevStudio, ICSim, CANgaroo |
| Python Tools | python-can, cantools, strym, CanCat |
| CAN-over-IP | cannelloni, tincan, canny |
| Libraries | libwecan, VCAN, go-socketcan, QtCanBus |

Sources: [README.md:165-266]()

### CAN Databases and Signal Definitions

Resources for working with CAN database formats:

| Category | Examples |
|----------|----------|
| Formats Documentation | DBC Format Specification, KCD |
| Tools | cabana, CANBabel, canmatrix |
| Parsers | Vector DBC, dbcppp, pydbc |

Sources: [README.md:271-317]()

### Hardware Interfaces

Hardware options for interfacing with CAN networks:

| Platform | Examples |
|----------|----------|
| ARM/STM32 | panda, SuperCAN, candleLight, CANtact |
| Arduino | arduino-canhacker, CANBus-Triple, arduino-mcp2515 |
| ESP8266/ESP32 | ESP32_CANViewer, esp32-slcan, RejsaCAN-ESP32 |
| Single Board Computers | BeagleBone Black socketcan, rpi-can-logger, CANoPi |

Sources: [README.md:320-447]()

## Resource Quality Indicators

The repository uses the "🔝" symbol to mark highly recommended resources within each category. These indicators help users identify tools that are particularly well-regarded or widely used by the community.

Example highly recommended resources include:
- CarHackingTools
- python-can
- cantools
- ESP32_CANViewer
- panda (hardware interface)

Sources: [README.md:33-34]()

## Community and Contribution

The Awesome CAN Bus repository is community-driven and welcomes contributions following the guidelines in the contributing.md file. The project is licensed under CC0 1.0 Universal, effectively placing it in the public domain.

For more details on how to contribute to the repository, see [Contributing Guidelines](#4).

Sources: [README.md:449-453](), [license:1-5]()

## Related Resources

The repository is complemented by two related resources:
1. The [awesome-automotive-can-id](#) repository, which collects CAN ID information
2. The [awesome-linbus](#) repository, which focuses on LIN bus resources

Sources: [README.md:458-460]()

## Conclusion

The Awesome CAN Bus repository serves as a comprehensive resource hub for CAN bus technology, providing curated links to tools, documentation, and hardware across the entire protocol stack. Whether you're performing automotive security research, developing CAN-based systems, or learning about vehicular networks, this repository offers a valuable starting point for finding the right tools and resources.

---

# Page: CAN Bus Protocol Stack

# CAN Bus Protocol Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the layered architecture of the Controller Area Network (CAN) bus protocol stack, explaining how different protocols interact across various layers from physical connections to high-level application protocols. It covers the fundamental CAN protocol defined by ISO 11898 and extends to higher-level protocols such as ISO-TP, UDS, OBD-II, and J1939 that are built on top of the basic CAN framework. For specific tools related to each protocol, see [Tools and Resources](#3).

Sources: [README.md:107-162]()

## Protocol Stack Overview

The CAN bus protocol operates as a layered architecture similar to the OSI model, with each layer building upon the services provided by the layer below it. This organized structure allows for modular development, standardization, and interoperability between different implementations.

```mermaid
flowchart TD
    subgraph "Protocol Stack"
        direction TB
        phys["Physical Layer<br>(CAN Hardware)"]
        data["Data Link Layer<br>(CAN Protocol - ISO 11898)"]
        trans1["Transport Layer<br>(ISO-TP - ISO 15765-2)"]
        trans2["Transport Layer<br>(J1939 Transport)"]
        app1["Application Layer<br>(UDS - ISO 14229)"]
        app2["Application Layer<br>(OBD-II)"]
        app3["Application Layer<br>(J1939 Application Protocols)"]
        
        phys --> data
        data --> trans1
        data --> trans2
        trans1 --> app1
        trans1 --> app2
        trans2 --> app3
    end
```

*Diagram: CAN Bus Protocol Stack Layers*

Sources: [README.md:107-162](), [README.md:271-318]()

## Physical Layer

The physical layer represents the hardware components necessary for CAN communication, including transceivers, controllers, and the physical medium (typically twisted pair cables).

### Key Features

- **Differential Signaling**: Uses two wires (CAN_H and CAN_L) with differential voltage to provide noise immunity
- **Speeds**: Supports data rates up to 1 Mbps in standard configurations, with higher rates in CAN FD
- **Bus Topology**: Linear bus with termination resistors at both ends
- **Node Connection**: All devices connect directly to the bus without a central controller

### Hardware Implementation

The repository contains numerous hardware implementations for CAN bus interfaces, including:

| Hardware Platform | Notable Examples | Features |
|-------------------|------------------|----------|
| STM32 | panda, STM32duino_CAN_Library | Multiple CAN interfaces, J2534 support |
| Arduino | arduino-canhacker, CANBus-Triple | MCP2515-based solutions |
| ESP32 | ESP32_CANViewer, esp32-slcan | Web interfaces, wireless capabilities |
| Single Board Computers | CANoPi, beaglebone_black_socketcan | Integration with Linux SocketCAN |

Sources: [README.md:320-434](), [README.md:181-182]()

## Data Link Layer

The data link layer is defined by the core CAN protocol (ISO 11898) and manages frame transmission, arbitration, error detection, and fault confinement.

### CAN Frame Structure

```mermaid
flowchart LR
    subgraph "Standard CAN Frame (2.0A)"
        SOF["SOF<br>1 bit"] --> ID["Identifier<br>11 bits"]
        ID --> RTR["RTR<br>1 bit"]
        RTR --> IDE["IDE<br>1 bit"]
        IDE --> r0["r0<br>1 bit"]
        r0 --> DLC["DLC<br>4 bits"]
        DLC --> DATA["Data Field<br>0-8 bytes"]
        DATA --> CRC["CRC<br>15 bits"]
        CRC --> CRCD["CRC Delimiter<br>1 bit"]
        CRCD --> ACK["ACK<br>1 bit"]
        ACK --> ACKD["ACK Delimiter<br>1 bit"]
        ACKD --> EOF["EOF<br>7 bits"]
        EOF --> IFS["IFS<br>3 bits"]
    end
```

*Diagram: CAN 2.0A Frame Structure*

### Key Features

- **Message-based**: Data is transmitted in frames rather than to specific nodes
- **Priority-based Arbitration**: Non-destructive bitwise arbitration using message identifiers
- **Error Detection**: CRC, bit stuffing, form check, and other mechanisms
- **Error Confinement**: Nodes with persistent errors are automatically disconnected
- **Standard (11-bit) and Extended (29-bit) Identifiers**: Support for both formats

Sources: [README.md:72-97]()

## Transport Layer

The transport layer protocols manage the segmentation and reassembly of data that exceeds the 8-byte limitation of standard CAN frames.

### ISO-TP (ISO 15765-2)

ISO-TP is primarily used in diagnostic systems and enables the transmission of up to 4095 bytes of data by breaking it into multiple CAN frames.

```mermaid
flowchart LR
    subgraph "ISO-TP Communication Flow"
        FF["First Frame<br>(FF)"] --> CF1["Consecutive Frame<br>(CF #1)"]
        CF1 --> CF2["Consecutive Frame<br>(CF #2)"]
        CF2 --> CFn["...<br>CF #n"]
        
        FC["Flow Control<br>(FC)"] -.- FF
    end
```

*Diagram: ISO-TP Segmented Message Transfer*

### J1939 Transport Protocol

J1939 includes its own transport protocol for messages exceeding 8 bytes, supporting:

- **Broadcast Announcement Message (BAM)**: One-to-many communication without acknowledgment
- **Connection Mode Data Transfer (CMDT)**: One-to-one communication with acknowledgment
- **Packets up to 1785 bytes**: Larger payload capacity than ISO-TP

Sources: [README.md:128-136](), [README.md:139-152]()

## Application Layer

The application layer contains protocols that provide specific services and functionality to applications using the CAN network.

### UDS (ISO 14229)

Unified Diagnostic Services provides standardized diagnostic services for ECU access:

- **Diagnostic Session Control**: Enables different diagnostic modes
- **ECU Reset**: Commands to reset ECUs
- **Security Access**: Authentication for secure operations
- **Read/Write Data**: Access to ECU memory and parameters
- **Routine Control**: Execution of predefined routines
- **Data Transfer**: Upload/download of data blocks

### OBD-II

On-Board Diagnostics II is a standardized set of diagnostic codes and protocols required in modern vehicles:

- **Standardized DTCs**: Diagnostic Trouble Codes for common issues
- **Parameter IDs (PIDs)**: Standardized data identifiers
- **Emissions Monitoring**: Focus on emissions-related systems
- **Regulatory Requirement**: Mandated in vehicles sold in many markets

### J1939 Application Protocols

SAE J1939 defines application protocols primarily for heavy-duty vehicles:

- **Standardized PGNs**: Parameter Group Numbers for specific data types
- **SPNs**: Suspect Parameter Numbers that define individual signals
- **Industry-specific Extensions**: Specialized protocols for different vehicle types
- **Network Management**: Address claiming and other network control functions

```mermaid
flowchart TD
    subgraph "Protocol Relationships"
        CAN["CAN Protocol<br>(ISO 11898)"]
        
        ISOTP["ISO-TP<br>(ISO 15765-2)"]
        J1939T["J1939<br>Transport"]
        
        UDS["UDS<br>(ISO 14229)"]
        OBD["OBD-II"]
        J1939A["J1939<br>Applications"]
        
        CAN --> ISOTP
        CAN --> J1939T
        
        ISOTP --> UDS
        ISOTP --> OBD
        J1939T --> J1939A
    end
```

*Diagram: Protocol Relationships in the CAN Stack*

Sources: [README.md:124-127](), [README.md:110-118](), [README.md:139-152]()

## Repository Implementation

The awesome-canbus repository organizes tools and resources according to their position in the protocol stack, making it easier to find appropriate solutions for specific layers.

```mermaid
flowchart TD
    subgraph "Repository Structure by Protocol Layer"
        direction TB
        
        hw["Hardware<br>(Physical Layer)"]
        utils["Utils<br>(Data Link Layer)"]
        trans["Protocol Tools<br>(Transport Layer)"]
        app["Protocol Tools<br>(Application Layer)"]
        
        hw --> |Interfaces with| utils
        utils --> |Builds on| trans
        trans --> |Enables| app
        
        subgraph "Hardware"
            arm["ARM-based"]
            arduino["Arduino"]
            esp["ESP32/ESP8266"]
            sbc["Single Board Computers"]
        end
        
        subgraph "Utils"
            linux["Linux related"]
            gui["GUI Tools"]
            python["Python Tools"]
            libs["Libraries"]
        end
        
        subgraph "Transport"
            isotp["ISO-TP Tools"]
            j1939t["J1939 Tools"]
        end
        
        subgraph "Application"
            obd["OBD-II Tools"]
            uds["UDS"]
            j2534["J2534 Tools"]
        end
        
        hw --- arm
        hw --- arduino
        hw --- esp
        hw --- sbc
        
        utils --- linux
        utils --- gui
        utils --- python
        utils --- libs
        
        trans --- isotp
        trans --- j1939t
        
        app --- obd
        app --- uds
        app --- j2534
    end
```

*Diagram: Repository Mapping to Protocol Layers*

Sources: [README.md:39-69]()

## Protocol Tool Examples

Below is a table mapping some key tools in the repository to their respective protocol layers:

| Layer | Protocol | Notable Tools | Features |
|-------|----------|---------------|----------|
| Physical | CAN Hardware | panda, candleLight, CANable | USB adapters, debugging interfaces |
| Data Link | CAN Protocol | can-utils, SavvyCAN, BUSMASTER | Frame analysis, monitoring, simulation |
| Transport | ISO-TP | isotp-c, python-can-isotp, cantools | Message segmentation, reassembly |
| Transport | J1939 | J1939-Framework, python-j1939 | J1939 frame handling |
| Application | UDS | python-UDSonCAN, uds-c | Diagnostic services implementation |
| Application | OBD-II | freediag, ELM327-emulator | Vehicle diagnostics, parameter reading |
| Application | J1939 | TruckDevil, Open-SAE-J1939 | Heavy vehicle protocol implementation |

The repository also contains utilities for working with CAN databases (DBC, KCD formats) which provide signal definitions for interpreting the data payload in CAN messages:

| Format | Description | Tools |
|--------|-------------|-------|
| DBC | Vector's proprietary format for CAN signal definitions | cantools, cabana, Vector DBC |
| KCD | Open XML-based format for CAN definitions | CANBabel, cantools |

Sources: [README.md:175-201](), [README.md:214-231](), [README.md:275-318]()

## Protocol Implementation Mapping

The following diagram illustrates how different software components in the repository implement various parts of the CAN protocol stack:

```mermaid
flowchart TD
    subgraph "Code to Protocol Mapping"
        direction TB
        phys["Physical Layer"]
        data["Data Link Layer"]
        trans["Transport Layer"]
        app["Application Layer"]
        
        phys --> data
        data --> trans
        trans --> app
        
        phys --- p1["panda<br>candleLight<br>STM32duino_CAN"]
        
        data --- d1["can-utils<br>SavvyCAN<br>python-can"]
        
        trans --- t1["isotp-c<br>python-can-isotp<br>J1939-Framework"]
        
        app --- a1["python-UDSonCAN<br>freediag<br>TruckDevil"]
    end
```

*Diagram: Implementation Mapping in Repository*

Sources: [README.md:337-338](), [README.md:365-366](), [README.md:177-178](), [README.md:214-217](), [README.md:132-136](), [README.md:124-127]()

## CAN Databases

CAN databases are essential for interpreting the data payloads in CAN messages, providing signal definitions, scaling factors, and metadata. The repository includes tools for working with the following formats:

### DBC Format

The de facto standard for CAN databases developed by Vector Informatik GmbH:

- Proprietary format but widely used
- Defines messages, signals, and their properties
- Contains network node information
- Includes signal scaling, offsets, and engineering units

### KCD Format

An open XML-based alternative to DBC:

- Open format with public specification
- Similar functionality to DBC
- XML structure for better interoperability
- Used by some open-source CAN tools

Tools in the repository support creating, editing, and converting between these formats, enabling users to work with signal definitions from various sources.

Sources: [README.md:275-318]()

## Conclusion

The CAN Bus Protocol Stack forms a robust, layered architecture that enables reliable communication in vehicles and industrial systems. From the basic CAN protocol to application-specific implementations like UDS and OBD-II, each layer builds upon the previous one to provide increased functionality while maintaining compatibility with the underlying infrastructure.

The awesome-canbus repository provides a comprehensive collection of tools, libraries, and resources that span all layers of the protocol stack, making it easier for developers, researchers, and hobbyists to work with CAN bus systems at any level of abstraction.

---

# Page: Basic CAN Protocol

# Basic CAN Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the fundamental aspects of the Controller Area Network (CAN) protocol, focusing on its core specifications, message structure, arbitration mechanism, and error handling capabilities. This page covers the basic CAN protocol as defined in ISO 11898, which forms the foundation for higher-level automotive and industrial communication protocols.

For information about higher-level protocols built on top of CAN (such as ISO-TP, UDS, OBD-II, and J1939), see [Higher-Level Protocols](#2.2).

Sources: [README.md:107-149]()

## CAN Protocol Overview

The Controller Area Network (CAN) is a robust serial communication protocol initially developed by Robert Bosch GmbH in the 1980s for in-vehicle networks. It was designed to replace complex wiring harnesses with a two-wire bus system, allowing Electronic Control Units (ECUs) to communicate without a host computer.

CAN is a message-based protocol that follows a multi-master architecture, where any node can transmit messages when the bus is free. It uses a non-destructive arbitration mechanism to resolve bus contention, prioritizing messages with lower identifiers.

### CAN Protocol Stack

```mermaid
graph TD
    subgraph "CAN Protocol Stack"
        A["Physical Layer<br>CAN Hardware"] --> B["Data Link Layer<br>CAN Protocol - ISO 11898"]
        B --> C1["Transport Layer<br>ISO-TP - ISO 15765-2"]
        B --> C2["Transport Layer<br>J1939"]
        C1 --> D1["Application Layer<br>UDS - ISO 14229"]
        C1 --> D2["Application Layer<br>OBD-II"]
        C2 --> D3["Application Layer<br>J1939 Higher Protocols"]
    end
    
    classDef protocol stroke:#333,stroke-width:2px
    classDef implementation stroke:#333,stroke-width:2px
    
    class B,C1,C2,D1,D2,D3 protocol
    class A implementation
```

Sources: [README.md:107-149]()

## Physical Layer

The CAN physical layer defines the electrical characteristics, signaling methods, and physical medium used for transmission.

### Electrical Characteristics

CAN uses a differential signaling system with two wires: CAN_H (CAN High) and CAN_L (CAN Low). This differential approach provides excellent noise immunity and allows for reliable communication in electrically noisy environments typical in automotive and industrial applications.

### Bus States

CAN defines two bus states:
- **Dominant State (logical 0)**: CAN_H is higher than CAN_L (typically CAN_H ≈ 3.5V and CAN_L ≈ 1.5V)
- **Recessive State (logical 1)**: Both CAN_H and CAN_L are at approximately the same voltage (typically ≈ 2.5V)

### Bit Representation

```mermaid
graph LR
    subgraph "CAN Bus Voltage Levels"
        direction TB
        subgraph "Recessive Bit (1)"
            R1["CAN_H (≈2.5V)"]
            R2["CAN_L (≈2.5V)"]
        end
        
        subgraph "Dominant Bit (0)"
            D1["CAN_H (≈3.5V)"]
            D2["CAN_L (≈1.5V)"]
        end
    end
```

### Network Topology

CAN networks typically use a linear bus topology with termination resistors at each end of the bus to prevent signal reflections.

```mermaid
graph LR
    subgraph "CAN Bus Topology"
        TR1["Termination<br>Resistor<br>(120Ω)"] --- N1["Node 1"] --- N2["Node 2"] --- N3["..."] --- N4["Node N"] --- TR2["Termination<br>Resistor<br>(120Ω)"]
    end
```

Sources: [README.md:178-182]()

## Data Link Layer

The data link layer is the core of the CAN protocol, defining message formats, arbitration, and error detection/handling mechanisms.

### Message Frame Types

CAN protocol supports four frame types:

| Frame Type | Description |
|------------|-------------|
| Data Frame | Contains data being transmitted from one node to others |
| Remote Frame | Request for transmission of a specific identifier |
| Error Frame | Transmitted when a node detects an error condition |
| Overload Frame | Provides an extra delay between data or remote frames |

### Standard CAN Message Frame Structure

```mermaid
graph LR
    subgraph "CAN Data Frame (Standard Format)"
        SOF["SOF<br>1 bit"] --> ID["Identifier<br>11 bits"] --> RTR["RTR<br>1 bit"] --> IDE["IDE<br>1 bit"] --> r0["r0<br>1 bit"] --> DLC["DLC<br>4 bits"] --> DATA["Data Field<br>0-8 bytes"] --> CRC["CRC<br>15 bits"] --> DELIM["CRC Delimiter<br>1 bit"] --> ACK["ACK<br>1 bit"] --> ACKD["ACK Delimiter<br>1 bit"] --> EOF["EOF<br>7 bits"] --> IFS["IFS<br>3 bits"]
    end
```

Where:
- **SOF**: Start of Frame bit (always dominant/0)
- **Identifier**: Message identifier (priority)
- **RTR**: Remote Transmission Request (0 for data frames, 1 for remote frames)
- **IDE**: Identifier Extension bit (0 for standard format)
- **r0**: Reserved bit
- **DLC**: Data Length Code (0-8 bytes)
- **Data Field**: The actual data being transmitted (0-8 bytes)
- **CRC**: Cyclic Redundancy Check for error detection
- **ACK**: Acknowledgment bit
- **EOF**: End of Frame
- **IFS**: Interframe Space

### Extended CAN Message Frame Structure

```mermaid
graph LR
    subgraph "CAN Data Frame (Extended Format)"
        SOF["SOF<br>1 bit"] --> ID["Identifier A<br>11 bits"] --> SRR["SRR<br>1 bit"] --> IDE["IDE<br>1 bit"] --> ID_B["Identifier B<br>18 bits"] --> RTR["RTR<br>1 bit"] --> r1["r1<br>1 bit"] --> r0["r0<br>1 bit"] --> DLC["DLC<br>4 bits"] --> DATA["Data Field<br>0-8 bytes"] --> CRC["CRC<br>15 bits"] --> DELIM["CRC Delimiter<br>1 bit"] --> ACK["ACK<br>1 bit"] --> ACKD["ACK Delimiter<br>1 bit"] --> EOF["EOF<br>7 bits"] --> IFS["IFS<br>3 bits"]
    end
```

Where additional fields compared to standard format are:
- **SRR**: Substitute Remote Request (always recessive)
- **IDE**: 1 for extended format
- **Identifier B**: Additional 18 bits of identifier
- **r1**: Additional reserved bit

Sources: [README.md:72-97]()

### Arbitration Process

CAN uses a non-destructive bitwise arbitration process to resolve bus contention when multiple nodes attempt to transmit simultaneously.

```mermaid
sequenceDiagram
    participant "Node A (ID: 15)" as A
    participant "CAN Bus" as Bus
    participant "Node B (ID: 23)" as B
    
    Note over A,B: Arbitration starts
    A->>Bus: Bit 10: 0
    B->>Bus: Bit 10: 0
    Note over A,B: Both continue (dominant wins)
    
    A->>Bus: Bit 9: 0
    B->>Bus: Bit 9: 0
    Note over A,B: Both continue (dominant wins)
    
    A->>Bus: Bit 8: 0
    B->>Bus: Bit 8: 0
    Note over A,B: Both continue (dominant wins)
    
    A->>Bus: Bit 7: 0
    B->>Bus: Bit 7: 0
    Note over A,B: Both continue (dominant wins)
    
    A->>Bus: Bit 6: 0
    B->>Bus: Bit 6: 1
    Note over A,B: Node B loses arbitration<br>(recessive loses to dominant)
    
    A->>Bus: Bit 5: 1
    Note over A,B: Node A continues transmission
    
    B-->>Bus: Becomes receiver
    Note over B: Waits for next free bus
```

The arbitration process works as follows:
1. All nodes start transmitting their message simultaneously
2. Each node transmits its identifier bit by bit, monitoring the bus value
3. If a node transmits a recessive bit (1) but sees a dominant bit (0) on the bus, it loses arbitration and becomes a receiver
4. The node with the lowest identifier (highest priority) wins arbitration and completes its transmission

This mechanism ensures that:
- The highest priority message always gets transmitted first
- No data is lost during the arbitration process
- Bus bandwidth is efficiently utilized

Sources: [README.md:72-82]()

### Error Handling

CAN implements robust error detection and handling mechanisms to ensure reliable communication:

#### Error Detection Methods

| Method | Description |
|--------|-------------|
| Bit Monitoring | Each transmitter monitors the bus level and detects errors if the observed bit differs from the transmitted bit |
| Bit Stuffing | After 5 consecutive identical bits, a complementary bit is inserted to ensure proper synchronization |
| CRC Check | 15-bit Cyclic Redundancy Check to verify data integrity |
| Frame Check | Verification of fixed format fields (CRC delimiter, ACK delimiter, EOF) |
| ACK Check | Transmitters check for acknowledgment from at least one receiver |

#### Error Confinement

CAN nodes implement an error confinement mechanism using error counters:

1. Each node maintains two error counters:
   - Transmit Error Counter (TEC)
   - Receive Error Counter (REC)

2. Nodes can be in one of three states:
   - Error Active: Normal operation, can signal errors with Active Error Flags
   - Error Passive: Can transmit but signals errors with Passive Error Flags
   - Bus Off: Cannot transmit on the bus, must recover through reset or timeout

This mechanism prevents faulty nodes from disrupting the entire network by automatically isolating problematic nodes.

```mermaid
stateDiagram-v2
    [*] --> "Error Active"
    "Error Active" --> "Error Passive": TEC or REC > 127
    "Error Passive" --> "Error Active": TEC and REC < 128
    "Error Passive" --> "Bus Off": TEC > 255
    "Bus Off" --> "Error Active": Reset or 128 occurrences of 11 recessive bits
```

Sources: [README.md:72-97]()

## CAN Implementations

### CAN 2.0A/B

CAN 2.0 is the most widely implemented version of the CAN protocol and exists in two variants:

| Feature | CAN 2.0A | CAN 2.0B |
|---------|----------|----------|
| Identifier Length | 11 bits (Standard) | 11 bits (Standard) or 29 bits (Extended) |
| Message IDs | 0-2047 | 0-536,870,911 |
| Data Length | 0-8 bytes | 0-8 bytes |
| Max Bitrate | 1 Mbps | 1 Mbps |

### CAN FD (Flexible Data-Rate)

CAN FD is an extension of the classical CAN protocol that addresses its limitations:

| Feature | Classical CAN | CAN FD |
|---------|---------------|--------|
| Data Length | 0-8 bytes | 0-64 bytes |
| Bit Rate During Data Phase | Fixed | Can be increased |
| Max Bitrate | 1 Mbps | Up to 8 Mbps (typically) |
| CRC Length | 15 bits | 17 or 21 bits |

CAN FD introduces two new frame formats:
- FD format without bit rate switch
- FD format with bit rate switch

```mermaid
graph LR
    subgraph "CAN FD Data Frame"
        SOF["SOF<br>1 bit"] --> ID["Identifier<br>11/29 bits"] --> r0["r0<br>1 bit"] --> IDE["IDE<br>1 bit"] --> EDL["EDL<br>1 bit"] --> BRS["BRS<br>1 bit"] --> ESI["ESI<br>1 bit"] --> DLC["DLC<br>4 bits"] --> DATA["Data Field<br>0-64 bytes"] --> CRC["CRC<br>17/21 bits"] --> DELIM["CRC Delimiter<br>1 bit"] --> ACK["ACK<br>1 bit"] --> ACKD["ACK Delimiter<br>1 bit"] --> EOF["EOF<br>7 bits"] --> IFS["IFS<br>3 bits"]
    end
```

Where new fields include:
- **EDL**: Extended Data Length (recessive for CAN FD)
- **BRS**: Bit Rate Switch (recessive allows higher bit rate during data phase)
- **ESI**: Error State Indicator (transmitter error state)

Sources: [README.md:327-328]()

## Hardware Implementations

CAN requires both software protocol implementation and hardware transceivers to interface with the physical bus. Common hardware implementations include:

### CAN Transceivers

CAN transceivers convert the logical signals from the CAN controller to differential signals on the bus. Common transceivers include:
- MCP2551
- TJA1050
- SN65HVD230

### CAN Controllers

CAN controllers handle the protocol implementation and are found as:
- Dedicated ICs (e.g., MCP2515)
- Integrated into microcontrollers (e.g., STM32, ESP32)
- SBC interfaces (e.g., Raspberry Pi with CAN HAT)

```mermaid
graph TD
    subgraph "Common CAN Hardware Implementation"
        MC["Microcontroller<br>or Computer"] <--> CANC["CAN Controller"]
        CANC <--> CANT["CAN Transceiver"]
        CANT <--> CANB["CAN Bus"]
    end
```

Sources: [README.md:320-440]()

## Diagnostic and Development Tools

Various tools exist for monitoring, debugging, and interacting with CAN networks:

| Tool Type | Description | Examples |
|-----------|-------------|----------|
| Bus Analyzers | Hardware/software to monitor CAN traffic | SavvyCAN, CANalyze |
| Protocol Analyzers | Decode higher layer protocols | UDSim, J1939 tools |
| Adapters | Connect computers to CAN networks | USB-CAN adapters, ELM327 |
| Libraries | Software interfaces to CAN | python-can, SocketCAN |
| Simulators | Emulate CAN networks or nodes | ECU-simulator |

Sources: [README.md:100-106](), [README.md:166-249]()

## Conclusion

The Basic CAN Protocol provides a robust foundation for communication in automotive and industrial applications. Its key strengths include:

1. Message-based communication with prioritization
2. Multi-master architecture without host computer
3. Robust error detection and handling mechanisms
4. High noise immunity through differential signaling
5. Non-destructive arbitration for bus access
6. Widespread adoption leading to a rich ecosystem of tools

These characteristics make CAN an ideal choice for safety-critical and real-time applications where reliability is paramount.

---

# Page: Higher-Level Protocols

# Higher-Level Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the transport and application layer protocols built on top of the basic CAN bus protocol. It explains key higher-level protocols including ISO-TP, UDS, OBD-II, and J1939, as well as their relationships and implementations in the awesome-canbus repository. For information on the basic CAN protocol fundamentals, see [Basic CAN Protocol](#2.1).

## CAN Protocol Layering

CAN (Controller Area Network) itself only defines the physical and data link layers of communication. Higher-level protocols extend this foundation to provide services like reliable data transfer of larger messages, diagnostic capabilities, and application-specific functionalities.

```mermaid
flowchart TD
    subgraph "CAN Protocol Stack"
        A["Physical Layer
        CAN Hardware"]
        B["Data Link Layer
        CAN Protocol (ISO 11898)"]
        C1["Transport Layer
        ISO-TP (ISO 15765-2)"]
        C2["Transport Layer
        J1939"]
        D1["Application Layer
        UDS (ISO 14229)"]
        D2["Application Layer
        OBD-II"]
        D3["Application Layer
        J1939 Higher Protocols"]
        
        A --> B
        B --> C1
        B --> C2
        C1 --> D1
        C1 --> D2
        C2 --> D3
    end
```

Sources: [README.md:108-163]()

## Transport Layer Protocols

Transport layer protocols solve the 8-byte message size limitation of standard CAN frames, enabling transmission of larger data blocks.

### ISO-TP (ISO 15765-2)

ISO-TP (ISO Transport Protocol) allows the transmission of messages larger than 8 bytes by segmenting them into multiple CAN frames. It provides:

- Message segmentation and reassembly
- Flow control
- Addressing capabilities
- Error handling

ISO-TP is the foundation for automotive diagnostic communications and is standardized as ISO 15765-2.

#### Key ISO-TP Implementations

| Library | Language | Description |
|---------|----------|-------------|
| isotp-c | C | Implementation of ISO-TP protocol for embedded systems |
| python-can-isotp | Python | Python implementation with python-can integration |
| CanTp | C | AUTOSAR-compliant implementation |
| aioisotp | Python | Asyncio-based implementation |

Sources: [README.md:130-135]()

### J1939 Transport Layer

The J1939 transport protocol is primarily used in heavy-duty vehicles and industrial applications. It provides:

- Multi-packet message transmission
- Connection management
- Broadcast announcements
- Proprietary transport mechanisms

Unlike ISO-TP, J1939 integrates both transport and application layer concepts in a single standard.

Sources: [README.md:141-151]()

## Application Layer Protocols

Application layer protocols define specific services and message formats for vehicle diagnostics and communications.

```mermaid
flowchart TD
    subgraph "Application Layer Protocols"
        ISO["ISO-TP Transport"]
        J1939T["J1939 Transport"]
        
        UDS["UDS (ISO 14229)
        - Diagnostic services
        - ECU programming
        - Security access"]
        
        OBD["OBD-II
        - Emissions monitoring
        - DTCs
        - Parameter IDs"]
        
        J1939A["J1939 Applications
        - PGNs
        - SPNs
        - Heavy vehicle systems"]
        
        ISO --> UDS
        ISO --> OBD
        J1939T --> J1939A
    end
```

Sources: [README.md:120-151]()

### UDS (ISO 14229)

UDS (Unified Diagnostic Services) is a diagnostic communication protocol used for ECU diagnostics and programming in modern vehicles. UDS defines:

- Diagnostic services (read/write memory, input/output control)
- Session control
- ECU programming capabilities
- Security access mechanisms
- Data formatting rules

UDS communications typically use ISO-TP as the transport layer.

#### Key UDS Implementations

| Library | Language | Description |
|---------|----------|-------------|
| python-UDSonCAN | Python | Python implementation of ISO-14229 |
| uds-c | C | UDS and OBD-II library for embedded systems |
| iso14229 | C | ISO-14229 server and client implementation |

Sources: [README.md:123-126]()

### OBD-II

OBD-II (On-Board Diagnostics II) is a standardized diagnostic system for vehicles. It provides:

- Emissions-related diagnostics
- Diagnostic Trouble Codes (DTCs)
- Real-time vehicle data via Parameter IDs (PIDs)
- Standardized connector and protocols

While OBD-II can use various transport protocols, modern implementations typically use ISO-TP over CAN.

#### Notable OBD-II Tools

- DDT4All: Tool for creating ECU parameter screens
- freediag: Free diagnostic software for OBD-II vehicles
- Arduino-OBD2-Async: Arduino library for asynchronous OBD-II data requests
- pyvit: Python Vehicle Interface Toolkit

Sources: [README.md:111-118]()

### J1939 Application Layer

J1939 application layer defines Parameter Group Numbers (PGNs) and Suspect Parameter Numbers (SPNs) for standardized communication in heavy-duty vehicles and industrial equipment. Key features include:

- Standardized messaging for engine, transmission, brakes, etc.
- Well-defined parameter encoding rules
- Industry-specific message definitions
- Manufacturer-specific extensions

#### J1939 Implementation Examples

| Tool/Library | Description |
|--------------|-------------|
| J1939-Framework | Framework for working with J1939 frames |
| python-j1939 | SAE J1939 support for Python |
| can-utils (j1939 fork) | Linux tools with J1939 support |
| Open-SAE-J1939 | J1939 protocol for embedded systems |
| libj1939 | J1939 library for microcontrollers |

Sources: [README.md:141-151]()

## Protocol Interrelationships

The following diagram shows the practical relationships between these protocols and their implementations in the awesome-canbus repository:

```mermaid
graph TD
    subgraph "Protocol Hierarchy"
        CAN["Basic CAN Protocol
        (ISO 11898)"]
        
        ISOTP["ISO-TP
        (ISO 15765-2)"]
        
        J1939T["J1939 Transport"]
        
        UDS["UDS
        (ISO 14229)"]
        
        OBD["OBD-II"]
        
        J1939A["J1939 Applications"]
        
        CAN --> ISOTP
        CAN --> J1939T
        ISOTP --> UDS
        ISOTP --> OBD
        J1939T --> J1939A
    end
    
    subgraph "Implementations"
        ISOTP_IMPL["ISO-TP Implementations:
        - isotp-c
        - python-can-isotp
        - CanTp
        - aioisotp"]
        
        UDS_IMPL["UDS Implementations:
        - python-UDSonCAN
        - uds-c
        - iso14229"]
        
        OBD_IMPL["OBD-II Tools:
        - DDT4All
        - freediag
        - Arduino-OBD2-Async"]
        
        J1939_IMPL["J1939 Tools:
        - J1939-Framework
        - python-j1939
        - Open-SAE-J1939"]
        
        ISOTP --> ISOTP_IMPL
        UDS --> UDS_IMPL
        OBD --> OBD_IMPL
        J1939A --> J1939_IMPL
    end
```

Sources: [README.md:111-151]()

## J2534 Interface Standard

J2534 is not directly a protocol but a standard API for vehicle network interface devices. It provides:

- Standardized interface for diagnostic tools
- Protocol-agnostic access to vehicle networks
- Support for multiple protocols (CAN, ISO-TP, etc.)

J2534 interfaces are commonly used by service technicians for reprogramming vehicle ECUs.

### J2534 Tools in Repository

- j2534-tcp: Virtual J2534 driver over TCP/IP
- SharpWrap2534: J2534 wrapper suite
- gocanflasher: Trionic flasher with J2534 support

Sources: [README.md:156-162]()

## Diagnostic Use Cases

Higher-level protocols serve different purposes in vehicle diagnostics and communication:

| Protocol | Primary Use Cases | Typical Applications |
|----------|-------------------|----------------------|
| ISO-TP | Message segmentation, reliable transport | Foundation for diagnostic protocols |
| UDS | ECU diagnostics, programming, security | Manufacturer diagnostic tools, ECU flashing |
| OBD-II | Emissions monitoring, standardized diagnostics | Scan tools, emissions testing |
| J1939 | Heavy vehicle systems, industrial equipment | Fleet management, engine diagnostics |
| J2534 | Standardized interface for multiple protocols | Service bay programming tools |

Sources: [README.md:111-162]()

## Protocol Implementation Resources

The repository contains numerous tools and libraries for working with these higher-level protocols:

```mermaid
graph TD
    subgraph "Protocol Tools by Language"
        C["C/C++ Implementations"]
        PY["Python Implementations"]
        EMB["Embedded Implementations"]
        
        C --> C1["isotp-c"]
        C --> C2["uds-c"]
        C --> C3["J1939-Framework"]
        C --> C4["iso14229"]
        
        PY --> PY1["python-can-isotp"]
        PY --> PY2["python-UDSonCAN"] 
        PY --> PY3["python-j1939"]
        PY --> PY4["aioisotp"]
        
        EMB --> EMB1["CanTp (AUTOSAR)"]
        EMB --> EMB2["Arduino-OBD2-Async"]
        EMB --> EMB3["Open-SAE-J1939"]
        EMB --> EMB4["embr::j1939"]
    end
```

Sources: [README.md:123-151]()

## Testing and Simulation

For testing and development purposes, the repository contains simulation tools for higher-level protocols:

- ECU-simulator: Simulates vehicle diagnostic services with UDS and ISO-TP support
- ELM327-emulator: Simulates ELM327 OBD-II adapter with multi-ECU simulation
- UDSim: Unified Diagnostic Services simulator and fuzzer

These tools allow developers to test protocol implementations without connecting to actual vehicles.

Sources: [README.md:101-105]()

---

# Page: Tools and Resources

# Tools and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the different categories of tools and resources available for CAN bus analysis, reverse engineering, and development. It serves as a guide to navigate the extensive collection of utilities, software libraries, hardware interfaces, and protocol-specific tools cataloged in the Awesome CAN Bus repository.

For detailed information on specific protocols and their architecture, see [CAN Bus Protocol Stack](#2). For information on contributing to this collection, see [Contributing Guidelines](#4).

Sources: [README.md:31-38]()

## CAN Bus Tools Ecosystem Overview

The CAN bus tools ecosystem can be categorized into several interconnected areas, each serving different purposes in the development, analysis, and reverse engineering process.

```mermaid
flowchart TD
    subgraph "CAN Bus Tools Ecosystem"
        RE["Hacking & Reverse Engineering Tools"]
        TEST["Test Equipment & Simulators"]
        PROTO["Protocol-Specific Tools"]
        UTIL["Utilities & Libraries"]
        DB["CAN Databases & Signal Definitions"]
        HW["Hardware Interfaces"]
        
        RE <--> PROTO
        RE <--> HW
        TEST <--> PROTO
        TEST <--> HW
        PROTO <--> UTIL
        PROTO <--> DB
        UTIL <--> DB
        UTIL <--> HW
        DB <--> HW
    end
```

Sources: [README.md:39-69]()

## Hacking and Reverse Engineering Tools

This category includes specialized tools designed for reverse engineering CAN bus messages and security analysis of automotive networks. These tools are essential for understanding proprietary vehicle protocols, identifying security vulnerabilities, and developing custom applications.

### Key Capabilities

- Message sniffing and logging
- Payload analysis and pattern recognition
- Protocol fuzzing and manipulation
- Signal visualization and interpretation
- Vehicle network mapping

### Notable Tools

| Tool | Description | Platform |
|------|-------------|----------|
| CarHackingTools | Collection of scripts to jump start car research | Multi-platform |
| Caring Caribou | Friendly car security exploration tool | Linux |
| CAN_Reverse_Engineering | Automated payload reverse engineering pipeline | Python |
| CANalyzat0r | Security analysis toolkit for proprietary protocols | Linux |
| CANToolz | Black-box CAN network analysis framework | Python |
| can-explorer | Visualization tool for reverse engineering | Web-based |

```mermaid
graph TD
    subgraph "Reverse Engineering Process"
        A["Data Acquisition"] --> B["Traffic Analysis"]
        B --> C["Signal Identification"]
        C --> D["Protocol Understanding"]
        D --> E["Custom Application Development"]
    end
    
    subgraph "Tool Categories"
        T1["Hardware Interfaces (panda, CANtact)"]
        T2["Logging Tools (carhacking, CANghost)"]
        T3["Analysis Tools (CANalyze, Caring Caribou)"]
        T4["Visualization (can-explorer, CANToolz)"]
        T5["Fuzzing Tools (UDSim, CANToolz)"]
    end
    
    A --- T1
    A --- T2
    B --- T2
    B --- T3
    C --- T3
    C --- T4
    D --- T3
    D --- T5
    E --- T3
    E --- T5
```

Sources: [README.md:72-97]()

## Test Equipment and Simulators

Test equipment and simulators allow developers to test CAN bus implementations without requiring access to actual vehicle networks. These tools simulate ECUs, generate standard-compliant messages, and enable validation of diagnostic services.

### Available Simulator Types

- ECU simulators that implement specific vehicle diagnostic services
- OBD-II protocol simulators
- Network traffic generators
- Hardware-in-the-loop (HIL) testing systems

```mermaid
graph LR
    subgraph "Testing Environment"
        REAL["Real Vehicle Network"]
        SIM["Simulated Environment"]
        
        subgraph "Test Tools"
            ECU["ECU Simulators"]
            OBD["OBD-II Emulators"]
            LOGGER["CAN Loggers"]
            REPLAY["Message Replay Tools"]
        end
        
        TEST["Test Application"] --"Development"--> SIM
        TEST --"Validation"--> REAL
        
        SIM --- ECU
        SIM --- OBD
        SIM --- LOGGER
        SIM --- REPLAY
        
        REAL --- LOGGER
    end
```

Sources: [README.md:100-103]()

## Protocol-Specific Tools

The CAN ecosystem includes several higher-level protocols built on top of the base CAN specification. Each protocol has specialized tools for interaction, diagnostics, and development.

### Protocol Tool Categories

```mermaid
graph TD
    subgraph "Protocol Tools"
        CAN["Base CAN Protocol"]
        
        CAN --> ISOTP["ISO-TP (ISO 15765-2)"]
        CAN --> J1939["SAE J1939"]
        
        ISOTP --> UDS["UDS (ISO 14229)"]
        ISOTP --> OBD["OBD-II"]
        
        J1939 --> J1939APP["J1939 Applications"]
        
        subgraph "Interfaces"
            J2534["J2534 Tools"]
        end
        
        UDS --- J2534
        OBD --- J2534
    end
```

### OBD-II Tools

OBD-II (On-Board Diagnostics II) is a standardized diagnostic system used in vehicles. Tools in this category facilitate reading diagnostic trouble codes, sensor data, and other vehicle information through the OBD-II interface.

| Tool | Purpose | Features |
|------|---------|----------|
| DDT4All | ECU parameter screens | Works with cheap ELM327 interfaces |
| ELM327SLCAN | CAN bus sniffer | Based on ELM327 chip |
| freediag | Diagnostic software | OBD-II compliant diagnostics |
| O2OO | Diagnostic tool | Stores data in SQLite database |

### UDS Tools

Unified Diagnostic Services (UDS) is defined by ISO 14229 and provides a standardized approach to vehicle diagnostics. These tools implement the UDS protocol for diagnostics, firmware updates, and ECU programming.

| Tool | Language | Features |
|------|----------|----------|
| python-UDSonCAN | Python | Full implementation of ISO-14229 |
| uds-c | C | UDS and OBD-II library |
| iso14229 | C | UDS server and client for embedded systems |

### ISO-TP Tools

ISO-TP (ISO 15765-2) is a transport protocol that allows sending messages larger than the 8-byte CAN frame limit. Tools in this category implement the ISO-TP protocol for reliable transport over CAN.

### J1939 Tools

SAE J1939 is a higher-layer protocol used in commercial vehicles and heavy equipment. These tools provide support for J1939 message parsing, network management, and diagnostic operations.

### J2534 Tools

J2534 is an API standard for vehicle ECU reprogramming. Tools in this category provide interfaces that implement the J2534 standard for vehicle diagnostics and ECU programming.

Sources: [README.md:107-163]()

## Utilities and Software Libraries

This section covers general-purpose utilities and software libraries for working with CAN bus data, including platform-specific tools, GUI applications, and programming interfaces.

### Categories of Utilities

```mermaid
graph TD
    subgraph "Utility Categories"
        COMMON["Common Tools"]
        LINUX["Linux-Specific"]
        GUI["GUI Applications"]
        PYTHON["Python Tools"]
        CANIP["CAN-over-IP"]
        OTHER["Other Utilities"]
        LIB["Libraries"]
        EXAMPLE["Example Code"]
    end
    
    subgraph "Implementation"
        IMPL1["Command-line Tools"]
        IMPL2["Visual Analyzers"]
        IMPL3["Programming APIs"]
        IMPL4["Network Bridges"]
    end
    
    COMMON --- IMPL1
    LINUX --- IMPL1
    LINUX --- IMPL4
    GUI --- IMPL2
    PYTHON --- IMPL3
    PYTHON --- IMPL2
    CANIP --- IMPL4
    LIB --- IMPL3
    EXAMPLE --- IMPL3
```

### Common Utilities

General-purpose CAN tools that work across multiple platforms, including command-line utilities and analysis frameworks.

### Linux-Related Tools

Linux provides extensive support for CAN hardware through the SocketCAN interface, which is part of the Linux kernel. These tools are specifically designed to work with SocketCAN interfaces.

| Tool | Description |
|------|-------------|
| can-utils | Collection of userspace utilities for SocketCAN |
| SocketCAN | Linux kernel support for CAN hardware interfaces |
| can-isotp | Linux kernel module for ISO 15765-2 protocol |
| J1939 | Linux kernel support for J1939 protocol |

### GUI Tools

Graphical user interfaces for CAN bus analysis, monitoring, and interaction, making it easier to visualize and interpret CAN data.

| Tool | Platform | Features |
|------|----------|----------|
| SavvyCAN | Cross-platform | Analysis, playback, filtering |
| CANdevStudio | Cross-platform | Simulation with visual programming |
| BUSMASTER | Windows | Analysis, simulation, testing |
| CANgaroo | Qt-based | CAN bus analyzer |
| PlotJuggler | Cross-platform | Time series visualization |

### Python Tools

Python-specific libraries and utilities for CAN bus communication, providing high-level APIs for working with CAN data.

| Tool | Purpose | Features |
|------|---------|----------|
| python-can | Core CAN support | Interfaces with various CAN adapters |
| cantools | CAN BUS tools | DBC file parsing, message encoding/decoding |
| strym | Data logging | Real-time visualization |
| CanCat | Analysis | Interactive CAN bus toolkit |

### CAN-over-IP

Tools that enable tunneling CAN traffic over IP networks, allowing remote access to CAN buses and distributed development.

### Libraries

Programming libraries for various languages that provide APIs for CAN communication, message encoding/decoding, and protocol implementation.

### Examples

Sample code and projects that demonstrate how to use CAN interfaces and libraries in different programming environments.

Sources: [README.md:165-266]()

## CAN Databases and Signal Definitions

CAN databases provide definitions for decoding raw CAN data into meaningful signals. This section covers the formats and tools used for managing these definitions.

### CAN Database Formats

```mermaid
graph TD
    subgraph "CAN Database Ecosystem"
        RAWCAN["Raw CAN Messages"]
        
        RAWCAN --> DB["CAN Database"]
        
        DB --> DBC["DBC Format"]
        DB --> KCD["KCD Format (XML)"]
        DB --> OTHER["Other Formats (ARXML, SYM, etc.)"]
        
        DBC --> CONV["Format Converters"]
        KCD --> CONV
        OTHER --> CONV
        
        DB --> PARSER["Database Parsers"]
        
        PARSER --> APP["Applications"]
    end
```

### DBC Format

DBC is the de facto standard for CAN databases, developed by Vector Informatik GmbH. It defines how to interpret CAN messages and their signals.

| Tool | Purpose | Language |
|------|---------|----------|
| cabana | DBC creation and editing | Web-based |
| cantools | DBC file parsing | Python |
| Vector DBC | CAN database access library | C++ |
| dbcppp | DBC file parser | C/C++ |

### KCD Format

KCD is an open XML-based format for describing communication relationships in CAN, similar to the DBC format but with an open specification.

### Converters and Parsers

Tools that allow conversion between different CAN database formats or provide libraries for parsing and using these formats in applications.

| Tool | Supported Formats | Language |
|------|-------------------|----------|
| cantools (Moqvist) | DBC, KCD, SYM, ARXML, CDD | Python |
| canmatrix | ARXML, DBC, DBF, KCD | Python |
| CANBabel | KCD, DBC | C++ |
| dbcc | DBC to C, CSV, JSON, XML | C |

Sources: [README.md:270-318]()

## Hardware Interfaces

This section covers the various hardware options for interfacing with CAN networks, including commercial adapters, microcontroller-based solutions, and DIY projects.

### Hardware Interface Categories

```mermaid
graph TD
    subgraph "Hardware Categories"
        COM["Commercial Adapters"]
        ARM["ARM-based Solutions"]
        STM32["STM32 Implementations"]
        ARD["Arduino-based"]
        ESP["Espressif Systems (ESP8266/ESP32)"]
        SBC["Single Board Computers"]
        OTHER["Other Hardware"]
    end
    
    subgraph "Interface Types"
        USB["USB-to-CAN"]
        UART["UART-to-CAN"]
        ETH["Ethernet-to-CAN"]
        WIFI["WiFi-to-CAN"]
        BT["Bluetooth-to-CAN"]
    end
    
    COM --- USB
    COM --- ETH
    
    ARM --- USB
    ARM --- UART
    
    STM32 --- USB
    STM32 --- UART
    STM32 --- ETH
    
    ARD --- USB
    ARD --- UART
    
    ESP --- WIFI
    ESP --- BT
    ESP --- USB
    
    SBC --- USB
    SBC --- ETH
```

### ARM-based Solutions

CAN interfaces implemented on ARM microcontrollers, providing flexible and often open-source hardware solutions.

| Project | Microcontroller | Features |
|---------|-----------------|----------|
| panda | STM32F413 | 3x CAN, 2x LIN, 1x GMLAN, J2534 support |
| USB_CAN-FD | ATSAME51J | Open source CAN-FD interface |
| SuperCAN | ATSAME51 | USB to CAN-FD protocol firmware |
| PiCCANTE | Raspberry Pi Pico | Up to 3x CAN interfaces, ELM327 emulator |

### STM32 Implementations

STM32 microcontrollers are particularly popular for CAN interfaces due to their built-in CAN controllers and widespread availability.

| Project | MCU | Description |
|---------|-----|-------------|
| candleLight_fw | STM32F042 | Firmware for various USB-CAN adapters |
| cantact-hw | STM32F042 | Open hardware CAN tool design |
| STM32duino_CAN | STM32F103 | CAN library for STM32duino |
| CAN_OMEGA | STM32F411 | Ultimate CAN bus hardware for car hacking |

### Arduino-based Solutions

Arduino platforms with CAN shields or built-in CAN controllers provide an accessible entry point for CAN development.

| Project | Description |
|---------|-------------|
| arduino-canhacker | CanHacker adapter on Arduino + MCP2515 |
| Arduino-canbus-monitor | CAN bus monitoring tool with SLCAN protocol |
| CANBus-Triple | Car hacking platform with AVR and MCP2515 |
| arduino-mcp2515 | Arduino MCP2515 CAN interface library |

### Espressif Systems (ESP8266, ESP32)

ESP microcontrollers offer WiFi and Bluetooth connectivity in addition to CAN capabilities, enabling wireless CAN interfaces.

| Project | Platform | Features |
|---------|----------|----------|
| ESP32_CANViewer | ESP32 | Browser-based CAN interface |
| esp32-slcan | ESP32 | SLCAN compatible device |
| esp32_canbus_gateway | ESP32 | CAN module on ESP32 + TJA1050 |
| esp-idf-can2http | ESP32 | CAN to HTTP bridge |

### Single Board Computers

Single board computers like Raspberry Pi and BeagleBone can interface with CAN buses using add-on hardware or built-in peripherals.

### Other Hardware

Miscellaneous hardware solutions that don't fit into the above categories, including specialized commercial products and unique implementations.

Sources: [README.md:320-447]()

## Tool Selection Guide

When selecting CAN bus tools for a particular project, consider the following factors:

1. **Protocol requirements** - Does your project require support for specific higher-level protocols like UDS, OBD-II, or J1939?
2. **Hardware compatibility** - What CAN interfaces do you have available, and which tools support them?
3. **Operating system** - Some tools are platform-specific, while others work cross-platform.
4. **Programming language** - Tools and libraries exist for many languages including Python, C/C++, JavaScript, and more.
5. **Software license** - Consider whether the tool's license is compatible with your project.

```mermaid
flowchart TD
    START["Project Requirements"] --> PROT["Protocol Selection"]
    PROT --> HW["Hardware Selection"]
    HW --> OS["Operating System Choice"]
    OS --> LANG["Programming Language"]
    LANG --> IMPL["Implementation Tools"]
    
    subgraph "Protocol Options"
        P1["Raw CAN"]
        P2["ISO-TP"]
        P3["UDS"]
        P4["OBD-II"]
        P5["J1939"]
    end
    
    subgraph "Hardware Options"
        H1["Commercial Interfaces"]
        H2["DIY Solutions"]
        H3["Microcontroller-based"]
        H4["SBC-based"]
    end
    
    subgraph "Software Categories"
        S1["Reverse Engineering"]
        S2["Diagnostics"]
        S3["Monitoring"]
        S4["Development"]
    end
    
    PROT --- P1
    PROT --- P2
    PROT --- P3
    PROT --- P4
    PROT --- P5
    
    HW --- H1
    HW --- H2
    HW --- H3
    HW --- H4
    
    IMPL --- S1
    IMPL --- S2
    IMPL --- S3
    IMPL --- S4
```

Sources: [README.md:39-69](), [README.md:72-97](), [README.md:320-447]()

## Integration Patterns

Many CAN bus projects require the integration of multiple tools and components. Here are common integration patterns:

### Data Acquisition and Analysis Pipeline

```mermaid
graph LR
    HW["Hardware Interface"] --> LOG["Logging Tool"]
    LOG --> PARSER["Database Parser"]
    PARSER --> ANALYZE["Analysis Tool"]
    ANALYZE --> VIZ["Visualization"]
    
    subgraph "Example Tools"
        HW1["panda / CANtact"]
        LOG1["can-utils / python-can"]
        PARSER1["cantools / Vector DBC"]
        ANALYZE1["SavvyCAN / CANToolz"]
        VIZ1["PlotJuggler / can-explorer"]
    end
    
    HW --- HW1
    LOG --- LOG1
    PARSER --- PARSER1
    ANALYZE --- ANALYZE1
    VIZ --- VIZ1
```

### Cross-Platform Development Environment

```mermaid
graph TD
    subgraph "Development Workflow"
        DEV["Development Machine"] --> SIM["Simulation"]
        SIM --> TEST["Testing"]
        TEST --> DEPLOY["Deployment"]
    end
    
    subgraph "Tool Chain"
        IDE["IDE / Editor"]
        LIB["CAN Libraries"]
        DBCTOOLS["DBC Tools"]
        SIMTOOLS["Simulation Tools"]
        TESTTOOLS["Testing Tools"]
        FLASH["Flashing Tools"]
    end
    
    DEV --- IDE
    DEV --- LIB
    DEV --- DBCTOOLS
    SIM --- SIMTOOLS
    TEST --- TESTTOOLS
    DEPLOY --- FLASH
```

Sources: [README.md:165-266](), [README.md:270-318]()

## Conclusion

The Awesome CAN Bus repository provides a comprehensive collection of tools and resources for working with CAN bus technology. By understanding the categories and relationships between different tools, developers can select the most appropriate solutions for their specific needs, whether they are reverse engineering vehicle networks, developing new CAN-based applications, or implementing diagnostic systems.

For more detailed information on specific protocols, see the [CAN Bus Protocol Stack](#2) page. For information on contributing to this collection, refer to the [Contributing Guidelines](#4) page.

Sources: [README.md:31-38](), [README.md:39-69]()

---

# Page: Hacking and Reverse Engineering Tools

# Hacking and Reverse Engineering Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.url](README.url)

</details>



## Purpose and Scope

This document provides detailed information about the tools available for hacking and reverse engineering CAN bus networks in vehicles. These tools allow security researchers, automotive engineers, and hobbyists to analyze, manipulate, and understand the communication protocols used in modern vehicles. For information about general test equipment and simulators that are not specifically focused on security research, see [Test Equipment and Simulators](#3.2).

Sources: [README.md:72-97]()

## Overview of CAN Bus Hacking Tools

CAN bus hacking tools are specialized software and frameworks designed to intercept, decode, analyze, and manipulate the messages transmitted over a vehicle's CAN network. These tools enable researchers to:

1. Monitor real-time CAN bus traffic
2. Identify and reverse engineer message patterns
3. Inject custom messages into the network
4. Fuzz communication protocols to discover vulnerabilities
5. Simulate ECU responses for testing
6. Visualize and analyze collected data

Sources: [README.md:72-97]()

## Tool Categories

The available tools can be categorized based on their primary functions and capabilities:

```mermaid
flowchart TD
    RE["CAN Bus Reverse Engineering"] --> Analysis["Data Analysis Tools"]
    RE --> Visualization["Visualization Tools"]
    RE --> Frameworks["Security Frameworks"]
    RE --> Fuzzing["Simulation & Fuzzing"]
    RE --> Injection["Packet Injection"]
    
    Analysis --> |"Parse raw CAN data"| A1["CAN_Reverse_Engineering"]
    Analysis --> |"Pattern recognition"| A2["ReCAN"]
    Analysis --> |"Offline analysis"| A3["reversegear"]
    
    Visualization --> |"Plot data streams"| V1["parse_can_logs"]
    Visualization --> |"Interactive visualization"| V2["can-explorer 🔝"]
    
    Frameworks --> |"Comprehensive toolkit"| F1["CarHackingTools 🔝"]
    Frameworks --> |"Exploration framework"| F2["Caring Caribou 🔝"]
    Frameworks --> |"Security analysis"| F3["CANalyzat0r 🔝"]
    Frameworks --> |"Black-box analysis"| F4["CANToolz 🔝"]
    Frameworks --> |"Packet manipulation"| F5["Scapy"]
    
    Fuzzing --> |"UDS protocol fuzzing"| Z1["UDSim"]
    Fuzzing --> |"CAN UDS simulation"| Z2["uds-server"]
    
    Injection --> |"Low-level library"| I1["canhack"]
    Injection --> |"Injection toolkit"| I2["Carpunk"]
    Injection --> |"Automated scripts"| I3["CANghost"]
    
    classDef top font-weight:bold;
    class F1,F2,F3,F4,V2 top;
```

Sources: [README.md:72-97]()

## Key Tools and Frameworks

### Comprehensive Frameworks

These are full-featured toolkits that provide multiple capabilities for CAN bus analysis and reverse engineering:

1. **CarHackingTools** 🔝
   - Collection of common car hacking tools and scripts
   - Jump-starts vehicle research and hacking
   - Provides various scripts to automate common tasks

2. **Caring Caribou** 🔝
   - User-friendly car security exploration tool
   - Modular architecture with various commands for security testing
   - Supports multiple interfaces and provides extensive diagnostics

3. **CANalyzat0r** 🔝
   - Security analysis toolkit for proprietary car protocols
   - Features packet sniffing, fuzzing, and replay capabilities
   - Includes graphical interface for easier analysis

4. **CANToolz** 🔝
   - Black-box CAN network analysis framework
   - Modular architecture for flexible testing
   - Supports advanced fuzzing and replay attacks

5. **CANanalyze**
   - Framework for interacting with automotive protocols
   - Supports CAN, ISO-TP, and UDS protocols
   - Developed by Renault for automotive testing

6. **Scapy**
   - Python-based interactive packet manipulation library
   - Supports multiple automotive protocols (CAN/ISO-TP/UDS/GMLAN)
   - Extensible architecture for custom protocol development

Sources: [README.md:73-76](), [README.md:81-82](), [README.md:94-95]()

### Reverse Engineering and Analysis Tools

These tools focus specifically on analyzing and reverse engineering CAN bus messages:

1. **CAN_Reverse_Engineering** 🔝
   - Automated payload reverse engineering pipeline
   - Helps identify message patterns and meaning
   - Uses machine learning techniques for pattern recognition

2. **ReCAN**
   - Specialized for reverse engineering Controller Area Networks
   - Developed by Cyberdefence Lab Murcia
   - Focuses on protocol analysis and message reconstruction

3. **parse_can_logs**
   - Parses CAN logs and visualizes data streams
   - Helps identify patterns through plotting
   - Useful for offline analysis of captured data

4. **reversegear**
   - Offline reverse engineering tools for automotive networks
   - Developed by LinkLayer
   - Provides specialized tools for deeper analysis

5. **can-explorer** 🔝
   - CAN bus visualization tool to aid in reverse engineering
   - Interactive interface for exploring message patterns
   - Helps identify relationships between messages

Sources: [README.md:76-77](), [README.md:78-80](), [README.md:97]()

### Simulation and Fuzzing Tools

These tools help simulate ECU responses and test for vulnerabilities through fuzzing:

1. **UDSim**
   - Unified Diagnostic Services simulator and fuzzer
   - Successor to uds-server
   - Simulates ECU responses for testing diagnostic services

2. **uds-server**
   - CAN UDS simulator and fuzzer
   - Focuses on the UDS diagnostic protocol
   - Useful for testing diagnostic tools and finding vulnerabilities

Sources: [README.md:86-87]()

### Packet Injection and Attack Tools

These tools focus on injecting packets into CAN networks for testing security:

1. **canhack**
   - Low-level CAN protocol hacking library
   - Provides primitives for direct manipulation of CAN frames
   - Useful for targeted testing and attacks

2. **canDrive**
   - Collection of tools specifically for car hacking
   - Simplified interface for testing various attack vectors
   - Designed for security researchers

3. **Carpunk**
   - CAN injection toolkit and successor of CANghost
   - Specialized for message injection attacks
   - Includes automated attack sequences

4. **CANghost**
   - Automated script for hacking into CAN bus
   - Focuses on automated attack techniques
   - Predecessor to Carpunk with more basic capabilities

5. **canTot**
   - Quick and dirty canbus hacking framework
   - Lightweight and simple to use
   - Designed for rapid testing

Sources: [README.md:88-93]()

## CAN Bus Hacking Workflow

The following diagram illustrates a typical workflow when using these tools for CAN bus hacking and reverse engineering:

```mermaid
flowchart LR
    subgraph "Hardware Interface"
        HW1["USB CAN Adapter"]
        HW2["Custom Hardware"]
        HW3["OBD-II Port"]
    end
    
    subgraph "Data Acquisition"
        DA1["Sniffing"]
        DA2["Logging"]
        DA3["Monitoring"]
    end
    
    subgraph "Analysis"
        AN1["Visualization"]
        AN2["Pattern Recognition"]
        AN3["Reverse Engineering"]
        AN4["Message Decoding"]
    end
    
    subgraph "Testing & Exploitation"
        TE1["Message Injection"]
        TE2["Fuzzing"]
        TE3["Attack Simulation"]
        TE4["Vulnerability Testing"]
    end
    
    subgraph "Tools"
        T1["CarHackingTools"]
        T2["Caring Caribou"]
        T3["CANalyzat0r"]
        T4["CANToolz"]
        T5["CAN_Reverse_Engineering"]
        T6["can-explorer"]
        T7["UDSim"]
        T8["Carpunk"]
    end
    
    HW1 & HW2 & HW3 --> DA1 & DA2 & DA3
    DA1 & DA2 & DA3 --> AN1 & AN2 & AN3 & AN4
    AN1 & AN2 & AN3 & AN4 --> TE1 & TE2 & TE3 & TE4
    
    T1 & T2 --> DA1 & DA2 & DA3
    T3 & T4 --> DA1 & DA2 & DA3 & TE1 & TE2 & TE3
    T5 --> AN2 & AN3 & AN4
    T6 --> AN1 & AN2
    T7 --> TE2 & TE4
    T8 --> TE1 & TE3
```

Sources: [README.md:72-97]()

## Tool to Protocol Mapping

Different tools support various protocols used in automotive networks. The following diagram shows which tools support which protocols:

```mermaid
flowchart TD
    subgraph "Protocols"
        P1["CAN (ISO 11898)"]
        P2["ISO-TP (ISO 15765-2)"]
        P3["UDS (ISO 14229)"]
        P4["OBD-II"]
        P5["J1939"]
    end
    
    subgraph "Primary Tools"
        T1["CarHackingTools 🔝"]
        T2["Caring Caribou 🔝"]
        T3["CANalyzat0r 🔝"]
        T4["CANToolz 🔝"]
        T5["CAN_Reverse_Engineering 🔝"]
        T6["can-explorer 🔝"]
        T7["Scapy"]
        T8["CANanalyze"]
        T9["UDSim"]
    end
    
    P1 --> T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9
    P2 --> T2 & T7 & T8
    P3 --> T7 & T8 & T9
    P4 --> T1 & T7
    P5 --> T1
    
    classDef top font-weight:bold;
    class T1,T2,T3,T4,T5,T6 top;
```

Sources: [README.md:72-97]()

## Selecting the Right Tool

When choosing a CAN bus hacking tool, consider:

1. **Your specific use case**:
   - For general exploration, start with comprehensive frameworks like Caring Caribou or CarHackingTools
   - For visualization, use tools like can-explorer or parse_can_logs
   - For fuzzing and vulnerability testing, use UDSim or CANToolz

2. **Your hardware**:
   - Ensure the tool supports your CAN interface hardware
   - Some tools may require specific hardware adapters

3. **Protocol support**:
   - Verify the tool supports the protocols you need to work with (CAN, ISO-TP, UDS, etc.)
   - For OBD-II or J1939 specific work, choose tools with explicit support

4. **Expertise level**:
   - Beginner: Start with Caring Caribou or can-explorer for easier interfaces
   - Advanced: Consider more powerful frameworks like CANalyzat0r, CANToolz, or Scapy

The tools marked with 🔝 in the README are highly recommended and generally provide the best balance of features and usability.

Sources: [README.md:33-36](), [README.md:72-97]()

## Integration with Other Tools

Many of these hacking and reverse engineering tools can be used in conjunction with other tools in the Awesome CAN Bus repository:

| Tool Category | Integration Purpose |
|---------------|---------------------|
| [Protocol-Specific Tools](#3.3) | For deeper protocol analysis beyond basic CAN |
| [Utilities and Software Libraries](#3.4) | For additional processing and automation |
| [CAN Databases](#3.5) | For signal definition and decoding |
| [Hardware Interfaces](#3.6) | For physical connection to vehicle networks |

For a complete view of available CAN bus tools beyond hacking and reverse engineering, explore the other sections of this wiki.

Sources: [README.md:39-68]()

---

# Page: Test Equipment and Simulators

# Test Equipment and Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.url](README.url)

</details>



## Purpose and Scope

This document describes the test equipment and simulators available in the Awesome CAN Bus repository that facilitate testing, development, and validation of CAN bus applications. These tools allow developers to simulate Electronic Control Units (ECUs) and other CAN devices without requiring actual hardware, which is particularly useful for development, debugging, and testing purposes.

For information about hardware interfaces for connecting to real CAN networks, see [Hardware Interfaces](#3.6). For protocol-specific diagnostic tools, see [Protocol-Specific Tools](#3.3).

Sources: [README.md:100-104]()

## Overview of CAN Bus Simulation

CAN bus simulators and test equipment serve a critical role in automotive software development by allowing developers to:

1. Test diagnostic applications without physical vehicle access
2. Develop and validate CAN tools in a controlled environment
3. Recreate specific network conditions or error scenarios
4. Simulate responses from multiple ECUs simultaneously

These tools range from simple protocol emulators to sophisticated ECU simulation environments that can mimic complex vehicle networks.

## Simulation in the CAN Protocol Stack

Test equipment and simulators can operate at different layers of the CAN protocol stack:

```mermaid
flowchart TD
    subgraph "CAN Protocol Stack"
        A["Physical Layer<br>CAN Hardware"] --> B["Data Link Layer<br>CAN Protocol (ISO 11898)"]
        B --> C1["Transport Layer<br>ISO-TP (ISO 15765-2)"]
        B --> C2["Transport Layer<br>J1939"]
        C1 --> D1["Application Layer<br>UDS (ISO 14229)"]
        C1 --> D2["Application Layer<br>OBD-II"]
        
        style A fill:#f5f5f5,stroke:#333
        style B fill:#f5f5f5,stroke:#333
        style C1 fill:#f5f5f5,stroke:#333
        style C2 fill:#f5f5f5,stroke:#333
        style D1 fill:#f5f5f5,stroke:#333
        style D2 fill:#f5f5f5,stroke:#333
    end
    
    subgraph "Simulation Tools"
        E1["ECU Simulator"] -.-> D1
        E1 -.-> D2
        E1 -.-> C1
        E2["ELM327 Emulator"] -.-> B
        E2 -.-> C1
        E2 -.-> D2
    end
```

*Diagram: CAN Protocol Stack and Simulator Integration Points*

Sources: [README.md:100-106](), [README.md:108-136]()

## Available Test Equipment and Simulators

### ECU Simulator

The ECU simulator is a tool designed to simulate vehicle diagnostic services, allowing developers to test OBD-II dongles and diagnostic tools without requiring access to a physical vehicle.

**Key features:**
- Simulates ECU responses to diagnostic requests
- Supports UDS (ISO 14229) protocol
- Supports ISO-TP (ISO 15765-2) transport protocol
- Can be used for testing diagnostic applications and tools

**Use cases:**
- Testing OBD-II dongles
- Developing and debugging diagnostic applications
- Validating protocol implementations

Sources: [README.md:102-103]()

### ELM327 Emulator

The ELM327 Emulator simulates the behavior of ELM327-based OBD-II adapter hardware, which is commonly used to interface with vehicle diagnostic systems.

**Key features:**
- Emulates ELM327 adapters' responses and behavior
- Supports multi-ECU simulation for complex testing scenarios
- Allows testing of OBD-II software without physical ELM327 hardware
- Can simulate various vehicle conditions and parameters

**Use cases:**
- Testing OBD-II software applications
- Debugging communication issues with ELM327-based tools
- Validating OBD-II scan tools' functionality

Sources: [README.md:103-104]()

## Simulation Architecture and Workflow

```mermaid
flowchart LR
    subgraph "Development Environment"
        A["Diagnostic Application<br>Under Development"] --> B["Simulated Interface"]
        B <--> C["Simulator"]
    end
    
    subgraph "ECU_Simulator Components"
        C --> D["ISO-TP Handler"]
        C --> E["UDS Service Handler"]
        C --> F["OBD-II Service Handler"]
        
        D --> G["Simulated Network Layer"]
        E --> G
        F --> G
    end
    
    subgraph "Vehicle Network Simulation"
        G <--> H["Virtual ECU 1<br>(Engine)"]
        G <--> I["Virtual ECU 2<br>(Transmission)"]
        G <--> J["Virtual ECU 3<br>(Body Control)"]
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
```

*Diagram: Simulator Architecture and Integration with Development Environment*

Sources: [README.md:102-104]()

## Simulator Integration with Testing Workflows

```mermaid
sequenceDiagram
    participant Developer
    participant DiagApp as "Diagnostic Application"
    participant Simulator as "ECU/ELM327 Simulator"
    participant VirtualECUs as "Virtual ECUs"
    
    Developer->>DiagApp: Run diagnostic test
    DiagApp->>Simulator: Send diagnostic request
    Simulator->>VirtualECUs: Forward request to appropriate ECU
    VirtualECUs->>Simulator: Response with simulated data
    Simulator->>DiagApp: Return diagnostic response
    DiagApp->>Developer: Display results
    
    Developer->>Simulator: Configure fault conditions
    Simulator->>VirtualECUs: Apply configured faults
    Developer->>DiagApp: Run diagnostic test with faults
    DiagApp->>Simulator: Send diagnostic request
    Simulator->>VirtualECUs: Forward request 
    VirtualECUs->>Simulator: Response with fault data
    Simulator->>DiagApp: Return fault diagnostic response
    DiagApp->>Developer: Display fault detection results
```

*Diagram: Typical Testing Workflow Using Simulators*

Sources: [README.md:102-104]()

## Comparison of Available Simulators

| Feature | ECU Simulator | ELM327 Emulator |
|---------|---------------|-----------------|
| **Primary Purpose** | Simulate vehicle diagnostic services | Emulate ELM327 adapter hardware |
| **Supported Protocols** | UDS (ISO 14229), ISO-TP (ISO 15765-2) | OBD-II over ELM327 command set |
| **Target Users** | Developers of diagnostic tools and applications | Developers of OBD-II software using ELM327 interface |
| **ECU Simulation** | Single/limited ECUs | Multi-ECU simulation |
| **Integration** | Direct CAN protocol stack integration | Serial/USB interface emulation |
| **Repository** | ecu-simulator | ELM327-emulator |

Sources: [README.md:102-104]()

## Relation to Other CAN Bus Tools

Test equipment and simulators complement other tools in the CAN bus ecosystem:

1. **Diagnostic Tools**: Used alongside simulators to test diagnostic capabilities without real vehicles
2. **Protocol Libraries**: Many simulators implement or utilize CAN protocol libraries like ISO-TP and UDS
3. **Hardware Interfaces**: Simulators often replace hardware interfaces during development stages
4. **Reverse Engineering Tools**: Can be used to validate findings from reverse engineering efforts

For particularly complex testing scenarios, simulators are often used in conjunction with hardware-in-the-loop (HIL) testing systems that may include both simulated and real components.

Sources: [README.md:42-68](), [README.md:100-104]()

## Typical Use Cases

### Development Testing
- Testing new diagnostic applications against simulated ECU responses
- Validating protocol implementations
- Developing without requiring constant access to real vehicles

### Debugging
- Reproducing specific vehicle states or error conditions
- Isolating issues between software and hardware components
- Testing edge cases that might be difficult to reproduce with real vehicles

### Education and Research
- Learning CAN protocols without requiring expensive hardware
- Experimenting with protocol modifications in a controlled environment
- Developing proof-of-concept tools for vehicle security research

Sources: [README.md:102-104]()

## Additional Resources

For related tools and resources, consider exploring:

- [Protocol-Specific Tools](#3.3) - For tools specific to OBD-II, UDS, ISO-TP, and other protocols
- [Hacking and Reverse Engineering Tools](#3.1) - For tools focused on CAN bus analysis and reverse engineering
- [Hardware Interfaces](#3.6) - For physical CAN interfaces that complement simulation environments
- [Linux Related](#3.4) - For CAN simulation tools integrated with Linux SocketCAN

Sources: [README.md:39-68]()

---

# Page: Protocol-Specific Tools

# Protocol-Specific Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.url](README.url)

</details>



This page documents tools that are designed for specific CAN bus-related protocols in the Awesome CAN Bus repository. The tools are organized by the protocol they support, focusing on diagnostic and communication protocols built on top of the basic CAN bus protocol. For information about general CAN utilities and libraries, see [Utilities and Software Libraries](#3.4). For hardware interfaces, see [Hardware Interfaces](#3.6).

## Protocol Stack Overview

Before diving into specific tools, it's important to understand how different protocols relate to each other in the CAN bus ecosystem.

```mermaid
graph TD
    subgraph "CAN Protocol Stack"
        A["Physical Layer<br>(CAN Hardware)"] --> B["Data Link Layer<br>(CAN Protocol - ISO 11898)"]
        
        B --> C1["Transport Layer<br>ISO-TP (ISO 15765-2)"]
        B --> C2["Transport Layer<br>J1939"]
        
        C1 --> D1["Application Layer<br>UDS (ISO 14229)"]
        C1 --> D2["Application Layer<br>OBD-II"]
        C2 --> D3["Application Layer<br>J1939 Higher Protocols"]
        
        style A fill:#f5f5f5,stroke:#333
        style B fill:#f5f5f5,stroke:#333
        style C1 fill:#f5f5f5,stroke:#333
        style C2 fill:#f5f5f5,stroke:#333
        style D1 fill:#f5f5f5,stroke:#333
        style D2 fill:#f5f5f5,stroke:#333
        style D3 fill:#f5f5f5,stroke:#333

        E["J2534 API<br>(Interface Standard)"] -.- A
        E -.- B
        E -.- C1
        E -.- D1
        E -.- D2
        
        style E fill:#f5f5f5,stroke:#333,stroke-dasharray: 5 5
    end
```

Sources: [README.md:107-163]()

## OBD-II Tools

OBD-II (On-Board Diagnostics II) is a standardized vehicle diagnostic system that provides access to various vehicle subsystems. It's primarily used for emissions monitoring but can also access other vehicle data.

```mermaid
graph LR
    subgraph "OBD-II Tools Ecosystem"
        User["User/Developer"] --> GUI["GUI-based Tools<br>- DDT4All<br>- O2OO"]
        User --> CLI["CLI Tools<br>- OBD2-Scantool<br>- freediag"]
        User --> LIB["Libraries<br>- Arduino-OBD2-Async<br>- pyvit"]
        
        GUI --> A["Vehicle OBD-II Port"]
        CLI --> A
        LIB --> A
        
        B["ELM327 Adapter"] --> A
        B --- C["ELM327SLCAN<br>(ELM327 based CAN sniffer)"]
        
        style User fill:#f5f5f5,stroke:#333
        style GUI fill:#f5f5f5,stroke:#333
        style CLI fill:#f5f5f5,stroke:#333
        style LIB fill:#f5f5f5,stroke:#333
        style A fill:#f5f5f5,stroke:#333
        style B fill:#f5f5f5,stroke:#333
        style C fill:#f5f5f5,stroke:#333
    end
```

### Available OBD-II Tools

| Tool | Description | Type |
|------|-------------|------|
| [DDT4All](https://github.com/cedricp/ddt4all) | Create custom ECU parameter screens and connect with ELM327 | GUI |
| [ELM327SLCAN](https://github.com/qnx425/ELM327SLCAN) | Vehicle's CAN bus sniffer based on ELM327 | Utility |
| [Arduino-OBD2-Async](https://github.com/v-ivanyshyn/Arduino-OBD2-Async) | Arduino OBD library with asynchronous data requesting | Library |
| [CAN-Shark](https://github.com/quantyle/CAN-Shark) | Working with OBD PIDs from Arduino + MCP2515 shield | Utility |
| [OBD2-Scantool](https://github.com/AustinMurphy/OBD2-Scantool) | Python scantool to read OBD2 info from cars | CLI |
| [O2OO](https://www.vanheusden.com/O2OO/) | OBD-II compliant car diagnostic tool with sqlite logging | Utility |
| [freediag](https://github.com/fenugrec/freediag) | Free diagnostic software for OBD-II compliant motor vehicles | CLI |
| [pyvit](https://github.com/linklayer/pyvit) | Python Vehicle Interface Toolkit (archived) | Library |

Sources: [README.md:109-118]()

## UDS Tools

Unified Diagnostic Services (UDS) is a diagnostic communication protocol specified in ISO 14229 standard. It's used for ECU diagnostics and programming in automotive applications.

### Available UDS Tools

| Tool | Description | Language |
|------|-------------|----------|
| [python-UDSonCAN](https://github.com/pylessard/python-udsoncan) | Python implementation of UDS ISO-14229 standard | Python |
| [uds-c](https://github.com/openxc/uds-c) | UDS and OBD-II C Library | C |
| [iso14229](https://github.com/driftregion/iso14229) | C implementation of UDS server and client for embedded systems | C |
| [UDSim](https://github.com/zombieCraig/UDSim) | UDS Simulator and Fuzzer (successor of uds-server) | N/A |
| [uds-server](https://github.com/zombieCraig/uds-server) | CAN UDS Simulator and Fuzzer | N/A |

Sources: [README.md:120-126](), [README.md:86-87]()

## ISO-TP Tools

ISO-TP (ISO 15765-2) is a transport protocol that sits on top of CAN and allows for the transmission of messages larger than the 8-byte CAN frame limit.

```mermaid
graph TD
    subgraph "ISO-TP Operation"
        A["Application Data<br>(>8 bytes)"] --> B["ISO-TP Layer"]
        B -->|"Segmentation"| C["CAN Frames<br>(Multiple 8-byte frames)"]
        C --> D["CAN Bus"]
        
        E["Receiver<br>CAN Interface"] --> F["ISO-TP Layer"]
        F -->|"Reassembly"| G["Complete Application Data"]
        D --> E
        
        style A fill:#f5f5f5,stroke:#333
        style B fill:#f5f5f5,stroke:#333
        style C fill:#f5f5f5,stroke:#333
        style D fill:#f5f5f5,stroke:#333
        style E fill:#f5f5f5,stroke:#333
        style F fill:#f5f5f5,stroke:#333
        style G fill:#f5f5f5,stroke:#333
    end
```

### Available ISO-TP Tools

| Tool | Description | Language |
|------|-------------|----------|
| [isotp-c](https://github.com/openxc/isotp-c) | Implementation of ISO-TP (ISO15765-2) CAN protocol | C |
| [python-can-IsoTP](https://github.com/pylessard/python-can-isotp) | Python implementation of ISO-TP protocol | Python |
| [CanTp](https://github.com/Sauci/CanTp) | ISO 15765-2 implementation according to AUTOSAR spec v4.4.0 | N/A |
| [aioisotp](https://github.com/christiansandberg/aioisotp) | ISO-TP implementation for asyncio Python | Python |
| [can-isotp](https://github.com/hartkopp/can-isotp) | Linux Kernel Module for ISO 15765-2:2016 (kernel >= 5.10) | C |
| [iso15765-canbus](https://github.com/devcoons/iso15765-canbus) | Implementation of ISO15765-2 in C | C |

Sources: [README.md:128-135](), [README.md:182-183](), [README.md:259-260]()

## J1939 Tools

SAE J1939 is a higher-layer protocol used for communication between ECUs on heavy-duty vehicles. It defines how messages are structured and transmitted over the CAN bus.

```mermaid
graph LR
    subgraph "J1939 Ecosystem"
        A["J1939 Message"] -->|"Contains"| B["PGN<br>(Parameter Group Number)"]
        B -->|"Contains"| C["SPN<br>(Suspect Parameter Number)"]
        
        D["J1939 Tools"] -->|"Interact with"| A
        D -->|"Decode"| B
        D -->|"Interpret"| C
        
        E["Engines<br>CAT, Perkins, Wartsalla, MTU, VOLVO"] <-->|"Use"| A
        
        style A fill:#f5f5f5,stroke:#333
        style B fill:#f5f5f5,stroke:#333
        style C fill:#f5f5f5,stroke:#333
        style D fill:#f5f5f5,stroke:#333
        style E fill:#f5f5f5,stroke:#333
    end
```

### Available J1939 Tools

| Tool | Description | Type |
|------|-------------|------|
| [J1939-CANBUS](https://github.com/taha842/J1939-CANBUS) | Supports multiple engine manufacturers | Utility |
| [J1939-Framework](https://github.com/famez/J1939-Framework) | Framework for J1939 Frames used in vehicle industries | Framework |
| [python-j1939](https://github.com/milhead2/python-j1939) | SAE J1939 support with python-can package | Library |
| [can-utils with J1939 support](https://github.com/kurt-vd/can-utils/tree/j1939-v6) | Additional tools for J1939 | Utility |
| [test-can-j1939](https://github.com/kurt-vd/test-can-j1939) | How to use CAN J1939 on Linux | Guide |
| [libj1939](https://github.com/paoloteti/libj1939) | Library for microcontrollers | Library |
| [Pretty-J1939](https://github.com/nmfta-repo/pretty_j1939) | Pretty-printing J1939 logs | Utility |
| [TruckDevil](https://github.com/LittleBlondeDevil/TruckDevil) | Tool for assessing ECUs using J1939 | Security |
| [python-can-j1939](https://github.com/juergenH87/python-can-j1939) | SAE J1939 support for Python | Library |
| [Open-SAE-J1939](https://github.com/DanielMartensson/Open-SAE-J1939) | Free J1939 protocol for embedded systems or PC | Library |
| [embr::j1939](https://github.com/malachi-iot/j1939) | Lean, portable J1939 library for embedded MCUs | Library |

Additionally, the Linux kernel includes J1939 support since kernel version 5.4.

Sources: [README.md:137-152](), [README.md:180-181]()

## J2534 Tools

J2534 (also known as PassThru) is an API standard that allows aftermarket scan tools to communicate with vehicle ECUs for diagnostics and programming.

### Available J2534 Tools

| Tool | Description | Type |
|------|-------------|------|
| [j2534-tcp](https://github.com/brandonros/j2534-tcp) | Virtual J2534 driver over TCP/IP | Utility |
| [SharpWrap2534](https://github.com/MEAT-Inc/SharpWrap2534) | J2534 Wrapper Suite | Library |
| [gocanflasher](https://github.com/roffe/gocanflasher) | Trionic 5/7/8 CANbus flasher with J2534 support | Utility |

Sources: [README.md:154-163]()

## Protocol Integration and Interoperability

The various protocol-specific tools often need to work together in real-world applications. The following diagram illustrates the typical relationships between these protocols and how they're commonly used together.

```mermaid
graph TD
    subgraph "Protocol Interoperability"
        P["Physical CAN Interface"] --> IsoTP["ISO-TP Tools"]
        P --> J1939["J1939 Tools"]
        
        IsoTP --> UDS["UDS Tools"]
        IsoTP --> OBD["OBD-II Tools"]
        
        J2534["J2534 API"] --> P
        J2534 --> IsoTP
        J2534 --> UDS
        J2534 --> OBD
        
        UDS --> D["ECU Diagnostics and Programming"]
        OBD --> V["Vehicle Diagnostics"]
        J1939 --> H["Heavy Vehicle Systems"]
        
        style P fill:#f5f5f5,stroke:#333
        style IsoTP fill:#f5f5f5,stroke:#333
        style J1939 fill:#f5f5f5,stroke:#333
        style UDS fill:#f5f5f5,stroke:#333
        style OBD fill:#f5f5f5,stroke:#333
        style J2534 fill:#f5f5f5,stroke:#333
        style D fill:#f5f5f5,stroke:#333
        style V fill:#f5f5f5,stroke:#333
        style H fill:#f5f5f5,stroke:#333
    end
```

### Cross-Protocol Tools

Some tools support multiple protocols or provide integration between protocols:

- **Scapy**: Python-based interactive packet manipulation program & library that supports CAN/ISOTP/UDS/GMLAN and many other protocols.
- **ECU-simulator**: Simulates vehicle diagnostic services supporting both UDS (ISO 14229) and ISO-TP (ISO 15765-2) protocols.
- **CANanalyze**: Framework from Renault that can be used to interact with automotive protocols like CAN/ISOTP/UDS.

Sources: [README.md:95-96](), [README.md:102-103](), [README.md:94-95]()

## Protocol-Specific Simulators and Emulators

For testing without actual vehicle hardware, several simulators and emulators are available:

| Tool | Description | Protocols Supported |
|------|-------------|---------------------|
| [ECU-simulator](https://github.com/lbenthins/ecu-simulator) | Simulates vehicle diagnostic services | UDS, ISO-TP |
| [ELM327-emulator](https://github.com/Ircama/ELM327-emulator) | ELM327 Emulator for testing software | OBD-II |
| [UDSim](https://github.com/zombieCraig/UDSim) | UDS Simulator and Fuzzer | UDS |
| [uds-server](https://github.com/zombieCraig/uds-server) | CAN UDS Simulator and Fuzzer | UDS |
| [esp32-obd2-emulator](https://github.com/limiter121/esp32-obd2-emulator) | ESP32-based OBD-II emulator | OBD-II |
| [ESP32_OBD2_Emulator](https://github.com/MagnusThome/ESP32_OBD2_Emulator) | Simple OBD2 car emulator on ESP32-S3 | OBD-II |

Sources: [README.md:102-104](), [README.md:86-87](), [README.md:418-422]()

## Conclusion

Protocol-specific tools are essential components in the CAN bus ecosystem, enabling diagnostics, monitoring, and programming of vehicle ECUs through standardized interfaces. The tools range from libraries for embedded systems to full-featured diagnostic applications, covering the major automotive protocols built on CAN bus technology.

For development of custom applications using these protocols, see [Utilities and Software Libraries](#3.4), which includes general-purpose libraries and utilities that can be combined with protocol-specific tools.

---

# Page: Utilities and Software Libraries

# Utilities and Software Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.url](README.url)

</details>



## Purpose and Scope

This document provides a comprehensive overview of utilities and software libraries for working with Controller Area Network (CAN) bus data. It covers general-purpose tools, operating system-specific utilities, programming language libraries, and graphical user interfaces for CAN bus analysis, monitoring, and development. For protocol-specific tools like OBD-II, UDS, or J1939, see [Protocol-Specific Tools](#3.3). For hardware interfaces, see [Hardware Interfaces](#3.6).

## Overview of CAN Bus Utilities and Libraries

CAN bus utilities and libraries provide essential functionality for interacting with CAN networks, processing CAN messages, and developing CAN-based applications. These tools range from low-level interfaces to high-level frameworks and operate across various platforms and programming languages.

```mermaid
flowchart TD
    subgraph "CAN Bus Utilities and Libraries"
        A["Common Utilities"] --> A1["General Purpose Tools"]
        A --> A2["Traffic Analysis Tools"]
        
        B["OS-Specific Tools"] --> B1["Linux SocketCAN Utilities"]
        B --> B2["Kernel Modules"]
        
        C["Graphical Tools"] --> C1["Analyzers and Monitors"]
        C --> C2["Simulators and Testers"]
        
        D["Programming Libraries"] --> D1["Python Libraries"]
        D --> D2["C/C++ Libraries"]
        D --> D3["Other Language Libraries"]
        
        E["Specialized Utilities"] --> E1["CAN-over-IP"]
        E --> E2["Other Specialized Tools"]
    end
```

Sources: [README.md:39-56](), [README.md:165-267]()

## Common Utilities

Common utilities provide general-purpose functionality for CAN bus analysis, monitoring, and testing. These tools typically work across multiple platforms and offer a wide range of features for working with CAN networks.

Key utilities include:

| Tool | Description | Notable Features |
|------|-------------|------------------|
| cantools | Collection of CLI tools for CAN bus network | Multiple command-line utilities |
| BUSMASTER | Open source software for simulation, analysis, and testing | Comprehensive bus system analysis |
| signalbroker-server | Tool for reading/writing various buses using gRPC | Language-agnostic via gRPC |
| CANiBUS | CAN device vehicle research server | OpenGarages.org project |

Sources: [README.md:167-173]()

## Operating System-Specific Tools

### Linux Tools

Linux provides extensive support for CAN interfaces through the kernel's SocketCAN subsystem, which treats CAN interfaces like regular network interfaces. This enables standard socket programming techniques for CAN communication.

```mermaid
graph TD
    subgraph "Linux CAN Ecosystem"
        A["Linux Kernel"] --> B["SocketCAN"]
        A --> C["CAN Protocol Stack"]
        
        B --> D["Raw CAN"]
        B --> E["Broadcast Manager"]
        B --> F["ISO-TP"]
        B --> G["J1939"]
        
        H["can-utils"] --> I["candump/cansend"]
        H --> J["canplayer"]
        H --> K["cansniffer"]
        H --> L["canbusload"]
        
        M["Third-Party Tools"] --> N["elmcan driver"]
        M --> O["can-isotp module"]
        M --> P["gs_usb driver"]
    end
```

Key Linux CAN tools include:

| Tool | Description | Notable Features |
|------|-------------|------------------|
| Linux CAN Utils | Collection of userspace utilities for SocketCAN | candump, cansend, cansniffer, etc. |
| SocketCAN | Linux kernel CAN bus support | Treats CAN devices as network interfaces |
| can-isotp | Linux kernel module for ISO 15765-2:2016 | Transport protocol support |
| elmcan | SocketCAN kernel driver for ELM327 devices | Support for ELM327 adapters |
| J1939 kernel module | Linux kernel support for J1939 | Advanced protocol support |

Sources: [README.md:176-184]()

## Graphical User Interface Tools

GUI tools provide visual interfaces for monitoring, analyzing, and interacting with CAN bus traffic. These tools typically offer features like real-time message display, signal plotting, and interactive message transmission.

```mermaid
flowchart LR
    subgraph "GUI Tools Workflow"
        A["Hardware Interface"] --> B["Message Capture"]
        B --> C["Message Display/Decoding"]
        C --> D["Signal Analysis/Visualization"]
        D --> E["Database Integration"]
        
        F["Message Generation"] --> G["Bus Interaction"]
        
        H["Recording"] --> I["Playback/Simulation"]
    end
```

Notable GUI tools include:

| Tool | Description | Platform | Key Features |
|------|-------------|----------|--------------|
| CANdevStudio | CAN simulation software | Cross-platform | Drag-and-drop GUI, functional blocks |
| SavvyCAN | Qt-based analysis tool | Cross-platform | SocketCAN support, advanced analysis |
| ICSim | Instrument Cluster Simulator | Linux | Vehicle dashboard simulation |
| CANgaroo | Qt-based analyzer | Cross-platform | Comprehensive analysis capabilities |
| PlotJuggler | Time series visualization | Cross-platform | Powerful data visualization |
| OpenSourceLogger | Data acquisition software | Cross-platform | CAN message analysis, J1939 messaging |

Sources: [README.md:186-210]()

## Programming Language Libraries

### Python Libraries

Python offers a rich ecosystem of CAN bus libraries, making it a popular choice for CAN bus development, testing, and analysis.

```mermaid
graph TD
    subgraph "Python CAN Ecosystem"
        A["python-can"] --> B["Hardware Interfaces"]
        A --> C["Message Handling"]
        
        D["cantools"] --> E["DBC File Parsing"]
        D --> F["Message Encoding/Decoding"]
        
        G["python-can-isotp"] --> H["ISO-TP Protocol"]
        
        I["python-udsoncan"] --> J["UDS Protocol"]
        
        K["Visualization Libraries"] --> L["strym"]
        K --> M["canviewer"]
        K --> N["CanoPy"]
    end
```

Key Python libraries include:

| Library | Description | Notable Features |
|---------|-------------|------------------|
| python-can | CAN interface package | Hardware abstraction, message handling |
| cantools | CAN BUS tools | DBC parsing, message encoding/decoding |
| strym | Real-time logging and visualization | USB-CAN interface integration |
| can4python | Linux SocketCAN handling | Signal-focused abstraction |
| CanCat | Swiss army knife for CAN | Comprehensive toolset |
| canviewer | GUI inspection tool | Live and recorded data viewing |

Sources: [README.md:212-231]()

### Libraries for Other Languages

Various programming languages offer libraries for CAN bus interaction, providing developers with options suitable for their preferred development environment.

| Language | Library | Description |
|----------|---------|-------------|
| C/C++ | libwecan | Header-only lib for signal encoding/decoding |
| C/C++ | VCAN | Virtual CAN and CAN-FD library |
| C++ | Qt CAN Bus | Multiplatform plugin-based library |
| Golang | go-socketcan | SocketCAN library for Go |
| Java | JavaCAN | Java binding for SocketCAN |
| C | iso15765-canbus | ISO 15765-2 implementation |

Sources: [README.md:251-261]()

## Specialized Utilities

### CAN-over-IP Solutions

CAN-over-IP solutions enable CAN networks to extend over IP networks, allowing remote access to CAN buses and integration with network-based tools.

```mermaid
graph LR
    subgraph "CAN-over-IP Architecture"
        A["CAN Bus"] --> B["CAN-IP Gateway"]
        B --> C["IP Network"]
        C --> D["Remote CAN-IP Gateway"]
        D --> E["Remote CAN Bus"]
        
        C --> F["Analysis Tools"]
        C --> G["Monitoring Applications"]
    end
```

Notable CAN-over-IP tools:

| Tool | Description | Protocol | Features |
|------|-------------|----------|----------|
| cannelloni | SocketCAN over Ethernet tunnel | UDP | Efficient tunneling |
| tincan | CAN bus traffic visualization | UDP | Visual interface |
| pican | TCP CAN reader | TCP | Simple implementation |
| canny | Simple CAN-over-IP gateway | Multiple | Flexible gateway |

Sources: [README.md:233-239]()

### Other Specialized Utilities

Various specialized utilities provide unique functionality for specific use cases or hardware platforms.

| Tool | Description | Notable Features |
|------|-------------|------------------|
| c0f | CAN bus fingerprinting tool | Maker and model identification |
| canqv | Quick CAN frame inspection | Uses CAN_RAW |
| Candle.NET | .NET wrapper for Candle API | Support for various USB adapters |
| canSerializer | Library for serializing CAN frames | Transport over non-CAN layers |
| Seeed-USB-CAN-Linux | CLI Linux support for USB-CAN adapters | Chinese adapter support |

Sources: [README.md:242-249]()

## Code Examples

Code examples demonstrate practical implementations of CAN bus communication and provide starting points for CAN application development.

| Example | Description | Language | Focus |
|---------|-------------|----------|-------|
| CAN-Examples | Example C code for CAN Sockets | C | Linux SocketCAN |
| socketcan-demo | Example programs for SocketCAN | C | SocketCAN usage |

Sources: [README.md:263-267]()

## Integration Patterns

The following diagram illustrates common integration patterns for CAN bus utilities and libraries within larger systems:

```mermaid
graph TD
    subgraph "CAN Bus System Integration"
        A["Physical CAN Interface"] --> B["Driver Layer"]
        B --> C["Socket API/Library"]
        
        C --> D["Low-Level Utilities"]
        C --> E["Application Libraries"]
        
        D --> F["Analysis Tools"]
        D --> G["Diagnostic Tools"]
        
        E --> H["Application Software"]
        E --> I["Custom Solutions"]
        
        J["Configuration Files"] --> K["Database Tools"]
        K --> L["Signal Definitions"]
        
        L --> H
        L --> F
    end
```

Sources: [README.md:40-68](), [README.md:165-267]()

## Selecting the Right Tools

When choosing CAN bus utilities and libraries, consider the following factors:

1. **Hardware Compatibility**: Ensure tools support your CAN interface hardware
2. **Operating System**: Select tools that work with your development environment
3. **Programming Language**: Choose libraries that integrate with your codebase
4. **Feature Requirements**: Identify specific needs (monitoring, analysis, simulation)
5. **Performance**: Consider message throughput and real-time requirements
6. **License Compatibility**: Verify license terms match your project needs

The rich ecosystem of CAN utilities and libraries offers solutions for virtually any CAN bus application, from simple monitoring to complex system simulation and integration.

---

# Page: CAN Databases and Signal Definitions

# CAN Databases and Signal Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.url](README.url)

</details>



This page documents CAN database formats and signal definitions used in CAN bus communications. It covers common formats like DBC and KCD, tools for creating and manipulating these files, and how these databases enable the interpretation of raw CAN data into meaningful information. For information about hardware interfaces that generate CAN data, see [Hardware Interfaces](#3.6).

## What Are CAN Databases?

CAN databases provide the necessary mapping between raw binary CAN messages and their human-readable representation. Without a CAN database, messages on the bus are just IDs and bytes with no contextual meaning. These databases define:

1. Messages (frames) by their ID, name, and length
2. Signals within messages (specific data points)
3. Encoding/decoding parameters for those signals
4. Value tables for enumerated values
5. Sender and receiver relationships

```mermaid
graph TD
    subgraph "CAN Bus Data Flow"
        RAW["Raw CAN Frames"] -->|"Interpreted using"| DB["CAN Database (.dbc/.kcd)"]
        DB --> DEC["Decoded Data"]
        DEC --> APP["Applications/Tools"]
    end
    
    subgraph "Example Signal Decode"
        F["Frame ID: 0x123, Data: 05 A0 00 00 00 00 00 00"] -->|"Using database definition"| S["Engine Speed = 1440 RPM"]
    end
```

Sources: [README.md:271-279]()

## Common Database Formats

### DBC Format

DBC (Database CAN) is the de facto standard for CAN databases, developed by Vector Informatik GmbH. Despite being proprietary, it has become the most widely used format in the industry.

Key characteristics:
- Text-based format with a specialized syntax
- Defines messages, signals, nodes, value tables, and attributes
- Supports signal multiplexing
- Contains scaling factors and offsets for raw-to-physical value conversion
- No official public documentation (though unofficial specifications exist)

```
BO_ 856 CDU_1: 8 CDU
 SG_ CDU_HVACOffButtonSt : 0|1@0+ (1,0) [0|1] ""  HVAC
 SG_ CDU_HVACOffButtonStVD : 1|1@0+ (1,0) [0|1] ""  HVAC
 SG_ CDU_HVACAutoButtonSt : 2|1@0+ (1,0) [0|1] ""  HVAC
```
*Example snippet of DBC file syntax showing message definition with signals*

Sources: [README.md:276-284]()

### KCD Format

KCD (Kayak CAN Definition) is an open XML-based alternative to DBC.

Key characteristics:
- XML-based format with standard structure
- Open format with documented schema
- Similar capabilities to DBC
- Better interoperability with standard XML tools
- Originally developed for the Kayak CAN analysis tool

```xml
<NetworkDefinition>
  <Document name="Example">
    <Node id="1" name="Engine"/>
    <Node id="2" name="Transmission"/>
    <Message id="0x123" name="EngineData" length="8">
      <Signal name="EngineSpeed" offset="0" length="16" endianess="little">
        <Value min="0" max="8000" slope="0.5" intercept="0" unit="rpm"/>
        <Notes>Engine rotational speed</Notes>
      </Signal>
    </Message>
  </Document>
</NetworkDefinition>
```
*Example snippet of KCD file syntax*

Sources: [README.md:285-288]()

## Anatomy of Signal Definitions

Signal definitions are the core component of CAN databases, specifying how to interpret raw data bytes into meaningful values.

```mermaid
graph TD
    subgraph "CAN Frame"
        MID["Message ID: 0x123"]
        MDATA["Data Bytes: 8 bytes"]
    end
    
    subgraph "Signal Definition"
        SNAME["Signal Name: 'EngineSpeed'"]
        SBIT["Start Bit: 16"]
        SLEN["Length: 16 bits"]
        SEND["Endianness: Little (Intel)"]
        SSIGN["Signedness: Unsigned"]
        SFACTOR["Scaling Factor: 0.125"]
        SOFFSET["Offset: 0"]
        SUNIT["Unit: RPM"]
        SRANGE["Min/Max: 0-8000 RPM"]
    end
    
    MID --> SNAME
    MDATA --> SBIT
    SBIT --> VALUE["Raw Value Extraction"]
    SLEN --> VALUE
    SEND --> VALUE
    VALUE --> PHYS["Physical Value Calculation"]
    SSIGN --> PHYS
    SFACTOR --> PHYS
    SOFFSET --> PHYS
    PHYS --> FINAL["Final Value: 1650 RPM"]
    SUNIT --> FINAL
    SRANGE --> VAL["Validation"]
    FINAL --> VAL
```

Signal definition attributes:
- **Name**: Human-readable identifier
- **Start Bit**: Position in the message where the signal begins
- **Length**: Number of bits in the signal
- **Byte Order**: Big endian (Motorola) or little endian (Intel)
- **Sign**: Whether the signal is signed or unsigned
- **Factor and Offset**: For converting raw values to physical values using the formula: `PhysicalValue = RawValue × Factor + Offset`
- **Unit**: Physical unit of measurement (e.g., km/h, rpm, °C)
- **Valid Range**: Minimum and maximum valid values

Sources: [README.md:276-284]()

## Tools for CAN Database Management

The Awesome CAN Bus repository includes numerous tools for working with CAN databases:

### Visualization and Creation Tools

- **cabana**: CAN visualizer and DBC maker from comma.ai - highlighted as a top recommendation ("🔝") in the repository
- **dbcview**: Plots graphs of sending and receiving nodes linked by messages
- **CAN_BUS_DBC_VIEWER**: GUI-based CAN bus DBC viewer
- **PlotJuggler with CAN-dbs plugin**: Visualizes CAN data using DBC files

Sources: [README.md:283-284](), [README.md:314-315](), [README.md:207-208]()

### Conversion and Parsing Tools

- **cantools by Erik Moqvist**: Python library for parsing DBC, KCD, SYM, ARXML 4, and CDD files (highlighted as a top recommendation)
- **canmatrix**: Tool for converting between formats (.arxml, .dbc, .dbf, .kcd)
- **CANBabel**: Translator for CAN description formats (KCD r/w and DBC read)
- **dbcc**: DBC to C compiler (also outputs CSV, JSON, and XML)
- **convert_dbc_to_cpp_file**: Utility to convert DBC files to C++ functions

Sources: [README.md:290-302]()

### DBC-Specific Tools

- **Vector DBC**: Library to access CAN Databases
- **dbcppp**: C/C++ DBC file parser/tool
- **can_decoder**: API for decoding raw CAN bus data using DBC databases
- **dbc_reader**: Virtual CAN bus reader from DBC file (Python)
- **VectorDbcChecker**: GUI application for checking DBC files for message duplication, missed network nodes, signal overlap, etc.

Sources: [README.md:304-318]()

## Database Integration with Analysis Workflows

CAN databases are integral to most CAN analysis workflows, as illustrated below:

```mermaid
flowchart LR
    subgraph "Capture" 
        HW["Hardware Interface"] -->|"Raw CAN data"| LOG["Data Logging"]
    end
    
    subgraph "Database Creation/Management"
        KNOWN["Known Signals"] -->|"Manual entry"| DBC["DBC/KCD File"]
        LOG -->|"Analysis"| RE["Signal Reverse Engineering"]
        RE --> DBC
        DBC -->|"Refinement"| DBC
    end
    
    subgraph "Analysis & Visualization"
        LOG -->|"Raw data"| VIZ["Visualization Tools"]
        DBC -->|"Signal definitions"| VIZ
        VIZ -->|"Feedback"| RE
    end
    
    subgraph "Application"
        DBC -->|"Integration"| SW["Software Implementation"]
        VIZ -->|"Verification"| SW
    end
```

Many CAN tools in the repository can work directly with database files:

1. **SavvyCAN**: Cross-platform Qt-based GUI analysis tool that supports loading and using DBC files
2. **python-can**: CAN package with database file support for decoding signals
3. **cantools (Python)**: Library with DBC/KCD support for message encoding/decoding
4. **can4python**: Package showing contents of KCD files (including those converted from DBC)

Sources: [README.md:194](), [README.md:212-215](), [README.md:290-300]()

## Practical Applications

### Reverse Engineering and Signal Discovery

When reverse engineering a CAN network without documentation:

1. Capture CAN traffic using hardware interfaces
2. Analyze patterns in the data to identify signals
3. Create initial database entries with identified signals
4. Refine signal definitions through experimentation
5. Document findings in a CAN database file

Tools like **cabana** from comma.ai are specifically designed for this iterative process, allowing visual inspection of CAN data and creation of DBC files.

### Development and Testing

For developers building CAN-enabled devices:

1. Use CAN databases to establish a common interface definition
2. Validate message implementations against database specifications
3. Test signals against acceptable ranges and scaling
4. Document interfaces for integration with other systems

### Vehicle Diagnostics and Tuning

For automotive applications:

1. Use standard OBD-II parameter definitions (PIDs) with additional vehicle-specific databases
2. Import manufacturer-specific DBC files into analysis tools
3. Monitor real-time data using decoded signal values
4. Create custom dashboard displays using signal definitions

Sources: [README.md:39-68](), [README.md:270-318]()

## Database Formats in the Ecosystem

CAN databases provide the critical link between raw bus data and meaningful information. The DBC format remains the dominant standard despite being proprietary, while KCD offers an open alternative with XML-based structure.

When working with CAN systems, having access to accurate database files or the tools to create them is essential for effective analysis, development, and reverse engineering.

For working with these databases in specific protocols like J1939, UDS, or OBD-II, refer to the [Protocol-Specific Tools](#3.3) page which covers tools that integrate with these database formats for specialized protocol handling.

Sources: [README.md:271-318]()

---

# Page: Hardware Interfaces

# Hardware Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.url](README.url)

</details>



## Purpose and Scope

This page documents the various hardware options for interfacing with CAN networks. It covers commercial adapters, microcontroller-based solutions, and DIY projects that enable communication with CAN bus systems. Hardware interfaces serve as the crucial bridge between CAN networks and computers, allowing for monitoring, analysis, and interaction with vehicle and industrial CAN networks.

For information about software tools for analyzing CAN data, see [Utilities and Software Libraries](#3.4). For protocol-specific tools that work with these hardware interfaces, see [Protocol-Specific Tools](#3.3).

Sources: [README.md:320-321]()

## Hardware Interface Architecture

Hardware interfaces for CAN typically follow one of several architectural patterns, depending on their intended use case and implementation platform.

### CAN Interface General Architecture

```mermaid
flowchart LR
    subgraph "CAN Network"
        CAN_H["CAN_H Signal"]
        CAN_L["CAN_L Signal"]
    end
    
    subgraph "Hardware Interface"
        TRANSCEIVER["CAN Transceiver\n(e.g., MCP2551, TJA1050)"]
        CONTROLLER["CAN Controller\n(dedicated or MCU-integrated)"]
        MCU["Microcontroller\n(STM32, ESP32, Arduino, etc.)"]
        INTERFACE["Host Interface\n(USB, Ethernet, UART, etc.)"]
    end
    
    subgraph "Host Computer"
        DRIVER["Device Driver\n(SocketCAN, proprietary, etc.)"]
        SOFTWARE["Analysis Software\n(SavvyCAN, cantools, etc.)"]
    end
    
    CAN_H <--> TRANSCEIVER
    CAN_L <--> TRANSCEIVER
    TRANSCEIVER <--> CONTROLLER
    CONTROLLER <--> MCU
    MCU <--> INTERFACE
    INTERFACE <--> DRIVER
    DRIVER <--> SOFTWARE
```

Sources: [README.md:322-322](), [README.md:326-377]()

### Hardware Interface Types

```mermaid
graph TD
    ROOT["CAN Hardware Interfaces"]
    
    ROOT --> ARM["ARM-based\nInterfaces"]
    ROOT --> ARDUINO["Arduino-based\nSolutions"]
    ROOT --> ESP["Espressif Systems\n(ESP8266/ESP32)"]
    ROOT --> SBC["Single Board Computers\n(RPi, BeagleBone)"]
    ROOT --> OTHERS["Other Hardware\n(PIC, custom designs)"]
    
    ARM --> STM32["STM32 Solutions\n(Most popular)"]
    ARM --> STM32F0["STM32F0x2\n(candleLight, CANtact)"]
    ARM --> OTHER_ARM["Other ARM MCUs"]
    
    ARDUINO --> SHIELDS["Arduino Shields\n(MCP2515 based)"]
    ARDUINO --> LIBS["CAN Libraries\n(arduino-mcp2515)"]
    
    ESP --> ESP32["ESP32\n(Built-in CAN)"]
    ESP --> ESP8266["ESP8266\n(External CAN)"]
    
    SBC --> RPI["Raspberry Pi\n(PiCAN)"]
    SBC --> BBB["BeagleBone Black\n(Built-in CAN)"]
    
    OTHERS --> PIC["PIC Microcontrollers"]
    OTHERS --> CUSTOM["Custom Hardware"]
```

Sources: [README.md:325-446]()

## ARM-based Hardware Interfaces

ARM-based microcontrollers are among the most popular platforms for CAN interfaces due to their performance, cost-effectiveness, and many having built-in CAN controllers.

### Key ARM-Based Projects

| Project | Platform | Features | Interface Type |
|---------|----------|----------|---------------|
| [USB_CAN-FD](https://github.com/RudolphRiedel/USB_CAN-FD) | ATSAME51J | CAN-FD support | USB |
| [SuperCAN](https://github.com/jgressmann/supercan) | ATSAME51 | High performance, CAN-FD | USB |
| [FlexCAN](https://github.com/collin80/FlexCAN_Library) | Teensy 3.1-3.6 | Arduino library | USB |
| [Open-OBD2-datalogger](https://github.com/arturlangner/Open-OBD2-datalogger) | NXP Kinetis E | SD card logging | SD |
| [PiCCANTE](https://github.com/Alia5/PiCCANTE) | Raspberry Pi Pico | Up to 3 CAN interfaces, ELM327 emulator | USB |

Sources: [README.md:327-333]()

### STM32-based Solutions

STM32 microcontrollers from STMicroelectronics are particularly popular for CAN interfaces due to their integrated CAN controllers, good performance and wide availability.

```mermaid
graph TD
    subgraph "STM32 CAN Interface Solutions"
        PANDA["panda\n(STM32F413)\n3x CAN, 2x LIN, 1x GMLAN"]
        STM32DUINO["STM32duino CAN Library\n(STM32F103)"]
        PCAN_PRO["pcan_pro_x\n(PEAK PCAN PRO FD)"]
        CANNON["CANnon\n(STM32 bootloader)"]
        HADOUCAN["hadoucan-fw\n(STM32H750)"]
        CANCAN["CANCAN\n(STM32F407 recorder)"]
        BUS_MAN["CAN-BUS-Man-In-The-Middle\n(STM32F105)"]
        VECTOR["vector_can\n(Vector VN1610 implementation)"]
        CAN_OMEGA["CAN_OMEGA\n(STM32F411)\nCar hacking platform"]
    end
    
    PANDA --> COMMA["Used by comma.ai\nfor autonomous driving"]
    STM32DUINO --> BLUEPILL["Popular with\nBluePill boards"]
    PCAN_PRO --> PROF["Professional-grade\nCAN interface"]
    CANNON --> BOOT["Bootloader for\nCAN devices"]
    HADOUCAN --> FD["USB-CAN FD\nadapter"]
    CANCAN --> REC["CAN data\nrecorder"]
    BUS_MAN --> MITM["Man-in-the-middle\nfor CAN hacking"]
    VECTOR --> EMU["Emulates commercial\nVector hardware"]
    CAN_OMEGA --> HACK["Ultimate car hacking\nhardware"]
```

Sources: [README.md:336-360]()

### STM32F0x2-based Interfaces

The STM32F042 is particularly popular for USB-to-CAN adapters due to its built-in USB and CAN peripherals in a small, low-cost package.

| Project | Description | Key Features |
|---------|-------------|--------------|
| [candleLight_fw](https://github.com/candle-usb/candleLight_fw) | Compatible firmware for multiple adapters | Works with candleLight, CANtact, CANable, etc. |
| [CANsniffer](https://github.com/majbthrd/CANsniffer) | Simple CAN bus sniffer | Less complex than commercial products |
| [cantact-hw](https://github.com/linklayer/cantact-hw) | Hardware design for CANtact | Uses [cantact-fw](https://github.com/linklayer/cantact-fw) firmware |
| [USB2CAN](https://github.com/roboterclubaachen/usb2can) | Compact isolated adapter | Galvanic isolation |
| [ELM329](https://github.com/ObdDiag-Net/elm329) | Open-source OBD adapter | ELM327 compatible |
| [OBD2CAN](https://github.com/autosportlabs/OBD2CAN) | OBD-II to CAN bridge | Uses ChibiOS RTOS |

Sources: [README.md:363-376]()

## Arduino-based Solutions

Arduino platforms offer an accessible way to interface with CAN networks, typically using external CAN controller chips like the MCP2515.

### Key Arduino CAN Projects

```mermaid
graph TD
    subgraph "Arduino CAN Solutions"
        CANHACKER["arduino-canhacker\n(Arduino + MCP2515)"]
        OPEN_USB["open-usb-can\n(ATMega32U + MCP2515)"]
        LOGGER["CAN-bus-SD-logger\n(Arduino + SD Card)"]
        MONITOR["arduino-canbus-monitor\n(SLCAN protocol)"]
        MCP2515["arduino-mcp2515\n(MCP2515 Library)"]
        TRIPLE["CANBus-Triple\n(Car hacking platform)"]
        SLCANUINO["slcanuino\n(SocketCAN for Arduino)"]
        OBD2["arduino-OBD2\n(OBD-II Library)"]
    end
    
    CANHACKER --> LAWICEL["Implements\nLawicel protocol"]
    OPEN_USB --> DONGLE["USB-CAN\ndongle"]
    LOGGER --> J1939["Focuses on\nJ1939 logging"]
    MONITOR --> ASCII["CAN ASCII/SLCAN\nprotocol"]
    MCP2515 --> LIB["Base library for\nmany projects"]
    TRIPLE --> TRIPLE_HW["Works with\nCANBus-Triple hardware"]
    SLCANUINO --> SOCKET["Linux SocketCAN\ncompatibility"]
    OBD2 --> CAR["Car data\naccess"]
```

Sources: [README.md:381-398]()

Arduino CAN interfaces typically consist of an Arduino board connected to a CAN controller (often MCP2515) and a CAN transceiver (like TJA1050 or MCP2551). The MCP2515 communicates with the Arduino via SPI.

## Espressif Systems (ESP8266, ESP32)

ESP32 microcontrollers provide a cost-effective solution for CAN interfaces with the added benefit of WiFi connectivity, enabling wireless CAN monitoring and control.

### ESP32 CAN Projects

| Project | Description | Key Features |
|---------|-------------|--------------|
| [ESP-IDF-CANBus-Monitor](https://github.com/nopnop2002/esp-idf-CANBus-Monitor) | Monitor CAN traffic | ESP-IDF based |
| [esp32-slcan](https://github.com/mintynet/esp32-slcan) | SLCAN compatible device | Serial-CAN adapter |
| [ESP32_CANViewer](https://github.com/Cellgalvano/ESP32_CANViewer) | Web-based CAN interface | Browser visualization |
| [esp-idf-can2http](https://github.com/nopnop2002/esp-idf-can2http) | CAN to HTTP bridge | RESTful access to CAN |
| [ESP32-Arduino-CAN](https://github.com/miwagner/ESP32-Arduino-CAN) | Arduino library for ESP32 CAN | Easy Arduino integration |
| [esp32-obd2-emulator](https://github.com/limiter121/esp32-obd2-emulator) | OBD-II emulator | WiFi-controlled web UI |
| [ESP32S3RET](https://github.com/MagnusThome/ESP32S3RET) | Reverse engineering tool | For ESP32-S3 |
| [RejsaCAN-ESP32](https://github.com/MagnusThome/RejsaCAN-ESP32) | ESP32-S3 CAN board | Complete hardware solution |

Sources: [README.md:402-426]()

### ESP32 CAN Interface Architecture

```mermaid
flowchart LR
    subgraph "ESP32 CAN Interface"
        TWAI["ESP32 TWAI Controller\n(Built-in CAN)"]
        DRIVER["ESP-IDF TWAI Driver"]
        APP["Application Layer\n(Monitor, Bridge, etc.)"]
        WIFI["WiFi Interface"]
        WEB["Web Server\n(optional)"]
    end
    
    subgraph "External"
        TRANSCEIVER["CAN Transceiver\n(e.g., SN65HVD230)"]
        CAN_BUS["CAN Bus"]
        CLIENT["Web Client/\nMobile App"]
    end
    
    TWAI <--> DRIVER
    DRIVER <--> APP
    APP <--> WIFI
    APP <--> WEB
    WIFI <--> CLIENT
    TWAI <--> TRANSCEIVER
    TRANSCEIVER <--> CAN_BUS
```

Sources: [README.md:404-425]()

## Single Board Computers (SBC)

Single Board Computers like Raspberry Pi and BeagleBone provide powerful platforms for CAN interfaces, especially for advanced applications requiring substantial processing power.

### SBC CAN Interface Examples

| Platform | Project | Description |
|----------|---------|-------------|
| BeagleBone Black | [beaglebone_black_socketcan](https://github.com/BlueAndi/beaglebone_black_socketcan) | SocketCAN interface guide |
| Raspberry Pi | [rpi-can-logger](https://github.com/JonnoFTW/rpi-can-logger) | CAN logger with PiCAN2 and GPS |
| Raspberry Pi Zero | [CANoPi](https://github.com/SushiBits/CANoPi) | CAN interface for Pi Zero |

Sources: [README.md:431-434]()

### SBC CAN Interface Usage

SBCs typically interface with CAN in one of three ways:
1. Using built-in CAN controllers (BeagleBone Black)
2. Via SPI-based CAN controllers (PiCAN2 for Raspberry Pi using MCP2515)
3. Through USB CAN adapters (compatible with many of the ARM-based solutions mentioned above)

When using SBCs, the Linux SocketCAN interface provides a standardized way to access the CAN bus from software applications.

## Other Hardware Options

Several other hardware platforms are used for CAN interfaces, including PIC microcontrollers and specialized custom hardware.

| Hardware | Description | Features |
|----------|-------------|----------|
| [Microchip CAN BUS Analyzer](https://github.com/rkollataj/mcba_firmware) | PIC18F2550/PIC18F2680 based | With Linux kernel driver |
| [elm327_clone](https://github.com/darkspr1te/elm327_clone) | PIC18F25K80 based | ELM327 compatible |
| [BB-to-STM32](https://github.com/mvollrath/canbus_bbone_stm32) | BeagleBone + STM32F4 | LED sync demonstration |

Sources: [README.md:438-442]()

## Hardware Selection Guide

When choosing a CAN hardware interface, consider the following factors:

```mermaid
flowchart TD
    START["Hardware Selection Process"]
    
    START --> Q1{"Need for\nCAN-FD?"}
    Q1 -->|Yes| FD["Consider:\nSuperCAN, USB_CAN-FD,\npcan_pro_x, BudgetCANv2"]
    Q1 -->|No| BASIC["Standard CAN interfaces\nsufficient"]
    
    BASIC --> Q2{"USB or\nWireless?"}
    Q2 -->|USB| USB["Consider:\ncandleLight, CANtact,\npanda, Arduino+MCP2515"]
    Q2 -->|Wireless| ESP["Consider:\nESP32 based solutions,\nESP32_CANViewer"]
    
    FD --> Q3{"Development\nExpertise?"}
    USB --> Q3
    ESP --> Q3
    
    Q3 -->|Beginner| BEG["Consider:\nArduino solutions,\nELM327 compatible"]
    Q3 -->|Intermediate| INT["Consider:\nESP32, STM32F042 based"]
    Q3 -->|Advanced| ADV["Consider:\nSTM32 custom solutions,\nSBC with SocketCAN"]
    
    BEG --> FEATURES["Evaluate features:\n- Price\n- Software compatibility\n- Protocol support\n- Community"]
    INT --> FEATURES
    ADV --> FEATURES
```

Sources: [README.md:321-446]()

### Comparison of Hardware Interface Types

| Interface Type | Pros | Cons | Best For |
|----------------|------|------|----------|
| STM32F042 based (candleLight, CANtact) | Small, low cost, USB interface, good support | Basic features, usually single channel | General purpose CAN monitoring, beginners |
| Advanced STM32 based (panda, CAN_OMEGA) | Multiple channels, additional protocols (LIN, GMLAN), powerful | More complex, sometimes more expensive | Automotive research, multi-bus systems |
| Arduino based solutions | Accessible, well-documented, many examples | Usually slower, requires external CAN controller | Hobbyists, education, simple projects |
| ESP32 based solutions | WiFi connectivity, built-in CAN, web interfaces | Power consumption for battery operation | Remote monitoring, IoT applications |
| SBC based solutions | Full operating system, powerful processing | Larger physical size, higher power consumption | Data logging, advanced processing, gateways |

Sources: [README.md:326-434]()

## Hardware-related Tools

Several tools assist with hardware configuration and development:

| Tool | Description | Use Case |
|------|-------------|----------|
| [CAN Bus Bit Timing Calculator](https://www.kvaser.com/support/calculators/bit-timing-calculator/) | Online tool for timing calculations | For SJA1000 and MCP2510/MCP2515 |
| [STM8S208 CAN Speed Calculator](https://github.com/iDoka/STM8S208-CAN-Speed-Calculator) | Calculator for STM8/STM32 | Configuring baud rates |

Sources: [README.md:446-448]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [contributing.md](contributing.md)

</details>



This document outlines the process and requirements for contributing to the Awesome CAN Bus repository. It explains how to submit new resources for inclusion, the pull request workflow, and how to address reviewer feedback. For information about the Code of Conduct that governs participation in this project, see [Code of Conduct](#4.1).

## Overview of the Contribution Process

The Awesome CAN Bus repository maintains a curated list of resources related to CAN bus technology. Contributions that add valuable tools, libraries, documentation, and other resources are welcomed from the community. All contributions must adhere to quality standards and follow the established process.

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        A["Create GitHub Account"] --> B["Fork Repository"]
        B --> C["Edit README.md"]
        C --> D["Propose Changes"]
        D --> E["Submit Pull Request"]
        E --> F["CI Checks"]
        F --> G["Maintainer Review"]
        G --> H["Address Feedback"]
        H --> I["Changes Merged"]
    end
```

Sources: [contributing.md:7-16]()

## Prerequisites for Contributing

Before submitting a contribution, ensure you have:

1. A [GitHub account](https://github.com/join)
2. Familiarity with the existing content in the repository
3. Understanding of [GitHub Flavored Markdown](https://help.github.com/articles/github-flavored-markdown/)
4. Read and agreed to abide by the [Contributor Code of Conduct](code-of-conduct.md)

Sources: [contributing.md:3-9]()

## Step-by-Step Contribution Guide

Follow these steps to contribute a new resource to the Awesome CAN Bus repository:

```mermaid
flowchart TD
    subgraph "Detailed Contribution Steps"
        A["Access Repository<br>github.com/iDoka/awesome-canbus"] --> B["Navigate to README.md"]
        B --> C["Click Edit Icon"]
        C --> D["Make Changes<br>Following Guidelines"]
        D --> E["Explain Changes<br>in Commit Message"]
        E --> F["Submit Pull Request"]
    end
```

1. **Access the repository**: Navigate to the Awesome CAN Bus GitHub page at https://github.com/iDoka/awesome-canbus
2. **Open the README file**: Click on the `README.md` file in the repository
3. **Edit the file**: Click the edit icon (pencil) in the top right corner of the file view
4. **Make your changes**: Add your resource in the appropriate category, following the formatting of existing entries
5. **Propose changes**: Add a descriptive comment explaining your addition and click "Propose file change"
6. **Submit the pull request**: Complete the pull request form with detailed information about your contribution

Sources: [contributing.md:11-16]()

## Automated Validation and CI Process

All contributions undergo automated validation through the CI workflow. Understanding this process helps ensure your submission passes these checks on the first attempt.

```mermaid
flowchart TD
    subgraph "CI Validation Process"
        A["Pull Request Submitted"] --> B["GitHub Actions<br>Workflow Triggered"]
        B --> C["Checkout Repository"]
        C --> D["Run awesome-lint"]
        D --> E{"Checks Pass?"}
        E -->|"Yes"| F["Ready for<br>Maintainer Review"]
        E -->|"No"| G["CI Failure<br>Notification"]
        G --> H["Fix Issues<br>and Update PR"]
        H --> B
    end
```

The repository uses `awesome-lint` to ensure all contributions meet the quality standards of the awesome list ecosystem. The CI checks:

- Proper formatting and structure
- Appropriate descriptions
- Valid links
- Consistency with awesome list guidelines

Sources: [.github/workflows/main.yml:1-14]()

## Updating Your Pull Request

Sometimes, maintainers may request changes to your pull request before it can be merged. Here's how to address feedback:

1. Review maintainer comments carefully
2. Make the requested changes to your branch
3. Push the changes to update your pull request
4. Respond to the feedback indicating the changes have been made

Common reasons for requested changes include:
- Spelling or formatting errors
- Placement in a more appropriate category
- Need for a better description
- Failing CI checks

For detailed guidance on modifying pull requests, refer to [this guide](https://github.com/RichardLitt/knowledge/blob/master/github/amending-a-commit-guide.md) on amending commits.

Sources: [contributing.md:18-22]()

## Contribution Requirements

For a successful contribution, ensure your submission meets these requirements:

| Requirement | Description |
|-------------|-------------|
| Relevance | Resource must be directly related to CAN bus technology |
| Quality | High-quality resources that provide value to the community |
| Description | Clear, concise description of the resource |
| Category | Placed in the appropriate section of the README |
| Formatting | Follows existing formatting conventions |
| Validation | Passes the automated awesome-lint checks |

The best contributions add unique value to the list and avoid duplicating existing entries.

Sources: [contributing.md:5-7]()

## Repository Structure and Contribution Targets

The primary target for contributions is the `README.md` file, which contains the curated list of resources organized by category:

```mermaid
graph TD
    subgraph "README Structure"
        ROOT["README.md<br>Main Resource List"] 
        
        ROOT --> HACKING["Hacking & Reverse<br>Engineering Tools"]
        ROOT --> TEST["Test Equipment<br>& Simulators"]
        ROOT --> PROTOCOLS["Protocol-Specific<br>Tools"]
        ROOT --> UTILS["Utilities &<br>Libraries"]
        ROOT --> DB["CAN Databases &<br>Signal Definitions"]
        ROOT --> HW["Hardware<br>Interfaces"]
        
        PROTOCOLS --> OBD["OBD-II Tools"]
        PROTOCOLS --> UDS["UDS Tools"]
        PROTOCOLS --> ISOTP["ISO-TP Tools"]
        PROTOCOLS --> J1939["J1939 Tools"]
        PROTOCOLS --> J2534["J2534 Tools"]
    end
```

When adding a new resource, carefully consider which category is most appropriate for your contribution. If none of the existing categories seem suitable, you may propose a new category, but provide a clear rationale for why it's needed.

Sources: [contributing.md:11-16]()

## Best Practices for Contributions

To ensure your contribution is accepted with minimal revisions:

1. **Research first**: Check if the resource already exists in the list
2. **Follow the format**: Match the style of existing entries
3. **Be concise**: Provide a clear, brief description of the resource
4. **Be specific**: Explain what makes this resource valuable
5. **Validate your submission**: Ensure links work and descriptions are accurate
6. **Explain your changes**: Provide context in your PR description

Following these practices increases the likelihood of your contribution being accepted quickly.

Sources: [contributing.md:7-22]()

## Conclusion

Contributing to the Awesome CAN Bus repository helps build a valuable resource for the CAN bus community. By following these guidelines, you ensure your contributions are high-quality and aligned with the repository's goals.

For questions about the contribution process not covered in this guide, please open an issue in the repository.

For related information, see:
- [Code of Conduct](#4.1)
- [Security Policy](#4.2)
- [Repository Maintenance](#5)

---

# Page: Code of Conduct

# Code of Conduct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-of-conduct.md](code-of-conduct.md)

</details>



## Purpose and Scope

This document details the Code of Conduct (CoC) implemented in the Awesome CAN Bus repository. The CoC establishes expected behavior standards for all contributors and community members, ensuring a welcoming and inclusive environment for collaboration. It defines acceptable conduct, enforcement procedures, and responsibilities of various stakeholders in the project.

For information about the general contribution process, see [Contributing Guidelines](#4).

Sources: [code-of-conduct.md:1-11]()

## Role in Repository Governance

The Code of Conduct serves as a foundational governance document within the repository's community management framework. It establishes the behavioral expectations that underpin all contribution activities and community interactions.

### Code of Conduct Positioning Diagram

```mermaid
graph TD
    subgraph "Repository Governance Structure"
        COC["Code of Conduct<br>(code-of-conduct.md)"]
        CONTRIB["Contributing Guidelines<br>(contributing.md)"]
        README["Main Repository Content<br>(README.md)"]
        SECURITY["Security Policy<br>(.github/SECURITY.md)"]
        CI["CI Workflow<br>(.github/workflows/main.yml)"]
        
        COC -->|"Establishes Behavioral Standards For"| CONTRIB
        CONTRIB -->|"Defines Process For Modifying"| README
        SECURITY -->|"Defines Vulnerability Reporting For"| README
        CI -->|"Enforces Quality Standards On"| README
    end
    
    subgraph "Governance Application"
        ISSUES["Issue Discussions"]
        PRS["Pull Requests"]
        COMMENTS["Code Reviews & Comments"]
        EVENTS["Community Events"]
        
        COC -.->|"Governs Behavior In"| ISSUES
        COC -.->|"Governs Behavior In"| PRS
        COC -.->|"Governs Behavior In"| COMMENTS
        COC -.->|"Governs Behavior In"| EVENTS
    end
```

Sources: [code-of-conduct.md:47-53]()

## Core Principles

The Code of Conduct is built around a central pledge to foster an open and welcoming environment for all participants, regardless of personal characteristics or identity. It establishes clear standards of behavior through specific examples of both positive and negative conduct.

### Positive Behavioral Standards

* Using welcoming and inclusive language
* Respecting differing viewpoints and experiences
* Gracefully accepting constructive criticism
* Focusing on community benefit
* Showing empathy towards other community members

### Unacceptable Behaviors

* Sexualized language/imagery and unwelcome sexual attention
* Trolling, insulting comments, and personal/political attacks
* Public or private harassment
* Publishing others' private information without permission
* Other unprofessional conduct

Sources: [code-of-conduct.md:12-32]()

## Enforcement Process

The Code of Conduct defines a clear enforcement process to address violations and ensure community standards are maintained.

### Enforcement Workflow Diagram

```mermaid
flowchart TD
    A["Incident Occurs"] --> B["Incident Reported to Project Team"]
    B --> C["Review and Investigation"]
    C --> D["Determination of Response"]
    D --> E{Response Type}
    E -->|"Warning"| F["Private Warning Issued"]
    E -->|"Temporary Ban"| G["Temporary Repository Access Restriction"]
    E -->|"Permanent Ban"| H["Permanent Repository Access Restriction"]
    E -->|"Other Action"| I["Customized Response Based on Circumstances"]
    
    subgraph "Maintainer Responsibilities"
        M1["Clarify Standards"]
        M2["Take Corrective Action"]
        M3["Moderate Content"]
        M4["Enforce Conduct Rules"]
    end
    
    C -.->|"Guided By"| M1
    D -.->|"Informed By"| M2
    D -.->|"May Include"| M3
    D -.->|"According To"| M4
```

Sources: [code-of-conduct.md:34-45](), [code-of-conduct.md:55-66]()

## Responsibilities and Accountability

### Project Maintainer Responsibilities

Project maintainers have specific responsibilities within the Code of Conduct framework:

1. Clarifying acceptable behavior standards
2. Taking appropriate corrective action for unacceptable behavior
3. Moderating content (comments, commits, wiki edits, issues, etc.)
4. Applying temporary or permanent bans when necessary
5. Maintaining confidentiality regarding incident reports

### Accountability Measures

The Code of Conduct also establishes accountability for the maintainers themselves:

* Maintainers who fail to follow or enforce the Code of Conduct may face temporary or permanent repercussions
* Enforcement actions are determined by project leadership
* Enforcement must be conducted in good faith

Sources: [code-of-conduct.md:34-45](), [code-of-conduct.md:64-66]()

## Scope and Application

The Code of Conduct has a clearly defined scope of application that extends beyond direct repository interactions.

| Context | Application | Examples |
|---------|-------------|----------|
| Project Spaces | Full application | Repository issues, pull requests, code reviews, wiki edits |
| Public Spaces | When representing the project | Using official email, social media accounts |
| Online Events | When appointed as representative | Virtual conferences, webinars, forums |
| Offline Events | When appointed as representative | Conferences, meetups, presentations |

Sources: [code-of-conduct.md:47-53]()

## Reporting and Resolution Process

### Reporting Mechanism

The Code of Conduct defines a formal reporting process for violations:

1. Incidents are reported by contacting the project team via email
2. All complaints receive review and investigation
3. The project team determines an appropriate response
4. Confidentiality is maintained regarding the reporter

### Resolution Process Characteristics

* Incident reporting is directed to a designated contact email
* Investigation is thorough and contextual
* Response is scaled to the nature of the violation
* Reporter confidentiality is prioritized
* Additional enforcement policies may be published separately

Sources: [code-of-conduct.md:55-62]()

## Implementation Details

The Code of Conduct is implemented as a dedicated Markdown file at the repository root. It is adapted from the Contributor Covenant (version 1.4), a widely used template for open-source projects.

### Code of Conduct File Structure

```mermaid
graph TD
    COC["code-of-conduct.md"]
    
    COC --> S1["Our Pledge<br>(Lines 3-10)"]
    COC --> S2["Our Standards<br>(Lines 12-32)"]
    COC --> S3["Our Responsibilities<br>(Lines 34-45)"]
    COC --> S4["Scope<br>(Lines 47-53)"]
    COC --> S5["Enforcement<br>(Lines 55-66)"]
    COC --> S6["Attribution<br>(Lines 68-74)"]
    
    S1 -->|"Defines"| P["Core Values"]
    S2 -->|"Lists"| PB["Positive Behaviors"]
    S2 -->|"Lists"| NB["Negative Behaviors"]
    S3 -->|"Outlines"| MR["Maintainer Roles"]
    S4 -->|"Clarifies"| A["Applicability"]
    S5 -->|"Establishes"| EP["Enforcement Process"]
    S6 -->|"Credits"| CC["Contributor Covenant"]
```

The Code of Conduct file provides a complete framework for community behavior, enforcement processes, and maintainer responsibilities. The document serves as a reference point for all community interactions within the Awesome CAN Bus ecosystem.

Sources: [code-of-conduct.md:1-74]()

## Relationship to Contributing Guidelines

The Code of Conduct works in conjunction with the [Contributing Guidelines](#4) to create a structured framework for participation in the repository. While the Contributing Guidelines focus on the technical and procedural aspects of contribution, the Code of Conduct establishes the behavioral expectations that underpin all community interactions.

Sources: [code-of-conduct.md:1-74]()

---

# Page: Security Policy

# Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)

</details>



## Purpose and Scope

This document outlines the security policy for the Awesome CAN Bus repository. It specifically details the process for reporting security vulnerabilities discovered in the repository itself or in any of the resources listed within it. For information about contributing to the repository in general, see [Contributing Guidelines](#4), and for expected behavior when interacting with the project, see [Code of Conduct](#4.1).

Sources: [.github/SECURITY.md:1-1]()

## Reporting Security Vulnerabilities

The Awesome CAN Bus repository has a straightforward process for reporting security vulnerabilities. When you discover a potential security issue, you should:

1. Open an issue in the GitHub repository
2. Apply the label `type: security` to the issue
3. Provide sufficient details about the vulnerability

Sources: [.github/SECURITY.md:3-5]()

### Recommended Information to Include

When reporting a security vulnerability, it's recommended to include the following information to facilitate assessment and remediation:

| Information | Description |
|-------------|-------------|
| Description | Clear explanation of the vulnerability |
| Location | Specific resource, tool, or code where the vulnerability was found |
| Impact | Potential consequences if exploited |
| Reproduction steps | Steps to reproduce the vulnerability |
| Suggested fix | If available, recommendations for addressing the issue |

Sources: [.github/SECURITY.md:5-5]()

## Security Vulnerability Handling Process

The process for handling security vulnerabilities follows a standard workflow from reporting to resolution.

```mermaid
flowchart TD
    A["Vulnerability Discovery"] --> B["Open GitHub Issue"]
    B --> C["Apply 'type: security' Label"]
    C --> D["Maintainer Review"]
    D --> E{"Vulnerability Valid?"}
    E -->|Yes| F["Issue Prioritization"]
    E -->|No| G["Close Issue with Explanation"]
    F --> H["Create Resolution Plan"]
    H --> I["Implement Fix or Update"]
    I --> J["Close Issue"]
    
    style A stroke-width:2px
    style J stroke-width:2px
```

Sources: [.github/SECURITY.md:3-5]()

## Types of Security Concerns

The security policy addresses several categories of security concerns related to the Awesome CAN Bus repository.

```mermaid
graph TD
    subgraph "Security_Policy"
        SP["Security Policy"]
        SP --> RI["Repository Infrastructure Issues"]
        SP --> LR["Listed Resources Issues"]
        SP --> CS["CAN Bus Security Concerns"]
    end
    
    subgraph "Repository_Issues"
        RI --> RC["Repository Configuration"]
        RI --> CI["CI/CD Pipeline"]
        RI --> WF["GitHub Workflows"]
    end
    
    subgraph "Resource_Issues"
        LR --> TR["Tools with Security Flaws"]
        LR --> MR["Malicious Resources"]
        LR --> DR["Deprecated/Vulnerable Resources"]
    end
    
    subgraph "CAN_Bus_Security"
        CS --> PA["Protocol Attacks"]
        CS --> VA["Vehicle/Device Access"]
        CS --> DA["Data Manipulation"]
    end
```

Sources: [.github/SECURITY.md:1-7]()

### Repository Infrastructure Issues

Security concerns may relate to the repository's infrastructure, including:

- GitHub repository configuration
- CI/CD pipeline vulnerabilities 
- Workflow security issues
- Access control problems

### Listed Resources Issues

As a curated list of CAN bus resources, security concerns may involve:

- Security vulnerabilities in listed tools or libraries
- Outdated resources with known security flaws
- Malicious resources that could harm users' systems
- Tools that could enable unauthorized vehicle access

### CAN Bus Security Context

While not directly addressed by the repository's security policy, it's worth noting that CAN bus technology inherently presents security challenges in automotive and industrial contexts:

- CAN protocols often lack built-in authentication mechanisms
- Many CAN implementations prioritize reliability over security
- Vulnerabilities in CAN systems can potentially affect vehicle safety
- Tools listed in the repository may be used for both security research and potentially malicious purposes

## Integration with Repository Governance

The security policy is an integral part of the repository's governance structure, working alongside other policy documents.

```mermaid
graph TD
    subgraph "Repository_Governance"
        RM["README.md"] --> CG["Contributing Guidelines"]
        RM --> COC["Code of Conduct"]
        RM --> SP["Security Policy"]
        CG --> GHWF["GitHub Workflows"]
        SP --> SI["Security Issues"]
        SI --> IL["Issue with 'type: security' Label"]
    end
    
    subgraph "Issue_Flow"
        IL --> MR["Maintainer Review"]
        MR --> RA["Risk Assessment"]
        RA --> RE["Repository Edit/Update"]
    end
```

Sources: [.github/SECURITY.md:1-7]()

## Best Practices for Security-Related Contributions

When contributing security-related resources to the Awesome CAN Bus repository, consider the following best practices:

1. Clearly indicate the security implications of tools or resources
2. Provide context for security-focused tools (e.g., designed for penetration testing, vulnerability assessment)
3. Note any required permissions or legal considerations for using security tools
4. Indicate when resources follow responsible disclosure principles

## Conclusion

The security policy for the Awesome CAN Bus repository provides a clear mechanism for reporting security vulnerabilities through GitHub issues with the `type: security` label. While the policy is straightforward, it plays an important role in maintaining the integrity and trustworthiness of this curated resource collection for CAN bus technology.

Sources: [.github/SECURITY.md:1-7]()

---

# Page: Repository Maintenance

# Repository Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitattributes](.gitattributes)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the tools, configurations, and processes used to maintain the Awesome CAN Bus repository. It covers repository configuration files, continuous integration processes, and file organization strategies that ensure consistent quality and reliable operation of the repository.

For information about the archiving system that creates local copies of referenced GitHub repositories, see [Repository Archiving System](#5.1).

## Repository Configuration Files

The Awesome CAN Bus repository employs several configuration files to standardize development workflows and ensure consistency across contributions.

### Git Configuration

```mermaid
graph TD
    subgraph "Git Configuration Files"
        A["gitattributes"] --> B["Text Normalization<br>* text=auto eol=lf"]
        A --> C["Binary Handling<br>*.png binary<br>*.pdf binary"]
        A --> D["Merge Strategy<br>README.md merge=union"]
        A --> E["Language Detection<br>archive.sh -linguist-detectable"]
        
        F["gitignore"] --> G["Ignored Paths<br>archive/*"]
    end
```

Sources: [.gitattributes:1-7](), [.gitignore:1-2]()

The repository uses Git configuration files to control file handling:

1. **`.gitattributes`**: Defines how Git should handle different file types:
   - Uses automatic text file detection with LF line endings
   - Marks PNG and PDF files as binary to prevent text conversion
   - Sets a union merge strategy for README.md to reduce merge conflicts
   - Excludes archive.sh from language statistics

2. **`.gitignore`**: Specifies files and directories to be ignored by Git:
   - Excludes the `archive/` directory where cloned repositories are stored

### Editor Configuration

The `.editorconfig` file ensures consistent coding style regardless of the editor used by contributors:

```
# Editor Configuration
indent_style = space
end_of_line = lf
charset = utf-8
trim_trailing_whitespace = true
insert_final_newline = true
```

Sources: [.editorconfig:1-10]()

This configuration ensures:
- Consistent use of spaces for indentation
- LF line endings across all text files
- UTF-8 character encoding
- No trailing whitespace
- Files end with a newline

## Continuous Integration

The repository uses GitHub Actions for continuous integration to maintain quality standards automatically.

```mermaid
flowchart TD
    A["GitHub Actions Trigger"] -->|"Push to main or<br>Pull Request"| B["CI Workflow"]
    B --> C["Run awesome-lint"]
    C -->|"Pass"| D["Build Succeeds"]
    C -->|"Fail"| E["Build Fails"]
    E --> F["Fix Issues"]
    F --> B
```

Sources: [.github/workflows/main.yml:1-15]()

The CI workflow:
1. Triggers on every push to the main branch or pull request
2. Runs `awesome-lint` to validate the README.md file
3. Ensures the list adheres to the [Awesome List](https://github.com/sindresorhus/awesome) community standards

### CI Workflow Configuration

```yaml
name: CI
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
jobs:
  Awesome_Lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
        with:
          fetch-depth: 0
      - run: npx awesome-lint
```

Sources: [.github/workflows/main.yml:1-15]()

The workflow configuration:
- Uses `actions/checkout@v2` to clone the repository
- Sets `fetch-depth: 0` to fetch the complete git history (required by awesome-lint)
- Runs `npx awesome-lint` to check the README.md against community standards

## Repository Organization

The repository's organization follows a specific pattern to maintain clarity and prevent conflicts.

```mermaid
graph TD
    subgraph "Repository Structure"
        A["README.md"] -->|"Core content<br>Union merge strategy"| B["Curated List"]
        C["Configuration Files"] -->|"Control behavior"| D["Git & Editor Config"]
        E["GitHub Workflows"] -->|"Automate checks"| F["Quality Control"]
        G["Documentation"] -->|"Guide contributors"| H["Guidelines & Policies"]
        I["Utility Scripts"] -->|"Support maintenance"| J["archive.sh"]
    end
```

Sources: [.gitattributes:4]()

Key organizational aspects:

1. **README.md** - The primary content file uses a union merge strategy to reduce conflicts when multiple PRs update the list
2. **Configuration files** - Located in the repository root for easy discovery
3. **GitHub workflows** - Stored in `.github/workflows/` directory per GitHub standards
4. **Archive directory** - Excluded from Git through `.gitignore` to prevent unintended commits

## Merge Strategies

Special attention is given to how changes to the README.md file are merged:

```mermaid
flowchart TD
    A["README.md<br>merge=union"] -->|"Multiple PRs"| B["Git Merge Process"]
    B -->|"Without union"| C["Standard Merge<br>Line-by-line comparison"]
    B -->|"With union"| D["Union Merge<br>Combines changes intelligently"]
    C -->|"Often"| E["Merge Conflicts"]
    D -->|"Reduced"| E
```

Sources: [.gitattributes:4]()

The `merge=union` attribute in `.gitattributes` for README.md:
- Instructs Git to use a more intelligent merging strategy for README.md
- Reduces conflicts when multiple pull requests modify different sections of the file
- Particularly important for a collaborative, community-maintained resource list

## Maintenance Workflow Integration

The entire maintenance system works together to support the repository's main purpose as a curated resource list.

```mermaid
flowchart TD
    subgraph "Contribution Process"
        A["New Resource<br>PR Created"] --> B["CI Checks"]
        B -->|"Passes"| C["Maintainer Review"]
        B -->|"Fails"| D["Fix Formatting"]
        D --> B
        C -->|"Approved"| E["Merge to Main"]
    end
    
    subgraph "Maintenance Systems"
        E --> F["Git Attributes Applied"]
        F --> G["README.md<br>Union Merge"]
        E -.->|"Triggers"| H["Archive Update Process"]
    end
```

Sources: [.gitattributes:1-7](), [.github/workflows/main.yml:1-15](), [.gitignore:1-2]()

This integrated workflow:
1. Ensures all contributions meet quality standards through CI checks
2. Applies appropriate Git handling for different file types
3. Uses special merge strategies for README.md to handle concurrent updates
4. Connects with the archiving system to maintain local copies of referenced repositories

## Summary

The maintenance of the Awesome CAN Bus repository relies on a combination of:

| Component | Purpose | File |
|-----------|---------|------|
| Git Attributes | Control file handling and merging strategies | `.gitattributes` |
| Git Ignore | Exclude generated content from version control | `.gitignore` |
| Editor Config | Ensure consistent coding style | `.editorconfig` |
| CI Workflow | Automate quality checks | `.github/workflows/main.yml` |

These systems work together to maintain a high-quality, community-driven resource list while minimizing maintenance overhead and conflicts.

---

# Page: Repository Archiving System

# Repository Archiving System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.url](README.url)
- [archive.sh](archive.sh)

</details>



## Purpose and Scope

This document describes the Repository Archiving System for the Awesome CAN Bus project. The system is designed to automatically create and maintain local copies of all GitHub repositories referenced in the README.md file. This serves as a preservation mechanism to ensure continued access to these valuable resources, even if the original repositories become unavailable or are removed from GitHub.

The system consists of a bash script (`archive.sh`) that extracts GitHub URLs from the README.md file, creates a list of these URLs, and then clones or updates local copies of the repositories.

For information about the general repository maintenance and CI checks, see [Repository Maintenance](#5).

Sources: [archive.sh:4-13]()

## System Overview

The Repository Archiving System performs three main functions:

1. Extracting GitHub URLs from the README.md file
2. Maintaining a list of these URLs in README.url
3. Creating and updating local copies of the repositories in an "archive" directory

The system is designed to be efficient, only updating the URL list when necessary and only fetching the latest commits by default to save disk space.

### Archiving System Architecture

```mermaid
flowchart TD
    subgraph "Input Sources"
        README["README.md"]
    end

    subgraph "Processing Components"
        EXTRACT["URL Extraction Process"]
        README_URL["README.url"]
        SCRIPT["archive.sh"]
    end

    subgraph "Archive Storage"
        ARCHIVE["archive/user+repo"]
    end

    README -->|"Input for"| EXTRACT
    EXTRACT -->|"Writes to"| README_URL
    README_URL -->|"Input for"| SCRIPT
    SCRIPT -->|"Creates/Updates"| ARCHIVE
    
    class README "input"
    class README_URL "intermediate"
    class SCRIPT "processor"
    class ARCHIVE "output"
```

Sources: [archive.sh:16-20](), [archive.sh:90-110]()

## Key Components

### README.url File

The README.url file serves as an intermediate data store containing a list of all GitHub repository URLs extracted from the README.md file. Each line in the file represents a single GitHub repository URL.

The file is automatically generated and updated by the `archive.sh` script when necessary, based on the modification dates of README.md and README.url.

Example content:
```
https://github.com/jgamblin/CarHackingTools
https://github.com/CaringCaribou/caringcaribou
https://github.com/brent-stone/CAN_Reverse_Engineering
...
```

Sources: [README.url:1-222]()

### archive.sh Script

The `archive.sh` script is the core component of the archiving system. It performs the following functions:

1. Checks if README.md exists
2. Checks if README.url exists and if it needs to be updated
3. Extracts GitHub URLs from README.md if necessary
4. Creates an archive directory
5. Clones or updates each repository listed in README.url

The script uses several Unix utilities to parse the README.md file and extract GitHub URLs, including pandoc, hjson, yq, grep, sed, and cut.

Sources: [archive.sh:1-113]()

## Archiving Process Workflow

### URL Extraction and Repository Management Process

```mermaid
flowchart TD
    START(["Start"])
    CHECK_README{"README.md exists?"}
    CREATE_README_URL["Create README.url"]
    CHECK_README_URL{"README.url exists?"}
    CHECK_DATES{"README.md newer than README.url?"}
    UPDATE_README_URL["Update README.url"]
    SKIP["Skip updating README.url"]
    CREATE_DIR["Create archive directory"]
    PROCESS_URLS["Process URLs from README.url"]
    URL_LOOP["For each URL in README.url"]
    EXTRACT_INFO["Extract username and repo name"]
    CHECK_REPO{"Repository already cloned?"}
    UPDATE_REPO["Update repository with git pull"]
    CLONE_REPO["Clone repository with git clone"]
    NEXT_URL{"More URLs?"}
    END(["Finish"])

    START --> CHECK_README
    CHECK_README -->|"Yes"| CHECK_README_URL
    CHECK_README -->|"No"| END

    CHECK_README_URL -->|"Yes"| CHECK_DATES
    CHECK_README_URL -->|"No"| CREATE_README_URL

    CHECK_DATES -->|"Yes"| UPDATE_README_URL
    CHECK_DATES -->|"No"| SKIP

    CREATE_README_URL --> CREATE_DIR
    UPDATE_README_URL --> CREATE_DIR
    SKIP --> CREATE_DIR

    CREATE_DIR --> PROCESS_URLS
    PROCESS_URLS --> URL_LOOP
    URL_LOOP --> EXTRACT_INFO
    EXTRACT_INFO --> CHECK_REPO

    CHECK_REPO -->|"Yes"| UPDATE_REPO
    CHECK_REPO -->|"No"| CLONE_REPO

    UPDATE_REPO --> NEXT_URL
    CLONE_REPO --> NEXT_URL

    NEXT_URL -->|"Yes"| URL_LOOP
    NEXT_URL -->|"No"| END
```

Sources: [archive.sh:49-110]()

## Technical Implementation Details

### URL Extraction Pipeline

The system uses a pipeline of command-line tools to extract GitHub URLs from the README.md file:

```mermaid
flowchart LR
    README["README.md"] -->|"Input"| PANDOC["pandoc\n-f markdown -t json"]
    PANDOC -->|"JSON output"| HJSON["hjson -j"]
    HJSON -->|"Parsed JSON"| YQ["yq eval\n-p json -o yaml"]
    YQ -->|"YAML output"| GREP1["grep -iv idoka"]
    GREP1 -->|"Filtered output"| GREP2["grep 'github.com'"]
    GREP2 -->|"GitHub URLs"| SED["sed 's/^[ \t]*//'"]
    SED -->|"Trimmed lines"| CUT["cut -d' ' -f3"]
    CUT -->|"Clean URLs"| README_URL["README.url"]
```

This pipeline converts the Markdown to a structured format, then extracts and filters the GitHub URLs before writing them to README.url.

Sources: [archive.sh:68-74](), [archive.sh:80-86]()

### Repository Storage Structure

The archives are stored in a structured format in the archive directory:

```mermaid
graph TD
    ARCHIVE["archive/"] --> USER1REPO1["username1+repo1/"]
    ARCHIVE --> USER1REPO2["username1+repo2/"]
    ARCHIVE --> USER2REPO1["username2+repo1/"]
    
    USER1REPO1 --> FILES1[".git and repository files"]
    USER1REPO2 --> FILES2[".git and repository files"]
    USER2REPO1 --> FILES3[".git and repository files"]
```

The system uses a naming convention of `username+repository` to organize the cloned repositories, using the `+` character as a delimiter between the username and repository name.

Sources: [archive.sh:38](), [archive.sh:97-109]()

## Configuration Options

The archiving script includes several configurable parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `DIR` | `archive` | The directory where repositories are cloned |
| `DELIMITER` | `+` | The character used to separate username and repository name in directory names |
| `GIT_OPTS` | `--depth=1` | Git options for cloning repositories (default saves space by only cloning latest commit) |
| `FILE_MD` | `README.md` | The input Markdown file containing repository links |
| `FILE_URL` | `README.url` | The output file containing extracted GitHub URLs |

To clone full repository histories instead of just the latest commits, you can modify the `GIT_OPTS` variable in the script:

```bash
# Default (shallow clone)
GIT_OPTS="--depth=1"

# For full history
GIT_OPTS=""
```

Sources: [archive.sh:37-45]()

## Using the Archiving System

### Prerequisites

The archiving system requires the following tools to be installed:

- bash (version 4.4.20 or later)
- git (version 2.24.0 or later)
- pandoc (version 3.1.8 or later)
- hjson (version v4.3.0 or later)
- yq (version v4.35.2 or later)
- grep (version 3.1 or later)
- sed (version 4.4 or later)
- cut (version 8.28 or later)

Sources: [archive.sh:22-31]()

### Running the Script

To use the archiving system, simply run the `archive.sh` script from the repository root:

```bash
./archive.sh
```

The script will automatically:
1. Check if README.md exists
2. Create or update README.url if necessary
3. Create the archive directory if it doesn't exist
4. Clone or update repositories based on the URLs in README.url

Sources: [archive.sh:10]()

## Future Enhancements

The script includes some planned enhancements that are documented as TODOs:

1. Add the archive folder to .gitignore to prevent accidental inclusion of archived repositories in the main repository
2. Use chapter names from README.md as part of the folder names to better organize the archived repositories

These enhancements would require additional markdown parsing logic to extract chapter information from the README.md file.

Sources: [archive.sh:16-20]()