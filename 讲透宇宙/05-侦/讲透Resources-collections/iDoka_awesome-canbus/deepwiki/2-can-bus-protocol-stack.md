<!-- source: DeepWiki mcp.deepwiki.com · repo iDoka/awesome-canbus · page 2 CAN Bus Protocol Stack · fetched 2026-11-16 -->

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

