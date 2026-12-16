<!-- source: DeepWiki mcp.deepwiki.com · repo iDoka/awesome-canbus · page 1 Overview of Awesome CAN Bus · fetched 2026-11-16 -->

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

