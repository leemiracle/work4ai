# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fw/.gitignore](fw/.gitignore)
- [fw/makefile](fw/makefile)

</details>



This document provides a technical introduction to Sniffle, a Bluetooth Low Energy (BLE) sniffer implemented on TI CC1352/CC26x2 hardware. It covers the system's purpose, high-level architecture, and core capabilities. For detailed information about specific subsystems, refer to the corresponding subsystem documentation pages.

## Purpose and Scope

Sniffle is a comprehensive BLE sniffer designed to capture and analyze Bluetooth 5 and 4.x (LE) traffic. It consists of custom firmware for TI CC1352/CC26x2 radio hardware and a set of Python tools for analyzing captured data. This document covers the high-level system architecture, supported hardware platforms, and core capabilities. For detailed information about the firmware architecture, see [Firmware Architecture](#2), and for the Python client implementation, see [Python Client Architecture](#3).

Sources: [README.md:1-21]()

## System Architecture

```mermaid
graph TD
    subgraph "Host Computer"
        PythonCLI["Python CLI Tools"]
        Wireshark["Wireshark Plugin"]
        PCAP["PCAP File Storage"]
    end
    
    subgraph "Hardware Device"
        Firmware["Sniffle Firmware"]
        RadioHW["TI CC1352/CC26x2 Radio"]
    end
    
    subgraph "BLE Environment"
        BLEDevices["BLE Devices"]
    end
    
    PythonCLI <-->|"Serial/UART"| Firmware
    Wireshark <-->|"Extcap Interface"| PythonCLI
    PythonCLI -->|"Export"| PCAP
    Firmware <-->|"Control"| RadioHW
    RadioHW <-->|"RF Signals"| BLEDevices
```

Sniffle operates as a two-part system:

1. **Hardware Device**: Runs custom firmware on TI CC1352/CC26x2 hardware, which directly interacts with BLE radio signals.

2. **Host Computer**: Executes Python tools that communicate with the hardware device via a serial (UART) connection, providing user interface, packet processing, and integration with tools like Wireshark.

The system captures BLE traffic between devices in the environment, processes this data, and presents it to the user through command-line interfaces or Wireshark visualization.

Sources: [README.md:3-21]()

## Core Components

### Firmware Components

```mermaid
graph TD
    subgraph "Sniffle Firmware Core Components"
        RadioTask["RadioTask"]
        RadioWrapper["RadioWrapper"]
        CommandTask["CommandTask"]
        PacketTask["PacketTask"]
        TXQueue["TXQueue"]
        AuxAdvScheduler["AuxAdvScheduler"]
        Messenger["messenger"]
    end
    
    CommandTask -->|"Commands"| RadioTask
    RadioTask -->|"Uses"| RadioWrapper
    RadioTask -->|"Schedules events"| AuxAdvScheduler
    RadioWrapper -->|"Radio frames"| PacketTask
    RadioTask -->|"Transmit"| TXQueue
    PacketTask -->|"Packet data"| Messenger
    CommandTask -->|"Uses"| Messenger
```

The firmware architecture is centered around several key components:

- **RadioTask**: Central component responsible for BLE radio operations including sniffing, connection following, and advertising
- **RadioWrapper**: Abstraction layer for the hardware radio
- **CommandTask**: Processes commands received from the host computer
- **PacketTask**: Filters and processes received BLE packets before transmitting to host
- **Supporting components**: Handle auxiliary functions like transmission queuing, scheduling, and messaging

Sources: [fw/makefile:149-169](), [README.md:5-17]()

### Python Client Components

```mermaid
graph TD
    subgraph "Python Client Core Components"
        SniffleHW["SniffleHW\nHardware Interface"]
        PacketDecoder["Packet Decoder"]
        PcapWriter["PCAP Writer"]
        CLITools["Command Line Tools\n(sniff_receiver.py, scanner.py)"]
        WiresharkPlugin["Wireshark Extcap Plugin"]
    end
    
    CLITools -->|"Uses"| SniffleHW
    WiresharkPlugin -->|"Uses"| SniffleHW
    SniffleHW -->|"Decodes packets"| PacketDecoder
    PacketDecoder -->|"Writes to"| PcapWriter
```

The Python client software includes several components that work together to provide the user interface and data processing capabilities:

- **SniffleHW**: Core interface to the hardware device
- **Command-line tools**: Various utilities for sniffing, scanning, and analysis
- **Packet processing**: Decodes raw BLE packets into human-readable format
- **Wireshark integration**: Allows real-time packet capture and analysis within Wireshark

Sources: [README.md:18-20](), [README.md:210-218](), [README.md:457-497]()

## Packet Processing Flow

```mermaid
flowchart LR
    BLESignal["BLE RF Signal"] --> RadioHW["Radio Hardware"]
    RadioHW --> RadioWrapper["RadioWrapper"]
    RadioWrapper --> RadioTask["RadioTask"]
    RadioTask -->|"Filter & Process"| PacketTask["PacketTask"]
    PacketTask -->|"UART"| Messenger["messenger"]
    Messenger --> SniffleHW["SniffleHW Python"]
    SniffleHW --> PacketDecoder["Packet Decoder"]
    PacketDecoder --> PcapWriter["PCAP Writer"]
    PacketDecoder --> UserInterface["CLI Display"]
```

This diagram illustrates how BLE packets flow through the Sniffle system:

1. Radio hardware captures RF signals from the BLE environment
2. Firmware components process, filter, and forward the packets
3. Host software receives, decodes, and presents the packets to the user
4. Optionally, packets are written to PCAP files for further analysis

Sources: [README.md:5-17](), [README.md:210-213]()

## Supported Hardware Platforms

Sniffle supports a variety of hardware platforms based on the TI CC1352/CC26x2 chipsets:

| Platform | Description | Build Variant |
|----------|-------------|--------------|
| CC26x2R Launchpad | TI CC2642R/CC2652R development board | CC2642R1F/CC2652R1F |
| CC1352R Launchpad | TI CC1352R development board | CC1352R1F3 |
| CC2652RB Launchpad | TI CC2652RB development board | CC2652RB1F |
| CC1352P Launchpad | TI CC1352P development board | CC1352P1F3 |
| CC2652R7 Launchpad | TI CC2652R7 development board | CC2652R74 |
| CC1352P7 Launchpad | TI CC1352P7 development board | CC1352P74 |
| CC2651P3 Launchpad | TI CC2651P3 development board | CC2651P31 |
| CC1354P10 Launchpad | TI CC1354P10 development board | CC1354P106 |
| SONOFF CC2652P USB Dongle | Compact USB dongle form factor | CC2652P1F |
| EC Catsniffer V3 | Electronic Cats sniffer hardware | CC1352P74_1M |

Sources: [README.md:24-34](), [fw/makefile:11-18]()

## Key Features and Capabilities

Sniffle offers a comprehensive set of BLE sniffing capabilities:

| Feature | Description |
|---------|-------------|
| Bluetooth 5 Support | Full support for BT5 features including extended advertising, channel selection algorithms |
| PHY Modes | Support for all BT5 PHY modes (1M, 2M, and coded modes) |
| Connection Following | Ability to follow BLE connections to capture data traffic |
| Parameter Updates | Support for capturing channel map, connection parameter, and PHY change operations |
| Filtering | MAC address and RSSI based filtering to focus on devices of interest |
| Extended Advertising | Support for BT5 extended advertising (non-periodic) |
| Multi-Channel Capture | Capability to capture advertisements on all three primary channels for reliable connection detection |
| Wireshark Integration | Built-in plugin for real-time visualization and analysis in Wireshark |
| PCAP Export | Saving captured data in PCAP format for detailed analysis |
| Transmit Capability | Ability to perform active scanning, connection initiation, and advertising |

Sources: [README.md:5-21](), [README.md:503-524]()

## Command Line Tools

Sniffle provides several command-line tools for different use cases:

| Tool | Purpose |
|------|---------|
| sniff_receiver.py | Main tool for capturing BLE advertisements and connections |
| scanner.py | Active scanning tool that issues scan requests and reports devices |
| initiator.py | Tool for initiating connections to BLE peripherals |
| advertiser.py | Tool for advertising as a BLE peripheral device |

The most commonly used tool is `sniff_receiver.py`, which provides a range of options for filtering, connection following, and data capture. The `-m` option allows filtering by MAC address, `-r` filters by RSSI value, and `-e` enables extended advertising capture.

Sources: [README.md:209-244](), [README.md:343-362](), [README.md:503-524]()

## Wireshark Integration

Sniffle integrates with Wireshark through an extcap plugin, allowing for real-time visualization and analysis of BLE traffic. The plugin makes it possible to launch Sniffle directly from the Wireshark GUI by selecting the 'Sniffle' capture interface.

Installation instructions for the Wireshark plugin differ slightly between operating systems:
- On Linux and macOS, the plugin can be symlinked into the Wireshark personal extcap directory
- On Windows, the plugin files need to be copied into the appropriate directory

For more detailed information about Wireshark integration, see [Wireshark Integration Guide](#4.4).

Sources: [README.md:457-497]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [fw/makefile](fw/makefile)
- [python_cli/sniffle_extcap.py](python_cli/sniffle_extcap.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Sniffle Bluetooth Low Energy sniffer's architecture, describing how its key components interact across the hardware and software boundaries. It covers the core firmware components running on TI CC1352/CC26x2 radio hardware, the Python-based host software, and how they communicate to capture and analyze BLE traffic. For information about specific hardware platforms supported by Sniffle, see [Supported Platforms](#1.2).

## High-Level System Architecture

Sniffle consists of three main parts: firmware that runs on TI CC1352/CC26x2 hardware, Python-based host software running on a computer, and integration with Wireshark for packet analysis.

```mermaid
graph TD
    subgraph "Host Computer"
        PyTools["Python CLI Tools"]
        WireShark["Wireshark Plugin"]
        PCAP["PCAP File Storage"]
    end
    
    subgraph "Hardware"
        Firmware["Sniffle Firmware"]
        RadioHW["CC1352/CC26x2 Radio"]
    end
    
    subgraph "BLE Environment"
        BLEDevices["BLE Devices"]
    end
    
    PyTools <-->|"Serial/UART"| Firmware
    WireShark <-->|"Extcap Interface"| PyTools
    PyTools -->|"Export"| PCAP
    Firmware <-->|"Control"| RadioHW
    RadioHW <-->|"RF Signals"| BLEDevices
```

The system follows a layered architecture where:
1. The firmware directly controls the radio hardware to sniff BLE packets
2. The host software communicates with the firmware via a serial interface
3. The host software processes and presents the captured data to the user

Sources: [README.md:1-21](), [python_cli/sniffle_extcap.py:22-60]()

## Firmware Architecture

The firmware running on the TI CC1352/CC26x2 hardware is organized around several key tasks that handle different aspects of the BLE sniffing process.

### Core Components

```mermaid
graph TD
    subgraph "Firmware Components"
        RadioTask["RadioTask"]
        RadioWrapper["RadioWrapper"]
        CommandTask["CommandTask"]
        PacketTask["PacketTask"]
        Messenger["messenger"]
        TXQueue["TXQueue"]
        AuxAdvScheduler["AuxAdvScheduler"]
        DelayHopTrigger["DelayHopTrigger"]
    end
    
    CommandTask -->|"Commands"| RadioTask
    RadioTask -->|"Uses"| RadioWrapper
    RadioTask -->|"Schedules"| AuxAdvScheduler
    RadioWrapper -->|"Frames"| PacketTask
    RadioTask -->|"Transmit"| TXQueue
    PacketTask -->|"Packets"| Messenger
    CommandTask -->|"Uses"| Messenger
    RadioTask -->|"Triggers"| DelayHopTrigger
```

The firmware architecture consists of several key components:

1. **RadioTask**: The central component that manages BLE radio operations including sniffing, connection following, and advertising. It maintains the radio state and handles transitions between different operational modes.

2. **RadioWrapper**: Provides an abstraction layer for the radio hardware, exposing functions to receive frames, transmit data, and control the radio.

3. **CommandTask**: Receives and processes commands from the host computer, translating them into operations for the RadioTask.

4. **PacketTask**: Processes and filters received packets before transmitting them to the host via the Messenger component.

5. **Supporting components**:
   - **TXQueue**: Manages outgoing packet transmission
   - **AuxAdvScheduler**: Schedules processing of BT5 extended advertising
   - **DelayHopTrigger**: Handles timing for channel hopping
   - **Messenger**: Manages communication with the host

Sources: [fw/RadioTask.c:7-108](), [fw/RadioTask.h:7-109]()

### Operational States

The firmware operates in different states depending on the current operation mode:

```mermaid
stateDiagram-v2
    [*] --> STATIC
    STATIC --> ADVERT_SEEK: Start advertisement hopping
    ADVERT_SEEK --> ADVERT_HOP: Find advertisement pattern
    ADVERT_HOP --> DATA: Connection detected
    
    STATIC --> SCANNING: Active scanning
    STATIC --> ADVERTISING: Start advertising
    STATIC --> INITIATING: Initiate connection
    
    INITIATING --> CENTRAL: Connection established
    ADVERTISING --> PERIPHERAL: Connection accepted
    
    DATA --> STATIC: Connection lost
    CENTRAL --> STATIC: Connection lost
    PERIPHERAL --> STATIC: Connection lost
    
    STATIC --> PAUSED: Pause requested
    PAUSED --> STATIC: Resume
```

The RadioTask component defines these operational states in [fw/RadioTask.c:47-60](), which determine the firmware's behavior:

- **STATIC**: Listening on a single channel
- **ADVERT_SEEK**: Looking for advertisements to establish hopping pattern
- **ADVERT_HOP**: Hopping between advertising channels
- **DATA**: Following a connection as an observer
- **PAUSED**: Temporarily suspended operation
- **INITIATING**: Initiating a connection to a peripheral
- **CENTRAL**: Active in a connection as the central
- **PERIPHERAL**: Active in a connection as the peripheral
- **ADVERTISING**: Broadcasting as an advertiser
- **SCANNING**: Actively scanning for advertisements

Sources: [fw/RadioTask.c:340-589]()

## Host Software Architecture

The host software provides the user interface, hardware communication, and packet processing capabilities.

```mermaid
graph TD
    subgraph "Python Host Software"
        CLI["Command Line Tools"]
        SniffleHW["SniffleHW Class"]
        PacketDecoder["Packet Decoder"]
        PcapWriter["PCAP Writer"]
        WiresharkPlugin["Extcap Plugin"]
    end
    
    CLI -->|"Uses"| SniffleHW
    WiresharkPlugin -->|"Uses"| SniffleHW
    SniffleHW -->|"Raw Packets"| PacketDecoder
    PacketDecoder -->|"Decoded Data"| CLI
    PacketDecoder -->|"Decoded Data"| PcapWriter
    CLI -->|"Commands"| SniffleHW
    WiresharkPlugin -->|"Extcap Interface"| Wireshark["Wireshark"]
```

### Key Components

1. **Command Line Tools**: Scripts like `sniff_receiver.py`, `scanner.py`, and `initiator.py` that provide user interfaces for different functions.

2. **SniffleHW Class**: Core interface to the hardware that:
   - Manages the serial connection
   - Sends commands to the firmware
   - Receives and processes raw packet data
   - Implements hardware control functions

3. **Packet Decoder**: Converts raw BLE packets into structured data:
   - Parses BLE protocol layers
   - Extracts address information, payloads, etc.
   - Classifies packet types

4. **PCAP Writer**: Exports captured packets to PCAP format for use with Wireshark or other analysis tools.

5. **Wireshark Plugin**: Integrates Sniffle with Wireshark through the extcap interface, allowing real-time packet capture and analysis.

Sources: [python_cli/sniffle_extcap.py:61-559](), [README.md:456-497]()

## Communication Protocol

The firmware and host software communicate through a serial interface, exchanging commands and packet data.

```mermaid
sequenceDiagram
    participant User
    participant CLI as Python CLI
    participant HW as SniffleHW
    participant Command as CommandTask
    participant Radio as RadioTask
    
    User->>CLI: Execute command
    CLI->>HW: Send configuration
    HW->>Command: Transmit command bytes
    Command->>Radio: Configure operation
    Radio-->>Command: State updates
    Command-->>HW: Send responses/packets
    HW-->>CLI: Process and deliver
    CLI-->>User: Display results
```

The communication protocol includes:

1. **Command Format**: Structured messages sent from host to firmware
2. **Packet Format**: BLE packet data and metadata sent from firmware to host
3. **State Messages**: Updates about the sniffer's operational state

When sniffing packets, the data flow is:
1. Radio hardware captures RF signals
2. RadioTask processes and filters the packets
3. PacketTask prepares packets for transmission
4. Messenger sends the packets to the host
5. SniffleHW class receives and decodes the packets
6. Packet Decoder extracts meaningful information
7. Data is displayed to the user or written to PCAP files

Sources: [fw/RadioTask.c:200-220](), [python_cli/sniffle_extcap.py:392-407]()

## BLE Packet Processing Flow

The flow of BLE packets through the system demonstrates how all components work together:

```mermaid
flowchart LR
    BLE["BLE RF Signal"] --> RadioHW["Radio Hardware"]
    RadioHW --> RadioWrapper["RadioWrapper"]
    RadioWrapper --> RadioTask["RadioTask"]
    RadioTask -->|"Filter & Process"| PacketTask["PacketTask"]
    PacketTask -->|"UART"| Messenger["Messenger"]
    Messenger --> SniffleHW["SniffleHW"]
    SniffleHW --> PacketDecoder["Packet Decoder"]
    PacketDecoder --> Output["CLI/PCAP/Wireshark"]
```

### Packet Capture Processing

1. **Radio Hardware Reception**:
   - The CC1352/CC26x2 radio captures RF signals
   - Basic hardware filtering occurs based on channel, access address, etc.

2. **RadioWrapper Processing**:
   - Provides a common interface to the radio hardware
   - Handles PHY mode selection (1M, 2M, Coded)
   - Manages timing for packet reception

3. **RadioTask Analysis**:
   - Determines if packets are advertisements or data packets
   - For advertisements: tracks hopping patterns, identifies connection requests
   - For data packets: tracks connection parameters, follows channel hopping
   - Reacts to PDUs via the `reactToPDU` function [fw/RadioTask.c:641-890]()

4. **PacketTask Processing**:
   - Filters packets based on configured criteria
   - Formats packet data for transmission to host

5. **Host-Side Processing**:
   - SniffleHW receives raw packets and basic metadata
   - PacketDecoder parses BLE protocol specifics
   - Data is presented to the user or exported to PCAP

Sources: [fw/RadioTask.c:641-890](), [python_cli/sniffle_extcap.py:408-425]()

## Special Features and Operational Modes

Sniffle supports several specialized operational modes that distinguish it from other BLE sniffers.

### Advertisement Hopping

One of Sniffle's key features is its ability to hop between advertising channels (37, 38, and 39) to reliably capture connections. This is implemented in the firmware's ADVERT_SEEK and ADVERT_HOP states.

```mermaid
sequenceDiagram
    participant Radio as RadioTask
    participant ADV37 as "Channel 37"
    participant ADV38 as "Channel 38"
    participant ADV39 as "Channel 39"
    
    Radio->>ADV37: Listen for advertisement
    Note over Radio,ADV37: Capture advertisement
    Radio->>Radio: Calculate hop timing
    Radio->>ADV38: Hop to next channel
    Note over Radio,ADV38: Capture advertisement
    Radio->>ADV39: Hop to next channel
    Note over Radio,ADV39: Capture advertisement
    Radio->>ADV37: Return to channel 37
    Note over Radio: Detect connection request
    Radio->>Radio: Switch to DATA state
```

The hopping mechanism allows Sniffle to:
1. Measure advertisement intervals
2. Time the hops between advertising channels
3. Detect connection requests on any advertising channel
4. Transition to connection following when a connection is established

Sources: [fw/RadioTask.c:676-790]()

### Connection Following

When a connection is detected, Sniffle transitions to following the connection across data channels:

```mermaid
flowchart TD
    CR["Connection Request Detected"] --> AA["Extract Connection Parameters<br>(Access Address, CRC Init, Hop Interval)"]
    AA --> CSA["Determine Channel Selection Algorithm<br>(CSA#1 or CSA#2)"]
    CSA --> CM["Compute Channel Map"]
    CM --> CF["Follow Connection"]
    
    subgraph "Connection Following"
        CF --> |"Channel Hop"| NE["Next Connection Event"]
        NE --> MP["Measure Connection Parameters"]
        MP --> AD["Adjust for Clock Drift"]
        AD --> NE
    end
```

The firmware performs several complex operations during connection following:
1. Radio parameters are configured from the connection request
2. Channel hopping is synchronized using the target's timing
3. Clock drift is compensated for to maintain synchronization
4. Connection parameter changes are detected and adapted to

For encrypted connections, Sniffle even attempts to infer parameter changes by observing timing patterns.

Sources: [fw/RadioTask.c:231-340](), [README.md:319-337]()

### Active Transmission Modes

Beyond passive sniffing, Sniffle can act as an active BLE device:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> STATIC
    
    STATIC --> ADVERTISING: advertise()
    ADVERTISING --> PERIPHERAL: Connection accepted
    
    STATIC --> SCANNING: scan()
    
    STATIC --> INITIATING: initiateConn()
    INITIATING --> CENTRAL: Connection established
```

These active modes allow Sniffle to:
1. Advertise as a peripheral device
2. Actively scan for other devices
3. Initiate connections as a central device
4. Transmit and receive data on established connections

This functionality enables additional use cases beyond passive sniffing, such as device testing and interaction.

Sources: [fw/RadioTask.h:44-78](), [README.md:502-516]()

## Wireshark Integration

Sniffle integrates with Wireshark through an extcap plugin, allowing for real-time packet capture and analysis.

```mermaid
flowchart TD
    User["User"] -->|"Launch"| Wireshark["Wireshark"]
    Wireshark -->|"Start Capture"| Plugin["Sniffle Extcap Plugin"]
    Plugin -->|"Configure"| Sniffle["Sniffle Hardware"]
    Sniffle -->|"Capture Packets"| Plugin
    Plugin -->|"Write PCAP"| FIFO["FIFO Pipe"]
    FIFO -->|"Read Packets"| Wireshark
    Plugin <-->|"Control Messages"| Wireshark
```

The extcap plugin architecture:
1. The plugin is registered with Wireshark's extcap interface
2. When selected, Wireshark launches the plugin with appropriate parameters
3. The plugin configures the Sniffle hardware and begins capturing
4. Captured packets are written to a FIFO in PCAP format
5. Wireshark reads from the FIFO and displays packets in real-time

This integration provides the full power of Wireshark's protocol analysis while leveraging Sniffle's specialized BLE capture capabilities.

Sources: [python_cli/sniffle_extcap.py:62-367](), [README.md:458-497]()

## Platform Support

Sniffle firmware supports multiple TI hardware platforms with different capabilities. The build system selects the appropriate options based on the target platform.

```mermaid
graph TD
    subgraph "Supported Platforms"
        CC26X2["CC26X2R1 Platforms<br>CC2642R1F, CC2652R1F"]
        CC1352R["CC1352R1 Platforms<br>CC1352R1F3"]
        CC2652RB["CC2652RB Platforms<br>CC2652RB1F"]
        CC1352P["CC1352P1 Platforms<br>CC1352P1F3, CC2652P1F"]
        CC2652R7["CC2652R7 Platforms<br>CC2652R74"]
        CC1352P7["CC1352P7 Platforms<br>CC1352P74, CC2652P74"]
        CC2651P3["CC2651P3 Platforms<br>CC2651P31"]
        CC1354P10["CC1354P10 Platforms<br>CC1354P106"]
    end
    
    CC26X2 -->|"Build"| Firmware["Sniffle Firmware"]
    CC1352R -->|"Build"| Firmware
    CC2652RB -->|"Build"| Firmware
    CC1352P -->|"Build"| Firmware
    CC2652R7 -->|"Build"| Firmware
    CC1352P7 -->|"Build"| Firmware
    CC2651P3 -->|"Build"| Firmware
    CC1354P10 -->|"Build"| Firmware
```

The firmware can be configured for different hardware configurations and capabilities:
1. Standard TI Launchpad boards (CC26x2R1, CC1352R1, etc.)
2. Third-party boards like SONOFF CC2652P USB Dongle
3. Development boards like EC Catsniffer

Platform-specific considerations include:
- Processor capabilities (floating point support)
- UART baud rate limitations
- Radio hardware features

Sources: [fw/makefile:1-211](), [README.md:24-34]()

## Summary

The Sniffle system architecture combines specialized firmware running on capable RF hardware with flexible host software to create a powerful BLE sniffing solution. The layered design separates concerns between hardware control, packet processing, and user interface, allowing for:

1. High performance packet capture at the firmware level
2. Sophisticated real-time analysis at the host level
3. Flexible integration with industry-standard tools like Wireshark

This architecture supports Sniffle's advanced features like advertising channel hopping, connection following, and active BLE device emulation that distinguish it from other BLE sniffers.

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fw/.gitignore](fw/.gitignore)
- [fw/build_all_platforms.sh](fw/build_all_platforms.sh)
- [fw/cc13x4_cc26x4_tirtos7.lds](fw/cc13x4_cc26x4_tirtos7.lds)
- [fw/ccxml/CC1354P10.ccxml](fw/ccxml/CC1354P10.ccxml)
- [fw/makefile](fw/makefile)
- [fw/sniffle.syscfg](fw/sniffle.syscfg)

</details>



This document details the hardware platforms officially supported by Sniffle and outlines important platform-specific considerations for each device type. For information about the overall system architecture, see [System Architecture](#1.1).

## 1. Overview of Supported Hardware

Sniffle supports a range of Texas Instruments CC13xx and CC26xx based hardware platforms, including both official TI Launchpad development boards and third-party hardware devices that utilize these chipsets.

```mermaid
flowchart TD
    subgraph "Supported Hardware Categories"
        TI["TI Launchpad Boards"]
        ThirdParty["Third-Party Hardware"]
    end
    
    subgraph "TI Launchpads"
        CC26x2["CC26x2 Family"]
        CC13x2["CC13x2 Family"]
        CC26x1["CC26x1 Family"]
        CC13x4["CC13x4 Family"]
    end
    
    subgraph "Third-Party Devices"
        SONOFF["SONOFF CC2652P Dongle"]
        CatSniffer["Electronic Cats Catsniffer V3"]
    end
    
    TI --> CC26x2
    TI --> CC13x2
    TI --> CC26x1
    TI --> CC13x4
    ThirdParty --> SONOFF
    ThirdParty --> CatSniffer
    
    CC26x2 --> CC26x2R["CC26x2R Launchpad"]
    CC26x2 --> CC2652RB["CC2652RB Launchpad"]
    CC26x2 --> CC2652R7["CC2652R7 Launchpad"]
    
    CC13x2 --> CC1352R["CC1352R Launchpad"]
    CC13x2 --> CC1352P["CC1352P Launchpad"]
    CC13x2 --> CC1352P7["CC1352P7 Launchpad"]
    
    CC26x1 --> CC2651P3["CC2651P3 Launchpad"]
    
    CC13x4 --> CC1354P10["CC1354P10 Launchpad"]
```

Sources: [README.md:24-34](), [fw/makefile:11-19]()

## 2. TI Launchpad Development Boards

### 2.1 Supported Board Variants

The following TI Launchpad development boards are officially supported:

| Family | Specific Board | Build Platform | Notes |
|--------|---------------|----------------|-------|
| CC26x2 | CC26x2R Launchpad | CC2642R1F/CC2652R1F | Default build target |
| CC26x2 | CC2652RB Launchpad | CC2652RB1F | |
| CC26x2 | CC2652R7 Launchpad | CC2652R74 | |
| CC13x2 | CC1352R Launchpad | CC1352R1F3 | |
| CC13x2 | CC1352P Launchpad | CC1352P1F3 | Has built-in power amplifier |
| CC13x2 | CC1352P7 Launchpad | CC1352P74 | |
| CC26x1 | CC2651P3 Launchpad | CC2651P31 | Soft floating point |
| CC13x4 | CC1354P10 Launchpad | CC1354P106 | Uses Cortex-M33 |

Sources: [fw/makefile:11-19](), [fw/makefile:42-83](), [README.md:24-32]()

### 2.2 Build and Flash Process

All TI Launchpad boards follow the same build process but require specifying the correct platform identifier for non-default targets:

```
make PLATFORM=<platform_identifier>
```

The CC26x2R Launchpad is the default build target if no platform is specified. To flash firmware onto a Launchpad board, use:

```
make PLATFORM=<platform_identifier> load
```

This requires DSLite, which is included with TI's UniFlash tool.

Sources: [README.md:108-121](), [README.md:121-127](), [fw/makefile:32-34]()

```mermaid
flowchart TD
    subgraph "Firmware Build Process for Launchpads"
        Setup["Set up build environment:
        - ARM GNU Toolchain
        - TI SDK
        - DSLite"]
        
        BuildCmd["Build firmware:
        make PLATFORM=<identifier>"]
        
        FlashCmd["Flash firmware:
        make PLATFORM=<identifier> load"]
        
        Setup --> BuildCmd --> FlashCmd
    end
```

Sources: [README.md:22-127]()

## 3. Third-Party Hardware

### 3.1 SONOFF CC2652P USB Dongle Plus

The SONOFF CC2652P USB Dongle Plus is a commercially available BLE/Zigbee dongle that uses the CC2652P chipset and is compatible with Sniffle.

#### Flashing Method

Unlike Launchpad boards, the SONOFF dongle uses a different flashing method via its built-in ROM bootloader:

```
python3 cc2538-bsl.py -p /dev/ttyUSB0 --bootloader-sonoff-usb -ewv sniffle_cc1352p1_cc2652p1.hex
```

#### Special Considerations

Some SONOFF dongles manufactured during the 2022 chip shortage use CP2102 (non-N) USB/UART bridge chips limited to 921600 baud instead of the 2000000 baud used by default. For these devices:

1. Use the `CC2652P1F_1M` build variant (`sniffle_cc1352p1_cc2652p1_1M.hex`)
2. Add the `-b 921600` option when running Sniffle utilities

Sources: [README.md:128-157]()

### 3.2 Electronic Cats Catsniffer V3

The Catsniffer V3 by Electronic Cats uses a CC1352 chip with an RP2040 co-processor.

#### Flashing Method

Electronic Cats provides a dedicated tool for firmware loading:

```
python3 catnip_uploader.py load 2 COMPORT
```

This uses the `nccgroup_v1.10.0_sniffle_cc1352p7_1M.hex` firmware, which corresponds to the `CC1352P74_1M` build variant limited to 921600 baud.

Sources: [README.md:158-206]()

## 4. Platform-Specific Considerations

### 4.1 Baud Rate Variants

Some platforms support or require a lower 921600 baud rate instead of the default 2000000 baud rate. These are identified with a `_1M` suffix in the build variant name.

| Platform | 1M Baud Variant | Notes |
|----------|----------------|-------|
| CC2652RB | CC2652RB1F_1M | |
| CC1352P1/CC2652P1 | CC1352P1F3_1M/CC2652P1F_1M | For SONOFF dongles with CP2102 |
| CC1352P7 | CC1352P74_1M | For Catsniffer V3 |

When using these platforms, add `-b 921600` to all Python CLI command invocations.

Sources: [fw/makefile:20-20](), [README.md:143-157](), [README.md:195-206]()

### 4.2 Hardware Capability Differences

While all supported platforms provide the core functionality needed for BLE sniffing, there are some notable hardware differences:

1. **Power Amplifier** - CC1352P and CC1352P7 platforms include a built-in power amplifier for extended range
2. **Floating Point Unit**:
   - Most platforms use hardware floating point (FPV4-SP-D16)
   - CC2651P3 uses software floating point
   - CC1354P10 uses a newer FPV5-SP-D16 FPU with Cortex-M33
3. **Processor**:
   - Most platforms use Cortex-M4F
   - CC1354P10 uses Cortex-M33

Sources: [fw/makefile:89-98]()

### 4.3 XDS110 UART Latency Considerations

The XDS110 debugger used on TI Launchpad boards can introduce up to 30ms of latency at high baud rates due to buffered DMA-driven UART operation. While this is fine for passive sniffing, it may affect timing-sensitive operations.

Prior to mid-2024, there was an additional issue with severe latency at high baud rates that affected small frequent writes. This was fixed by TI, but for older firmware versions, a workaround is provided to modify the XDS110 firmware.

Sources: [README.md:525-580]()

## 5. Firmware Build System Structure

```mermaid
flowchart TD
    subgraph "Firmware Build System"
        make["makefile"]
        syscfg["sniffle.syscfg"]
        buildscript["build_all_platforms.sh"]
        
        make -- "includes" --> SDK["TI SimpleLink SDK"]
        make -- "uses" --> syscfg
        buildscript -- "invokes" --> make
        
        subgraph "Platform Definitions"
            CC26X2["CC26X2R1_PLATFORMS:
            - CC2642R1F
            - CC2652R1F"]
            
            CC1352R["CC1352R1_PLATFORMS:
            - CC1352R1F3"]
            
            CC2652RB["CC2652RB_PLATFORMS:
            - CC2652RB1F
            - CC2652RB1F_1M"]
            
            CC1352P1["CC1352P1_PLATFORMS:
            - CC1352P1F3
            - CC2652P1F
            - CC1352P1F3_1M
            - CC2652P1F_1M"]
            
            CC2652R7["CC2652R7_PLATFORMS:
            - CC2652R74"]
            
            CC1352P7["CC1352P7_PLATFORMS:
            - CC1352P74
            - CC2652P74
            - CC1352P74_1M"]
            
            CC2651P3["CC2651P3_PLATFORMS:
            - CC2651P31"]
            
            CC1354P10["CC1354P10_PLATFORMS:
            - CC1354P106"]
            
            BaudRate["1M_BAUD_PLATFORMS:
            - CC2652RB1F_1M
            - CC1352P1F3_1M
            - CC2652P1F_1M
            - CC1352P74_1M"]
        end
        
        make -- "defines" --> CC26X2
        make -- "defines" --> CC1352R
        make -- "defines" --> CC2652RB
        make -- "defines" --> CC1352P1
        make -- "defines" --> CC2652R7
        make -- "defines" --> CC1352P7
        make -- "defines" --> CC2651P3
        make -- "defines" --> CC1354P10
        make -- "defines" --> BaudRate
    end
```

Sources: [fw/makefile:1-87](), [fw/build_all_platforms.sh:1-52]()

## 6. Prebuilt Firmware Availability

For users who don't want to set up a build environment, prebuilt firmware binaries are available from the GitHub releases page. When using prebuilt firmware, it's important to use the Python code corresponding to the same release tag rather than the master branch to avoid compatibility issues.

The `build_all_platforms.sh` script builds firmware for all supported platforms.

Sources: [README.md:40-45](), [fw/build_all_platforms.sh:1-52]()

---

# Page: Firmware Architecture

# Firmware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/CommandTask.c](fw/CommandTask.c)
- [fw/CommandTask.h](fw/CommandTask.h)
- [fw/PacketTask.c](fw/PacketTask.c)
- [fw/PacketTask.h](fw/PacketTask.h)
- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [fw/RadioWrapper.c](fw/RadioWrapper.c)
- [fw/RadioWrapper.h](fw/RadioWrapper.h)
- [fw/debug.c](fw/debug.c)
- [fw/debug.h](fw/debug.h)
- [fw/messenger.h](fw/messenger.h)

</details>



The Sniffle firmware is the embedded software that runs on TI CC1352/CC26x2 radio hardware, enabling it to operate as a versatile Bluetooth Low Energy sniffer. This document explains the architecture and design of this firmware, detailing how its components work together to capture, process, and transmit BLE packets. For information about the host-side Python software that interfaces with this firmware, see [Python Client Architecture](#3).

## Overview of Firmware Components

The Sniffle firmware is organized around several concurrent tasks running on the TI-RTOS (Real-Time Operating System). These components work together to provide a flexible system that can passively monitor BLE traffic, actively follow connections, and even participate in BLE communications.

```mermaid
graph TD
    subgraph "Core Components"
        RadioTask["RadioTask"]
        RadioWrapper["RadioWrapper"]
        CommandTask["CommandTask"]
        PacketTask["PacketTask"]
    end
    
    subgraph "Supporting Components"
        Messenger["messenger"]
        Debug["debug"]
        TXQueue["TXQueue"]
        AuxScheduler["AuxAdvScheduler"]
        DelayTrigger["DelayHopTrigger"]
    end
    
    subgraph "Interfaces"
        Host["Host Computer (UART)"]
        Radio["Radio Hardware"]
    end
    
    Host -->|"Commands"| CommandTask
    CommandTask -->|"Configure"| RadioTask
    RadioTask -->|"Control"| RadioWrapper
    RadioWrapper -->|"Low-level API"| Radio
    Radio -->|"RF Events"| RadioWrapper
    RadioWrapper -->|"Frame Callbacks"| RadioTask
    RadioTask -->|"Packet Data"| PacketTask
    PacketTask -->|"Formatted Data"| Messenger
    Messenger -->|"UART Transmission"| Host
    
    RadioTask -->|"Trigger Delayed Hops"| DelayTrigger
    RadioTask -->|"Schedule Aux Adv"| AuxScheduler
    RadioTask -->|"Debug Messages"| Debug
    Debug -->|"Logging"| PacketTask
    RadioTask -->|"TX Data"| TXQueue
```

Sources: [fw/RadioTask.c](), [fw/RadioWrapper.c](), [fw/CommandTask.c](), [fw/PacketTask.c]()

## Core Components

### RadioTask

The RadioTask ([fw/RadioTask.c](), [fw/RadioTask.h]()) is the central component of the firmware, responsible for managing the BLE radio operations. It implements a state machine that controls radio behavior and processes BLE packets.

#### RadioTask State Machine

```mermaid
stateDiagram-v2
    [*] --> STATIC: Initialize
    
    STATIC --> ADVERT_SEEK: Track advertisements
    ADVERT_SEEK --> ADVERT_HOP: Found advertisements
    ADVERT_HOP --> DATA: Connection established
    
    STATIC --> DATA: Follow connection
    DATA --> STATIC: Connection ended
    
    STATIC --> PAUSED: Pause
    PAUSED --> STATIC: Resume
    
    STATIC --> INITIATING: Initiate connection
    INITIATING --> CENTRAL: Connection established
    CENTRAL --> STATIC: Connection ended
    
    STATIC --> ADVERTISING: Legacy advertising
    ADVERTISING --> PERIPHERAL: Connection received
    ADVERTISING --> STATIC: Stop advertising
    
    STATIC --> ADVERTISING_EXT: Extended advertising
    ADVERTISING_EXT --> PERIPHERAL: Connection received
    ADVERTISING_EXT --> STATIC: Stop advertising
    
    STATIC --> PERIPHERAL: Accept connection
    PERIPHERAL --> STATIC: Connection ended
    
    STATIC --> SCANNING: Scan for devices
    SCANNING --> STATIC: Stop scanning
```

Sources: [fw/RadioTask.c:47-60](), [fw/RadioTask.c:342-589]()

The RadioTask operates in different states defined by the `SnifferState` enum:

- **STATIC**: Passive sniffing on a fixed channel
- **ADVERT_SEEK**: Identify an advertiser to follow
- **ADVERT_HOP**: Track advertisements across channels
- **DATA**: Follow an established BLE connection
- **PAUSED**: Temporarily paused
- **INITIATING**: Actively establishing a connection
- **CENTRAL**: Acting as a BLE central device
- **PERIPHERAL**: Acting as a BLE peripheral device
- **ADVERTISING**: Broadcasting as a BLE device
- **SCANNING**: Actively scanning for BLE devices
- **ADVERTISING_EXT**: Extended advertising (BLE 5.0+)

The main task loop in `radioTaskFunction()` executes different operations based on the current state, configuring the radio appropriately and processing received packets.

### RadioWrapper

The RadioWrapper ([fw/RadioWrapper.c](), [fw/RadioWrapper.h]()) provides an abstraction layer between the RadioTask and the hardware. It encapsulates the complexity of configuring and controlling the TI radio hardware through the RF driver.

Key functions include:

- `RadioWrapper_init()`: Initialize radio hardware
- `RadioWrapper_recvFrames()`: Configure radio to receive packets on a specific channel
- `RadioWrapper_recvAdv3()`: Receive advertisements across channels 37, 38, 39
- `RadioWrapper_scan()`: Perform active scanning
- `RadioWrapper_central()`: Operate as a BLE central device
- `RadioWrapper_peripheral()`: Operate as a BLE peripheral device
- `RadioWrapper_advertise3()`: Advertise on all primary advertising channels

The RadioWrapper uses callback mechanisms to route received packets back to the RadioTask.

Sources: [fw/RadioWrapper.c:62-149](), [fw/RadioWrapper.h:10-120]()

### CommandTask

The CommandTask ([fw/CommandTask.c](), [fw/CommandTask.h]()) receives and processes commands from the host computer via the UART interface.

#### Command Processing Flow

```mermaid
sequenceDiagram
    participant Host as "Host Computer"
    participant Messenger as "messenger"
    participant Command as "CommandTask"
    participant Radio as "RadioTask"
    
    Host->>Messenger: Send command bytes
    Messenger->>Command: messenger_recv()
    note right of Command: Decode command opcode
    
    alt COMMAND_SETCHANAAPHY
        Command->>Radio: setChanAAPHYCRCI()
    else COMMAND_ADVHOP
        Command->>Radio: advHopSeekMode()
    else COMMAND_FOLLOW
        Command->>Radio: setFollowConnections()
    else COMMAND_TRANSMIT
        Command->>TXQueue: TXQueue_insert()
    else COMMAND_CONNECT
        Command->>Radio: initiateConn()
    else Other commands
        Command->>Radio: Various configuration functions
    end
    
    Radio->>Host: Status response (via PacketTask)
```

Sources: [fw/CommandTask.c:59-221](), [fw/CommandTask.h:13-36]()

The CommandTask supports numerous commands including:
- Setting radio parameters (channel, access address, PHY mode)
- Configuring packet filtering
- Controlling connection following
- Initiating connections
- Transmitting BLE packets
- Configuring advertising and scanning

### PacketTask

The PacketTask ([fw/PacketTask.c](), [fw/PacketTask.h]()) processes received BLE packets, applies filters, and transmits them to the host computer.

#### Packet Processing Flow

```mermaid
graph TD
    RadioHardware["Radio Hardware"] -->|"Raw Signal"| RadioWrapper
    RadioWrapper -->|"BLE_Frame"| RadioTask
    RadioTask -->|"indicatePacket()"| PacketFilter["Packet Filtering"]
    PacketFilter -->|"RSSI Filter"| CheckRSSI{"RSSI ≥ threshold?"}
    CheckRSSI -->|"No"| Discard["Discard Packet"]
    CheckRSSI -->|"Yes"| MACFilter["MAC Filter"]
    MACFilter -->|"If enabled"| CheckMAC{"MAC matches?"}
    CheckMAC -->|"No"| Discard
    CheckMAC -->|"Yes"| QueueCheck{"Queue full?"}
    QueueCheck -->|"Yes"| Discard
    QueueCheck -->|"No"| Queue["Queue Packet"]
    Queue -->|"Post semaphore"| ProcessTask["PacketTask Thread"]
    ProcessTask -->|"sendPacket()"| Format["Format Packet"]
    Format -->|"messenger_send()"| UART["Send to Host"]
```

Sources: [fw/PacketTask.c:192-260](), [fw/PacketTask.c:64-74]()

The PacketTask maintains a queue of packets to ensure efficient processing:

```c
// Queue implementation with atomic operations for thread safety
#define JANKY_QUEUE_SIZE 8u
#define JANKY_QUEUE_MASK (JANKY_QUEUE_SIZE - 1)

static uint8_t packet_buf[PACKET_SIZE*JANKY_QUEUE_SIZE];
static BLE_Frame s_frames[JANKY_QUEUE_SIZE];

static volatile atomic_uint queue_head; // insert here
static volatile atomic_uint queue_tail; // take out item from here
```

It also handles various special message types:
- BLE frames (normal packets)
- Debug messages
- Marker messages (for timing)
- State change notifications
- Measurement reports

## Connection Following

One of Sniffle's core features is the ability to follow BLE connections as they hop across data channels. This requires understanding and implementing the BLE channel selection algorithms.

### Connection Parameters

When following a connection, Sniffle tracks connection parameters in the `RadioConfig` structure:

```c
struct RadioConfig {
    uint64_t chanMap;
    uint32_t hopIntervalTicks;
    uint32_t connTimeoutTicks;
    uint16_t offset;
    uint16_t peripheralLatency;
    PHY_Mode phy;
    bool intervalCertain:1;
    bool chanMapCertain:1;
    bool winOffsetCertain:1;
};
```

Sources: [fw/RadioTask.h:92-102]()

These parameters are extracted from connection request packets and used to predict the timing and channel for each connection event.

### Channel Selection Algorithms

Sniffle implements both Channel Selection Algorithm #1 (legacy) and Channel Selection Algorithm #2 (introduced in BLE 5.0):

```c
static inline uint8_t getCurrChan()
{
    if (use_csa2)
        return csa2_computeChannel(connEventCount);
    else
        return mapping_table[curUnmapped];
}
```

Sources: [fw/RadioTask.c:222-229](), [fw/RadioTask.c:590-625]()

When a connection is established, Sniffle:
1. Detects the CONNECT_IND or AUX_CONNECT_REQ packet
2. Extracts connection parameters
3. Determines if CSA#1 or CSA#2 will be used
4. Starts following the connection by hopping to the appropriate channel for each connection event

## Supporting Components

### TXQueue

The TXQueue component manages packets to be transmitted when Sniffle is actively participating in a connection (as central or peripheral). It provides a queue that allows the host to enqueue packets for transmission.

Sources: [fw/RadioTask.c:24](), [fw/RadioTask.c:919-922]()

### AuxAdvScheduler

The AuxAdvScheduler handles scheduling for auxiliary advertising channels in BLE 5.0 extended advertising. This allows Sniffle to capture advertising data sent on data channels rather than just the primary advertising channels.

Sources: [fw/RadioTask.c:32](), [fw/RadioTask.c:360-370]()

### DelayHopTrigger

The DelayHopTrigger provides precise timing for channel hopping, which is critical for following advertisements and connections effectively.

Sources: [fw/RadioTask.c:30](), [fw/RadioTask.c:789-790]()

### Message Communication

The messenger component ([fw/messenger.h]()) provides communication between the firmware and host computer via UART. It defines message formats for:

| Message Type | ID | Description |
|--------------|---|-------------|
| MESSAGE_BLEFRAME | 0x10 | BLE packet frame |
| MESSAGE_DEBUG | 0x11 | Debug text message |
| MESSAGE_MARKER | 0x12 | Timing marker |
| MESSAGE_STATE | 0x13 | State change notification |
| MESSAGE_MEASURE | 0x14 | Measurement report |

Sources: [fw/messenger.h:12-18](), [fw/PacketTask.c:107-190]()

## BLE Frame Structure

The central data structure used throughout the firmware is the `BLE_Frame`, which represents a captured BLE packet:

```c
typedef struct
{
    uint32_t timestamp; // 4 MHz radio ticks
    uint16_t length:14;
    uint16_t crcError:1;
    uint16_t direction:1; // 0 is C->P, 1 is P->C
    uint16_t eventCtr;
    int8_t rssi;
    uint8_t channel:6;
    PHY_Mode phy:2;
    uint8_t *pData;
} BLE_Frame;
```

Sources: [fw/RadioWrapper.h:42-53]()

This structure contains all relevant metadata about a packet, including timing information, signal strength, channel, and PHY mode, as well as a pointer to the actual packet data.

## Initialization Sequence

When the firmware starts, the components are initialized in the following sequence:

1. RadioTask_init() - Configure the radio task
2. RadioWrapper_init() - Initialize the radio hardware
3. TXQueue_init() - Set up the transmission queue
4. PacketTask_init() - Initialize packet processing
   - Configure LED for packet activity indication
   - Initialize messenger (UART)
5. CommandTask_init() - Configure command processing

The tasks then run concurrently, communicating through function calls, callbacks, and message queues.

Sources: [fw/RadioTask.c:179-186](), [fw/RadioWrapper.c:62-88](), [fw/PacketTask.c:77-105](), [fw/CommandTask.c:47-56]()

## Summary

The Sniffle firmware architecture provides a flexible and capable platform for BLE packet capture and analysis. Its multi-task design allows it to efficiently handle radio operations, packet processing, and host communication concurrently. The RadioTask state machine enables various modes of operation, from passive sniffing to active participation in BLE communications, making Sniffle a versatile tool for BLE development and security research.

Sources: [fw/RadioTask.c](), [fw/RadioWrapper.c](), [fw/CommandTask.c](), [fw/PacketTask.c]()

---

# Page: RadioTask

# RadioTask

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [fw/RadioWrapper.c](fw/RadioWrapper.c)
- [fw/RadioWrapper.h](fw/RadioWrapper.h)

</details>



RadioTask is the core component of the Sniffle firmware responsible for managing Bluetooth Low Energy (BLE) radio operations. It acts as the central controller for all radio-related functionality, including passive sniffing, connection following, and active device operations (advertising, scanning, and connections).

For information about command processing, see [Command Processing](#2.2), and for packet handling after reception, see [Packet Processing](#2.3).

## 1. Purpose and Responsibilities

The RadioTask component:

- Controls the radio hardware through the RadioWrapper interface
- Manages different operational modes (sniffing, advertising, connection following)
- Implements BLE protocol state machines
- Handles timing-sensitive operations like channel hopping
- Processes received packets to extract connection parameters
- Manages connection tracking and parameter inference (for encrypted connections)

Sources: [fw/RadioTask.h:7-110](), [fw/RadioTask.c:63-108]()

## 2. Architecture and Interactions

RadioTask is implemented as a TI-RTOS task that runs continuously, processing radio operations based on the current state. It sits at the center of Sniffle's firmware, coordinating various components.

```mermaid
graph TD
    subgraph "RadioTask Components"
        RT["RadioTask"]
        States["SnifferState\nEnum"]
        RadioConfig["RadioConfig\nStruct"]
    end
    
    subgraph "Packet Flow"
        RX["Packet Reception"]
        Process["Packet Processing"]
        Indicate["Packet Indication"]
    end
    
    subgraph "Supporting Components"
        RW["RadioWrapper"]
        PT["PacketTask"]
        TXQ["TXQueue"]
        AUXS["AuxAdvScheduler"]
        DHT["DelayHopTrigger"]
        DST["DelayStopTrigger"]
    end
    
    RT -->|"Uses"| States
    RT -->|"Maintains"| RadioConfig
    RT -->|"Invokes"| RW
    RW -->|"Returns packets"| RX
    RX -->|"Triggers"| Process
    Process -->|"Forwards via"| Indicate
    Indicate -->|"Sends to"| PT
    RT -->|"Schedules via"| AUXS
    RT -->|"Uses"| TXQ
    RT -->|"Triggers"| DHT
    RT -->|"Uses"| DST
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: RadioTask Component Interactions**

Sources: [fw/RadioTask.c:13-32](), [fw/RadioTask.c:179-188]()

## 3. RadioTask States

RadioTask operates in different states that define its behavior. The state machine controls how the radio hardware is configured and how packets are processed.

```mermaid
stateDiagram-v2
    [*] --> STATIC
    
    STATIC --> ADVERT_SEEK: advHopSeekMode()
    STATIC --> SCANNING: scan()
    STATIC --> INITIATING: initiateConn()
    STATIC --> ADVERTISING: advertise()
    STATIC --> ADVERTISING_EXT: advertiseExtended()
    
    ADVERT_SEEK --> ADVERT_HOP: Connection advertisement found
    ADVERT_HOP --> DATA: CONNECT_IND received
    ADVERT_HOP --> STATIC: Stop command
    
    SCANNING --> STATIC: Stop command
    
    INITIATING --> CENTRAL: Connection established
    INITIATING --> STATIC: Timeout/Failure
    
    ADVERTISING --> PERIPHERAL: CONNECT_IND received
    ADVERTISING --> STATIC: Stop command
    
    ADVERTISING_EXT --> PERIPHERAL: Connection established
    ADVERTISING_EXT --> STATIC: Stop command
    
    DATA --> PAUSED: Connection ended & pauseAfterSniffDone
    DATA --> STATIC: Connection ended & !pauseAfterSniffDone
    
    CENTRAL --> STATIC: Connection ended
    PERIPHERAL --> STATIC: Connection ended
    
    PAUSED --> STATIC: Resume command
```

**Diagram: RadioTask State Machine**

The primary states are:

| State | Description | Primary Functions |
|-------|-------------|-------------------|
| STATIC | Base state, statically listening on specified channel | Passive sniffing |
| ADVERT_SEEK | Seeking advertisement packets to follow | Advertisement detection |
| ADVERT_HOP | Following advertising packets across channels | Advertisement following |
| DATA | Following a BLE connection as passive observer | Connection sniffing |
| PAUSED | Temporarily paused | None (waiting) |
| INITIATING | Attempting to initiate a connection | Active connection initiation |
| CENTRAL | Acting as a central device in a connection | Central role |
| PERIPHERAL | Acting as a peripheral device in a connection | Peripheral role |
| ADVERTISING | Sending legacy advertisements | Legacy advertising |
| SCANNING | Actively scanning for advertisements | Active scanning |
| ADVERTISING_EXT | Sending extended advertisements | Extended advertising |

Sources: [fw/RadioTask.c:47-60](), [fw/RadioTask.c:200-220](), [fw/RadioTask.c:342-588]()

## 4. Channel Management and Hopping

RadioTask implements BLE channel hopping algorithms for both legacy channel selection (Algorithm #1) and the newer CSA #2. This allows Sniffle to follow connections even as they hop across the 37 BLE data channels.

```mermaid
flowchart LR
    subgraph "Channel Selection"
        CSA1["Channel Selection\nAlgorithm #1\n(computeMap1)"]
        CSA2["Channel Selection\nAlgorithm #2\n(csa2_computeMapping)"]
    end
    
    subgraph "Connection Tracking"
        EventCounter["connEventCount"]
        ChanMap["rconf.chanMap"]
        HopIncrement["hopIncrement"]
        CurUnmapped["curUnmapped"]
    end
    
    subgraph "Timing"
        NextHopTime["nextHopTime"]
        AnchorOffsets["anchorOffset[]"]
        LastAnchorTicks["lastAnchorTicks"]
    end
    
    RT["radioTaskFunction()"] --> |"selects"| CSA
    CSA --> CSA1
    CSA --> CSA2
    CSA1 --> |"produces"| MappingTable["mapping_table[]"]
    CSA2 --> |"configures"| CSA2Params["CSA2 parameters"]
    
    RT --> |"increments"| EventCounter
    RT --> |"updates"| CurUnmapped
    
    EventCounter --> |"used by"| CSA2
    CurUnmapped --> |"used by"| CSA1
    MappingTable --> |"determines"| NextChannel["Next Channel"]
    CSA2Params --> |"determines"| NextChannel
    
    RT --> |"adjusts"| NextHopTime
    RT --> |"updates"| AnchorOffsets
    RT --> |"records"| LastAnchorTicks
    
    ChanMap --> |"configures"| CSA
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: BLE Channel Hopping Mechanism**

Key aspects of channel management:

1. **Connection Parameters**:
   - Access Address (`accessAddress`)
   - Channel Map (`rconf.chanMap`)
   - Hop Increment (`hopIncrement`)
   - Connection Interval (`rconf.hopIntervalTicks`)

2. **Channel Selection**:
   - Legacy Algorithm (CSA #1): Uses `mapping_table[]` for channel remapping
   - CSA #2: Uses `csa2_computeChannel()` function with connection event counter

3. **Clock Drift Compensation**:
   - Tracks anchor points and adjusts timing to compensate for device clock differences
   - Uses median filtering on anchor offsets to improve stability

Sources: [fw/RadioTask.c:590-625](), [fw/RadioTask.c:229-233](), [fw/RadioTask.c:232-340]()

## 5. Packet Processing

RadioTask receives BLE packets and processes them to extract information and potentially change state. The packet processing flow varies depending on the current state of RadioTask.

```mermaid
flowchart TD
    Start["Packet Received"] --> CheckState{"In Data\nState?"}
    
    CheckState -->|"No\n(advertising channels)"| DecodeAdvHeader["Decode Advertising Header"]
    CheckState -->|"Yes\n(data channels)"| DecodeDataHeader["Decode Data Header"]
    
    DecodeAdvHeader --> ClassifyAdvPDU{"Classify PDU\nType"}
    
    ClassifyAdvPDU -->|"ADV_IND,\nADV_DIRECT_IND,\nADV_NONCONN_IND,\nADV_SCAN_IND"| HandleAdv["Process & Track\nAdvertisement"]
    ClassifyAdvPDU -->|"SCAN_REQ"| HandleScanReq["Update Hop\nScheduling"]
    ClassifyAdvPDU -->|"ADV_EXT_IND"| HandleAdvExt["Process Extended\nAdvertisement"]
    ClassifyAdvPDU -->|"CONNECT_IND"| HandleConnInd["Process Connection\nRequest"]
    
    HandleAdv --> UpdateHop["Update Hop Timing"]
    HandleScanReq --> Postpone["Postpone Channel Hop"]
    HandleAdvExt --> ScheduleAux["Schedule Auxiliary\nAdvertisement"]
    HandleConnInd --> ExtractParams["Extract Connection\nParameters"]
    
    ExtractParams --> TransitionState["Transition to\nDATA/PERIPHERAL State"]
    
    DecodeDataHeader --> ClassifyDataPDU{"Classify Data\nPDU Type"}
    
    ClassifyDataPDU -->|"LL Control PDU"| HandleControl["Process Control PDU"]
    ClassifyDataPDU -->|"Data PDU"| HandleData["Process Data PDU"]
    
    HandleControl --> UpdateParams["Update Connection\nParameters"]
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: Packet Processing Flow**

Key packet processing functions:

1. `reactToPDU()`: Entry point for packet processing
2. `reactToDataPDU()`: Processes packets received on data channels
3. `reactToAdvExtPDU()`: Processes extended advertising packets
4. `handleConnReq()`: Processes connection requests

For encrypted connections, RadioTask implements parameter inference techniques to:
- Detect and adapt to connection parameter updates
- Infer channel map changes
- Detect PHY mode changes

Sources: [fw/RadioTask.c:641-890](), [fw/RadioTask.c:892-1101](), [fw/RadioTask.c:1103-1215]()

## 6. Channel Hopping Timing

RadioTask implements precise timing mechanisms to ensure reliable channel hopping when following BLE communications.

```mermaid
sequenceDiagram
    participant ADV as "Advertiser/Central"
    participant RT as "RadioTask"
    participant DHT as "DelayHopTrigger"
    participant RW as "RadioWrapper"
    
    ADV->>RT: Packet on Channel 37
    Note over RT: Calculate timing
    RT->>DHT: Schedule hop trigger
    Note over RT: Continue listening on Ch 37
    
    DHT-->>RT: Trigger after configured delay
    RT->>RW: RadioWrapper_trigAdv3()
    Note over RW: Switch to Channel 38
    
    ADV->>RT: Packet on Channel 38
    Note over RT: Process packet
    
    alt SCAN_REQ received
        RT->>DHT: Postpone hop to Ch 39
        Note over RT: Allow time for SCAN_RSP
    end
    
    DHT-->>RT: Trigger hop to Ch 39
    RT->>RW: Switch to Channel 39
    
    ADV->>RT: Packet on Channel 39
    
    alt CONNECT_IND received
        Note over RT: Extract connection parameters
        RT->>RT: Transition to DATA state
        Note over RT: Begin connection following
    end
```

**Diagram: Advertisement Hopping Timing**

The timing mechanism accounts for:
- Inter-frame spaces defined in the BLE specification
- Hardware and software latencies
- Potential scan responses or connection requests
- Variable radio turnaround times between different controllers

Sources: [fw/RadioTask.c:711-790](), [fw/RadioTask.c:791-822](), [fw/RadioTask.c:147-164](fw/RadioWrapper.c:147-164)

## 7. Connection Parameter Management

RadioTask manages connection parameters and uses various techniques to determine them when sniffing connections.

### Connection Parameters

| Parameter | Description | Storage | Determination Method |
|-----------|-------------|---------|---------------------|
| Access Address | Unique identifier for connection | `accessAddress` | From CONNECT_IND |
| Channel Map | Active channels for hopping | `rconf.chanMap` | From CONNECT_IND or LL_CHANNEL_MAP_IND |
| Hop Increment | Increment for channel selection | `hopIncrement` | From CONNECT_IND |
| CRC Initialization | Initial CRC value | `crcInit` | From CONNECT_IND |
| Connection Interval | Time between connection events | `rconf.hopIntervalTicks` | From CONNECT_IND or measured |
| Window Offset | Initial timing offset | `rconf.offset` | From CONNECT_IND or measured |
| Connection Event Counter | Current event number | `connEventCount` | Maintained by RadioTask |
| PHY Mode | Physical layer mode (1M, 2M, Coded) | `rconf.phy` | From CONNECT_IND or LL_PHY_UPDATE_IND |

For encrypted connections where parameters cannot be directly observed, RadioTask implements parameter inference techniques:

1. **Interval Measurement**: 
   - Records time between anchor points
   - Uses median filtering to determine stable interval

2. **Window Offset Calculation**:
   - Measures time delta between expected and actual anchor points
   - Calculates window offset based on the difference

3. **Channel Map Testing**:
   - Tests which channels are active
   - Builds channel map based on observed activity

Sources: [fw/RadioTask.c:73-87](), [fw/RadioTask.c:232-340](), [fw/RadioTask.c:1040-1097]()

## 8. API Reference

RadioTask provides several external interfaces to control its operation:

| Function | Purpose | Notes |
|----------|---------|-------|
| `RadioTask_init()` | Initialize the RadioTask | Called during system startup |
| `inDataState()` | Check if in a data connection state | Returns true if in DATA, CENTRAL, or PERIPHERAL state |
| `reactToPDU()` | Process a received packet | Main entry point for packet processing |
| `setChanAAPHYCRCI()` | Configure channel, AA, PHY, CRC | Sets parameters for STATIC state |
| `pauseAfterSniffDone()` | Configure pause behavior | Controls whether to PAUSE after connection |
| `advHopSeekMode()` | Enter advertisement seeking mode | Starts the process of finding and following advertisements |
| `setFollowConnections()` | Enable/disable connection following | Controls whether to follow CONNECT_IND packets |
| `setAuxAdvEnabled()` | Enable/disable auxiliary advertisement support | For BLE 5+ extended advertising |
| `setAddr()` | Set Sniffle's MAC address | For active modes (advertising, scanning, initiating) |
| `initiateConn()` | Start a connection as central | Transitions to INITIATING state |
| `advertise()` | Start legacy advertising | Transitions to ADVERTISING state |
| `advertiseExtended()` | Start extended advertising | Transitions to ADVERTISING_EXT state |
| `scan()` | Start active scanning | Transitions to SCANNING state |
| `setInstaHop()` | Configure immediate channel hopping | For encrypted connection following |
| `setChanMap()` | Manually set channel map | Override automatic channel map detection |
| `preloadConnParamUpdates()` | Configure expected param changes | For encrypted connections |
| `preloadPhyUpdate()` | Configure expected PHY changes | For encrypted connections |
| `setCrcValidation()` | Enable/disable CRC checking | Controls packet filtering based on CRC |

Sources: [fw/RadioTask.h:16-79]()

## 9. Implementation Notes

### Radio Resource Management

RadioTask uses TI's RF driver to control the radio hardware via the RadioWrapper abstraction. Key aspects:

- Uses TI-RTOS task scheduling
- Handles radio configuration parameters
- Implements timing-sensitive operations using RF driver timing
- Controls the RadioWrapper component for all radio operations

### Encrypted Connection Handling

RadioTask implements several techniques to follow encrypted connections where control PDUs cannot be decrypted:

1. **Parameter Inference**:
   - Measures time between packets to infer connection interval
   - Observes which channels receive data to infer channel map

2. **Preloaded Parameters**:
   - Allows preloading expected parameter changes
   - Supports preloading PHY mode changes

3. **Fast Hopping**:
   - "Insta-hop" feature to quickly jump to next channel
   - Improves reliability when following encrypted connections

Sources: [fw/RadioTask.c:962-1037](), [fw/RadioTask.c:232-340]()

---

# Page: Command Processing

# Command Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/CommandTask.c](fw/CommandTask.c)
- [fw/CommandTask.h](fw/CommandTask.h)
- [fw/base64.c](fw/base64.c)
- [fw/base64.h](fw/base64.h)
- [fw/messenger.c](fw/messenger.c)

</details>



This page explains how the Sniffle firmware processes commands from the host computer. The Command Processing system is responsible for receiving, decoding, and executing commands that control the radio hardware's behavior, such as changing channels, configuring sniffing parameters, and initiating BLE operations. For information about how BLE packets are captured and transmitted to the host, see [Packet Processing](#2.3).

## Command Processing Architecture

The Command Processing architecture in Sniffle consists of several key components:

```mermaid
flowchart TD
    subgraph "Host Computer"
        PyCLI["Python CLI Tools"]
    end
    
    subgraph "Communication Layer"
        UART["UART Interface"]
        Base64["Base64 Encoding/Decoding"]
        Messenger["messenger Module"]
    end
    
    subgraph "Firmware Command Processing"
        CmdTask["CommandTask"]
        CmdHandler["Command Handler Switch"]
        RadioTasks["Radio Control Functions"]
    end
    
    PyCLI -->|"Send encoded commands"| UART
    UART -->|"Raw bytes"| Base64
    Base64 -->|"Decoded message"| Messenger
    Messenger -->|"Binary command"| CmdTask
    CmdTask -->|"Parse opcode"| CmdHandler
    CmdHandler -->|"Execute command"| RadioTasks
    
    RadioTasks -->|"Status/Response"| Messenger
    Messenger -->|"Encoded response"| UART
    UART -->|"Response to host"| PyCLI
```

The command processing flow begins when the Python client on the host computer sends a command to the firmware over UART. The command is base64 encoded for reliable transmission. On the firmware side, the `messenger` module receives and decodes the message before passing it to the `CommandTask`. The `CommandTask` then processes the command based on its opcode and initiates the appropriate radio operation.

Sources: [fw/CommandTask.c:58-221](), [fw/messenger.c:22-125]()

## Command Structure

Commands sent from the host to the firmware follow a specific structure:

```mermaid
graph LR
    subgraph "Command Message Structure"
        Length["Byte 0: Length/4"]
        Opcode["Byte 1: Opcode"]
        Payload["Bytes 2+: Command-specific payload"]
    end
```

1. **First byte**: Indicates the message length divided by 4 (used for base64 encoding)
2. **Second byte**: Contains the command opcode
3. **Remaining bytes**: Command-specific payload

Each command opcode is defined in `CommandTask.h` and expects a specific payload structure.

Sources: [fw/CommandTask.c:66-70](), [fw/CommandTask.h:13-36]()

## Command Task Implementation

The `CommandTask` is initialized during system startup and runs as a continuous loop that processes incoming commands:

```mermaid
sequenceDiagram
    participant Main as "Main Application"
    participant CmdInit as "CommandTask_init()"
    participant CmdFunc as "commandTaskFunction()"
    participant Messenger as "messenger_recv()"
    participant RadioOps as "Radio Operations"
    
    Main->>CmdInit: Initialize command task
    CmdInit->>CmdFunc: Create and start task
    
    loop Command Processing Loop
        CmdFunc->>Messenger: Wait for command
        Messenger-->>CmdFunc: Return command buffer
        CmdFunc->>CmdFunc: Parse opcode
        
        alt Command = SETCHANAAPHY
            CmdFunc->>RadioOps: setChanAAPHYCRCI()
        else Command = PAUSEDONE
            CmdFunc->>RadioOps: pauseAfterSniffDone()
        else Command = RESET
            CmdFunc->>RadioOps: SysCtrlSystemReset()
        else Other Commands
            CmdFunc->>RadioOps: Execute appropriate function
        end
    end
```

The `CommandTask` is initialized with a moderate priority (3) and a stack size of 1024 bytes. It continuously receives messages through the messenger interface and processes them according to their opcode.

Sources: [fw/CommandTask.c:47-56](), [fw/CommandTask.c:59-221]()

## Command Types

The Sniffle firmware supports numerous commands for configuring and controlling the BLE sniffer. Here's a table of the most important commands:

| Command Opcode | Name | Description | Payload Structure |
|----------------|------|-------------|-------------------|
| 0x10 | COMMAND_SETCHANAAPHY | Set channel, access address, PHY mode, and CRC init | Channel (1B), Access Address (4B), PHY Mode (1B), CRC Init (4B) |
| 0x11 | COMMAND_PAUSEDONE | Pause after sniff done | Enable flag (1B) |
| 0x12 | COMMAND_RSSIFILT | Set RSSI filter threshold | RSSI threshold (1B) |
| 0x13 | COMMAND_MACFILT | Set MAC address filter | MAC address (6B) |
| 0x14 | COMMAND_ADVHOP | Enable advertisement hop seek mode | None |
| 0x15 | COMMAND_FOLLOW | Set connection following mode | Enable flag (1B) |
| 0x17 | COMMAND_RESET | Reset the system | None |
| 0x19 | COMMAND_TRANSMIT | Transmit a packet | EventCtr (2B), LLID (1B), Length (1B), Data (variable) |
| 0x1A | COMMAND_CONNECT | Initiate a connection | RxAdd (1B), Peer Address (6B), LL Data (22B) |
| 0x1C | COMMAND_ADVERTISE | Configure advertising | Mode (1B), Adv Data Len (1B), Adv Data (31B), Scan Rsp Len (1B), Scan Rsp Data (31B) |
| 0x22 | COMMAND_SCAN | Start scanning for advertisers | None |
| 0x24 | COMMAND_VERSION | Report firmware version | None |

Sources: [fw/CommandTask.h:13-36](), [fw/CommandTask.c:72-219]()

## Messenger Interface

The Messenger interface provides reliable communication between the host and firmware. It uses base64 encoding to ensure robust transmission over UART.

```mermaid
flowchart LR
    subgraph "Host"
        HostApp["Python Application"]
    end
    
    subgraph "UART Communication"
        TX["UART TX"]
        RX["UART RX"]
    end
    
    subgraph "Firmware"
        MessInit["messenger_init()"]
        MessSend["messenger_send()"]
        MessRecv["messenger_recv()"]
        B64Encode["base64_encode()"]
        B64Decode["base64_decode()"]
    end
    
    HostApp -->|"Send command"| TX
    TX -->|"Base64 encoded\ncommand + CRLF"| RX
    RX -->|"Raw bytes"| MessRecv
    MessRecv -->|"Encoded data"| B64Decode
    B64Decode -->|"Binary command"| CommandTask
    
    CommandTask -->|"Response data"| MessSend
    MessSend -->|"Binary data"| B64Encode
    B64Encode -->|"Encoded data"| TX
    TX -->|"Base64 response\n+ CRLF"| HostApp
    
    MessInit -.->|"Initialize"| RX
    MessInit -.->|"Initialize"| TX
```

### Message Protocol

1. All messages are base64 encoded and terminated with CRLF (`\r\n`)
2. The first decoded byte indicates the length of the message divided by 4
3. Messages are validated for proper structure and complete reception
4. Error handling is implemented to recover from malformed messages

Sources: [fw/messenger.c:22-33](), [fw/messenger.c:55-125](), [fw/messenger.c:127-149]()

## Command Processing Flow

When a command is received, it goes through several processing stages:

1. **Message Reception**: The messenger receives the base64 encoded message via UART
2. **Decoding**: The message is decoded from base64 to binary
3. **Validation**: The command length and structure are validated
4. **Opcode Parsing**: The command opcode is extracted and used to determine the action
5. **Command Execution**: The appropriate radio control function is called based on the opcode
6. **Response Generation**: Some commands generate responses that are sent back to the host

The `commandTaskFunction` implements a large switch statement that handles each command type with specific payload parsing and parameter validation.

Sources: [fw/CommandTask.c:59-221]()

## Base64 Encoding/Decoding

The base64 encoding/decoding is used to ensure reliable transmission of binary data over UART:

1. **Encoding**: Converts binary data to a printable ASCII format
2. **Decoding**: Converts the ASCII format back to binary
3. **Error Detection**: The decoder can detect invalid base64 characters or improper formatting
4. **CRLF Termination**: All messages are terminated with CRLF for synchronization

Sources: [fw/base64.c:34-67](), [fw/base64.c:69-114](), [fw/messenger.c:127-149]()

## Example Command Handling

Let's examine how a specific command is processed, using `COMMAND_SETCHANAAPHY` as an example:

1. Host sends a command to set channel 37, access address 0x8E89BED6, PHY mode 1M, and CRC init 0x555555
2. The command is base64 encoded and sent over UART
3. `messenger_recv()` receives and decodes the message
4. `commandTaskFunction` identifies the opcode as 0x10 (COMMAND_SETCHANAAPHY)
5. The function validates the payload length (must be 12 bytes)
6. It extracts the channel (37), access address (0x8E89BED6), PHY mode (PHY_1M), and CRC init (0x555555)
7. It calls `setChanAAPHYCRCI()` with these parameters to configure the radio

Sources: [fw/CommandTask.c:74-80]()

## Integration with Radio Operations

The Command Processing system integrates with the RadioTask (see [RadioTask](#2.1)) to control the radio hardware:

```mermaid
flowchart TB
    subgraph "Command Processing"
        CmdTask["CommandTask"]
        CmdSwitch["Command Switch Statement"]
    end
    
    subgraph "Radio Control"
        RadioOps["Radio Operations"]
        RadioTask["RadioTask"]
        RadioWrapper["RadioWrapper"]
    end
    
    subgraph "Supporting Components"
        TXQueue["TXQueue"]
        PacketTask["PacketTask"]
        AuxAdv["AuxAdvScheduler"]
    end
    
    CmdTask -->|"Process commands"| CmdSwitch
    CmdSwitch -->|"setChanAAPHYCRCI()"| RadioOps
    CmdSwitch -->|"pauseAfterSniffDone()"| RadioOps
    CmdSwitch -->|"advHopSeekMode()"| RadioOps
    CmdSwitch -->|"setFollowConnections()"| RadioOps
    
    RadioOps -->|"Configure"| RadioTask
    RadioTask -->|"Control"| RadioWrapper
    
    CmdSwitch -->|"TXQueue_insert()"| TXQueue
    TXQueue -->|"Packets to transmit"| RadioTask
    
    RadioTask -->|"Received packets"| PacketTask
```

The Command Processing system interacts with various other components of the firmware to control the BLE radio's behavior, including:

1. **RadioTask**: For configuring sniffing parameters, channel hopping, and connection following
2. **TXQueue**: For scheduling packet transmissions
3. **PacketTask**: For handling received packets
4. **AuxAdvScheduler**: For scheduling the capture of auxiliary advertisement packets

Sources: [fw/CommandTask.c:72-219]()

## Summary

The Command Processing system in Sniffle provides a flexible interface for controlling the BLE sniffer from the host computer. It receives commands over UART, processes them according to their opcode, and executes the appropriate radio operations. This system enables all the key capabilities of Sniffle, including scanning for advertisers, following connections, transmitting packets, and filtering captured traffic.

---

# Page: Packet Processing

# Packet Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/PacketTask.c](fw/PacketTask.c)
- [fw/PacketTask.h](fw/PacketTask.h)
- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [fw/debug.c](fw/debug.c)
- [fw/debug.h](fw/debug.h)
- [fw/messenger.h](fw/messenger.h)

</details>



This page details the packet processing subsystem within the Sniffle firmware, which handles the capture, filtering, and transmission of Bluetooth Low Energy (BLE) packets. It covers how packets flow from the radio hardware to the host computer, the packet structure, filtering mechanisms, and special message types.

For information on RadioTask and how it controls the radio state machine, see [RadioTask](#2.1). For details on how commands from the host are processed, see [Command Processing](#2.2).

## Packet Flow Overview

In Sniffle, packet processing follows a multi-stage pipeline from radio hardware capture to host computer delivery. The following diagram illustrates this flow:

```mermaid
flowchart LR
    subgraph "RF Environment"
        RF["Bluetooth\nRadio Signals"]
    end
    
    subgraph "RadioWrapper"
        RW["recvFrames()"]
    end
    
    subgraph "RadioTask"
        RT["reactToPDU()"]
    end
    
    subgraph "PacketTask"
        IP["indicatePacket()"]
        Q["Packet Queue"]
        SP["sendPacket()"]
    end
    
    subgraph "messenger"
        MS["messenger_send()"]
    end
    
    RF --> RW
    RW -->|"BLE_Frame"| IP
    IP -->|"Valid packets"| RT
    IP -->|"Queue packets"| Q
    Q -->|"Semaphore"| SP
    SP -->|"Formatted message"| MS
```

Sources: [fw/RadioTask.c:641-890](), [fw/PacketTask.c:213-260](), [fw/PacketTask.c:107-190]()

The key components in this flow are:

1. **RadioWrapper**: Interfaces with the radio hardware to capture BLE packets
2. **PacketTask**: Processes received packets, applies filters, and queues them for transmission
3. **RadioTask**: Interprets packet content and updates radio state accordingly
4. **messenger**: Formats and sends packets to the host computer

## Packet Task Implementation

The PacketTask is implemented as a dedicated RTOS task that manages packet processing and transmission to the host computer.

```mermaid
classDiagram
    class BLE_Frame {
        +uint8_t* pData
        +uint16_t length
        +int8_t rssi
        +uint32_t timestamp
        +uint8_t channel
        +uint8_t phy
        +uint8_t direction
        +uint16_t eventCtr
        +bool crcError
    }
    
    class PacketTask {
        -Task_Struct packetTask
        -Semaphore_Handle packetAvailSem
        -atomic_uint queue_head
        -atomic_uint queue_tail
        -BLE_Frame s_frames[]
        +void indicatePacket(BLE_Frame*)
        +void setMinRssi(int8_t)
        +void setMacFilt(bool, uint8_t*)
        +void setRpaFilt(bool, void*)
        -void sendPacket(BLE_Frame*)
        -bool macFilterCheck(BLE_Frame*)
    }
```

Sources: [fw/PacketTask.c:42-75](), [fw/PacketTask.h:7-37]()

### Key Features of Packet Processing

1. **Thread-safe Packet Queue**: Implemented using atomic operations for producer-consumer pattern
2. **Flexible Filtering**: Supports RSSI, MAC address, and Resolvable Private Address (RPA) filtering
3. **Message Formatting**: Converts BLE frames into message formats suitable for host consumption
4. **LED Indication**: Provides visual feedback of packet reception via an activity LED

## Packet Filtering

Packet filtering is handled primarily by the `indicatePacket()` function in PacketTask, which applies various filters before queueing packets for transmission.

```mermaid
flowchart TD
    START["indicatePacket()"] --> SPECIAL{"Channel >= 40?"}
    
    SPECIAL -->|"Yes\n(Special msg)"| QUEUE["Queue packet"]
    
    SPECIAL -->|"No\n(BLE packet)"| DATASTATE{"In data state?"}
    
    DATASTATE -->|"Yes\n(Connection)"| REACT["Call reactToPDU()"]
    
    DATASTATE -->|"No\n(Advertising)"| RSSI{"RSSI >= minRssi?"}
    
    RSSI -->|"No"| DISCARD1["Discard packet"]
    RSSI -->|"Yes"| MAC{"MAC filter\nenabled?"}
    
    MAC -->|"No"| REACT
    MAC -->|"Yes"| MACCHECK{"Address matches\nfilter?"}
    
    MACCHECK -->|"No"| DISCARD2["Discard packet"]
    MACCHECK -->|"Yes"| REACT
    
    REACT --> CRC{"CRC error?"}
    CRC -->|"No"| PROCESS["Process PDU"]
    CRC -->|"Yes"| QUEUE
    
    PROCESS --> QUEUE
    
    QUEUE --> END["End"]
```

Sources: [fw/PacketTask.c:213-260](), [fw/PacketTask.c:262-354]()

### Filtering Methods

1. **RSSI Filtering**: Packets below a configurable RSSI threshold are discarded
   ```c
   // RSSI filtering
   if (frame->rssi < minRssi)
       return;
   ```

2. **MAC Address Filtering**: Only packets from specified Bluetooth addresses are processed
   ```c
   // MAC filtering
   if (!macFilterCheck(frame))
       return;
   ```

3. **RPA Filtering**: Filters based on Identity Resolving Key (IRK) for resolvable private addresses
   ```c
   return isRandom && rpa_match(targIrk, mac);
   ```

## Packet Queue and Processing

The packet queue is implemented as a circular buffer with atomic operations for thread safety.

```mermaid
flowchart LR
    subgraph "Producer"
        IP["indicatePacket()"]
    end
    
    subgraph "Queue"
        QB["Circular Buffer\n(size 8)"]
        QH["queue_head\n(atomic)"]
        QT["queue_tail\n(atomic)"]
    end
    
    subgraph "Consumer"
        PT["packetTaskFunction()"]
        S["Semaphore"]
    end
    
    IP -->|"Add packet"| QB
    IP -->|"Increment"| QH
    IP -->|"Signal"| S
    S -->|"Wake up"| PT
    PT -->|"Take packet"| QB
    PT -->|"Increment"| QT
```

Sources: [fw/PacketTask.c:70-74](), [fw/PacketTask.c:192-211](), [fw/PacketTask.c:213-260]()

Key implementation details:
- Fixed-size circular buffer of 8 entries
- Atomic operations for thread-safe queue management
- Semaphore for signaling between producer and consumer
- LED indication of packet processing activity

## Message Formatting

Packets are formatted into different message types before being sent to the host computer:

```mermaid
flowchart TD
    START["sendPacket()"] --> CHECK{"Check message\nchannel"}
    
    CHECK -->|"MSGCHAN_DEBUG"| DEBUG["Format debug message"]
    CHECK -->|"MSGCHAN_MARKER"| MARKER["Format marker message"]
    CHECK -->|"MSGCHAN_STATE"| STATE["Format state message"]
    CHECK -->|"MSGCHAN_MEASURE"| MEASURE["Format measurement message"]
    CHECK -->|"BLE channel"| BLE["Format BLE frame message"]
    
    DEBUG --> SEND["messenger_send()"]
    MARKER --> SEND
    STATE --> SEND
    MEASURE --> SEND
    BLE --> SEND
    
    SEND --> END["End"]
```

Sources: [fw/PacketTask.c:107-190](), [fw/messenger.h:7-24]()

### Message Types

| Message Type | Value | Purpose | Contents |
|--------------|-------|---------|----------|
| MESSAGE_BLEFRAME | 0x10 | BLE packet data | Timestamp, length, CRC status, channel, PHY, RSSI, packet data |
| MESSAGE_DEBUG | 0x11 | Debug messages | Text string |
| MESSAGE_MARKER | 0x12 | Time marker | Current timestamp plus marker data |
| MESSAGE_STATE | 0x13 | Radio state change | New state value |
| MESSAGE_MEASURE | 0x14 | Measurement data | Measurement type and value |

Each message type has a specific format designed to efficiently transmit the relevant information to the host.

## BLE Frame Structure

The core data structure used for packet handling is the `BLE_Frame` structure:

```mermaid
classDiagram
    class BLE_Frame {
        +uint8_t* pData
        +uint16_t length
        +int8_t rssi
        +uint32_t timestamp
        +uint8_t channel
        +uint8_t phy
        +uint8_t direction
        +uint16_t eventCtr
        +bool crcError
    }
```

Sources: [fw/RadioWrapper.h]() (implied from usage in code)

Key fields explanation:
- **pData**: Pointer to the packet payload data
- **length**: Length of the packet payload
- **rssi**: Received Signal Strength Indicator value
- **timestamp**: 4MHz radio tick count when packet was received
- **channel**: BLE channel number (0-39) or special message channel (≥40)
- **phy**: Physical layer mode (1M, 2M, Coded S=8, Coded S=2)
- **direction**: Packet direction (0: peripheral to central, 1: central to peripheral)
- **eventCtr**: Connection event counter for data channel packets
- **crcError**: Flag indicating if CRC check failed

## Packet Processing Side Effects

When a packet is received, beyond forwarding it to the host, the system also performs protocol analysis through `reactToPDU()`. This function interprets the packet content and performs actions based on packet type:

1. **Advertising PDUs**: Update advertisement tracking state, schedule channel hopping
2. **Data PDUs**: Update connection parameters, track interval timing
3. **Connection Requests**: Set up connection parameters for following a connection
4. **Extended Advertising PDUs**: Schedule secondary channel monitoring

This processing allows Sniffle to track and follow BLE connections even with limited information about the connection parameters.

Sources: [fw/RadioTask.c:641-890]()

## Debug and Special Messages

For internal diagnostics and host communication, Sniffle provides several special message types:

```mermaid
flowchart LR
    subgraph "Debug Functions"
        DP["dprintf()"]
    end
    
    subgraph "Radio Task"
        SM["sendMarker()"]
        STC["stateTransition()"]
    end
    
    subgraph "Special Messages"
        DM["Debug Messages\nMSGCHAN_DEBUG"]
        MM["Marker Messages\nMSGCHAN_MARKER"]
        SM2["State Messages\nMSGCHAN_STATE"]
        MSM["Measurement Messages\nMSGCHAN_MEASURE"]
    end
    
    DP -->|"Creates"| DM
    SM -->|"Creates"| MM
    STC -->|"Creates"| SM2
    
    DM --> IP["indicatePacket()"]
    MM --> IP
    SM2 --> IP
    MSM --> IP
```

Sources: [fw/debug.c:12-32](), [fw/RadioTask.c:202-220]()

These special messages use the same packet processing pipeline as regular BLE packets but with special channel values to distinguish them from normal BLE packets.

## Summary

The packet processing subsystem in Sniffle handles the journey of BLE packets from radio capture to host computer delivery. It provides flexible filtering, efficient queuing, and appropriate message formatting to support the sniffer's functionality. By understanding this subsystem, developers can better utilize Sniffle's capabilities for BLE protocol analysis and debugging.

---

# Page: Supporting Components

# Supporting Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/AuxAdvScheduler.c](fw/AuxAdvScheduler.c)
- [fw/AuxAdvScheduler.h](fw/AuxAdvScheduler.h)
- [fw/DelayHopTrigger.c](fw/DelayHopTrigger.c)
- [fw/DelayHopTrigger.h](fw/DelayHopTrigger.h)
- [fw/DelayStopTrigger.c](fw/DelayStopTrigger.c)
- [fw/DelayStopTrigger.h](fw/DelayStopTrigger.h)
- [fw/RFQueue.c](fw/RFQueue.c)
- [fw/TXQueue.c](fw/TXQueue.c)
- [fw/TXQueue.h](fw/TXQueue.h)
- [fw/main.c](fw/main.c)
- [fw/sniffle_overrides.h](fw/sniffle_overrides.h)

</details>



This document details the auxiliary components in the Sniffle firmware that support the main tasks (RadioTask, CommandTask, and PacketTask). These components handle timing operations, event scheduling, and data queues, providing critical infrastructure for Bluetooth Low Energy (BLE) sniffing operations. For information about the main tasks, see [RadioTask](#2.1), [Command Processing](#2.2), and [Packet Processing](#2.3).

## Overview of Supporting Components

The Sniffle firmware includes several supporting components that augment the primary tasks:

1. **Timing Triggers** - Components that schedule delayed operations for critical BLE timing requirements
2. **Packet Transmission Queue** - A buffer system for managing outgoing packets
3. **Auxiliary Advertising Scheduler** - A component that manages the timing of auxiliary advertising events

These supporting components work together to enable precise timing control, efficient data handling, and proper scheduling of BLE operations.

```mermaid
graph TD
    subgraph "Sniffle Firmware Supporting Components"
        TXQ["TXQueue"]
        AAS["AuxAdvScheduler"]
        DHT["DelayHopTrigger"]
        DST["DelayStopTrigger"]
        RFQ["RFQueue"]
    end
    
    subgraph "Main Components"
        RT["RadioTask"]
        CT["CommandTask"]
        PT["PacketTask"]
    end
    
    CT -->|"Inserts packets"| TXQ
    RT -->|"Takes packets"| TXQ
    RT -->|"Uses for aux events"| AAS
    RT -->|"Triggers delayed hops"| DHT
    RT -->|"Triggers delayed stops"| DST
    RT -->|"Uses"| RFQ
    
    DHT -->|"Triggers"| RT
    DST -->|"Stops"| RT
    AAS -->|"Provides channel/PHY"| RT
```

Sources: [fw/main.c:18-22](), [fw/TXQueue.c:44-68](), [fw/DelayHopTrigger.c:39-50](), [fw/DelayStopTrigger.c:39-60](), [fw/AuxAdvScheduler.c:152-162]()

## Timing Triggers

Timing control is critical for BLE operations, especially when following connections or capturing auxiliary advertising packets. Sniffle implements two timing trigger components:

### DelayHopTrigger

The DelayHopTrigger component provides a mechanism to trigger channel hopping operations after a precise delay. This is crucial for BLE advertising and connection events that operate on specific timing intervals.

```mermaid
sequenceDiagram
    participant RT as RadioTask
    participant DHT as DelayHopTrigger
    participant Clock as ClockP (TI-RTOS)
    participant RW as RadioWrapper

    RT->>DHT: DelayHopTrigger_trig(delay_us)
    alt delay_us == 0
        DHT->>RW: RadioWrapper_trigAdv3()
    else delay_us > 0
        DHT->>Clock: ClockP_setTimeout()
        DHT->>Clock: ClockP_start()
        Note over DHT: Store target_ticks
        Clock-->>DHT: delay_tick callback
        DHT->>RW: RadioWrapper_trigAdv3()
    end
    
    RT->>DHT: DelayHopTrigger_postpone(delay_us)
    alt trig_pending == true
        DHT->>Clock: ClockP_stop()
        Note over DHT: Recalculate timing
        DHT->>Clock: ClockP_setTimeout()
        DHT->>Clock: ClockP_start()
    end
```

Sources: [fw/DelayHopTrigger.c:39-63](), [fw/DelayHopTrigger.h:12-15]()

### DelayStopTrigger

Similar to DelayHopTrigger, the DelayStopTrigger component allows for stopping radio operations after a specific delay. This is useful for managing power consumption and resource allocation.

```mermaid
sequenceDiagram
    participant RT as RadioTask
    participant DST as DelayStopTrigger
    participant Clock as ClockP (TI-RTOS)
    participant RW as RadioWrapper

    RT->>DST: DelayStopTrigger_trig(delay_us)
    alt delay_us == 0
        alt trig_pending == true
            DST->>Clock: ClockP_stop()
            Note over DST: Set trig_pending = false
        end
        DST->>RW: RadioWrapper_stop()
    else delay_us > 0
        Note over DST: Calculate new_target_ticks
        alt trig_pending and too_far_in_future
            Note over DST: Return (don't postpone a stop)
        else
            DST->>Clock: ClockP_stop()
            DST->>Clock: ClockP_setTimeout()
            DST->>Clock: ClockP_start()
            Note over DST: Update target_ticks
        end
        Clock-->>DST: delay_tick callback
        DST->>RW: RadioWrapper_stop()
    end
```

Sources: [fw/DelayStopTrigger.c:39-66](), [fw/DelayStopTrigger.h:12-14]()

Both delay trigger components are initialized at system startup in the `main.c` file. They use TI-RTOS Clock facilities to schedule callbacks after precise timing intervals.

## Packet Transmission Queue (TXQueue)

The TXQueue component manages outgoing BLE packets, providing a buffer between the CommandTask (which generates packets) and the RadioTask (which transmits them). It uses a circular buffer design to efficiently handle packets in a first-in-first-out (FIFO) manner.

```mermaid
classDiagram
    class TXQueue {
        +TXQueue_init()
        +TXQueue_insert(len, llid, data, eventCtr)
        +TXQueue_take(pRFQueue)
        +TXQueue_flush(numEntries)
        -queue_head
        -queue_tail
        -packet_buf[]
        -queue_entries[]
    }
    
    class CommandTask {
        +insert packets
    }
    
    class RadioTask {
        +take packets
        +flush queue
    }
    
    CommandTask --> TXQueue : inserts packets
    RadioTask --> TXQueue : takes/flushes packets
```

The queue is implemented as a circular buffer with a fixed size of 8 entries (defined as `TX_QUEUE_SIZE`). Each entry can hold up to 258 bytes (255 data bytes + 1 header byte for LLID + 2 bytes for event counter).

Key functions:
- `TXQueue_init()`: Initializes the queue structure
- `TXQueue_insert()`: Adds a packet to the queue (called by CommandTask)
- `TXQueue_take()`: Moves packets from the TXQueue to an RF queue for transmission (called by RadioTask)
- `TXQueue_flush()`: Releases processed entries (called by RadioTask)

```mermaid
graph LR
    subgraph "TXQueue Internal Structure"
        QB["packet_buf[PACKET_SIZE*TX_QUEUE_SIZE]"]
        QE["queue_entries[TX_QUEUE_SIZE]"]
        QH["queue_head (insert here)"]
        QT["queue_tail (take from here)"]
    end
    
    CT["CommandTask"] -->|"TXQueue_insert()"| QH
    QH -->|"points to"| QE
    QE -->|"points to"| QB
    QT -->|"points to"| QE
    RT["RadioTask"] -->|"TXQueue_take()"| QT
    RT -->|"TXQueue_flush()"| QT
```

Sources: [fw/TXQueue.c:1-105](), [fw/TXQueue.h:10-22]()

## Auxiliary Advertising Scheduler (AuxAdvScheduler)

The AuxAdvScheduler manages the timing of auxiliary advertising events in BLE. BLE 5.0 introduced extended advertising, which can include auxiliary advertising packets on different channels and with different PHY modes. The AuxAdvScheduler helps the RadioTask determine when and on which channel to listen for these auxiliary packets.

```mermaid
classDiagram
    class AuxAdvScheduler {
        +AuxAdvScheduler_insert(chan, phy, radio_time, duration)
        +AuxAdvScheduler_next(radio_time, chan, phy)
        +AuxAdvScheduler_reset()
        -aux_events[]
        -num_aux_events
    }
    
    class AuxSchedInfo {
        +uint8_t chan
        +PHY_Mode phy
        +uint32_t radio_time
        +uint32_t duration
    }
    
    class RadioTask {
        +schedule aux events
        +query next event
    }
    
    AuxAdvScheduler --> AuxSchedInfo : contains
    RadioTask --> AuxAdvScheduler : uses
```

The scheduler maintains a list of upcoming auxiliary advertising events, sorted by start time. It can handle up to 8 events (defined as `MAX_AUX_EVENTS`) and includes sophisticated logic to handle overlap between events.

Key functions:
- `AuxAdvScheduler_insert()`: Adds a new auxiliary event to the schedule
- `AuxAdvScheduler_next()`: Determines the next channel and PHY mode to use at a given time
- `AuxAdvScheduler_reset()`: Clears all scheduled events

The scheduler implements sophisticated algorithms for handling event overlap situations, including:
- Deduplication of events on the same channel/PHY
- Extension of event duration when overlapping events are detected
- Prioritization of the most recently started event when multiple are active

```mermaid
graph TD
    subgraph "Auxiliary Event Flow"
        RTA["RadioTask (Adv PDU processing)"]
        RT["RadioTask (main loop)"]
        AAS["AuxAdvScheduler"]
        RE["Radio Event"]
    end
    
    RTA -->|"Detects AUX_ADV_IND"| AAS
    AAS -->|"AuxAdvScheduler_insert(chan, phy, time, duration)"| AAS
    RT -->|"AuxAdvScheduler_next(current_time, &chan, &phy)"| AAS
    AAS -->|"Returns next channel/PHY to use"| RT
    RT -->|"Configures radio for aux event"| RE
```

Sources: [fw/AuxAdvScheduler.c:1-229](), [fw/AuxAdvScheduler.h:10-19]()

## Integration with Main Components

The supporting components integrate with the primary tasks to enable efficient BLE sniffing operations. Below is a diagram showing how these components fit into the overall firmware architecture:

```mermaid
graph TD
    subgraph "Main Tasks"
        RT["RadioTask"]
        CT["CommandTask"]
        PT["PacketTask"]
    end
    
    subgraph "Supporting Components"
        TXQ["TXQueue"]
        AAS["AuxAdvScheduler"]
        DHT["DelayHopTrigger"]
        DST["DelayStopTrigger"]
    end
    
    subgraph "Hardware Abstraction"
        RW["RadioWrapper"]
    end
    
    CT -->|"Receives commands"| TXQ
    RT -->|"Takes packets from"| TXQ
    RT -->|"Manages events with"| AAS
    RT -->|"Schedules hops with"| DHT
    RT -->|"Controls radio stop with"| DST
    
    DHT -->|"Triggers"| RW
    DST -->|"Stops"| RW
    RT -->|"Controls"| RW
    
    RW -->|"Sends data to"| PT
```

### Execution Flow with Supporting Components

Here's a simplified sequence diagram showing how the supporting components are used in typical BLE sniffing operations:

```mermaid
sequenceDiagram
    participant CT as CommandTask
    participant RT as RadioTask
    participant TXQ as TXQueue
    participant AAS as AuxAdvScheduler
    participant DHT as DelayHopTrigger
    participant DST as DelayStopTrigger
    participant RW as RadioWrapper
    
    Note over RT: Sniffing BLE advertising
    RT->>RW: Configure for advertising channels
    
    Note over RT: Detect extended advertising
    RT->>AAS: AuxAdvScheduler_insert(chan, phy, time, duration)
    RT->>DHT: DelayHopTrigger_trig(time_to_aux_adv)
    DHT-->>RW: After delay, trigger hop to aux channel
    
    Note over RT: Processing command from host
    CT->>TXQ: TXQueue_insert(len, llid, data, eventCtr)
    RT->>TXQ: TXQueue_take(rfQueue)
    RT->>RW: Transmit packets from queue
    RT->>TXQ: TXQueue_flush(numEntries)
    
    Note over RT: Stopping operations
    RT->>DST: DelayStopTrigger_trig(delay_us)
    DST-->>RW: After delay, stop radio operations
```

Sources: [fw/main.c:18-40](), [fw/AuxAdvScheduler.c:152-223](), [fw/TXQueue.c:44-104](), [fw/DelayHopTrigger.c:39-50](), [fw/DelayStopTrigger.c:39-60]()

## Summary

The supporting components of the Sniffle firmware provide essential functions for timing control, packet queuing, and event scheduling. These components work together with the main tasks to enable sophisticated BLE sniffing capabilities:

1. **Timing Triggers** (DelayHopTrigger and DelayStopTrigger) enable precise timing control for BLE operations.
2. **TXQueue** efficiently manages outgoing packets between CommandTask and RadioTask.
3. **AuxAdvScheduler** tracks and schedules auxiliary advertising events, critical for BLE 5.0 extended advertising.

These components contribute significantly to Sniffle's ability to capture, follow, and analyze BLE communications across various protocols and connection types.

---

# Page: Python Client Architecture

# Python Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_cli/scanner.py](python_cli/scanner.py)
- [python_cli/sniff_receiver.py](python_cli/sniff_receiver.py)
- [python_cli/sniffle/constants.py](python_cli/sniffle/constants.py)
- [python_cli/sniffle/decoder_state.py](python_cli/sniffle/decoder_state.py)
- [python_cli/sniffle/sdr_utils.py](python_cli/sniffle/sdr_utils.py)
- [python_cli/sniffle/sniffle_hw.py](python_cli/sniffle/sniffle_hw.py)
- [python_cli/sniffle/sniffle_sdr.py](python_cli/sniffle/sniffle_sdr.py)
- [python_cli/sniffle/whitening_ble.py](python_cli/sniffle/whitening_ble.py)

</details>



## Purpose and Scope

This document describes the architecture of the Sniffle Python client, which interfaces with Sniffle hardware to capture, decode, and analyze Bluetooth Low Energy (BLE) traffic. It covers the core hardware interfaces, packet decoding mechanisms, and command-line utilities provided by the Python client. For information about the firmware that runs on the hardware devices, see [Firmware Architecture](#2).

## High-Level Architecture Overview

The Python client architecture consists of several key components that work together to provide BLE sniffing functionality:

```mermaid
flowchart TB
    subgraph "Hardware Interfaces"
        SniffleHW["SniffleHW\nSerial interface to hardware"]
        SniffleSDR["SniffleSDR\nSoftware-Defined Radio interface"]
    end
    
    subgraph "Core Libraries"
        PacketDecoder["PacketDecoder\nParse raw BLE packets"]
        PcapWriter["PCAP Writer\nExport captured packets"]
        AdvDataDecoder["Advertisement Data Decoder\nParse advertisement fields"]
    end
    
    subgraph "Command Line Applications"
        SniffReceiver["sniff_receiver.py\nCapture and analyze BLE traffic"]
        Scanner["scanner.py\nActive BLE device scanner"]
        WiresharkPlugin["Wireshark extcap plugin"]
    end
    
    Hardware["Sniffle Hardware\nor SDR Device"]
    Wireshark["Wireshark"]
    PCAP["PCAP Files"]
    
    Hardware <--> SniffleHW
    Hardware <--> SniffleSDR
    
    SniffleHW --> PacketDecoder
    SniffleSDR --> PacketDecoder
    
    PacketDecoder --> AdvDataDecoder
    PacketDecoder --> PcapWriter
    
    SniffReceiver --> SniffleHW
    SniffReceiver --> SniffleSDR
    SniffReceiver --> PcapWriter
    
    Scanner --> SniffleHW
    Scanner --> PacketDecoder
    
    WiresharkPlugin --> SniffleHW
    PcapWriter --> PCAP
    PCAP --> Wireshark
    WiresharkPlugin --> Wireshark
```

Sources: [python_cli/sniffle/sniffle_hw.py:101-505](), [python_cli/sniffle/sniffle_sdr.py:116-173](), [python_cli/sniff_receiver.py:24-75](), [python_cli/scanner.py:48-72]()

## Hardware Interface Components

The hardware interfaces are the foundation of the Python client, providing communication with physical BLE sniffing hardware or Software-Defined Radio alternatives.

```mermaid
classDiagram
    class SniffleHW {
        +decoder_state: SniffleDecoderState
        +ser: Serial
        +cmd_chan_aa_phy()
        +cmd_rssi()
        +cmd_mac()
        +cmd_follow()
        +cmd_auxadv()
        +recv_and_decode()
        +setup_sniffer()
        +mark_and_flush()
        +cancel_recv()
    }
    
    class SniffleSDR {
        +decoder_state: SniffleDecoderState
        +pktq: Queue
        +chan_processors: List
        +cmd_chan_aa_phy()
        +cmd_rssi()
        +cmd_mac()
        +recv_and_decode()
        +setup_sniffer()
        +mark_and_flush()
        +cancel_recv()
    }
    
    SniffleSDR <|-- SniffleSoapySDR
    SniffleSDR <|-- SniffleFileSDR
    
    class SniffleSoapySDR {
        +sdr: SoapyDevice
        +source_start()
        +source_stop()
        +source_read()
    }
    
    class SniffleFileSDR {
        +file: File
        +source_read()
    }
    
    class ChannelProcessor {
        +chan: int
        +fs: float
        +feed()
        +process_pkt()
    }
    
    SniffleSDR --> ChannelProcessor: uses
```

Sources: [python_cli/sniffle/sniffle_hw.py:101-155](), [python_cli/sniffle/sniffle_sdr.py:116-148](), [python_cli/sniffle/sniffle_sdr.py:390-449](), [python_cli/sniffle/sniffle_sdr.py:450-462]()

### SniffleHW

The `SniffleHW` class provides the primary interface to physical Sniffle hardware through a serial port. It handles:

- Command transmission to configure the hardware
- Packet reception and decoding
- Connection following
- Advertisement scanning 
- Hardware auto-detection for multiple supported devices

Communication with the hardware follows a simple command-response pattern, where base64-encoded commands are sent over serial and responses are received as packets or status messages.

Sources: [python_cli/sniffle/sniffle_hw.py:101-505]()

### SniffleSDR

The `SniffleSDR` class provides an alternative interface using Software-Defined Radio hardware for BLE packet capture. It offers the same function call interface as `SniffleHW` but uses completely different hardware. It supports:

- Multiple receiver modes based on hardware capabilities
- Sample rate management
- Frequency selection based on BLE channels
- Channel processing for decoding BLE packets

The SDR interface processes raw samples through signal processing techniques to extract BLE packets, requiring more computational resources but potentially offering more flexibility.

Sources: [python_cli/sniffle/sniffle_sdr.py:116-388](), [python_cli/sniffle/sniffle_sdr.py:54-114]()

## Packet Processing Flow

The packet processing system is responsible for converting raw BLE radio data into structured packet objects that can be analyzed.

```mermaid
flowchart LR
    Radio["Radio Data\n(Serial or SDR)"] --> RawPacket["Raw Packet Data"]
    
    RawPacket --> PacketMessage["PacketMessage\nLow-level packet container"]
    
    PacketMessage --> DPacketMessage["DPacketMessage.decode()\nDecode packet type"]
    
    DPacketMessage --> AdvMessage["Advertisement Messages\n(AdvaMessage, AdvDirectIndMessage, etc.)"]
    DPacketMessage --> DataMessage["Data Messages\nConnection data"]
    
    AdvMessage --> AdvDataDecoder["Advertisement Data Decoder\nDecode payload fields"]
    
    PacketMessage --> PcapWriter["PCAP Writer\nWrite to Wireshark format"]
```

Sources: [python_cli/sniffle/sniffle_hw.py:382-392](), [python_cli/sniffle/sniffle_sdr.py:246-272](), [python_cli/sniff_receiver.py:149-170]()

### Packet Decoding Process

The packet decoding process follows these steps:

1. Raw data is received from the hardware interface (`SniffleHW` or `SniffleSDR`)
2. For hardware interface, packets come pre-formatted; for SDR, they must be extracted from raw samples
3. Basic packets are parsed into `PacketMessage` objects containing metadata and payload
4. `PacketMessage` objects are decoded into specific packet types based on BLE protocol specifications
5. For advertisements, the payload is further decoded to extract advertisement data fields

The `SniffleDecoderState` class maintains contextual information needed for decoding, including:
- Current access address and CRC initialization values
- Timestamp handling
- State tracking for multi-part transmissions (like extended advertisements)

Sources: [python_cli/sniffle/decoder_state.py:9-38](), [python_cli/sniffle/sniffle_hw.py:382-410](), [python_cli/sniffle/sniffle_sdr.py:48-52]()

## Command and Control Flow

The command and control flow manages how the Python client configures and controls the hardware.

```mermaid
sequenceDiagram
    participant CLI as "CLI Tool (sniff_receiver.py)"
    participant HW as "SniffleHW / SniffleSDR"
    participant Firmware as "Sniffle Firmware"
    participant Decoder as "Packet Decoder"
    
    CLI->>HW: setup_sniffer(mode, chan, ...)
    activate HW
    HW->>HW: Configure parameters
    HW->>Firmware: Send commands (cmd_*)
    deactivate HW
    
    CLI->>HW: mark_and_flush()
    HW->>Firmware: Send marker command
    Firmware-->>HW: Return marker
    
    loop Packet Reception
        CLI->>HW: recv_and_decode()
        activate HW
        HW->>Firmware: Await packet
        Firmware-->>HW: Send packet
        HW->>Decoder: Decode packet
        Decoder-->>HW: Return decoded packet
        HW-->>CLI: Return result
        deactivate HW
        
        CLI->>CLI: process_packet()
    end
    
    CLI->>HW: cancel_recv()
    HW->>Firmware: Cancel reception
```

Sources: [python_cli/sniff_receiver.py:73-129](), [python_cli/sniffle/sniffle_hw.py:444-505](), [python_cli/sniffle/sniffle_sdr.py:295-341]()

### Hardware Configuration Commands

The client libraries provide a rich set of commands to configure the sniffer hardware:

| Command | Purpose |
|---------|---------|
| `cmd_chan_aa_phy` | Set channel, access address, and PHY mode |
| `cmd_rssi` | Set minimum RSSI filter threshold |
| `cmd_mac` | Set MAC address filter |
| `cmd_irk` | Set Identity Resolving Key for RPA resolution |
| `cmd_follow` | Enable/disable connection following |
| `cmd_auxadv` | Enable/disable extended advertising |
| `cmd_scan` | Enable active scanning mode |
| `cmd_advertise` | Configure advertisement transmission |

These commands are wrapped in a higher-level `setup_sniffer()` method that configures multiple aspects of the sniffer in a single call.

Sources: [python_cli/sniffle/sniffle_hw.py:131-316](), [python_cli/sniffle/sniffle_hw.py:444-505](), [python_cli/sniffle/sniffle_sdr.py:177-341]()

## Command Line Applications

The Python client includes several command-line applications that provide practical tools for BLE analysis.

### sniff_receiver.py

The `sniff_receiver.py` tool is the primary interface for capturing and analyzing BLE traffic. It provides:

- Passive sniffing of BLE advertisements
- Active scanning for BLE devices
- Connection following to monitor BLE connections
- Filtering by MAC address, IRK, RSSI, or advertisement content
- PCAP export for Wireshark analysis
- Support for extended advertising and coded PHY
- Advertisement data decoding

Usage example:
```
./sniff_receiver.py -c 37 -r -60 -e -d -o capture.pcap
```

Sources: [python_cli/sniff_receiver.py:24-148]()

### scanner.py

The `scanner.py` tool provides active scanning functionality to discover BLE devices and their capabilities:

- Sends scan requests to devices to obtain more information
- Displays a summary of discovered devices
- Records both advertisements and scan responses
- Tracks signal strength (RSSI) statistics
- Can export PCAP files

Usage example:
```
./scanner.py -c 38 -r -70 -d
```

Sources: [python_cli/scanner.py:48-156]()

## SDR Signal Processing

When using the SDR interface, additional signal processing is applied to extract BLE packets from raw radio samples.

```mermaid
flowchart TB
    subgraph "SDR Signal Processing"
        Samples["RF Samples"] --> Resampler["Resampler\nAdjust sample rate"]
        Resampler --> Channelizer["Channelizer\nSeparate BLE channels"]
        Channelizer --> FMDemod["FM Demodulator\nExtract digital signal"]
        FMDemod --> SyncDetector["Sync Detector\nFind packet boundaries"]
        SyncDetector --> PacketExtract["Packet Extraction\nExtract packet bytes"]
        PacketExtract --> Dewhitening["Dewhitening\nUndo BLE whitening"]
        Dewhitening --> CRCCheck["CRC Check\nValidate packet integrity"]
        CRCCheck --> Packet["BLE Packet\n_SDRPacket object"]
    end
    
    Packet --> PacketMessage["PacketMessage\nStandard packet format"]
```

Sources: [python_cli/sniffle/sniffle_sdr.py:165-272](), [python_cli/sniffle/sdr_utils.py:165-253](), [python_cli/sniffle/whitening_ble.py:5-36]()

Key signal processing components include:

1. **Resampling** - Adjust sample rate for BLE packet detection
2. **Channelization** - Separate multiple BLE channels from wideband capture
3. **FM Demodulation** - Extract digital signal from frequency-modulated carrier
4. **Sync Detection** - Find BLE packet boundaries using access address
5. **Packet Extraction** - Convert demodulated bits to byte sequences
6. **Dewhitening** - Remove whitening applied by BLE specification
7. **CRC Checking** - Validate packet integrity

Sources: [python_cli/sniffle/sdr_utils.py:155-191](), [python_cli/sniffle/sniffle_sdr.py:54-114]()

## Factory Method Pattern for Hardware Interface

The system uses a factory method pattern to create the appropriate hardware interface based on the provided parameters:

```mermaid
flowchart TD
    make_sniffle_hw["make_sniffle_hw()"] --> CheckPort{Check port\nparameter}
    
    CheckPort -->|"starts with 'rfnm'"| CreateSDR["Create SniffleSoapySDR\nSDR interface"]
    CheckPort -->|"starts with 'file:'"| CreateFile["Create SniffleFileSDR\nFile replay interface"]
    CheckPort -->|"regular serial port\nor auto-detect"| CreateHW["Create SniffleHW\nHardware interface"]
    
    CreateSDR --> ReturnInterface["Return interface object"]
    CreateFile --> ReturnInterface
    CreateHW --> ReturnInterface
```

This pattern allows client applications to use the same code regardless of the hardware interface type, simplifying application development and enabling flexible hardware options.

Sources: [python_cli/sniffle/sniffle_hw.py:83-99]()

## Summary

The Python Client Architecture provides a flexible system for BLE packet capture and analysis. It supports multiple hardware interfaces (direct serial connection or Software-Defined Radio), comprehensive packet decoding, and practical command-line tools. The architecture follows a modular design that separates hardware interfacing, packet processing, and application logic.

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_cli/advertiser.py](python_cli/advertiser.py)
- [python_cli/initiator.py](python_cli/initiator.py)
- [python_cli/reset.py](python_cli/reset.py)
- [python_cli/scanner.py](python_cli/scanner.py)
- [python_cli/sniff_receiver.py](python_cli/sniff_receiver.py)
- [python_cli/sniffle/crc_ble.py](python_cli/sniffle/crc_ble.py)
- [python_cli/uart_test.py](python_cli/uart_test.py)
- [python_cli/version_check.py](python_cli/version_check.py)

</details>



This page documents the Python command line tools provided by Sniffle for BLE packet capture, analysis, and device emulation. These tools interact with the Sniffle hardware to enable various BLE sniffing tasks, from passive monitoring to active device interactions.

For information about the underlying hardware interface that these tools use, see [Hardware Interface](#3.2). For integration with Wireshark, see [Wireshark Integration](#3.5).

## Tool Overview

Sniffle provides several command line tools that serve different purposes:

1. **Packet Capture Tools**
   - `sniff_receiver.py` - Main packet capture tool for sniffing BLE traffic
   - `scanner.py` - Specialized tool for scanning and cataloging BLE advertisers

2. **Device Emulation Tools**
   - `initiator.py` - Emulates a BLE central device to establish connections
   - `advertiser.py` - Emulates a BLE peripheral device to send advertisements

3. **Utility Tools**
   - `reset.py` - Resets the Sniffle firmware
   - `version_check.py` - Checks firmware version compatibility
   - `uart_test.py` - Tests communication with Sniffle hardware

```mermaid
flowchart TB
    subgraph "Sniffle Command Line Tools"
        subgraph "Packet Capture"
            SNR["sniff_receiver.py"]
            SCN["scanner.py"]
        end
        
        subgraph "Device Emulation"
            INI["initiator.py"]
            ADV["advertiser.py"]
        end
        
        subgraph "Utilities"
            RST["reset.py"]
            VER["version_check.py"]
            URT["uart_test.py"]
        end
    end
    
    HW["Sniffle Hardware"]
    PCAP["PCAP Files"]
    WIRE["Wireshark"]
    
    SNR -->|"Capture BLE traffic"| HW
    SCN -->|"Scan for devices"| HW
    INI -->|"Connect to devices"| HW
    ADV -->|"Send advertisements"| HW
    RST -->|"Reset firmware"| HW
    VER -->|"Check version"| HW
    URT -->|"Test communication"| HW
    
    SNR -->|"Export"| PCAP
    SCN -->|"Export"| PCAP
    PCAP -->|"Import"| WIRE
```

Sources: [python_cli/sniff_receiver.py](), [python_cli/scanner.py](), [python_cli/initiator.py](), [python_cli/advertiser.py](), [python_cli/reset.py](), [python_cli/version_check.py](), [python_cli/uart_test.py]()

## Common Architecture

All Sniffle CLI tools follow a common architecture pattern:

1. Parse command-line arguments
2. Establish connection with Sniffle hardware 
3. Configure the radio for the specific task
4. Process BLE packets in real-time
5. Output results to console and/or PCAP files

```mermaid
sequenceDiagram
    participant User
    participant CLITool as "CLI Tool"
    participant SniffleHW as "SniffleHW Class"
    participant Hardware as "Sniffle Hardware"
    participant Decoder as "Packet Decoder"
    participant PCAP as "PCAP Writer"
    
    User->>CLITool: Run with arguments
    CLITool->>SniffleHW: Create instance
    SniffleHW->>Hardware: Open serial connection
    CLITool->>SniffleHW: Configure (channel, mode, filters)
    SniffleHW->>Hardware: Send commands
    
    loop Packet Processing
        Hardware->>SniffleHW: Raw packet data
        SniffleHW->>Decoder: Decode packet
        Decoder->>CLITool: Decoded packet
        CLITool->>User: Display packet info
        CLITool->>PCAP: Write packet (if enabled)
    end
    
    User->>CLITool: Ctrl+C (interrupt)
    CLITool->>SniffleHW: Cancel receive
    SniffleHW->>Hardware: Reset/close
```

Sources: [python_cli/sniff_receiver.py:18-148](), [python_cli/scanner.py:15-154]()

## Main Sniffing Tools

### sniff_receiver.py

This is the primary BLE packet capture tool. It supports capturing advertisements, following connections, and filtering packets based on various criteria.

#### Key Features

- Capture advertisements on channels 37, 38, or 39
- Follow BLE connections after advertisement
- Filter by MAC address, IRK, or advertisement content
- Filter by RSSI threshold
- Support for BLE5 extended advertising
- Export to PCAP for Wireshark analysis
- Decode advertising data

#### Command Line Options

| Option | Description |
|--------|-------------|
| `-s`, `--serport` | Sniffer serial port name |
| `-b`, `--baudrate` | Sniffer serial port baud rate |
| `-c`, `--advchan` | Advertising channel (37, 38, or 39) |
| `-p`, `--pause` | Pause sniffer after disconnect |
| `-r`, `--rssi` | Filter packets by minimum RSSI |
| `-m`, `--mac` | Filter packets by advertiser MAC |
| `-i`, `--irk` | Filter packets by advertiser IRK |
| `-S`, `--string` | Filter for advertisements containing the specified string |
| `-a`, `--advonly` | Passive scanning, don't follow connections |
| `-A`, `--scan` | Active scanning, don't follow connections |
| `-e`, `--extadv` | Capture BT5 extended (auxiliary) advertising |
| `-H`, `--hop` | Hop primary advertising channels in extended mode |
| `-l`, `--longrange` | Use long range (coded) PHY for primary advertising |
| `-d`, `--decode` | Decode advertising data |
| `-o`, `--output` | PCAP output file name |

```mermaid
flowchart TD
    sniff["sniff_receiver.py"]
    
    sniff -->|"1. Parse arguments"| args["ArgumentParser"]
    args -->|"2. Create hardware interface"| hw["make_sniffle_hw()"]
    hw -->|"3. Configure sniffer"| setup["setup_sniffer()"]
    setup -->|"4. Begin packet capture"| loop["Main capture loop"]
    
    loop -->|"Process packet"| print["print_message()"]
    loop -->|"Write to PCAP"| pcap["PcapBleWriter"]
    
    subgraph "Key Classes Used"
        SNH["SniffleHW"]
        PD["packet_decoder"]
        AD["advdata.decoder"]
        PC["pcap.PcapBleWriter"]
    end
```

Sources: [python_cli/sniff_receiver.py:24-148]()

#### Example Usage

To capture all BLE traffic on advertising channel 37:
```
python3 sniff_receiver.py -c 37
```

To capture and follow connections from a specific device:
```
python3 sniff_receiver.py -m 11:22:33:44:55:66 -o capture.pcap
```

Sources: [python_cli/sniff_receiver.py:24-59]()

### scanner.py

This tool is specialized for scanning and cataloging BLE advertisers. It captures and aggregates information about advertising devices, including statistics on signal strength.

#### Key Features

- Actively scans for BLE devices 
- Collects and displays statistics (RSSI min/max/avg, hit count)
- Captures both advertisements and scan responses
- Decodes advertising data
- Exports to PCAP

#### Command Line Options

| Option | Description |
|--------|-------------|
| `-s`, `--serport` | Sniffer serial port name |
| `-b`, `--baudrate` | Sniffer serial port baud rate |
| `-c`, `--advchan` | Advertising channel (37, 38, or 39) |
| `-r`, `--rssi` | Filter packets by minimum RSSI |
| `-l`, `--longrange` | Use long range (coded) PHY for primary advertising |
| `-d`, `--decode` | Decode advertising data |
| `-o`, `--output` | PCAP output file name |

Sources: [python_cli/scanner.py:48-61]()

## Device Emulation Tools

### initiator.py

This tool emulates a BLE central device that initiates connections to BLE peripherals.

#### Key Features

- Connect to devices by MAC address, IRK, or advertisement content
- Support for both normal and coded PHY modes
- Can send test packets after connection establishment
- Demonstrates connection parameter updates

#### Command Line Options

| Option | Description |
|--------|-------------|
| `-s`, `--serport` | Sniffer serial port name |
| `-b`, `--baudrate` | Sniffer serial port baud rate |
| `-c`, `--advchan` | Advertising channel (37, 38, or 39) |
| `-m`, `--mac` | Target MAC address |
| `-i`, `--irk` | Target IRK |
| `-S`, `--string` | Target by advertisement search string |
| `-l`, `--longrange` | Use long range (coded) PHY |
| `-P`, `--public` | Supplied MAC address is public |

Sources: [python_cli/initiator.py:19-32]()

### advertiser.py

This tool emulates a BLE peripheral device that sends advertisements and can accept connections.

#### Key Features

- Sends custom advertisements and scan responses
- Accepts incoming connections
- Configurable advertising interval
- Customizable advertising data

#### Command Line Options

| Option | Description |
|--------|-------------|
| `-s`, `--serport` | Sniffer serial port name |
| `-b`, `--baudrate` | Sniffer serial port baud rate |

Sources: [python_cli/advertiser.py:15-18]()

## Utility Tools

### reset.py

A simple utility to reset the Sniffle firmware when it becomes unresponsive or enters an inconsistent state.

```
python3 reset.py -s /dev/ttyACM0
```

Sources: [python_cli/reset.py:11-33]()

### version_check.py

Checks the version of the Sniffle firmware and verifies API compatibility with the Python tools.

```
python3 version_check.py -s /dev/ttyACM0
```

Sources: [python_cli/version_check.py:10-27]()

### uart_test.py

A diagnostic tool to test the UART communication between the host computer and Sniffle hardware.

```
python3 uart_test.py -s /dev/ttyACM0
```

Sources: [python_cli/uart_test.py:10-42]()

## Hardware Interface Usage

All CLI tools interact with the Sniffle hardware through the `SniffleHW` class. This class handles:

1. Serial communication with the hardware
2. Command encoding and transmission
3. Packet reception and decoding
4. Handling different BLE PHY modes

```mermaid
classDiagram
    class SniffleHW {
        -ser: Serial
        +cmd_chan_aa_phy()
        +cmd_follow()
        +cmd_rssi()
        +cmd_mac()
        +cmd_irk()
        +cmd_scan()
        +cmd_auxadv()
        +cmd_interval_preload()
        +setup_sniffer()
        +mark_and_flush()
        +recv_and_decode()
    }
    
    class PacketMessage {
        +timestamp
        +rssi
        +hexdump()
    }
    
    class DebugMessage {
        +timestamp
        +message
    }
    
    class StateMessage {
        +timestamp
        +old_state
        +new_state
    }
    
    SniffleHW --> PacketMessage : "decodes to"
    SniffleHW --> DebugMessage : "decodes to"
    SniffleHW --> StateMessage : "decodes to"
    
    class AdvaMessage
    class ScanRspMessage
    class DataMessage
    
    PacketMessage <|-- AdvaMessage
    PacketMessage <|-- ScanRspMessage
    PacketMessage <|-- DataMessage
```

Sources: [python_cli/sniff_receiver.py:11-12](), [python_cli/scanner.py:9](), [python_cli/initiator.py:10](), [python_cli/advertiser.py:9]()

## Common Workflows

### Capturing BLE Traffic

1. **Basic scanning**:
   ```
   python3 scanner.py
   ```

2. **Targeted sniffing**:
   ```
   python3 sniff_receiver.py -m 11:22:33:44:55:66
   ```

3. **Capture to PCAP for Wireshark analysis**:
   ```
   python3 sniff_receiver.py -o capture.pcap
   ```

### Device Emulation

1. **Advertise as a peripheral**:
   ```
   python3 advertiser.py
   ```

2. **Connect to a peripheral**:
   ```
   python3 initiator.py -m 11:22:33:44:55:66
   ```

### Troubleshooting

1. **Reset unresponsive hardware**:
   ```
   python3 reset.py
   ```

2. **Check firmware version compatibility**:
   ```
   python3 version_check.py
   ```

3. **Test UART connection**:
   ```
   python3 uart_test.py
   ```

Sources: [python_cli/sniff_receiver.py](), [python_cli/scanner.py](), [python_cli/initiator.py](), [python_cli/advertiser.py](), [python_cli/reset.py](), [python_cli/version_check.py](), [python_cli/uart_test.py]()

---

# Page: Hardware Interface

# Hardware Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_cli/reset.py](python_cli/reset.py)
- [python_cli/sniffle/crc_ble.py](python_cli/sniffle/crc_ble.py)
- [python_cli/sniffle/sniffle_hw.py](python_cli/sniffle/sniffle_hw.py)
- [python_cli/uart_test.py](python_cli/uart_test.py)
- [python_cli/version_check.py](python_cli/version_check.py)

</details>



## Purpose and Scope

This document details the `SniffleHW` class, which serves as the primary interface between the Python client and the Sniffle hardware device. It provides a comprehensive API for communicating with the firmware running on TI CC1352/CC26x2 hardware, including sending commands, receiving and decoding BLE packets, and managing the hardware state.

For information on the Software Defined Radio alternative interface, see [SDR Interface](#3.3). For details on how packets are processed after they are received, see [Packet Processing](#3.4).

## Hardware Connection Architecture

The hardware interface establishes and manages a serial (UART) connection to the Sniffle hardware device, which may be a TI development board, Sonoff Zigbee dongle, or CatSniffer board. The interface automatically detects connected hardware and provides mechanisms for hardware configuration and control.

```mermaid
graph TD
    subgraph "Python Client"
        CLI["Command Line Tools"]
        Wireshark["Wireshark Plugin"]
        SniffleHW["SniffleHW Class"]
        PacketDecoder["PacketDecoder"]
    end
    
    subgraph "Hardware"
        Serial["Serial Port"]
        CommandTask["CommandTask"]
        RadioTask["RadioTask"]
    end
    
    CLI -->|"Uses"| SniffleHW
    Wireshark -->|"Uses"| SniffleHW
    SniffleHW -->|"Serial/UART\nBase64 encoded commands"| Serial
    Serial -->|"Serial/UART\nBase64 encoded responses"| SniffleHW
    Serial -->|"Commands"| CommandTask
    CommandTask -->|"Configure"| RadioTask
    SniffleHW -->|"Packet data"| PacketDecoder
```

**Sources**: [python_cli/sniffle/sniffle_hw.py:105-126]()

## Device Detection and Connection

The `SniffleHW` class can automatically detect and connect to various Sniffle-compatible hardware devices. It supports the following hardware platforms:

1. TI development boards (detected via XDS110 debugger)
2. Sonoff Zigbee 3.0 USB Dongle Plus
3. CatSniffer v3 hardware

```mermaid
flowchart TD
    Start["SniffleHW Constructor"] -->|"No serport specified"| AutoDetect["Auto-detect hardware"]
    AutoDetect --> TryXDS["Try to find XDS110 port"]
    TryXDS -->|"Found"| Connect["Connect to device"]
    TryXDS -->|"Not found"| TrySonoff["Try to find Sonoff dongle"]
    TrySonoff -->|"Found"| Connect
    TrySonoff -->|"Not found"| TryCat["Try to find CatSniffer"]
    TryCat -->|"Found"| Connect
    TryCat -->|"Not found"| Error["Raise IOError: Device not found"]
    
    Start -->|"serport specified"| Connect
    Connect --> InitSerial["Initialize Serial connection"]
    InitSerial --> SendSync["Send command sync marker"]
```

**Sources**: [python_cli/sniffle/sniffle_hw.py:41-126]()

## Command Protocol

The `SniffleHW` class communicates with the firmware using a simple command protocol. Commands are base64 encoded before transmission over UART to ensure reliable transmission of binary data.

### Command Structure

1. Commands are constructed as byte sequences with a specific format
2. The first byte indicates the length of the command
3. The second byte is the command type (opcode)
4. Additional bytes contain command-specific parameters
5. The command is base64 encoded before transmission
6. A CRLF sequence terminates each command

```mermaid
sequenceDiagram
    participant Python as "Python Client"
    participant HW as "SniffleHW"
    participant Serial as "Serial Port"
    participant Firmware as "Firmware"
    
    Python->>HW: Call cmd_* method
    HW->>HW: Construct command byte list
    HW->>HW: Add length byte
    HW->>HW: Base64 encode
    HW->>HW: Add CRLF
    HW->>Serial: Write encoded command
    Serial->>Firmware: Transmit bytes
    Firmware->>Firmware: Process command
    Firmware->>Serial: Send response
    Serial->>HW: Read response
    HW->>HW: Base64 decode
    HW->>HW: Parse message type
    HW->>Python: Return decoded message
```

**Sources**: [python_cli/sniffle/sniffle_hw.py:125-316]()

## Command API

The `SniffleHW` class provides a rich API for controlling the Sniffle hardware. All commands are implemented as methods with the prefix `cmd_`.

### Key Command Categories

1. **Radio Configuration Commands**
   - `cmd_chan_aa_phy`: Configure channel, access address, PHY mode
   - `cmd_rssi`: Set minimum RSSI threshold
   - `cmd_crc_valid`: Enable/disable CRC validation
   - `cmd_tx_power`: Set transmission power level

2. **Sniffing Mode Commands**
   - `cmd_follow`: Enable/disable connection following
   - `cmd_auxadv`: Enable/disable auxiliary advertising pointer following
   - `cmd_scan`: Switch to active scanning mode
   - `cmd_mac`: Set MAC address filter for advertisements
   - `cmd_irk`: Set Identity Resolving Key for RPA resolution

3. **Connection Commands**
   - `cmd_connect`: Initiate a connection to a peer device
   - `cmd_setmap`: Set channel map for connection hopping
   - `cmd_interval_preload`: Configure expected hop interval changes
   - `cmd_phy_preload`: Configure expected PHY changes

4. **Device Control Commands**
   - `cmd_reset`: Reboot the sniffer firmware
   - `cmd_marker`: Send marker message for synchronization
   - `cmd_version`: Query firmware version

5. **Transmission Commands**
   - `cmd_transmit`: Transmit a custom PDU
   - `cmd_advertise`: Transmit legacy advertisements
   - `cmd_advertise_ext`: Transmit extended advertisements
   - `cmd_setaddr`: Set the device's MAC address

**Sources**: [python_cli/sniffle/sniffle_hw.py:133-316]()

## High-Level Sniffer Configuration

The `setup_sniffer` method provides a high-level interface for configuring the sniffer with common options:

```python
def setup_sniffer(self,
                 mode=SnifferMode.CONN_FOLLOW,  # Sniffing mode
                 chan=37,                       # Advertising channel
                 targ_mac=None,                 # Target MAC filter
                 targ_irk=None,                 # Target IRK filter
                 hop3=False,                    # Hop between ad channels
                 ext_adv=False,                 # Follow extended advertising
                 coded_phy=False,               # Use coded PHY
                 rssi_min=-128,                 # Minimum RSSI
                 interval_preload=[],           # Preloaded intervals
                 phy_preload=PhyMode.PHY_2M,    # Expected PHY
                 pause_done=False,              # Pause after connection
                 validate_crc=True,             # Validate CRC
                 txPower=5)                     # TX power level
```

This method configures multiple aspects of the sniffer in a single call, making it easier to set up the sniffer for common use cases.

**Sources**: [python_cli/sniffle/sniffle_hw.py:444-510]()

## Message Receiving and Decoding

The hardware interface receives messages from the sniffer and decodes them into appropriate Python objects.

### Message Reception Process

1. `_recv_msg` reads raw messages from the serial port
2. Messages are base64 decoded
3. The message type is determined from the first byte
4. `recv_and_decode` processes the message based on its type
5. Different message types are converted to appropriate message objects

### Message Types

| Message Type | Class | Description |
|--------------|-------|-------------|
| 0x10 | PacketMessage | BLE packet data |
| 0x11 | DebugMessage | Debug text message |
| 0x12 | MarkerMessage | Synchronization marker |
| 0x13 | StateMessage | Sniffer state update |
| 0x14 | MeasurementMessage | Performance measurements |

```mermaid
flowchart TD
    RecvMsg["_recv_msg()"] -->|"Read UART data"| ReadData["Read data from serial port"]
    ReadData -->|"Base64 decode"| DecodeData["Decode data"]
    DecodeData -->|"Extract type byte"| MsgType["Determine message type"]
    
    MsgType -->|"Type 0x10"| PacketMsg["Create PacketMessage"]
    MsgType -->|"Type 0x11"| DebugMsg["Create DebugMessage"]
    MsgType -->|"Type 0x12"| MarkerMsg["Create MarkerMessage"]
    MsgType -->|"Type 0x13"| StateMsg["Create StateMessage"]
    MsgType -->|"Type 0x14"| MeasureMsg["Create MeasurementMessage"]
    
    PacketMsg -->|"Optional"| DecodePacket["Decode to DPacketMessage"]
```

**Sources**: [python_cli/sniffle/sniffle_hw.py:317-409]()

## Synchronization and State Management

The `SniffleHW` class includes mechanisms for synchronizing with the hardware and managing state:

1. **Command Synchronization**: The `cmd_marker` method sends a marker command, which the firmware echoes back, ensuring command synchronization.

2. **Timestamp Synchronization**: The `mark_and_flush` method sends a marker, waits for it to be echoed back, and uses it to synchronize timestamps between the hardware and host.

3. **Firmware Version Check**: The `probe_fw_version` method queries the firmware version to ensure compatibility.

4. **Reset Mechanism**: In case of issues, the hardware can be reset using the reset utility.

```mermaid
flowchart TD
    MarkAndFlush["mark_and_flush()"] -->|"Generate random marker"| SendMarker["Send marker command"]
    SendMarker -->|"Wait for response"| ReceiveMarker["Receive marker message"]
    ReceiveMarker -->|"Verify marker data"| Synchronized["Synchronization complete"]
    
    ProbeVersion["probe_fw_version()"] -->|"Send version command"| WaitVersion["Wait for version response"]
    WaitVersion -->|"Timeout or response"| VersionCheck["Check API compatibility"]
```

**Sources**: [python_cli/sniffle/sniffle_hw.py:411-433](), [python_cli/reset.py:11-33](), [python_cli/version_check.py:10-27]()

## Usage Examples

### Basic Hardware Connection

```python
from sniffle.sniffle_hw import SniffleHW

# Automatically detect and connect to hardware
hw = SniffleHW()

# Or specify serial port and baud rate
hw = SniffleHW("/dev/ttyACM0", baudrate=2000000)
```

### Configuring for Passive Sniffing

```python
from sniffle.constants import SnifferMode

# Configure for passive advertising channel sniffing
hw.setup_sniffer(
    mode=SnifferMode.PASSIVE,  # Passive sniffing (no connection following)
    chan=37,                   # Listen on advertising channel 37
    ext_adv=True,              # Follow extended advertising
    rssi_min=-80               # Filter out weak signals
)
```

### Receiving and Processing Messages

```python
# Receive and decode a message
message = hw.recv_and_decode()

# Process different message types
if isinstance(message, PacketMessage):
    # Process BLE packet
    print(f"Received packet: {message}")
elif isinstance(message, StateMessage):
    # Handle state change
    print(f"Sniffer state changed: {message.state}")
```

**Sources**: [python_cli/sniffle/sniffle_hw.py:101-443]()

## Utility Tools

The Sniffle package includes several utility tools that use the hardware interface:

1. **reset.py**: Resets the sniffer firmware
2. **version_check.py**: Checks the firmware version and API compatibility
3. **uart_test.py**: Tests the UART connection by sending and receiving markers

These tools are useful for troubleshooting hardware connection issues.

**Sources**: [python_cli/reset.py:1-34](), [python_cli/version_check.py:1-28](), [python_cli/uart_test.py:1-42]()

## Integration Points

The `SniffleHW` class serves as the foundation for:

1. Command line tools that interface with the hardware
2. The Wireshark plugin for real-time packet analysis
3. Custom applications that need direct hardware control

When integrated with the packet decoder (`PacketDecoder`), it provides a complete pipeline from RF capture to usable BLE packet data.

**Sources**: [python_cli/sniffle/sniffle_hw.py:1-443]()

---

# Page: SDR Interface

# SDR Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_cli/sniffle/__init__.py](python_cli/sniffle/__init__.py)
- [python_cli/sniffle/channelizer.py](python_cli/sniffle/channelizer.py)
- [python_cli/sniffle/coding_ble.py](python_cli/sniffle/coding_ble.py)
- [python_cli/sniffle/constants.py](python_cli/sniffle/constants.py)
- [python_cli/sniffle/decoder_state.py](python_cli/sniffle/decoder_state.py)
- [python_cli/sniffle/hexdump.py](python_cli/sniffle/hexdump.py)
- [python_cli/sniffle/resampler.py](python_cli/sniffle/resampler.py)
- [python_cli/sniffle/sdr_utils.py](python_cli/sniffle/sdr_utils.py)
- [python_cli/sniffle/sniffle_sdr.py](python_cli/sniffle/sniffle_sdr.py)
- [python_cli/sniffle/whitening_ble.py](python_cli/sniffle/whitening_ble.py)

</details>



The SDR Interface provides an alternative hardware approach for the Sniffle Bluetooth Low Energy sniffer, enabling the use of Software Defined Radio (SDR) hardware instead of dedicated TI CC1352/CC26x2 devices for BLE packet capture. For information about the original dedicated hardware interface, see [Hardware Interface](#3.2).

## Architecture Overview

The SDR Interface consists of a base class for common functionality, hardware-specific implementations, and signal processing components that work together to extract BLE packets from raw radio samples.

```mermaid
graph TD
    subgraph "SDR Interface Components"
        SniffleSDR["SniffleSDR\nBase Class"]
        SniffleSoapySDR["SniffleSoapySDR\nHardware Implementation"]
        SniffleFileSDR["SniffleFileSDR\nFile Source Implementation"]
        
        ChannelProcessor["ChannelProcessor\nPer-channel processing"]
        ExactSyncDetector["ExactSyncDetector\nPacket boundary detection"]
        PolyphaseChannelizer["PolyphaseChannelizer\nMulti-channel splitting"]
        PolyphaseResampler["PolyphaseResampler\nSample rate conversion"]
    end
    
    subgraph "Python Tools"
        CLI["Command Line Tools"]
        PacketDecoder["Packet Decoder"]
    end
    
    CLI -->|"Uses"| SniffleSDR
    SniffleSDR --> ChannelProcessor
    ChannelProcessor -->|"Uses"| ExactSyncDetector
    ChannelProcessor -->|"Creates"| SDRPacket["_SDRPacket"]
    SDRPacket -->|"Converted to"| PacketMessage
    PacketMessage -->|"Processed by"| PacketDecoder
    
    SniffleSDR -.->|"Optional"| PolyphaseChannelizer
    SniffleSDR -.->|"Optional"| PolyphaseResampler
    
    SniffleSoapySDR -->|"Inherits from"| SniffleSDR
    SniffleFileSDR -->|"Inherits from"| SniffleSDR
```

Sources: [python_cli/sniffle/sniffle_sdr.py:38-52](), [python_cli/sniffle/sniffle_sdr.py:54-114](), [python_cli/sniffle/sniffle_sdr.py:116-388](), [python_cli/sniffle/sniffle_sdr.py:390-449](), [python_cli/sniffle/sniffle_sdr.py:450-462](), [python_cli/sniffle/channelizer.py:11-82](), [python_cli/sniffle/resampler.py:9-40](), [python_cli/sniffle/sdr_utils.py:207-232]()

## Class Hierarchy

The SDR Interface is built around a class hierarchy that provides different implementation options:

### Base Class: SniffleSDR

The `SniffleSDR` class [python_cli/sniffle/sniffle_sdr.py:116-388]() provides the core functionality for all SDR implementations:

- Sample acquisition and processing threads
- Channel processor management
- Packet queue handling
- Configuration interfaces for channel, PHY, RSSI, and MAC filtering

```mermaid
classDiagram
    class SniffleSDR {
        +pktq: Queue
        +decoder_state: SniffleDecoderState
        +logger: Logger
        +use_channelizer: bool
        +fs: float
        +gain: float
        +chan: int
        +phy: PhyMode
        +rssi_min: int
        +mac: bytes
        +validate_crc: bool
        +chan_processors: List[ChannelProcessor]
        +cmd_chan_aa_phy(chan, aa, phy, crci)
        +cmd_rssi(rssi)
        +cmd_mac(mac_bytes)
        +cmd_crc_valid(validate)
        +recv_and_decode()
        +setup_sniffer(mode, chan, targ_mac, ...)
        +source_start()
        +source_stop()
        +source_read(buffers)
    }
```

Sources: [python_cli/sniffle/sniffle_sdr.py:116-388]()

### Hardware-Specific Implementations

#### SniffleSoapySDR

The `SniffleSoapySDR` class [python_cli/sniffle/sniffle_sdr.py:390-449]() extends `SniffleSDR` to interface with physical SDR hardware using the SoapySDR library:

- Configures and connects to SDR hardware
- Sets up sample rate, bandwidth, center frequency, and gain
- Implements the sample acquisition methods
- Currently supports RFNM-based SDR hardware

#### SniffleFileSDR

The `SniffleFileSDR` class [python_cli/sniffle/sniffle_sdr.py:450-462]() extends `SniffleSDR` to read samples from pre-recorded files:

- Opens and reads from IQ sample files
- Converts file data to complex samples
- Useful for offline analysis of pre-recorded signals

Sources: [python_cli/sniffle/sniffle_sdr.py:390-449](), [python_cli/sniffle/sniffle_sdr.py:450-462]()

### Channel Processing

The `ChannelProcessor` class [python_cli/sniffle/sniffle_sdr.py:54-114]() handles processing of a single BLE channel:

- FM demodulation of raw samples
- Sync word detection using `ExactSyncDetector`
- Packet extraction and dewhitening
- CRC validation
- RSSI calculation
- Timestamp assignment
- Conversion to packet objects

```mermaid
classDiagram
    class ChannelProcessor {
        +chan: int
        +fs: float
        +samps_per_sym: int
        +sync_detector: ExactSyncDetector
        +gain: float
        +phy: PhyMode
        +set_t_start(t_start)
        +set_aa_crci(aa, crci)
        +feed(samples, start_sample)
        +ble_pkt_extract(samples_demod, peaks, chan, samps_per_sym)
        +process_pkt(chan, t_sync, pkt, rssi)
    }
```

Sources: [python_cli/sniffle/sniffle_sdr.py:54-114]()

### Supporting Classes

#### PolyphaseChannelizer

The `PolyphaseChannelizer` class [python_cli/sniffle/channelizer.py:11-82]() enables efficient splitting of wideband captures into individual BLE channels:

- Uses polyphase filterbank implementation for efficient computation
- Maps between RF channels and output array indices
- Employs multithreaded processing for better performance

#### PolyphaseResampler

The `PolyphaseResampler` class [python_cli/sniffle/resampler.py:9-40]() converts between different sample rates:

- Supports arbitrary rational resampling ratios
- Maintains phase coherence across multiple calls
- Provides efficient implementation for high-quality resampling

#### ExactSyncDetector

The `ExactSyncDetector` class [python_cli/sniffle/sdr_utils.py:207-232]() detects BLE packet boundaries by finding access address sync words:

- Uses efficient string search algorithm
- Supports configurable samples per symbol
- Handles bit order conversion
- Implements deduplication of multiple detections

Sources: [python_cli/sniffle/channelizer.py:11-82](), [python_cli/sniffle/resampler.py:9-40](), [python_cli/sniffle/sdr_utils.py:207-232]()

## Signal Processing Pipeline

The SDR interface implements a multi-stage signal processing pipeline to convert raw radio samples into BLE packets:

```mermaid
flowchart LR
    subgraph "SDR Source"
        IQSamples["IQ Samples"]
    end
    
    subgraph "Optional Processing"
        Resampling["PolyphaseResampler\nSample rate conversion"]
        Channelization["PolyphaseChannelizer\nMulti-channel splitting"]
    end
    
    subgraph "Channel Processing"
        FMDemod["FM Demodulation\nfm_demod2()"]
        SyncDetection["Sync Detection\nExactSyncDetector"]
        PktExtraction["Packet Extraction\nble_pkt_extract()"]
        Dewhitening["Channel Dewhitening\nle_dewhiten()"]
        CRCCheck["CRC Validation"]
    end
    
    subgraph "Packet Processing"
        SDRPacket["_SDRPacket Creation"]
        PacketMessage["PacketMessage Conversion"]
        Filtering["RSSI/MAC Filtering"]
        Decoding["Higher-level Decoding"]
    end
    
    IQSamples --> Resampling
    Resampling --> Channelization
    Channelization --> FMDemod
    
    FMDemod --> SyncDetection
    SyncDetection --> PktExtraction
    PktExtraction --> Dewhitening
    Dewhitening --> CRCCheck
    CRCCheck --> SDRPacket
    
    SDRPacket --> PacketMessage
    PacketMessage --> Filtering
    Filtering --> Decoding
```

The processing flow involves:

1. **Sample Acquisition**: Obtaining complex IQ samples from hardware or file
2. **Resampling**: Converting to an optimal sample rate for BLE processing
3. **Channelization**: In multi-channel mode, splitting wideband signal into individual channels
4. **Demodulation**: FM demodulation to convert to digital bits
5. **Sync Detection**: Finding packet boundaries using the BLE access address
6. **Packet Processing**: Extracting, dewhitening, and validating packets
7. **Message Creation**: Converting raw packets to structured message objects
8. **Filtering and Decoding**: Applying RSSI/MAC filters and decoding higher-level protocols

This pipeline runs asynchronously in separate threads to achieve efficient processing.

Sources: [python_cli/sniffle/sniffle_sdr.py:203-272](), [python_cli/sniffle/sdr_utils.py:165-172](), [python_cli/sniffle/sdr_utils.py:207-232](), [python_cli/sniffle/sniffle_sdr.py:95-106](), [python_cli/sniffle/whitening_ble.py:22-36]()

## Operating Modes

The SDR interface supports multiple operating modes to accommodate different hardware capabilities and monitoring needs:

### Single-Channel Mode

In this mode, the SDR is tuned to a specific BLE channel frequency. This is the simplest mode and works with most SDR hardware:

- Uses direct tuning to the channel frequency
- Typically runs at 2 MSPS (Mega-samples per second)
- Lower computational requirements
- Limited to one channel at a time

### Multi-Channel Mode

This mode captures multiple BLE channels simultaneously, enabled by the `use_channelizer` flag:

#### Partial Band Mode

- Captures several adjacent BLE channels (typically 5-10 channels)
- Uses medium bandwidth (40 MHz)
- Moderate computational requirements
- Good for monitoring a portion of the BLE spectrum

#### Full Band Mode

- Captures the entire BLE spectrum (all 40 channels)
- Uses wide bandwidth (90+ MHz)
- High computational and hardware requirements
- Ideal for comprehensive monitoring of all BLE activity

The implementation automatically selects appropriate sample rates and processing based on the chosen mode.

Sources: [python_cli/sniffle/sniffle_sdr.py:391-427]()

## Configuration Options

The SDR interface provides several configuration methods for customizing its behavior:

| Method | Description | Default |
|--------|-------------|---------|
| `cmd_chan_aa_phy()` | Sets channel, access address, PHY mode, and CRC init | chan=37, aa=0x8E89BED6, phy=PHY_1M |
| `cmd_rssi()` | Sets minimum RSSI threshold for packets | rssi=-128 |
| `cmd_mac()` | Sets MAC address filter for advertisements | None (no filtering) |
| `cmd_crc_valid()` | Enables/disables CRC validation | validate=True |
| `setup_sniffer()` | Comprehensive setup of sniffing parameters | mode=CONN_FOLLOW, chan=37 |

These methods provide a flexible interface for configuring the SDR to match specific monitoring requirements.

Sources: [python_cli/sniffle/sniffle_sdr.py:177-341]()

## Threading Model

The SDR interface uses a multi-threaded design to efficiently process samples:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Reader as Reader Thread
    participant Worker as Worker Thread
    participant Executor as Thread Pool Executor
    
    Main->>+Reader: Start source_read_worker
    Reader->>Reader: source_start()
    
    Main->>+Worker: Start recv_worker
    
    loop While running
        Reader->>Reader: source_read(buffers)
        Reader-->>Worker: Release data_sem
        Worker->>Worker: Process sample chunk
        
        Worker->>+Executor: Process channels in parallel
        Executor-->>-Worker: Return packets
        
        Worker->>Worker: Sort packets by timestamp
        Worker->>Worker: Filter by RSSI/CRC/MAC
        Worker->>Worker: Add to packet queue
        
        Main->>Worker: recv_and_decode()
        Worker-->>Main: Return packet from queue
    end
    
    Main->>-Worker: cancel_recv()
    Worker->>-Reader: Signal stop
    Reader->>Reader: source_stop()
```

Key aspects of the threading model:

1. **Reader Thread**: Continuously reads samples from the SDR source
2. **Worker Thread**: Processes samples to extract packets
3. **Thread Pool**: Processes multiple channels in parallel
4. **Semaphores**: Coordinate sample handoff between threads
5. **Packet Queue**: Buffers extracted packets for the main thread

This design allows for efficient processing of high sample rates while keeping the main thread responsive.

Sources: [python_cli/sniffle/sniffle_sdr.py:274-294](), [python_cli/sniffle/sniffle_sdr.py:343-379](), [python_cli/sniffle/sniffle_sdr.py:203-272]()

## Limitations and Considerations

When using the SDR interface instead of the dedicated hardware interface, there are several trade-offs to consider:

- **Hardware Requirements**: SDR hardware must support 2.4 GHz reception and adequate sample rates
- **Processing Power**: Signal processing is more CPU-intensive than with dedicated hardware
- **Memory Usage**: Processing high sample rates requires significant memory
- **Timing Accuracy**: May have lower precision for timing-sensitive operations
- **Sample Loss**: Can occur if processing can't keep up with sample rate
- **Feature Support**: Some advanced features may have limitations or reduced capabilities

The SDR interface is most suitable when:
- Dedicated TI hardware is unavailable
- Capturing multiple channels simultaneously is needed
- Working with pre-recorded captures
- More flexibility in hardware choice is desired

Sources: [python_cli/sniffle/sniffle_sdr.py:49-50](), [python_cli/sniffle/sniffle_sdr.py:442-443]()

---

# Page: Packet Processing

# Packet Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_cli/sniffle/advdata/__init__.py](python_cli/sniffle/advdata/__init__.py)
- [python_cli/sniffle/advdata/ad_types.py](python_cli/sniffle/advdata/ad_types.py)
- [python_cli/sniffle/advdata/decoder.py](python_cli/sniffle/advdata/decoder.py)
- [python_cli/sniffle/advdata/msd_apple.py](python_cli/sniffle/advdata/msd_apple.py)
- [python_cli/sniffle/advdata/msd_microsoft.py](python_cli/sniffle/advdata/msd_microsoft.py)
- [python_cli/sniffle/packet_decoder.py](python_cli/sniffle/packet_decoder.py)
- [python_cli/sniffle/pcap.py](python_cli/sniffle/pcap.py)
- [python_cli/sniffle/sniffer_state.py](python_cli/sniffle/sniffer_state.py)

</details>



This document describes how BLE packets are decoded, processed, and presented within Sniffle's Python client architecture. It focuses on the data flow from raw packets received from the hardware to fully decoded packet structures ready for analysis or export. For information about firmware-side packet processing, see [Packet Processing (Firmware)](#2.3).

## Packet Flow Overview

In Sniffle's Python client, packets go through several stages of processing, from raw binary data received from the hardware to structured, decoded BLE packets that can be analyzed or saved to PCAP files.

```mermaid
flowchart TD
    RawPacket["Raw Packet Data\nfrom Hardware"] --> PacketMessage["PacketMessage\n(Basic Parsing)"]
    PacketMessage --> DPacketMessage["DPacketMessage\n(Packet Type Detection)"]
    
    DPacketMessage --> AdvertMessage["AdvertMessage\n(Advertisement Packets)"]
    DPacketMessage --> DataMessage["DataMessage\n(Connection Data Packets)"]
    
    AdvertMessage --> |"Specialized Parsing"| AdvSubtypes["Advertisement Subtypes\n(ADV_IND, SCAN_REQ, etc.)"]
    DataMessage --> |"Specialized Parsing"| DataSubtypes["Data Subtypes\n(LL_DATA, LL_CONTROL, etc.)"]
    
    AdvSubtypes --> |"Extract Adv Data"| AdvDataDecoder["Advertisement Data Decoder"]
    AdvDataDecoder --> AdvRecords["Advertisement Data Records"]
    
    AdvSubtypes --> PcapWriter["PCAP Writer"]
    DataSubtypes --> PcapWriter
    
    PcapWriter --> PcapFile["PCAP File"]
```

**Diagram: Python Client Packet Processing Flow**

Sources:
- [python_cli/sniffle/packet_decoder.py:37-604]()
- [python_cli/sniffle/pcap.py:64-187]()
- [python_cli/sniffle/advdata/decoder.py:15-63]()

## Packet Message Classes

The packet processing architecture uses a class hierarchy to represent and decode BLE packets.

```mermaid
classDiagram
    class PacketMessage {
        +ts: float
        +ts_epoch: float
        +aa: int
        +rssi: int
        +chan: int
        +phy: int
        +body: bytes
        +data_dir: bool
        +crc_err: bool
        +event: int
        +crc_rev: int
        +str_header()
        +hexdump()
    }
    
    class DPacketMessage {
        +pdutype: string
        +_str_decode()
        +str_decode()
        +decode(pkt)
    }
    
    PacketMessage <|-- DPacketMessage
    
    DPacketMessage <|-- AdvertMessage
    DPacketMessage <|-- DataMessage
    
    AdvertMessage <|-- AdvaMessage
    AdvertMessage <|-- AdvDirectIndMessage
    AdvertMessage <|-- ScanReqMessage
    AdvertMessage <|-- ConnectIndMessage
    AdvertMessage <|-- AdvExtIndMessage
    
    AdvaMessage <|-- AdvIndMessage
    AdvaMessage <|-- AdvNonconnIndMessage
    AdvaMessage <|-- ScanRspMessage
    AdvaMessage <|-- AdvScanIndMessage
    
    AdvExtIndMessage <|-- AuxAdvIndMessage
    AuxAdvIndMessage <|-- AuxScanRspMessage
    AuxAdvIndMessage <|-- AuxChainIndMessage
    AdvExtIndMessage <|-- AuxConnectRspMessage
    
    DataMessage <|-- LlDataMessage
    DataMessage <|-- LlDataContMessage
    DataMessage <|-- LlControlMessage
```

**Diagram: Packet Class Hierarchy**

Sources:
- [python_cli/sniffle/packet_decoder.py:37-142]()
- [python_cli/sniffle/packet_decoder.py:154-167]()
- [python_cli/sniffle/packet_decoder.py:170-555]()

## Basic Packet Processing

### PacketMessage

The `PacketMessage` class is the foundation of the packet processing system, representing a raw packet received from the hardware. It handles basic parsing of the packet header and provides access to fundamental packet properties.

Key attributes of `PacketMessage`:

| Attribute | Type | Description |
|-----------|------|-------------|
| `ts` | float | Timestamp in seconds (relative to start of capture) |
| `ts_epoch` | float | Timestamp as epoch time |
| `aa` | int | Access Address (identifying a connection or advertisements) |
| `rssi` | int | Received Signal Strength Indicator |
| `chan` | int | BLE channel number (0-39) |
| `phy` | int | Physical layer (1M, 2M, Coded S=8, Coded S=2) |
| `body` | bytes | Packet payload |
| `data_dir` | bool | Direction (True for peripheral->central) |
| `crc_err` | bool | Whether CRC check failed |
| `crc_rev` | int | Reversed CRC for the packet |

Sources:
- [python_cli/sniffle/packet_decoder.py:37-121]()

### DPacketMessage

The `DPacketMessage` class decorates `PacketMessage` with decoding functionality. It's an abstract base class that defines the interface for decoded packets.

Key methods:
- `_str_decode()`: Implemented by subclasses to provide packet-specific decoding
- `str_decode()`: Public method that wraps `_str_decode()` in exception handling
- `decode()`: Static method that detects packet type and returns appropriate subclass instance

Sources:
- [python_cli/sniffle/packet_decoder.py:126-168]()

## Packet Type Decoding

The system differentiates between two main categories of BLE packets:

1. **Advertisement Packets** (represented by `AdvertMessage` and subclasses)
2. **Data Packets** (represented by `DataMessage` and subclasses)

### Advertisement Packet Decoding

Advertisement packets are identified by the standard BLE advertisement access address (0x8E89BED6) and are further categorized into subtypes based on the PDU type field.

The primary advertisement packet types include:
- `AdvIndMessage`: Connectable undirected advertising
- `AdvDirectIndMessage`: Connectable directed advertising 
- `AdvNonconnIndMessage`: Non-connectable undirected advertising
- `ScanReqMessage`: Scan request
- `ScanRspMessage`: Scan response
- `ConnectIndMessage`: Connect request
- `AdvScanIndMessage`: Scannable undirected advertising
- `AdvExtIndMessage`: Extended advertising

There are also specialized classes for BLE 5.0 auxiliary advertisement packets.

Sources:
- [python_cli/sniffle/packet_decoder.py:170-229]()
- [python_cli/sniffle/packet_decoder.py:316-555]()
- [python_cli/sniffle/constants.py]() (Reference to BLE_ADV_AA)

### Data Packet Decoding

Data packets use connection-specific access addresses and are parsed by the `DataMessage` class and its subclasses. They're categorized by the LLID (Logical Link ID) field:

- `LlDataMessage`: Complete L2CAP PDU or start of L2CAP PDU
- `LlDataContMessage`: Continuation of L2CAP PDU
- `LlControlMessage`: Link Layer control packet

`LlControlMessage` further decodes the opcode to identify specific control packet types (e.g., `LL_CONNECTION_UPDATE_IND`, `LL_CHANNEL_MAP_IND`, etc.).

Sources:
- [python_cli/sniffle/packet_decoder.py:231-314]()

## Advertisement Data Decoding

Advertisement packets contain structured data that provides information about the advertising device. This data is further decoded into `AdvDataRecord` objects by the advertisement data decoder.

```mermaid
flowchart TD
    AdvPacket["Advertisement Packet"] --> ExtractAdvData["Extract Advertisement Data"]
    ExtractAdvData --> DecodeAdvData["decode_adv_data()"]
    DecodeAdvData --> RecordList["List of AdvDataRecord objects"]
    
    RecordList --> |"Based on data type"| AdvRecordTypes["Specialized Record Types"]
    
    AdvRecordTypes --> FlagsRecord["FlagsRecord"]
    AdvRecordTypes --> ServiceListRecord["ServiceList Records"]
    AdvRecordTypes --> LocalNameRecord["LocalName Records"]
    AdvRecordTypes --> ServiceDataRecord["ServiceData Records"]
    AdvRecordTypes --> ManufacturerRecord["Manufacturer Specific Data"]
    
    ManufacturerRecord --> |"Based on company ID"| CompanyMSD["Company-Specific Decoders"]
    CompanyMSD --> AppleMSD["Apple MSD"]
    CompanyMSD --> MicrosoftMSD["Microsoft MSD"]
```

**Diagram: Advertisement Data Decoding Flow**

Sources:
- [python_cli/sniffle/advdata/decoder.py:15-63]()
- [python_cli/sniffle/advdata/ad_types.py:20-176]()

### Advertisement Data Record Types

The advertisement data decoder supports various data record types based on the Bluetooth SIG Ad Type specifications:

| Type ID | Record Class | Description |
|---------|--------------|-------------|
| 0x01 | `FlagsRecord` | Flags indicating discoverability and capabilities |
| 0x02/0x03 | `ServiceList16Record` | 16-bit service UUIDs (complete/incomplete) |
| 0x04/0x05 | `ServiceList32Record` | 32-bit service UUIDs (complete/incomplete) |
| 0x06/0x07 | `ServiceList128Record` | 128-bit service UUIDs (complete/incomplete) |
| 0x08 | `ShortenedLocalNameRecord` | Shortened local name |
| 0x09 | `CompleteLocalNameRecord` | Complete local name |
| 0x0A | `TXPowerLevelRecord` | TX power level |
| 0x16 | `ServiceData16Record` | Service data (16-bit UUID) |
| 0x20 | `ServiceData32Record` | Service data (32-bit UUID) |
| 0x21 | `ServiceData128Record` | Service data (128-bit UUID) |
| 0xFF | `ManufacturerSpecificDataRecord` | Manufacturer-specific data |

Sources:
- [python_cli/sniffle/advdata/decoder.py:22-37]()
- [python_cli/sniffle/advdata/ad_types.py:20-176]()

### Manufacturer-Specific Data Decoding

Manufacturer-specific data (type 0xFF) receives special handling with dedicated decoders for major companies:

- `AppleMSDRecord`: Decodes Apple's Continuity protocol data (AirDrop, Handoff, etc.)
- `MicrosoftMSDRecord`: Decodes Microsoft's BLE Beacon format

The Apple decoder can further parse specific message types within Apple's advertisement data, such as iBeacon, AirDrop, AirPlay, and Nearby Info messages.

Sources:
- [python_cli/sniffle/advdata/decoder.py:10-20]()
- [python_cli/sniffle/advdata/msd_apple.py:14-195]()
- [python_cli/sniffle/advdata/msd_microsoft.py:12-90]()

## PCAP Integration

The packet processing system integrates with PCAP file format to allow captured packets to be saved for later analysis or viewed in Wireshark.

### PcapBleWriter

The `PcapBleWriter` class writes BLE packets to PCAP files using the Wireshark BLE link-layer with PHDR format (DLT 256).

Key methods:
- `write_packet()`: Writes a packet with specified parameters
- `write_packet_message()`: Writes a `DPacketMessage` to the PCAP file

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant DPM as "DPacketMessage"
    participant Writer as "PcapBleWriter"
    participant File as "PCAP File"
    
    User->>Writer: create(output)
    Writer->>File: write_header()
    
    User->>Writer: write_packet_message(pkt)
    Writer->>DPM: extract packet info
    Writer->>Writer: determine PDU type and AUX type
    Writer->>Writer: write_packet(ts, aa, chan, rssi, body, ...)
    Writer->>File: write_packet_header(ts_sec, ts_usec, size)
    Writer->>Writer: generate payload()
    Writer->>File: write payload
    
    User->>Writer: close()
    Writer->>File: close()
```

**Diagram: PCAP Writing Process**

Sources:
- [python_cli/sniffle/pcap.py:64-187]()

### PcapBleReader

The `PcapBleReader` class reads BLE packets from PCAP files, reconstructing `DPacketMessage` objects from the stored data.

Key aspects:
- Maintains decoder state to properly interpret packet sequences
- Extracts physical layer parameters, CRC information, and timestamps
- Converts PCAP timestamps to the internal timestamp format used by Sniffle

Sources:
- [python_cli/sniffle/pcap.py:188-266]()

## State Management During Decoding

Packet decoding maintains state across packets to properly interpret them, especially for connection following and extended advertising scenarios.

The `SniffleDecoderState` class tracks:
- Current access address
- CRC initialization value
- Timestamps for handling discontinuities
- Pending auxiliary advertisement information
- Additional state for handling extended advertising

The `update_state()` function updates this state based on decoded packets, handling events like:
- Connection establishment (`ConnectIndMessage`)
- Extended advertisement chains
- Scan requests and responses

Sources:
- [python_cli/sniffle/packet_decoder.py:557-603]()
- [python_cli/sniffle/decoder_state.py]() (Referenced but not provided)
- [python_cli/sniffle/sniffer_state.py:1-32]()

## Packet Processing Integration

The packet processing system integrates with the rest of Sniffle through several interfaces:

```mermaid
flowchart LR
    subgraph "Hardware Interface"
        SniffleHW["SniffleHW Class"]
    end
    
    subgraph "Packet Processing"
        PacketDecoder["PacketMessage/DPacketMessage"]
        AdvDataDecoder["Advertisement Data Decoder"]
    end
    
    subgraph "Output Formats"
        PcapWriter["PcapBleWriter"]
        TextDisplay["Text Representation"]
    end
    
    subgraph "Applications"
        CLITools["Command Line Tools\n(sniff_receiver.py, etc.)"]
        WiresharkPlugin["Wireshark Plugin"]
    end
    
    SniffleHW -->|"Raw packets"| PacketDecoder
    PacketDecoder -->|"Decoded packets"| TextDisplay
    PacketDecoder -->|"Advertisement\ndata extraction"| AdvDataDecoder
    PacketDecoder -->|"Write packets"| PcapWriter
    
    TextDisplay -->|"Display to user"| CLITools
    PcapWriter -->|"Capture file"| WiresharkPlugin
    PcapWriter -->|"Save to file"| CLITools
```

**Diagram: Packet Processing System Integration**

Sources:
- Overall architecture based on all provided files

## Usage Examples

Here are common patterns for using the packet processing system:

### Decoding a Raw Packet

Raw packets from the hardware are first converted to `PacketMessage` objects, then decoded into the appropriate `DPacketMessage` subclass:

1. Create a `PacketMessage` from raw data
2. Use `DPacketMessage.decode()` to get a decoded packet
3. Access packet-specific fields and methods

### Working with Advertisement Data

For advertisement packets, the advertisement data can be further decoded:

1. Extract advertisement data from an advertisement packet
2. Use `decode_adv_data()` to get a list of advertisement data records
3. Process each record according to its type

### Writing Packets to PCAP

Captured packets can be written to PCAP files for use with Wireshark:

1. Create a `PcapBleWriter` with a file path or stream
2. Call `write_packet_message()` for each packet
3. Close the writer when finished

Sources:
- [python_cli/sniffle/packet_decoder.py:37-604]()
- [python_cli/sniffle/advdata/decoder.py:49-63]()
- [python_cli/sniffle/pcap.py:64-187]()

## Summary

The packet processing system in Sniffle's Python client provides a comprehensive framework for:
- Parsing raw BLE packets from the hardware
- Decoding different packet types and their specific fields
- Extracting and interpreting advertisement data
- Writing packets to PCAP files for analysis in Wireshark

This system forms the backbone of Sniffle's ability to capture, analyze, and present BLE communications in a human-readable and tool-compatible format.

---

# Page: Wireshark Integration

# Wireshark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_cli/sniffle/packet_decoder.py](python_cli/sniffle/packet_decoder.py)
- [python_cli/sniffle/pcap.py](python_cli/sniffle/pcap.py)
- [python_cli/sniffle/sniffer_state.py](python_cli/sniffle/sniffer_state.py)
- [python_cli/sniffle_extcap.py](python_cli/sniffle_extcap.py)

</details>



This page documents how Sniffle integrates with Wireshark for real-time Bluetooth Low Energy (BLE) packet analysis. Sniffle provides a Wireshark extcap plugin that allows users to capture, view, and analyze BLE packets directly within the Wireshark interface. For information about command-line usage without Wireshark, see [Command Line Tools](#3.1). For detailed instructions on setting up Wireshark with Sniffle, see [Wireshark Integration Guide](#4.4).

## 1. Extcap Plugin Architecture

Sniffle integrates with Wireshark through the "extcap" interface, which allows external capture programs to provide data to Wireshark. The integration follows this flow:

```mermaid
sequenceDiagram
    participant "Wireshark" as Wireshark
    participant "Sniffle Extcap Plugin" as Plugin
    participant "SniffleHW" as HW
    participant "Sniffle Device" as Device
    participant "BLE Environment" as BLE

    Wireshark->>Plugin: Query available interfaces
    Plugin-->>Wireshark: Return "Sniffle BLE sniffer" interface
    Wireshark->>Plugin: Query configuration options
    Plugin-->>Wireshark: Return available options

    Note over Wireshark,Plugin: User selects Sniffle and configures options

    Wireshark->>Plugin: Start capture (with options)
    Plugin->>Plugin: Create FIFOs/pipes
    Plugin->>HW: Initialize hardware interface
    HW->>Device: Configure for capture
    
    Device->>BLE: Monitor BLE traffic
    BLE-->>Device: BLE packets
    Device-->>HW: Raw packet data
    HW-->>Plugin: Decoded packet messages
    Plugin->>Plugin: Convert to PCAP format
    Plugin-->>Wireshark: Stream PCAP data

    Note over Wireshark,Plugin: User can control logging via button

    Wireshark->>Plugin: Control messages
    Plugin-->>Wireshark: Status updates
```

The `SniffleExtcapPlugin` class implements the extcap interface by responding to commands from Wireshark and managing the communication pipes for packet data and control messages. It handles the configuration options presented to the user in Wireshark's interface.

Sources: [python_cli/sniffle_extcap.py:62-537]()

## 2. PCAP Formatting for BLE

Sniffle uses a specialized PCAP format specifically designed for BLE Link Layer captures. This format includes BLE-specific metadata with each packet:

```mermaid
flowchart TD
    subgraph "PCAP Packet Structure"
        PH["PCAP Packet Header"]
        BP["BLE Packet Payload"]
        
        subgraph "BLE Payload Format"
            BH["BLE Header"]
            AA["Access Address"]
            CI["Coding Indicator (Coded PHY only)"]
            PD["Packet Data"]
            CRC["CRC"]
        end
    end
    
    PM["PacketMessage"] --> PcapWriter["PcapBleWriter"]
    PcapWriter --> PH
    PcapWriter --> BP
    BP --> BH
    BP --> AA
    BP --> CI
    BP --> PD
    BP --> CRC
    
    class PM,PcapWriter,PH,BP,BH,AA,CI,PD,CRC default;
```

The `PcapBleWriter` class handles the conversion between Sniffle's internal packet representation (`PacketMessage`) and the PCAP format. Key aspects include:

- Uses DLT (Data Link Type) 256, which is `DLT_BLUETOOTH_LE_LL_WITH_PHDR`
- Includes channel, RSSI, reference access address, and flags
- Correctly handles different PHY modes (1M, 2M, Coded S=8, Coded S=2)
- Supports advertising, data, and auxiliary packets
- Preserves packet timestamps, CRC status, and direction

Sources: [python_cli/sniffle/pcap.py:64-187]()

## 3. Capture Configuration Options

When using Sniffle through Wireshark, users can configure various capture options:

| Option | Description | Default |
|--------|-------------|---------|
| Sniffer serial port | The serial port connected to the Sniffle hardware | Required |
| Sniffer mode | Connection following, passive scanning, or active scanning | Connection following |
| Advertising channel | Channel to listen on (auto, all, 37, 38, 39) | Auto |
| Minimum RSSI | Filter packets by minimum signal strength (-128 to 0) | -128 |
| MAC Address | Filter packets by advertiser MAC | None |
| IRK | Filter packets by advertiser Identity Resolving Key | None |
| Advertisement string | Filter packets containing specific string | None |
| Preloaded encrypted con intervals | For following encrypted connections | None |
| Extended advertisements | Capture BT5 extended/auxiliary advertisements | No |
| Long range | Use coded PHY for primary advertising | No |
| Ignore encrypted PHY change | Don't follow PHY mode changes in encrypted connections | No |
| Allow CRC errors | Capture packets with CRC errors | No |

These options are defined in the `extcap_config()` method of the `SniffleExtcapPlugin` class and displayed in Wireshark's interface before starting capture.

Sources: [python_cli/sniffle_extcap.py:293-353]()

## 4. Packet Decoding Process

The following diagram illustrates how packets flow through the system from the Sniffle hardware to Wireshark:

```mermaid
flowchart LR
    Hardware["Sniffle Hardware"] --> HW["SniffleHW"]
    HW --> PKT["PacketMessage"]
    PKT --> DPKT["DPacketMessage"]
    DPKT --> PCAP["PcapBleWriter"]
    PCAP --> Wireshark["Wireshark Display"]

    subgraph "Packet Types"
        ADV["AdvertMessage"]
        DATA["DataMessage"]
        ADV_IND["AdvIndMessage"]
        CONN_IND["ConnectIndMessage"]
        LL_CTRL["LlControlMessage"]
    end
    
    DPKT --> ADV
    DPKT --> DATA
    ADV --> ADV_IND
    ADV --> CONN_IND
    DATA --> LL_CTRL
    
    ADV -.-> PCAP
    DATA -.-> PCAP
    ADV_IND -.-> PCAP
    CONN_IND -.-> PCAP
    LL_CTRL -.-> PCAP
```

The process involves:

1. `SniffleHW` receives raw packets from the hardware
2. `PacketMessage` objects are created with basic metadata (timestamp, RSSI, channel, etc.)
3. `DPacketMessage` and its subclasses decode packet contents based on type
4. `PcapBleWriter` formats the packets according to the PCAP BLE link-layer standard
5. Wireshark receives and displays the packets

This decoding chain allows Sniffle to provide detailed information about BLE-specific packet types and their contents to Wireshark.

Sources: [python_cli/sniffle/packet_decoder.py:37-603](), [python_cli/sniffle/pcap.py:113-179]()

## 5. Extcap Control Mechanism

Sniffle implements Wireshark's extcap control mechanism, allowing for communication between Wireshark and the plugin during capture:

```mermaid
flowchart TD
    subgraph "Control Communication"
        WS["Wireshark"]
        CTRLIN["Control-in FIFO"]
        CTRLOUT["Control-out FIFO"]
        PLUGIN["SniffleExtcapPlugin"]
        LOGGER["Log Handler"]
    end
    
    WS --> CTRLIN
    CTRLIN --> PLUGIN
    PLUGIN --> CTRLOUT
    CTRLOUT --> WS
    
    PLUGIN --> LOGGER
    LOGGER --> CTRLOUT
    
    class WS,CTRLIN,CTRLOUT,PLUGIN,LOGGER default;
```

The extcap control mechanism provides:

1. A control button in Wireshark to view capture logs
2. Status messages from Sniffle to Wireshark
3. Control messages from Wireshark to Sniffle
4. Graceful handling of capture termination

The control mechanism uses binary messages with specific formats defined by the Wireshark extcap interface. Sniffle implements message parsing and generation in the `readControlMessage()` and `writeControlMessage()` methods.

Sources: [python_cli/sniffle_extcap.py:428-536](), [python_cli/sniffle_extcap.py:538-551]()

## 6. Handling Special BLE Features

Sniffle's Wireshark integration handles several BLE-specific features:

### 6.1 PHY Mode Support

Sniffle supports all BLE PHY modes and correctly reports them to Wireshark:
- 1M PHY (standard)
- 2M PHY (higher data rate)
- Coded PHY with S=8 (long range)
- Coded PHY with S=2 (long range with higher data rate)

The PHY mode is encoded in the packet header's flags field before being sent to Wireshark.

Sources: [python_cli/sniffle/pcap.py:113-151]()

### 6.2 BLE 5 Extended Advertising

Sniffle can capture and decode BLE 5 extended advertising packets, including:
- Primary advertising channel packets
- Secondary (auxiliary) channel packets
- Chained advertisements
- Scan requests and responses on auxiliary channels

The system keeps track of extended advertising state to properly identify and label these packets.

Sources: [python_cli/sniffle/packet_decoder.py:426-556]()

### 6.3 Connection Following

When in connection following mode, Sniffle tracks connection parameters from `CONNECT_IND` packets and updates its internal state to follow the connection. Wireshark then receives both advertising and connection data packets.

Sources: [python_cli/sniffle/packet_decoder.py:378-425](), [python_cli/sniffle/packet_decoder.py:557-603]()

## 7. Using the Wireshark Integration

To use Sniffle with Wireshark:

1. Ensure Sniffle's Python CLI is properly installed and available in your PATH
2. Start Wireshark
3. Select "Sniffle BLE sniffer" from the capture interfaces
4. Configure the desired capture options
5. Start the capture
6. Use Wireshark's filter and analysis tools to examine the BLE traffic

During capture, you can click the "Log" button in Wireshark's toolbar to view detailed logs from Sniffle, which can be helpful for troubleshooting or understanding the capture process.

For more detailed setup and usage instructions, see [Wireshark Integration Guide](#4.4).

Sources: [python_cli/sniffle_extcap.py:557-558]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fw/makefile](fw/makefile)
- [python_cli/scanner.py](python_cli/scanner.py)
- [python_cli/sniff_receiver.py](python_cli/sniff_receiver.py)
- [python_cli/sniffle_extcap.py](python_cli/sniffle_extcap.py)

</details>



This guide provides practical instructions for using Sniffle to perform Bluetooth Low Energy (BLE) sniffing tasks. It covers installation, basic operation, advanced features, and Wireshark integration. For a high-level overview of Sniffle's architecture, see [System Architecture](#1.1). For details on the firmware running on the TI hardware, see [Firmware Architecture](#2).

## Installation and Setup

Before using Sniffle, you need to set up the hardware and software components.

### Hardware Requirements

Sniffle supports several TI hardware platforms:

| Hardware Platform | Support Status | Notes |
|------------------|----------------|-------|
| TI CC26x2R Launchpad | Full support | Default platform |
| TI CC1352R Launchpad | Full support | |
| TI CC1352P Launchpad | Full support | |
| TI CC2652R7 Launchpad | Full support | |
| SONOFF CC2652P USB Dongle Plus | Full support | Requires different flashing method |
| EC Catsniffer V3 | Full support | Requires Catnip Uploader |

### Firmware Installation

#### TI Launchpad Boards

1. Install DSLite (available through TI UniFlash)
2. Navigate to the `fw` directory
3. Run `make load` for the default CC26x2R platform
4. For other platforms, specify the platform:
   ```
   make PLATFORM=CC1352R1F load
   ```

#### SONOFF USB Dongle

Use the cc2538-bsl utility to flash the firmware:

```
python3 cc2538-bsl.py -p /dev/ttyUSB0 --bootloader-sonoff-usb -ewv sniffle_cc1352p1_cc2652p1.hex
```

#### Catsniffer V3

Use the Catnip Uploader tool:

```
python3 catnip_uploader.py load 2 COMPORT
```

### Python Requirements

Install the required Python package:

```
pip install pyserial
```

Sources: [README.md:22-43](), [README.md:95-148](), [README.md:159-206](), [fw/makefile:11-38]()

## Basic BLE Sniffing

### Command Line Interface Overview

```mermaid
flowchart TD
    User["User"]
    CLI["CLI Tool\nsniff_receiver.py"]
    HW["SniffleHW\nHardware Interface"]
    Firmware["Sniffer Firmware"]
    
    User -->|"Command-line arguments"| CLI
    CLI -->|"setup_sniffer()"| HW
    HW -->|"UART Commands"| Firmware
    Firmware -->|"BLE Packets"| HW
    HW -->|"Decoded Packets"| CLI
    CLI -->|"Formatted Output"| User
    
    class User,CLI,HW,Firmware box
```

Sniffle's primary CLI tool is `sniff_receiver.py`, which supports various command-line arguments to control sniffing behavior. The basic usage is:

```
./sniff_receiver.py [options]
```

### Core Command Line Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `-s`, `--serport` | Specify serial port | `--serport /dev/ttyACM0` |
| `-b`, `--baudrate` | Set baud rate (for 1M models) | `--baudrate 921600` |
| `-c`, `--advchan` | Select advertising channel (37, 38, 39) | `--advchan 38` |
| `-r`, `--rssi` | Filter by minimum RSSI | `--rssi -50` |
| `-m`, `--mac` | Filter by advertiser MAC | `--mac 12:34:56:78:9A:BC` |
| `-a`, `--advonly` | Passive scanning (don't follow connections) | `--advonly` |
| `-o`, `--output` | PCAP output file | `--output capture.pcap` |

### Basic Sniffing Examples

1. **Capture all advertisements on channel 38 with RSSI filter**:
   ```
   ./sniff_receiver.py -c 38 -r -50 -a
   ```

2. **Capture advertisements from a specific MAC address**:
   ```
   ./sniff_receiver.py -m 12:34:56:78:9A:BC -a -o data1.pcap
   ```

3. **Automatically lock onto the first device with strong signal**:
   ```
   ./sniff_receiver.py -m top -r -40 -o data2.pcap
   ```

### Packet Capture Process

```mermaid
sequenceDiagram
    participant User
    participant CLI as "sniff_receiver.py"
    participant HW as "SniffleHW"
    participant FW as "Firmware"
    participant BLE as "BLE Environment"
    
    User->>CLI: Launch with arguments
    CLI->>HW: make_sniffle_hw()
    CLI->>HW: setup_sniffer()
    HW->>FW: Configure sniffer parameters
    FW-->>BLE: Listen for packets
    
    loop Until Ctrl-C
        BLE->>FW: BLE packet
        FW->>HW: Packet data
        HW->>CLI: recv_and_decode()
        CLI->>User: Display packet info
        opt If -o specified
            CLI->>PCAP: Write to PCAP file
        end
    end
    
    User->>CLI: Ctrl-C
    CLI->>HW: cancel_recv()
```

Sources: [python_cli/sniff_receiver.py:25-86](), [python_cli/sniff_receiver.py:138-171](), [README.md:208-250](), [README.md:378-401]()

## Advanced Features

### MAC Address and Identity Filtering

The sniffer supports three mutually exclusive ways to identify devices:

1. **Static MAC Address** (`-m`): Filter by a fixed MAC address
2. **Identity Resolving Key** (`-i`): Track devices using Resolvable Private Addresses
3. **Advertisement String** (`-S`): Find devices based on advertisement content

```mermaid
graph TD
    subgraph "Target Device Filtering"
        MAC["MAC Filter\n-m option\nTargets specific address"]
        IRK["IRK Filter\n-i option\nTracks device across RPA changes"]
        STR["String Filter\n-S option\nSearches in advertisement data"]
    end
    
    subgraph "Sniffle Implementation"
        CMDT["CommandTask"]
        RADIOT["RadioTask"]
        RPA["RPA Resolver\nrpa_resolver.c"]
    end
    
    MAC -->|"Used by"| RADIOT
    IRK -->|"Configured in"| CMDT
    IRK -->|"Used by"| RPA
    STR -->|"Processed in"| RADIOT
    RPA -->|"Supports"| RADIOT

    class MAC,IRK,STR,CMDT,RADIOT,RPA box
```

#### IRK-based Filtering

For devices using Resolvable Private Addresses (RPAs), you can provide an Identity Resolving Key:

```
./sniff_receiver.py -i 4E0BEA5355866BE38EF0AC2E3F0EBC22
```

The IRK must be in big-endian format (MSB first).

#### Advertisement String Filtering

To find a device by content in its advertisement:

```
./sniff_receiver.py -S "hello"
```

For hexadecimal sequences, use escape sequences:

```
./sniff_receiver.py -S "\xDE\xAD\xBE\xEF"
```

### Extended Advertising

Bluetooth 5 introduced extended advertising with auxiliary packets. Sniffle supports capturing these with the `-e` option:

```
./sniff_receiver.py -e -r -55
```

For combined legacy and extended advertising:

```
./sniff_receiver.py -eH -m 12:34:56:78:9A:BC
```

### Coded PHY (Long Range) Mode

To capture on long range PHY:

```
./sniff_receiver.py -le -c 38
```

### Encrypted Connection Parameter Updates

For encrypted connections, you can preload expected connection parameters:

```
./sniff_receiver.py -Q 6:6,39:6
```

Format: `<interval>:<deltaInstant>`, where:
- `interval`: Connection interval in units of 1.25ms
- `deltaInstant`: Connection events between update command and application

### Additional Options

| Option | Description |
|--------|-------------|
| `-q`, `--quiet` | Hide empty data packets |
| `-n`, `--nophychange` | Ignore encrypted PHY mode changes |
| `-C`, `--crcerr` | Capture packets with CRC errors |
| `-p`, `--pause` | Pause sniffer after disconnect |
| `-d`, `--decode` | Decode advertising data |

Sources: [python_cli/sniff_receiver.py:87-132](), [README.md:251-337](), [README.md:402-432]()

## Active Scanning and Device Discovery

### Scanner Mode

Sniffle includes a dedicated scanner utility (`scanner.py`) for device discovery:

```mermaid
flowchart LR
    subgraph "Scanner Components"
        Scanner["scanner.py\nCommand-line Interface"]
        ScanMode["SnifferMode.ACTIVE_SCAN\nSends scan requests"]
        AdvList["advertisers Dictionary\nTracks discovered devices"]
    end
    
    subgraph "Packet Processing"
        HandlePkt["handle_packet()\nProcesses advertisements"]
        AdvClass["Advertiser Class\nStores device information"]
        DecodeAdv["decode_adv_data()\nParses advertisement fields"]
    end
    
    Scanner -->|"Configures"| ScanMode
    Scanner -->|"Maintains"| AdvList
    HandlePkt -->|"Updates"| AdvList
    AdvList -->|"Contains"| AdvClass
    Scanner -->|"Uses"| DecodeAdv
    
    class Scanner,ScanMode,AdvList,HandlePkt,AdvClass,DecodeAdv box
```

The scanner performs active scanning, sending scan requests to scannable devices and collecting both advertisements and scan responses.

### Basic Scanner Usage

```
./scanner.py -c 39 -r -50
```

Key options:
- `-c`: Advertising channel (37, 38, or 39)
- `-r`: RSSI filter
- `-l`: Use long range PHY
- `-d`: Decode advertising data
- `-o`: Save to PCAP file

### Scanner Output

The scanner provides a summary of discovered devices, showing:
- MAC address
- RSSI statistics (average, minimum, maximum)
- Number of received packets
- Advertisement and scan response content
- Decoded advertising data (with `-d`)

Sources: [python_cli/scanner.py:1-156](), [README.md:343-377]()

## Wireshark Integration

Sniffle includes a Wireshark plugin that allows capturing BLE traffic directly from the Wireshark interface.

### Plugin Installation

#### Linux/macOS
```
mkdir -p ~/.local/lib/wireshark/extcap
ln -s $(pwd)/python_cli/sniffle_extcap.py ~/.local/lib/wireshark/extcap
```

#### Windows
Copy the following files to your Wireshark personal extcap folder:
```
sniffle/
sniffle_extcap.py
sniffle_extcap.bat
```

The personal extcap folder can be found at: *Help* > *About Wireshark* > *Folders* > *Personal Extcap path*

### Using Sniffle with Wireshark

```mermaid
flowchart TD
    subgraph "Wireshark Integration"
        WS["Wireshark"]
        Extcap["sniffle_extcap.py\nExtcap Interface"]
        Config["extcap_config()\nDefines available options"]
        Capture["capture()\nManages BLE packet capture"]
    end
    
    subgraph "Hardware Interface"
        HW["make_sniffle_hw()\nHardware connection"]
        Setup["setup_sniffer()\nConfigure sniffer"]
        PCAP["PcapBleWriter\nFormat packets for Wireshark"]
    end
    
    WS -->|"Launch"| Extcap
    Extcap -->|"Register options"| Config
    Extcap -->|"Start capture"| Capture
    Capture -->|"Initialize"| HW
    Capture -->|"Configure"| Setup
    Capture -->|"Write packets"| PCAP
    PCAP -->|"Display packets"| WS
    
    class WS,Extcap,Config,Capture,HW,Setup,PCAP box
```

After installation:

1. Start Wireshark
2. Select *Capture* > *Refresh Interfaces* (if needed)
3. The "Sniffle BLE sniffer" interface should appear in the capture interfaces list
4. Select the Sniffle interface and click on the gear icon to configure:
   - Serial port
   - Sniffer mode
   - Advertising channel
   - Filters (RSSI, MAC, IRK, etc.)
   - Other options (extended advertising, long range, etc.)
5. Click "Start" to begin capturing

### Wireshark Plugin Features

The Wireshark plugin provides the same functionality as the command-line tools with a graphical interface:

- Selecting the serial port from a dropdown list
- Setting all sniffer options through a configuration dialog
- Viewing packets in real-time with Wireshark's analysis capabilities
- Using Wireshark's built-in filters and display features
- Logging sniffer status through a dedicated control button

Sources: [python_cli/sniffle_extcap.py:62-128](), [python_cli/sniffle_extcap.py:280-354](), [python_cli/sniffle_extcap.py:356-428](), [README.md:457-497]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| No packets being captured | Check RSSI filter, try different advertising channel |
| Cannot find serial port | Check device connections, try specifying port with `-s` |
| High latency in packet display | For TI Launchpad boards, consider firmware modification |
| Sniffer stopped responding | Reset the board using the reset button |
| Wrong baud rate for SONOFF | Use `-b 921600` for CP2102 (non-N) models |

### Hardware Reset

If the sniffer firmware locks up, press the reset button:
- On Launchpad boards: Located beside the micro USB port
- On SONOFF dongles: May require power cycling

### UART Latency Issues

TI XDS110 debuggers can exhibit latency at high baud rates. For critical timing applications, consider modifying the XDS110 firmware as described in the README.

Sources: [README.md:536-571](), [README.md:143-158]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fw/build_all_platforms.sh](fw/build_all_platforms.sh)
- [fw/cc13x4_cc26x4_tirtos7.lds](fw/cc13x4_cc26x4_tirtos7.lds)
- [fw/ccxml/CC1354P10.ccxml](fw/ccxml/CC1354P10.ccxml)
- [fw/makefile](fw/makefile)

</details>



This page provides detailed instructions for installing and setting up Sniffle, a Bluetooth Low Energy (BLE) sniffer for TI CC1352/CC26x2 hardware. It covers hardware requirements, development environment setup, firmware installation, and software configuration. For information on using Sniffle for capturing BLE traffic, see [Basic BLE Sniffing](#4.2), and for working with Wireshark integration, see [Wireshark Integration Guide](#4.4).

## Hardware Requirements

Sniffle supports several TI hardware platforms based on the CC1352, CC26x2, and related chips. Choose one of the following supported devices:

| Device Type | Model | Notes |
|-------------|-------|-------|
| TI Launchpad Boards | CC26x2R Launchpad<br>CC2652RB Launchpad<br>CC1352R Launchpad<br>CC1352P Launchpad<br>CC2652R7 Launchpad<br>CC1352P7 Launchpad<br>CC2651P3 Launchpad<br>CC1354P10 Launchpad | Include built-in XDS110 debugger |
| USB Dongles | SONOFF CC2652P USB Dongle Plus | Uses CP2102N USB/UART bridge |
| Dev Boards | ElectronicCats Catsniffer V3 | Uses CC1352 & RP2040 |

**Hardware Installation Diagram**

```mermaid
flowchart TD
    subgraph "Hardware Selection"
        TILaunchpad["TI Launchpad Boards"]
        SONOFF["SONOFF CC2652P USB Dongle"]
        Catsniffer["ElectronicCats Catsniffer V3"]
    end
    
    subgraph "Host Computer"
        USB["USB Port"]
    end
    
    TILaunchpad -->|"Micro USB Connection"| USB
    SONOFF -->|"USB Connection"| USB
    Catsniffer -->|"USB Connection"| USB
    
    USB -->|"Provides power & communication"| SerialPorts["Serial Ports:\n- XDS110 Debug Interface\n- Virtual COM Port"]
```

Sources: [README.md:23-34]()

## Development Environment Setup

### Prerequisites

To build and install Sniffle, you'll need the following components:

1. **ARM GNU Toolchain** for AArch32 bare-metal target (arm-none-eabi)
2. **TI SimpleLink Low Power F2 SDK** (7.41.00.17 recommended)
3. **TI DSLite Programmer Software** (available through UniFlash)
4. **Python 3.9+** with PySerial installed

```mermaid
flowchart TD
    subgraph "Development Environment Components"
        ARM["ARM GNU Toolchain\narm-none-eabi-gcc"]
        SDK["TI SimpleLink SDK 7.41.00.17"]
        DSLite["TI DSLite/UniFlash"]
        Python["Python 3.9+ with PySerial"]
    end
    
    ARM -->|"Used by"| Makefile["Sniffle Makefile"]
    SDK -->|"Required by"| Makefile
    Makefile -->|"Builds"| Firmware["Sniffle Firmware (.hex)"]
    DSLite -->|"Flashes"| Firmware
    Firmware -->|"Loaded onto"| Hardware["Target Hardware"]
    Python -->|"Runs"| Tools["Python CLI Tools\nsniffle_hw.py"]
    Tools -->|"Communicates with"| Hardware
```

Sources: [README.md:35-38](), [fw/makefile:1-10]()

### Installing ARM GNU Toolchain

1. Download ARM GNU Toolchain from [ARM's website](https://developer.arm.com/downloads/-/arm-gnu-toolchain-downloads)
2. Extract the package to a location on your system
3. Ensure the compiler binaries are in your PATH or update the makefile accordingly

**Note:** The arm-none-eabi-gcc provided through Linux package managers may lack required header files. It's recommended to use the toolchain directly from ARM.

Sources: [README.md:47-52]()

### Installing TI SDK

1. Download the TI SimpleLink Low Power F2 SDK version 7.41.00.17 from [TI's website](https://www.ti.com/tool/download/SIMPLELINK-LOWPOWER-F2-SDK/7.41.00.17)
2. Run the installer and accept the license agreement
3. Install to the default location (`~/ti/` on Linux/Mac)
4. Edit the `imports.mak` file within the SDK installation directory:

```
# Example modification for imports.mak
XDC_INSTALL_DIR        ?= $(HOME)/ti/xdctools_3_62_01_15_core
SYSCONFIG_TOOL         ?= $(HOME)/ti/sysconfig_1.18.1/sysconfig_cli.sh
CMAKE                  ?= cmake
PYTHON                 ?= python3
GCC_ARMCOMPILER        ?= $(HOME)/arm_tools/arm-gnu-toolchain-13.3.rel1-x86_64-arm-none-eabi
```

Sources: [README.md:54-93]()

### Installing DSLite/UniFlash

1. Download and install [UniFlash](http://www.ti.com/tool/download/UNIFLASH) for your platform
2. The DSLite executable will be located at:
   - Linux: `~/ti/uniflash_x.y.z/deskdb/content/TICloudAgent/linux/ccs_base/DebugServer/bin/DSLite`
   - Windows: In the UniFlash installation directory
3. Add the DSLite directory to your system PATH

Sources: [README.md:95-106]()

## Building the Firmware

You can either build the firmware from source or use pre-built binaries attached to GitHub releases.

### Building from Source

1. Navigate to the `fw` directory in the Sniffle repository
2. Run `make` to build for the default platform (CC26x2R)
3. To build for a different platform, specify the PLATFORM parameter:

```bash
# Example for building SONOFF CC2652P firmware
make clean
make PLATFORM=CC2652P1F
```

The following platforms are supported:

| Hardware | PLATFORM Value | Notes |
|----------|---------------|-------|
| CC26x2R Launchpad | CC2642R1F, CC2652R1F | Default |
| CC1352R Launchpad | CC1352R1F3 | |
| CC2652RB Launchpad | CC2652RB1F | |
| CC1352P/CC2652P Launchpad | CC1352P1F3, CC2652P1F | |
| CC2652R7 Launchpad | CC2652R74 | |
| CC1352P7 Launchpad | CC1352P74, CC2652P74 | |
| CC2651P3 Launchpad | CC2651P31 | |
| CC1354P10 Launchpad | CC1354P106 | |
| SONOFF Dongle (921600 baud) | CC2652P1F_1M | For dongles with CP2102 (non-N) |
| Catsniffer V3 | CC1352P74_1M | |

Sources: [fw/makefile:11-36](), [fw/build_all_platforms.sh:1-51]()

### Using Pre-built Binaries

Pre-built firmware binaries are available on the GitHub releases page. Download the appropriate `.hex` file for your hardware platform.

## Firmware Installation

### TI Launchpad Installation

1. Connect the Launchpad board to your computer via USB
2. In the `fw` directory, run:

```bash
make load PLATFORM=<platform>
```

Alternatively, use the UniFlash GUI to flash the compiled `sniffle.hex` binary.

Sources: [README.md:121-127]()

### SONOFF USB Dongle Installation

1. Download the [cc2538-bsl](https://github.com/JelmerT/cc2538-bsl) utility
2. Put the SONOFF dongle into bootloader mode by holding the boot button while plugging it in
3. Flash the firmware using:

```bash
python3 cc2538-bsl.py -p /dev/ttyUSB0 --bootloader-sonoff-usb -ewv sniffle_cc1352p1_cc2652p1.hex
```

**Warning:** For SONOFF dongles with the CP2102 (non-N) USB/UART bridge, use the `sniffle_cc1352p1_cc2652p1_1M.hex` firmware and add the `-b 921600` option when invoking Sniffle tools.

Sources: [README.md:128-157]()

### Catsniffer V3 Installation

1. Download the [CatSniffer-Tools](https://github.com/ElectronicCats/CatSniffer-Tools)
2. Navigate to the `catnip_uploader` directory
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. List available firmware releases:

```bash
python3 catnip_uploader.py releases
```

5. Install the firmware (replace COMPORT with your device's port):

```bash
python3 catnip_uploader.py load 2 COMPORT
```

Sources: [README.md:158-206]()

## Python Client Setup

### Dependencies

1. Install Python 3.9 or later
2. Install PySerial:

```bash
pip install pyserial
```

### Installation Verification

To verify that Sniffle hardware is correctly recognized:

1. Connect your Sniffle device to the computer
2. Run the scanner utility with verbose output:

```bash
python3 python_cli/scanner.py -v
```

You should see output indicating the device was detected and communication established.

```mermaid
flowchart TD
    subgraph "Sniffle Software Components"
        PythonCLI["Python CLI Tools"]
        SniffleHW["SniffleHW Class"]
        Wireshark["Wireshark Plugin"]
    end
    
    subgraph "Hardware"
        Device["Sniffle Device"]
        UART["UART Interface"]
    end
    
    PythonCLI -->|"Instantiates"| SniffleHW
    SniffleHW -->|"Communicates via\nSerial Protocol"| UART
    UART -->|"Connected to"| Device
    Wireshark -->|"Uses"| PythonCLI
    
    UART -->|"XDS110 or\nCP2102N"| SerialPort["Serial Port\n(/dev/ttyACM0, COM1, etc)"]
```

Sources: [README.md:208-254]()

## Wireshark Integration

Sniffle includes a Wireshark plugin that allows you to launch Sniffle directly from the Wireshark GUI.

### Installation on Linux/Mac

1. Find your Wireshark Personal Extcap folder:
   - Open Wireshark
   - Go to Help > About Wireshark > Folders > Personal Extcap path
   - Default location: `~/.local/lib/wireshark/extcap`

2. Create a symbolic link to the Sniffle extcap plugin:

```bash
mkdir -p ~/.local/lib/wireshark/extcap
ln -s /path/to/sniffle/python_cli/sniffle_extcap.py ~/.local/lib/wireshark/extcap
```

On macOS, you might need to edit the shebang line in `sniffle_extcap.py` to point directly to Python with PySerial installed.

Sources: [README.md:457-480]()

### Installation on Windows

1. Find your Wireshark Personal Extcap folder:
   - Located at `%USERPROFILE%\AppData\Roaming\Wireshark\extcap`

2. Copy the following files from the `python_cli` directory:
   - `sniffle/` directory
   - `sniffle_extcap.py`
   - `sniffle_extcap.bat`

3. Edit `sniffle_extcap.bat` if needed to specify the Python interpreter location:

```
@echo off
C:\path\to\python.exe "%~dp0sniffle_extcap.py" %*
```

Sources: [README.md:482-497]()

### Activating the Plugin

After installing the plugin, restart Wireshark or choose Capture > Refresh Interfaces to enable the Sniffle interface.

## Troubleshooting

### Common Issues

1. **Sniffer firmware locks up**: Reset the MCU using the reset button located beside the USB port on Launchpad boards.

2. **XDS110 UART latency issues**: For time-sensitive operations, you may need to modify the XDS110 firmware to improve UART latency:

```bash
cd ~/ti/uniflash_8.6.0/deskdb/content/TICloudAgent/linux/ccs_base/common/uscif/xds110/
cp firmware_3.0.0.28.bin firmware_3.0.0.28_fastuart.bin
printf '\x00\x1f' | dd of=firmware_3.0.0.28_fastuart.bin bs=1 seek=$((0x0A14)) conv=notrunc
```

Verify the SHA256 sum and flash:
```bash
./xdsdfu -m
./xdsdfu -f firmware_3.0.0.28_fastuart.bin -r
```

Sources: [README.md:525-580]()

3. **Build errors**: Ensure the SDK is installed correctly and the `imports.mak` file is properly configured.

4. **Wrong firmware variant**: Using an incorrect firmware variant may brick your device. Ensure you select the proper firmware for your hardware.

Sources: [README.md:151-157](), [README.md:194-206]()

## Installation Flowchart

```mermaid
flowchart TD
    Start["Start Installation"] --> HasHardware{"Have Sniffle\nHardware?"}
    
    HasHardware -->|"No"| BuyHardware["Purchase Supported Hardware:\nTI Launchpad, SONOFF Dongle, or Catsniffer V3"]
    BuyHardware --> HasHardware
    
    HasHardware -->|"Yes"| BuildChoice{"Build Firmware\nor Use Pre-built?"}
    
    BuildChoice -->|"Pre-built"| GetPrebuilt["Download Pre-built Firmware\nfrom GitHub Releases"]
    BuildChoice -->|"Build"| SetupEnv["Setup Development Environment:\n1. ARM GNU Toolchain\n2. TI SDK\n3. DSLite/UniFlash"]
    
    SetupEnv --> BuildFirmware["Build Firmware with make\nPLATFORM=<target>"]
    BuildFirmware --> FlashDevice
    GetPrebuilt --> FlashDevice
    
    FlashDevice{"Which\nDevice?"}
    FlashDevice -->|"TI Launchpad"| FlashLaunchpad["Flash with make load\nor UniFlash"]
    FlashDevice -->|"SONOFF Dongle"| FlashSonoff["Flash with cc2538-bsl"]
    FlashDevice -->|"Catsniffer V3"| FlashCatsniffer["Flash with catnip_uploader"]
    
    FlashLaunchpad --> SetupPython
    FlashSonoff --> SetupPython
    FlashCatsniffer --> SetupPython
    
    SetupPython["Install Python 3.9+ and PySerial"] --> WiresharkNeeded{"Wireshark\nIntegration?"}
    
    WiresharkNeeded -->|"Yes"| InstallWiresharkPlugin["Install Wireshark Plugin:\n1. Find Personal Extcap folder\n2. Install sniffle_extcap.py"]
    WiresharkNeeded -->|"No"| SkipWireshark["Skip Wireshark Setup"]
    
    InstallWiresharkPlugin --> TestSetup
    SkipWireshark --> TestSetup
    
    TestSetup["Test Setup with\nscanner.py"] --> End["Installation Complete"]
```

Sources: [README.md:22-206](), [README.md:457-497]()

---

# Page: Basic BLE Sniffing

# Basic BLE Sniffing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_cli/reset.py](python_cli/reset.py)
- [python_cli/scanner.py](python_cli/scanner.py)
- [python_cli/sniff_receiver.py](python_cli/sniff_receiver.py)
- [python_cli/sniffle/crc_ble.py](python_cli/sniffle/crc_ble.py)
- [python_cli/uart_test.py](python_cli/uart_test.py)
- [python_cli/version_check.py](python_cli/version_check.py)

</details>



This page explains how to perform basic Bluetooth Low Energy (BLE) packet capture using Sniffle. It covers fundamental sniffing operations including passive monitoring, active scanning, and connection following. For advanced features like advertisement filtering and BLE device impersonation, see [Advanced Features](#4.3). For instructions on using Sniffle with Wireshark, see [Wireshark Integration Guide](#4.4).

## Overview of BLE Sniffing

Basic BLE sniffing with Sniffle involves capturing BLE packets from the radio environment for analysis. Sniffle can operate in several modes to capture different types of BLE traffic.

```mermaid
flowchart TD
    subgraph "Sniffle System"
        Hardware["Sniffle Hardware\n(CC1352/CC26x2)"]
        CLI["Python CLI Tools\n(sniff_receiver.py, scanner.py)"]
        PCAP["PCAP File"]
    end
    
    subgraph "BLE Environment"
        Advertiser["BLE Advertiser"]
        Scanner["BLE Scanner"]
        Central["BLE Central"]
        Peripheral["BLE Peripheral"]
    end
    
    Advertiser -->|"Advertisements"| Hardware
    Scanner -->|"Scan Requests"| Hardware
    Peripheral -->|"Data Packets"| Hardware
    Central -->|"Data Packets"| Hardware
    
    Hardware -->|"Captured Packets"| CLI
    CLI -->|"Decoded Output"| Console["Console Output"]
    CLI -->|"Export"| PCAP
```

Sources: [python_cli/sniff_receiver.py:1-183](), [python_cli/scanner.py:1-156]()

## Sniffing Modes

Sniffle supports three primary sniffing modes, each represented by the `SnifferMode` enum in the code:

| Mode | Description | Use Case |
|------|-------------|----------|
| `PASSIVE_SCAN` | Only captures advertisements | Monitoring devices without interaction |
| `ACTIVE_SCAN` | Sends scan requests to get more information | Device discovery with detailed information |
| `CONN_FOLLOW` | Captures advertisements and follows connections | Full connection monitoring |

```mermaid
flowchart LR
    Start["Start Sniffle"]
    
    subgraph "Select Mode"
        Passive["PASSIVE_SCAN\nCollect advertisements only"]
        Active["ACTIVE_SCAN\nCollect advertisements\nand send scan requests"]
        Follow["CONN_FOLLOW\nFollow complete connections"]
    end
    
    Start --> Select
    Select --> Passive
    Select --> Active
    Select --> Follow
    
    Passive --> Configure
    Active --> Configure
    Follow --> Configure
    
    Configure["Configure parameters:\n- Channel\n- PHY mode\n- Filters"]
    
    Configure --> Capture["Begin capture"]
```

Sources: [python_cli/sniff_receiver.py:110-115](), [python_cli/sniff_receiver.py:39-45]()

## Primary Command-Line Tools

Sniffle provides two main Python CLI tools for basic BLE sniffing:

### sniff_receiver.py

The `sniff_receiver.py` tool is the primary interface for capturing BLE packets. It provides the most comprehensive feature set, including:

- Capturing advertisements
- Following connections
- Filtering by MAC address, IRK, or advertisement content
- Output to console and/or PCAP files

```mermaid
flowchart TD
    CLI["sniff_receiver.py"]
    
    subgraph "Hardware Setup"
        Setup["setup_sniffer()\n- Configure mode\n- Set channel\n- Set filters"]
        Flush["mark_and_flush()\nClear old packets"]
    end
    
    subgraph "Processing Loop"
        Receive["recv_and_decode()\nGet next packet"]
        Print["print_message()\nDisplay packet"]
        PCAP["write_packet_message()\nSave to PCAP"]
    end
    
    CLI --> Setup
    Setup --> Flush
    Flush --> Receive
    Receive --> Print
    Receive --> PCAP
    Print --> Receive
    PCAP --> Receive
```

Sources: [python_cli/sniff_receiver.py:24-147]()

### scanner.py

The `scanner.py` tool is focused specifically on device discovery. It:

- Always operates in `ACTIVE_SCAN` mode
- Collects statistics about discovered devices
- Presents a summary of discovered devices when stopped

Sources: [python_cli/scanner.py:48-124]()

## Basic Usage

### Setting Up a Basic Capture

To start a basic BLE sniffing session with `sniff_receiver.py`:

```
python sniff_receiver.py [-s SERIAL_PORT] [-c CHANNEL] [-m MAC_ADDRESS] [-o OUTPUT_FILE]
```

Key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-s, --serport` | Serial port connected to Sniffle hardware | Auto-detect |
| `-c, --advchan` | Advertising channel (37, 38, 39) | 37 |
| `-m, --mac` | Filter by advertiser MAC address | No filter |
| `-o, --output` | PCAP output filename | No PCAP output |
| `-r, --rssi` | Minimum RSSI filter value | -128 (no filter) |
| `-p, --pause` | Pause sniffer after disconnect | Disabled |

Sources: [python_cli/sniff_receiver.py:25-59]()

### Selecting the Sniffing Mode

To select a specific sniffing mode:

- For passive scanning (advertisements only): `--advonly` or `-a`
- For active scanning (with scan requests): `--scan` or `-A`
- For connection following (default): No flag needed

Sources: [python_cli/sniff_receiver.py:38-45]()

### Example: Capturing All Advertisements on Channel 37

```
python sniff_receiver.py -c 37 -a
```

This command:
1. Uses the default serial port
2. Listens on advertising channel 37
3. Sets passive scanning mode (advertisements only)
4. Outputs captured packets to the console

Sources: [python_cli/sniff_receiver.py:28-29](), [python_cli/sniff_receiver.py:38-39]()

### Example: Following a Specific Device Connection

```
python sniff_receiver.py -m 11:22:33:44:55:66 -o capture.pcap
```

This command:
1. Filters for advertisements from the specified MAC address
2. Follows any connections established by this device
3. Saves the captured packets to a PCAP file for analysis in Wireshark

Sources: [python_cli/sniff_receiver.py:34](), [python_cli/sniff_receiver.py:58]()

## Packet Capture Process

```mermaid
sequenceDiagram
    participant User
    participant SniffReceiver as "sniff_receiver.py"
    participant SniffleHW as "SniffleHW class"
    participant Hardware as "Sniffle Hardware"
    participant BLEDevice as "BLE Device"
    
    User->>SniffReceiver: Execute with parameters
    SniffReceiver->>SniffleHW: make_sniffle_hw()
    SniffReceiver->>SniffleHW: setup_sniffer()
    SniffleHW->>Hardware: Configure radio
    Hardware->>BLEDevice: Monitor BLE traffic
    BLEDevice->>Hardware: BLE packets
    loop Until interrupted
        Hardware->>SniffleHW: Raw packet data
        SniffleHW->>SniffReceiver: Decoded packet
        SniffReceiver->>User: Display packet info
        alt PCAP enabled
            SniffReceiver->>PCAP: Write packet
        end
    end
    User->>SniffReceiver: Interrupt (Ctrl+C)
    SniffReceiver->>SniffleHW: cancel_recv()
```

Sources: [python_cli/sniff_receiver.py:73-147]()

## Scanning for BLE Devices

The `scanner.py` tool is designed specifically for finding and gathering information about available BLE devices.

### Basic Scanner Usage

```
python scanner.py [-s SERIAL_PORT] [-c CHANNEL] [-r RSSI] [-o OUTPUT_FILE]
```

Key parameters mirror those in `sniff_receiver.py`, but the tool always uses `ACTIVE_SCAN` mode and presents a summary of discovered devices when stopped.

### Scanner Output Example

When you press Ctrl+C to stop scanning, the tool will display a summary of all discovered devices sorted by signal strength:

```
Scan Results:
================================================================================
AdvA: 11:22:33:44:55:66 Avg/Min/Max RSSI: -65.3/-70/-60 Hits: 47

Advertisement:
PDU type: ADV_IND, TxAdd: Random
AdvA: 11:22:33:44:55:66 (random)
Length: 31, RSSI: -65, Channel: 37, CRC: OK
Payload: 02 01 06 11 07 1B C5 D5 A5 02 00 89 86 E4 11 29 D2 01 00 88 77...

Scan Response:
PDU type: SCAN_RSP, TxAdd: Random
AdvA: 11:22:33:44:55:66 (random)
Length: 31, RSSI: -64, Channel: 37, CRC: OK
Payload: 14 09 4D 79 20 42 4C 45 20 44 65 76 69 63 65 03 19 80 01 02 05...
================================================================================
```

Sources: [python_cli/scanner.py:98-124]()

## Troubleshooting

If you encounter issues with the Sniffle hardware not responding correctly, you can use the reset utility:

```
python reset.py [-s SERIAL_PORT]
```

This will attempt to reset the firmware and reestablish communication with the hardware.

To check if your Sniffle hardware is running the correct firmware version, use:

```
python version_check.py [-s SERIAL_PORT]
```

Sources: [python_cli/reset.py:11-33](), [python_cli/version_check.py:10-27]()

## Next Steps

After mastering basic BLE sniffing, you can:

1. Explore advanced filtering and targeting options in [Advanced Features](#4.3)
2. Learn to use Sniffle with Wireshark in [Wireshark Integration Guide](#4.4)
3. Analyze the captured packets using the PCAP files generated during sniffing

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [python_cli/advertiser.py](python_cli/advertiser.py)
- [python_cli/initiator.py](python_cli/initiator.py)

</details>



This page details the advanced capabilities of the Sniffle BLE sniffer beyond basic packet capture. These features enable sophisticated BLE analysis including connection following across frequency hops, connection parameter inference, BLE device impersonation, and handling of complex BLE 5+ features.

For basic BLE sniffing, see [Basic BLE Sniffing](#4.2). For integration with Wireshark, see [Wireshark Integration Guide](#4.4).

## Connection Following

One of Sniffle's most powerful features is its ability to follow BLE connections as they hop between data channels using either Channel Selection Algorithm #1 (CSA#1) or Channel Selection Algorithm #2 (CSA#2).

```mermaid
sequenceDiagram
    participant "Advertisement Channel (37-39)" as AdvChan
    participant "Sniffle" as Sniffle
    participant "Data Channels (0-36)" as DataChan
    
    Note over AdvChan, DataChan: Connection Establishment
    AdvChan->>Sniffle: CONNECT_IND
    Note right of Sniffle: Extract connection parameters:<br>- Access Address<br>- CRC Init<br>- Hop interval<br>- Channel Map<br>- Hop increment
    
    Note over Sniffle, DataChan: Connection Following
    Sniffle->>DataChan: Calculate initial data channel
    loop For each connection event
        Note right of Sniffle: Listen on current channel
        DataChan->>Sniffle: Receive data PDUs
        Note right of Sniffle: Process connection updates
        Note right of Sniffle: Calculate next channel
        Sniffle->>DataChan: Hop to next channel
    end
```

Sources: [fw/RadioTask.c:626-638](), [fw/RadioTask.c:839-878]()

### Connection Parameter Inference

When following connections where not all parameters are known (common when catching a connection in progress), Sniffle can infer the missing parameters:

- **Channel Map**: Tests channels to determine the active channel map
- **Connection Interval**: Measures timing between packets to infer the interval
- **Window Offset**: Calculates the timing offset in encrypted connections

This inference works across all connection states and handles PHY changes, connection parameter updates, and channel map updates.

Sources: [fw/RadioTask.c:191-230](), [fw/RadioTask.c:232-340]()

### Handling Encrypted Connections

Sniffle provides specialized features for following encrypted connections without having the encryption key:

#### Instant Hopping

The `instaHop` feature allows Sniffle to quickly move to the next channel after receiving the expected data, significantly improving the efficiency of following encrypted connections.

```mermaid
flowchart TD
    A["Receive Packet on Channel N"] --> B{"More Data Flag Set?"}
    B -->|"Yes"| C["Continue Listening on Channel N"]
    B -->|"No"| D["Calculate Next Channel (N+1)"]
    D --> E["Hop to Channel N+1"]
    C --> F{"Connection Event Complete?"}
    F -->|"Yes"| D
    F -->|"No"| C
```

Sources: [fw/RadioTask.c:120](), [fw/RadioTask.c:947-948]()

#### Encrypted Parameter Changes

For connections using encryption, Sniffle provides methods to handle connection parameter changes:

- **Preloaded Parameter Updates**: Load expected parameter changes in advance
- **PHY Change Detection**: Detect and adapt to PHY changes in encrypted connections
- **Connection Interval Inference**: Infer connection interval changes by observing timing patterns

Sources: [fw/RadioTask.c:101-117](), [fw/RadioTask.c:966-1036]()

## BLE Device Impersonation

Sniffle can function as either a BLE central or peripheral device, allowing for more interactive analysis.

```mermaid
flowchart TD
    subgraph "Sniffle Device Roles"
        CentralState["CENTRAL\nInitiate connections\nSend commands"]
        PeripheralState["PERIPHERAL\nRespond to connection requests\nSend/receive data"]
        AdvertisingState["ADVERTISING\nBroadcast advertisements\nRespond to scan requests"]
        ScanningState["SCANNING\nDiscovery of advertisements\nSend scan requests"]
    end
    
    AdvertisingState -->|"Connection established"| PeripheralState
    ScanningState -->|"Initiate connection"| CentralState
    CentralState -->|"Disconnect"| ScanningState
    PeripheralState -->|"Disconnect"| AdvertisingState
```

Sources: [fw/RadioTask.c:463-587](), [fw/RadioTask.h:46-62]()

### Central (Initiator) Mode

In central mode, Sniffle can:
- Initiate connections to peripherals
- Send Link Layer control PDUs (LL_PING_REQ, LL_CONNECTION_UPDATE_IND, etc.)
- Maintain timing as the connection master

The `initiator.py` script provides a Python interface for initiating connections:

Sources: [python_cli/initiator.py:1-161]()

### Peripheral (Advertiser) Mode

In peripheral mode, Sniffle can:
- Broadcast advertisements with custom data
- Respond to scan requests
- Accept connections from central devices

The `advertiser.py` script demonstrates creating a Bluetooth peripheral:

Sources: [python_cli/advertiser.py:1-74]()

### Advanced Advertising Features

Sniffle supports both legacy and extended advertising formats:

- **Legacy Advertising**: Basic advertising using channels 37-39
- **Extended Advertising**: BLE 5+ extended advertising with auxiliary channels
- **Custom Advertisement Data**: Full control over advertisement content
- **Scan Response Data**: Custom scan response content

Sources: [fw/RadioTask.c:560-586](), [fw/RadioTask.h:50-62]()

## Advertisement Analysis Features

### Auxiliary Advertisement Tracking

Sniffle can follow secondary advertisement channels referenced in primary advertisements, allowing complete tracking of BLE 5+ Extended Advertising chains.

```mermaid
sequenceDiagram
    participant Primary as "Primary Channel (37-39)"
    participant Secondary as "Secondary Channel (0-36)"
    participant Sniffle as "Sniffle"
    
    Primary->>Sniffle: ADV_EXT_IND with AuxPtr
    Note right of Sniffle: Extract AuxPtr:<br>Channel, Offset, PHY
    Note right of Sniffle: Schedule secondary scan
    Sniffle->>Secondary: Tune to secondary channel
    Secondary->>Sniffle: AUX_ADV_IND
    Note right of Sniffle: Process extended data
    
    alt Has more AuxPtr
        Note right of Sniffle: Schedule next auxiliary
        Sniffle->>Secondary: Follow chain
    end
```

Sources: [fw/RadioTask.c:360-369](), [fw/RadioTask.c:1103-1213]()

### Advertisement Hopping

For capturing advertisements in busy environments, Sniffle supports hopping between advertising channels (37, 38, and 39) to track specific advertisers.

- **Advertisement Interval Measurement**: Automatically measure the advertisement interval
- **Smart Hop Timing**: Calculate optimal hop times to catch advertisements and connection requests
- **Advertisement Caching**: Cache advertisement headers to detect connection algorithm capabilities

Sources: [fw/RadioTask.c:376-440](), [fw/RadioTask.c:676-821]()

## Advanced PHY Features

Sniffle supports all BLE PHY modes:

| PHY Mode | Data Rate | Description |
|----------|-----------|-------------|
| PHY_1M   | 1 Mbps    | Standard BLE rate |
| PHY_2M   | 2 Mbps    | High-speed rate (BLE 5+) |
| PHY_CODED | 125/500 Kbps | Long range coded PHY (BLE 5+) |

Sniffle can:
- Capture packets on any PHY mode
- Follow PHY changes during a connection
- Use different PHYs for primary and secondary advertisements
- Automatically handle PHY changes in encrypted connections

Sources: [fw/RadioTask.c:72](), [fw/RadioTask.c:1078-1097]()

## Clock Synchronization

Maintaining accurate timing is critical for following connections. Sniffle implements sophisticated clock synchronization:

- **Anchor Point Tracking**: Track the exact timing of connection events
- **Clock Drift Compensation**: Adjust for clock drift between devices
- **Window Widening**: Account for timing uncertainties when following connections
- **Median Filtering**: Use statistical methods to improve timing accuracy

Sources: [fw/RadioTask.c:190-230](), [fw/RadioTask.c:907-927]()

## Practical Usage Examples

### Following Encrypted Connections

To effectively follow encrypted connections:

1. Enable instant hopping:
   ```
   sniffle_hw.cmd_instahop(True)
   ```

2. For encrypted connections with known parameter updates, preload them:
   ```
   sniffle_hw.cmd_interval_preload([(interval1, offset1), (interval2, offset2)])
   ```

3. For encrypted connections with PHY changes, preload the expected PHY:
   ```
   sniffle_hw.preload_phy_update(False, PHY_2M)
   ```

### Creating a Custom BLE Peripheral

To create a custom BLE peripheral device:

1. Set random address:
   ```
   sniffle_hw.random_addr()
   ```

2. Configure advertising data:
   ```
   adv_data = bytes([...])  # Custom advertising data
   scan_rsp = bytes([...])  # Custom scan response
   ```

3. Start advertising:
   ```
   sniffle_hw.cmd_advertise(adv_data, scan_rsp)
   ```

### Targeting Specific Devices

To target specific devices by various criteria:

1. By MAC address:
   ```
   sniffle_hw.cmd_mac([0x11, 0x22, 0x33, 0x44, 0x55, 0x66], random=True)
   ```

2. By IRK (Identity Resolving Key) for tracking devices using Resolvable Private Addresses:
   ```
   sniffle_hw.cmd_irk(irk_bytes, clear=False)
   ```

3. By advertisement content:
   ```
   # Get MAC from device advertising specific string
   mac_bytes, is_public = get_mac_from_string(b"Device Name")
   ```

Sources: [python_cli/initiator.py:67-125]()

## Notes and Limitations

- Following encrypted connections without the key means payload data cannot be decrypted
- Clock drift can eventually cause connection following to fail over very long periods
- Instant hopping can miss some packets if both directions have data simultaneously
- Certain combinations of connection parameters may be challenging to infer automatically

---

# Page: Wireshark Integration Guide

# Wireshark Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fw/makefile](fw/makefile)
- [python_cli/sniffle_extcap.py](python_cli/sniffle_extcap.py)

</details>



## 1. Overview

This guide explains how to integrate Sniffle with Wireshark for real-time Bluetooth Low Energy (BLE) packet analysis. Sniffle provides a Wireshark extcap plugin that allows you to capture BLE traffic directly from the Wireshark interface, making it easier to analyze BLE communications with Wireshark's powerful protocol analysis features.

For information about general command-line usage of Sniffle without Wireshark, see [Basic BLE Sniffing](#4.2). For details about Sniffle's Python client architecture that supports the Wireshark integration, see [Python Client Architecture](#3).

Sources: [README.md:457-498]()

## 2. System Architecture

The Wireshark integration leverages Wireshark's extcap interface, which allows external capture programs to be launched from within Wireshark. The following diagram illustrates how Sniffle integrates with Wireshark:

```mermaid
flowchart TD
    subgraph "Wireshark"
        WS["Wireshark GUI"]
        EXTCAP["Extcap Interface"]
    end

    subgraph "Sniffle Python Client"
        PLUGIN["sniffle_extcap.py"]
        PCAPW["PcapBleWriter"]
        SNHW["SniffleHW Class"]
    end

    subgraph "Sniffle Hardware"
        FW["Sniffle Firmware"]
        RADIO["TI CC1352/CC26x2 Radio"]
    end

    BLE["BLE Device Traffic"]

    WS --> EXTCAP
    EXTCAP <--> PLUGIN
    PLUGIN --> PCAPW
    PCAPW --> WS
    PLUGIN --> SNHW
    SNHW <--> FW
    FW <--> RADIO
    RADIO <--> BLE
```

The integration works as follows:
1. Wireshark launches the Sniffle extcap plugin (`sniffle_extcap.py`) when the user selects the Sniffle capture interface
2. The plugin establishes communication with the Sniffle hardware through the `SniffleHW` class
3. BLE packets captured by the Sniffle hardware are sent to the plugin
4. The plugin formats the packets using `PcapBleWriter` and sends them to Wireshark for display

Sources: [python_cli/sniffle_extcap.py:21-27](), [README.md:457-460]()

## 3. Installation

### 3.1 Prerequisites

Before installing the Wireshark plugin, ensure you have:
- Wireshark installed (current version recommended)
- Sniffle repository cloned or downloaded
- Python 3.9+ with PySerial installed
- Sniffle hardware configured (see [Installation and Setup](#4.1))

Sources: [README.md:38](), [README.md:457-460]()

### 3.2 Finding Your Wireshark Extcap Folder

The first step is to locate your Wireshark extcap folder:

1. Open Wireshark
2. Go to **Help** > **About Wireshark**
3. Select the **Folders** tab
4. Look for the **Personal Extcap path** entry

Common locations:
- Linux/Mac OS: `~/.local/lib/wireshark/extcap`
- Windows: `%USERPROFILE%\AppData\Roaming\Wireshark\extcap`

Sources: [README.md:461-467]()

### 3.3 Installing on Linux/Mac OS

On Linux and macOS systems, you can create a symbolic link to the Sniffle extcap plugin:

```bash
mkdir -p ~/.local/lib/wireshark/extcap
ln -s /path/to/sniffle/python_cli/sniffle_extcap.py ~/.local/lib/wireshark/extcap
```

Replace `/path/to/sniffle` with the actual path to your Sniffle repository.

**Note for Mac OS users:** Wireshark on macOS may try to use the Xcode Python rather than the Python in your PATH. If the Sniffle plugin doesn't appear in Wireshark's interfaces, you may need to edit the shebang line of `sniffle_extcap.py` to directly point to the Python with PySerial installed.

Sources: [README.md:468-480]()

### 3.4 Installing on Windows

On Windows, you need to copy the following files from the `python_cli` directory to your Wireshark extcap folder:

```
sniffle/
sniffle_extcap.py
sniffle_extcap.bat
```

If Python is not in your PATH, you may need to edit `sniffle_extcap.bat` to specify the full path to your Python interpreter:

```batch
@echo off
C:\path\to\python.exe "%~dp0sniffle_extcap.py" %*
```

Sources: [README.md:482-497]()

### 3.5 Verifying Installation

After installing the plugin:

1. Restart Wireshark or select **Capture** > **Refresh Interfaces**
2. The Sniffle interface should appear in the list of available capture interfaces

Sources: [README.md:497-498]()

## 4. Capture Configuration

The Sniffle Wireshark plugin provides various configuration options to customize your BLE packet capture. These options are accessible through Wireshark's interface configuration dialog.

```mermaid
flowchart TD
    START["Start Wireshark"]
    CAPTURE["Open Capture Interfaces"]
    SNIFFLE["Locate 'Sniffle BLE sniffer'"]
    CONFIG["Click Settings icon"]
    OPTIONS["Configure capture options"]
    START --> CAPTURE
    CAPTURE --> SNIFFLE
    SNIFFLE --> CONFIG
    CONFIG --> OPTIONS
```

### 4.1 Available Options

When configuring Sniffle through Wireshark, the following options are available:

| Option | Description | Default |
|--------|-------------|---------|
| Sniffer serial port | The serial port connected to your Sniffle hardware | (required) |
| Sniffer mode | Connection following, passive scanning, or active scanning | Connection following |
| Advertising channel | Which advertising channel to listen on (37, 38, 39, auto, or all) | Auto |
| Minimum RSSI | Filter packets by signal strength | -128 (disabled) |
| MAC Address | Filter packets by advertiser MAC address | (none) |
| IRK | Filter packets by advertiser Identity Resolving Key | (none) |
| Advertisement string | Filter for advertisements containing a specific string | (none) |
| Preloaded encrypted con intervals | Expected encrypted connection interval changes | (none) |
| Extended advertisements | Capture BT5 extended advertisements | No |
| Long range | Use long range (coded) PHY for primary advertising | No |
| Ignore encrypted PHY change | Ignore encrypted PHY mode changes | No |
| Allow CRC errors | Capture packets with CRC errors | No |

Sources: [python_cli/sniffle_extcap.py:294-354]()

### 4.2 Configuration Logic and Constraints

The plugin enforces several constraints on configuration options:

- To hop across advertising channels (when "all" is selected), you must specify a MAC address or IRK
- Long-range PHY is only supported with extended advertising enabled
- Long-range PHY does not support advertising channel hopping
- You can only use one of MAC, IRK, or advertisement string filtering at a time

Sources: [python_cli/sniffle_extcap.py:264-272]()

## 5. Using Sniffle with Wireshark

### 5.1 Starting a Capture

To capture BLE traffic with Sniffle through Wireshark:

1. Open Wireshark
2. In the main interface, locate "Sniffle BLE sniffer" in the capture interfaces list
3. Configure capture options by clicking the settings icon next to the interface
4. Click the start button (or double-click the interface) to begin capturing

Wireshark will launch the Sniffle extcap plugin, which communicates with the Sniffle hardware to capture BLE packets.

### 5.2 Capture Process

This diagram illustrates the sequence of events during a BLE packet capture through Wireshark:

```mermaid
sequenceDiagram
    participant Wireshark
    participant Plugin as sniffle_extcap.py
    participant Hardware as SniffleHW
    participant Firmware as Sniffle Firmware
    participant BLE as BLE Device

    Wireshark->>Plugin: Start capture with options
    Plugin->>Plugin: Parse configuration
    Plugin->>Hardware: Initialize hardware interface
    Hardware->>Firmware: Configure sniffer
    Firmware->>Firmware: Set up radio (channel, filters)
    Plugin->>Wireshark: Send PCAP header
    Wireshark->>Plugin: Send INITIALIZED message
    loop Capture Loop
        BLE->>Firmware: Transmit BLE packet
        Firmware->>Hardware: Send packet data
        Hardware->>Plugin: Decoded packet
        Plugin->>Wireshark: Write packet to PCAP
    end
    Wireshark->>Plugin: Stop capture
    Plugin->>Hardware: Cancel receive
    Plugin->>Plugin: Close FIFOs
```

The capture process involves the following key components:

1. **Control Flow**:
   - The plugin receives commands from Wireshark through control FIFOs
   - Wireshark sends an INITIALIZED message to the plugin
   - The plugin can send log messages back to Wireshark

2. **Data Flow**:
   - BLE packets are captured by the Sniffle hardware
   - The plugin decodes the packets and writes them to a PCAP stream
   - Wireshark receives the PCAP data and displays it

Sources: [python_cli/sniffle_extcap.py:356-428](), [python_cli/sniffle_extcap.py:470-486]()

### 5.3 Analyzing BLE Traffic

Once BLE packets are captured in Wireshark, you can use Wireshark's analysis capabilities:

- View packet details and raw data
- Apply display filters (e.g., `btatt` for ATT protocol, `bthci_evt` for HCI events)
- Follow BLE connections
- Analyze BLE advertisements
- Export packet data for further analysis

The captured packets follow the same format as those from Ubertooth, making them compatible with existing Wireshark dissectors for BLE protocols.

## 6. Troubleshooting

### 6.1 Plugin Not Appearing in Wireshark

If the Sniffle interface doesn't appear in Wireshark:

- Verify that the plugin is correctly installed in the Wireshark extcap folder
- Check that `sniffle_extcap.py` has execute permissions (on Linux/Mac)
- Make sure PySerial is installed for the Python version being used
- On Mac OS, check that the shebang line in `sniffle_extcap.py` points to the correct Python executable
- Refresh the interfaces in Wireshark (**Capture** > **Refresh Interfaces**)

Sources: [README.md:476-480](), [README.md:497-498]()

### 6.2 Connection Issues

If Wireshark cannot connect to the Sniffle hardware:

- Check that the correct serial port is selected
- Verify that the Sniffle hardware is properly connected
- Make sure no other applications are using the serial port
- On Windows, try using the full COM port name (e.g., `//./COM3` instead of just `COM3`)

If you encounter persistent issues:

- Check the logs by clicking the "Log" button in the Wireshark toolbar
- Set the `SNIFFLE_LOG_FILE` and `SNIFFLE_LOG_LEVEL` environment variables for additional debugging

Sources: [python_cli/sniffle_extcap.py:77-94](), [python_cli/sniffle_extcap.py:287]()

### 6.3 Capturing Issues

If you experience problems during capture:

- Try different advertising channels
- Adjust the RSSI filter if you're not seeing expected packets
- Reset the Sniffle hardware if it becomes unresponsive
- Ensure the Sniffle firmware is up to date

For any hardware-related issues, refer to the main Sniffle documentation.

## 7. Internal Architecture

For those interested in the technical implementation, here's how the Sniffle extcap plugin is structured:

```mermaid
classDiagram
    class SniffleExtcapPlugin {
        -args
        -logger
        -hw
        -captureStream
        -controlReadStream
        -controlWriteStream
        -controlThread
        -captureStopped
        -controlsInitialized
        +main()
        +loadArgs()
        +parseArgs()
        +extcap_interfaces()
        +extcap_dlts()
        +extcap_config()
        +capture()
        +open_pipes()
        +close_pipes()
        +get_mac_from_string()
        +controlThreadMain()
        +readControlMessage()
        +writeControlMessage()
        +stopCapture()
    }
    
    class SniffleExtcapLogHandler {
        +plugin
        +emit()
    }
    
    class ArgumentParser {
        +error()
    }
    
    SniffleExtcapPlugin --> SniffleExtcapLogHandler
    SniffleExtcapPlugin --> ArgumentParser
```

The plugin follows Wireshark's extcap interface protocol, which involves:

1. **Interface Discovery**: When Wireshark starts, it calls the plugin with `--extcap-interfaces` to list available capture interfaces
2. **Configuration**: Wireshark calls the plugin with `--extcap-config` to get the configuration options
3. **Capture**: When the user starts a capture, Wireshark calls the plugin with `--capture` and other parameters
4. **Control Communication**: During capture, Wireshark and the plugin exchange control messages through FIFOs

Sources: [python_cli/sniffle_extcap.py:62-537]()

## 8. Summary

The Sniffle Wireshark integration provides a seamless way to capture and analyze BLE traffic directly from the Wireshark interface. By understanding the installation process, configuration options, and capture workflow, you can effectively use Sniffle with Wireshark for BLE protocol analysis.

For more advanced BLE sniffing features, refer to [Advanced Features](#4.3).

---

# Page: Developer Reference

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [python_cli/sniffle/packet_decoder.py](python_cli/sniffle/packet_decoder.py)
- [python_cli/sniffle/pcap.py](python_cli/sniffle/pcap.py)
- [python_cli/sniffle/sniffer_state.py](python_cli/sniffle/sniffer_state.py)
- [python_cli/sniffle/sniffle_hw.py](python_cli/sniffle/sniffle_hw.py)

</details>



This document provides comprehensive technical information for developers who want to extend or modify the Sniffle Bluetooth Low Energy sniffer. It covers key APIs, interfaces, and design patterns used throughout the codebase. For user documentation and usage guides, please refer to the [Usage Guide](#4) section. For information on building the firmware from source, see [Building from Source](#5.1).

## System Architecture Overview

Before diving into development details, it's important to understand Sniffle's overall architecture from a developer's perspective. The following diagram illustrates the key interfaces and components developers will interact with:

```mermaid
classDiagram
    class RadioTask {
        +init()
        +reactToPDU()
        +setChanAAPHYCRCI()
        +setFollowConnections()
        +setAuxAdvEnabled()
    }
    
    class RadioWrapper {
        +init()
        +recvFrames()
        +recvAdv3()
        +advertise3()
        +scan()
    }
    
    class PacketTask {
        +indicatePacket()
    }
    
    class SniffleHW {
        +cmd_chan_aa_phy()
        +cmd_rssi()
        +cmd_mac()
        +cmd_follow()
        +recv_and_decode()
        +setup_sniffer()
    }
    
    class PacketDecoder {
        +PacketMessage
        +DPacketMessage
        +AdvertMessage
        +DataMessage
    }
    
    class PcapWriter {
        +write_packet()
        +write_packet_message()
    }
    
    RadioTask --> RadioWrapper : uses
    RadioTask --> PacketTask : sends packets to
    SniffleHW --> PacketDecoder : decodes using
    SniffleHW --> PcapWriter : writes to
    PacketTask --> "Serial/UART" : transmits to host
    "Serial/UART" --> SniffleHW : receives from device
```

Sources: [fw/RadioTask.c:1-590](), [python_cli/sniffle/sniffle_hw.py:1-557](), [python_cli/sniffle/packet_decoder.py:1-604]()

## Core Components and Interfaces

### Firmware Components

#### RadioTask

RadioTask is the central component of the firmware, managing BLE radio operations. It coordinates different operational modes like passive sniffing, connection following, and advertising.

Key interfaces:

```mermaid
flowchart LR
    subgraph "RadioTask API"
        RT_init["RadioTask_init()"]
        RT_react["reactToPDU()"]
        RT_setChan["setChanAAPHYCRCI()"]
        RT_setFollow["setFollowConnections()"]
        RT_setAux["setAuxAdvEnabled()"]
    end
    
    subgraph "State Management"
        RT_init --> State["State Machine\n(SnifferState enum)"]
        RT_react --> State
    end
    
    subgraph "External Components"
        State --> RadioWrapper["RadioWrapper\n(Radio hardware abstraction)"]
        State --> PacketTask["PacketTask\n(Packet processing)"]
        State --> TXQueue["TXQueue\n(Transmit queue)"]
        State --> AuxAdvScheduler["AuxAdvScheduler\n(Secondary adv timing)"]
    end
```

The RadioTask state machine operates in several modes defined in the `SnifferState` enum:

- STATIC: Fixed channel listening
- ADVERT_SEEK: Looking for advertisements
- ADVERT_HOP: Following advertisements on channels 37/38/39
- DATA: Following a BLE connection
- PAUSED: Temporarily suspended operation
- INITIATING: Establishing a connection as central
- CENTRAL: Connected as central device
- PERIPHERAL: Connected as peripheral device
- ADVERTISING: Sending advertisements
- SCANNING: Active scanning
- ADVERTISING_EXT: Sending extended advertisements

Sources: [fw/RadioTask.c:47-60](), [fw/RadioTask.h:7-110](), [python_cli/sniffle/sniffer_state.py:7-19]()

#### RadioWrapper

RadioWrapper provides an abstraction layer for TI's RF Core driver, allowing RadioTask to control radio operations without dealing with hardware-specific details. It handles:

- Packet reception and transmission
- Channel and PHY mode configuration
- Access address and CRC initialization

Sources: [fw/RadioTask.c:26-33](), [fw/RadioTask.h:13-14]()

#### PacketTask

PacketTask processes received BLE packets before sending them to the host computer. It applies filters, formats packet data, and queues it for transmission over UART.

Sources: [fw/RadioTask.c:30-31]()

### Python Client Components

#### SniffleHW

SniffleHW is the primary interface to the Sniffle hardware from Python. It sends commands to control the device and receives and processes packet data.

```mermaid
flowchart TD
    subgraph "SniffleHW Class"
        Init["__init__(serport, logger, timeout, baudrate)"]
        SendCmd["_send_cmd(cmd_byte_list)"]
        CmdMethods["Command Methods\ncmd_chan_aa_phy()\ncmd_rssi()\ncmd_mac()\ncmd_follow()\netc."]
        RecvMsg["_recv_msg(desync)"]
        RecvDecode["recv_and_decode(desync)"]
        SetupSniffer["setup_sniffer(mode, chan, targ_mac, ...)"]
    end
    
    Init --> SendCmd
    CmdMethods --> SendCmd
    RecvMsg --> RecvDecode
    SetupSniffer --> CmdMethods
    
    SendCmd --> Serial["Serial Communication"]
    Serial --> RecvMsg
    RecvDecode --> PacketDecode["Packet Decoding"]
```

The SniffleHW class provides methods for configuring the sniffer:

- Channel, PHY, and access address configuration
- RSSI filtering
- MAC address filtering
- Connection following
- Extended advertising support
- Encrypted connection parameter handling

Each configuration option corresponds to a command method (e.g., `cmd_chan_aa_phy()`, `cmd_rssi()`) that sends a specific command code to the hardware.

Sources: [python_cli/sniffle/sniffle_hw.py:101-557]()

#### Packet Decoder

The packet decoder consists of a hierarchy of classes that interpret raw BLE packets and provide meaningful representations:

```mermaid
classDiagram
    PacketMessage <|-- DPacketMessage
    DPacketMessage <|-- AdvertMessage
    DPacketMessage <|-- DataMessage
    AdvertMessage <|-- AdvaMessage
    AdvertMessage <|-- AdvExtIndMessage
    AdvaMessage <|-- AdvIndMessage
    AdvaMessage <|-- AdvNonconnIndMessage
    DataMessage <|-- LlControlMessage
    DataMessage <|-- LlDataMessage
    
    class PacketMessage {
        +ts
        +aa
        +rssi
        +chan
        +phy
        +body
        +data_dir
        +crc_err
        +event
    }
    
    class DPacketMessage {
        +decode()
        +str_decode()
    }
    
    class AdvertMessage {
        +ChSel
        +TxAdd
        +RxAdd
        +ad_length
    }
    
    class DataMessage {
        +NESN
        +SN
        +MD
        +data_length
    }
```

This hierarchical design allows for specialized handling of different packet types while sharing common functionality.

Sources: [python_cli/sniffle/packet_decoder.py:37-603]()

#### PCAP Writer

The PCAP writer enables saving captured BLE packets to PCAP files for analysis in Wireshark:

```mermaid
flowchart LR
    PcapBleWriter["PcapBleWriter Class"] --> write_header["write_header()"]
    PcapBleWriter --> write_packet["write_packet(ts_usec, aa, chan, ...)"]
    PcapBleWriter --> write_packet_message["write_packet_message(pkt)"]
    PcapBleWriter --> payload["payload(aa, packet, ...)"]
    
    write_packet_message --> write_packet
    write_packet --> payload
    payload --> PCAP["PCAP File Format"]
```

The PCAP writer handles the correct formatting of BLE packets according to the Wireshark BLE Link Layer dissector requirements.

Sources: [python_cli/sniffle/pcap.py:64-187]()

## Packet Processing Flow

Understanding the packet flow through the system is essential for developers who want to modify or extend Sniffle. The following diagram illustrates how BLE packets are captured, processed, and presented to the user:

```mermaid
sequenceDiagram
    participant Radio as "Radio Hardware"
    participant RW as "RadioWrapper"
    participant RT as "RadioTask"
    participant PT as "PacketTask"
    participant UART as "UART/Serial"
    participant SHW as "SniffleHW"
    participant PD as "PacketDecoder"
    participant PCAP as "PcapWriter"

    Radio->>RW: Raw RF signal
    RW->>RT: BLE_Frame
    RT->>RT: reactToPDU(frame)
    RT->>PT: indicatePacket(frame)
    PT->>UART: Base64 encoded packet
    UART->>SHW: Serial data
    SHW->>SHW: _recv_msg()
    SHW->>PD: Decode packet
    PD->>SHW: PacketMessage/DPacketMessage
    SHW->>PCAP: write_packet_message()
```

1. The radio hardware captures RF signals and passes them to RadioWrapper
2. RadioWrapper processes the signals into BLE_Frame structures and passes them to RadioTask
3. RadioTask updates its state based on the packet content via reactToPDU()
4. RadioTask sends the packet to PacketTask via indicatePacket()
5. PacketTask formats and base64-encodes the packet for transmission over UART
6. SniffleHW receives and decodes the base64 data
7. SniffleHW uses PacketDecoder to interpret the packet contents
8. The decoded packet can be displayed to the user or written to a PCAP file

Sources: [fw/RadioTask.c:641-890](), [python_cli/sniffle/sniffle_hw.py:317-409](), [python_cli/sniffle/packet_decoder.py:126-169]()

## Command Processing Flow

Commands flow from the Python client to the firmware to control the sniffer's behavior:

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant SHW as "SniffleHW"
    participant UART as "UART/Serial"
    participant CMD as "CommandTask"
    participant RT as "RadioTask"

    App->>SHW: Call command method (e.g., cmd_chan_aa_phy())
    SHW->>SHW: _send_cmd([command code, parameters...])
    SHW->>UART: Base64 encoded command
    UART->>CMD: Binary command data
    CMD->>RT: Process command (e.g., setChanAAPHYCRCI())
    RT->>RT: Update state
```

1. The Python application calls a command method on SniffleHW
2. SniffleHW formats the command and encodes it in base64
3. The command is sent over UART to the firmware
4. CommandTask (not fully shown in provided files) receives and decodes the command
5. CommandTask calls the appropriate function in RadioTask
6. RadioTask updates its state based on the command

Sources: [python_cli/sniffle/sniffle_hw.py:125-315]()

## Extending the Firmware

### Adding a New Command

To add a new command to the firmware:

1. Define a new command code in the firmware
2. Add a handler for the command in CommandTask
3. Implement the necessary functionality in RadioTask or other components
4. Add a corresponding command method in the SniffleHW class

For example, to add a command to control TX power:

1. In firmware, define a new command code
2. In CommandTask, add handling for the new command
3. In RadioTask, implement TX power adjustment functionality
4. In SniffleHW, add a method like `cmd_tx_power()` that sends the command to the device

Sources: [python_cli/sniffle/sniffle_hw.py:312-315]()

### Modifying Packet Processing

To modify how packets are processed:

1. Update the `reactToPDU()` function in RadioTask.c for firmware-side processing
2. Extend the packet decoder hierarchy in packet_decoder.py for client-side processing

For example, to add support for a new advertisement type:

1. Add a new case in the switch statement in `reactToPDU()`
2. Create a new subclass of AdvertMessage in the packet decoder
3. Update the `decode()` static method to handle the new packet type

Sources: [fw/RadioTask.c:641-890](), [python_cli/sniffle/packet_decoder.py:189-229]()

## Development Guidelines

### Firmware Development

1. **State Management**: The RadioTask state machine is central to the firmware's operation. Be careful when modifying state transitions, and ensure all states are properly handled.

2. **Timing Considerations**: BLE timing is critical, especially for connection following. When modifying code that affects timing, be aware of the timing constraints specified in the BLE specification.

3. **Memory Constraints**: The firmware runs on a resource-constrained device. Be mindful of memory usage, especially when adding new features.

### Python Client Development

1. **Error Handling**: The SniffleHW class includes extensive error handling for communication with the hardware. Maintain this pattern when adding new functionality.

2. **Class Hierarchy**: The packet decoder uses a class hierarchy to represent different packet types. Follow this pattern when adding support for new packet types.

3. **Backward Compatibility**: Consider backward compatibility when modifying APIs, especially those that might be used by external tools.

## Command Reference Table

The following table lists the commands supported by the SniffleHW class:

| Command Method | Purpose | Parameters |
|----------------|---------|------------|
| cmd_chan_aa_phy | Configure channel, access address, and PHY | chan, aa, phy, crci |
| cmd_rssi | Set minimum RSSI threshold | rssi |
| cmd_mac | Set MAC address filter | mac_bytes, hop3 |
| cmd_follow | Enable/disable connection following | enable |
| cmd_auxadv | Enable/disable auxiliary advertising | enable |
| cmd_reset | Reboot the firmware | None |
| cmd_marker | Send synchronization marker | data |
| cmd_transmit | Queue a PDU for transmission | llid, pdu, event |
| cmd_connect | Initiate a connection | peerAddr, llData, is_random |
| cmd_setaddr | Set sniffer's own address | addr, is_random |
| cmd_advertise | Configure legacy advertising | advData, scanRspData, mode |
| cmd_adv_interval | Set advertising interval | intervalMs |
| cmd_irk | Set Identity Resolving Key | irk, hop3 |
| cmd_instahop | Enable immediate channel hopping | enable |
| cmd_setmap | Manually set channel map | chmap |
| cmd_interval_preload | Preload encrypted connection parameters | pairs |
| cmd_scan | Enter active scanning mode | None |
| cmd_phy_preload | Preload encrypted PHY change | phy |
| cmd_version | Query firmware version | None |
| cmd_advertise_ext | Configure extended advertising | advData, mode, phy1, phy2, adi |
| cmd_crc_valid | Enable/disable CRC validation | validate |
| cmd_tx_power | Set transmit power | power |

Sources: [python_cli/sniffle/sniffle_hw.py:133-315]()

## Packet Decoder Class Reference

The packet decoder uses a hierarchical class structure to represent different types of BLE packets:

| Class | Purpose | Notable Attributes |
|-------|---------|-------------------|
| PacketMessage | Base class for all packets | ts, aa, rssi, chan, phy, body, crc_err |
| DPacketMessage | Base class for decoded packets | Inherits from PacketMessage |
| AdvertMessage | Base class for advertising packets | ChSel, TxAdd, RxAdd, ad_length |
| DataMessage | Base class for data packets | NESN, SN, MD, data_length |
| AdvIndMessage | ADV_IND packet | AdvA, adv_data |
| ConnectIndMessage | CONNECT_IND packet | InitA, AdvA, aa_conn, CRCInit, etc. |
| AdvExtIndMessage | ADV_EXT_IND packet | AdvMode, AdvA, TargetA, AuxPtr, etc. |
| LlControlMessage | LL Control packet | opcode |

To decode a raw packet, use the static `decode()` method in DPacketMessage, which returns the appropriate specialized packet class based on the packet type.

Sources: [python_cli/sniffle/packet_decoder.py:37-314]()

## Sniffer State Machine

The sniffer firmware operates as a state machine, with transitions triggered by commands and packet events. Understanding this state machine is crucial for developers extending the firmware.

```mermaid
stateDiagram-v2
    [*] --> STATIC: Initial state
    
    STATIC --> ADVERT_SEEK: cmd_mac() with hop3=True
    ADVERT_SEEK --> ADVERT_HOP: After sufficient ads
    ADVERT_HOP --> DATA: On CONNECT_IND
    ADVERT_HOP --> STATIC: Cancel
    
    STATIC --> SCANNING: cmd_scan()
    STATIC --> INITIATING: cmd_connect()
    INITIATING --> CENTRAL: After connection established
    
    STATIC --> ADVERTISING: cmd_advertise()
    ADVERTISING --> PERIPHERAL: On received CONNECT_IND
    
    STATIC --> ADVERTISING_EXT: cmd_advertise_ext()
    ADVERTISING_EXT --> PERIPHERAL: On received CONNECT_IND
    
    DATA --> PAUSED: Connection lost & pause_when_done=True
    DATA --> ADVERT_SEEK: Connection lost & pause_when_done=False
    
    CENTRAL --> PAUSED: Connection lost & pause_when_done=True
    CENTRAL --> ADVERT_SEEK: Connection lost & pause_when_done=False
    
    PERIPHERAL --> PAUSED: Connection lost & pause_when_done=True
    PERIPHERAL --> ADVERT_SEEK: Connection lost & pause_when_done=False
    
    PAUSED --> STATIC: cmd_chan_aa_phy()
```

State transitions are managed by the `stateTransition()` function in RadioTask.c, which updates the current state and notifies the host.

Sources: [fw/RadioTask.c:200-220](), [python_cli/sniffle/sniffer_state.py:7-32]()

## Conclusion

This Developer Reference provides the technical information needed to understand, modify, and extend the Sniffle BLE sniffer. The system is built with a clean separation between firmware and host components, with well-defined interfaces between them. By following the patterns and guidelines established in the codebase, developers can add new functionality while maintaining compatibility with existing tools.

For specific implementation details, refer to the source code files referenced throughout this document. For build instructions, see the [Building from Source](#5.1) page.

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/.gitignore](fw/.gitignore)
- [fw/build_all_platforms.sh](fw/build_all_platforms.sh)
- [fw/cc13x4_cc26x4_tirtos7.lds](fw/cc13x4_cc26x4_tirtos7.lds)
- [fw/ccxml/CC1354P10.ccxml](fw/ccxml/CC1354P10.ccxml)
- [fw/sniffle.syscfg](fw/sniffle.syscfg)

</details>



This page provides detailed instructions for building the Sniffle firmware from source code. If you're looking for pre-built firmware binaries or installation instructions for using existing firmware, see [Installation and Setup](#4.1).

## 1. Prerequisites

Before building Sniffle firmware, you'll need:

```mermaid
graph TD
    subgraph "Required Prerequisites"
        A["TI Code Composer Studio (CCS)"]
        B["SimpleLink CC13xx/CC26xx SDK"]
        C["Supported Hardware Platform"]
        D["Git"]
    end
    
    A --- B
    B --- C
    A --- D
```

- **TI Code Composer Studio (CCS)**: The integrated development environment for TI microcontrollers
- **SimpleLink CC13xx/CC26xx SDK**: Software development kit for the TI wireless MCUs
- **Supported Hardware**: One of the supported TI CC13xx/CC26xx platforms
- **Git**: To clone the repository

Sources: [fw/build_all_platforms.sh](), [fw/sniffle.syscfg]()

## 2. Development Environment Setup

### 2.1 Install Required Software

1. Download and install [TI Code Composer Studio](https://www.ti.com/tool/CCSTUDIO)
2. Install the appropriate [SimpleLink CC13xx/CC26xx SDK](https://www.ti.com/tool/SIMPLELINK-CC13XX-CC26XX-SDK)
3. Clone the Sniffle repository:
   ```
   git clone https://github.com/nccgroup/Sniffle.git
   cd Sniffle
   ```

### 2.2 Supported Hardware Platforms

Sniffle firmware can be built for various Texas Instruments platforms:

```mermaid
graph TD
    subgraph "Supported Hardware Platforms"
        CC2652R1["CC2652R1F"]
        CC1352R1["CC1352R1F3"]
        CC2652RB["CC2652RB1F"]
        CC1352P1["CC1352P1F3"]
        CC2652R7["CC2652R74"]
        CC1352P7["CC1352P74"]
        CC2651P3["CC2651P31"]
        CC1354P10["CC1354P106"]
    end
    
    subgraph "High-Baud Variants (921600)"
        CC2652RB_1M["CC2652RB1F_1M"]
        CC2652P1_1M["CC2652P1F_1M"]
        CC1352P7_1M["CC1352P74_1M"]
    end
    
    CC2652RB --> CC2652RB_1M
    CC1352P1 --> CC2652P1_1M
    CC1352P7 --> CC1352P7_1M
```

Sources: [fw/build_all_platforms.sh:1-52]()

## 3. Building the Firmware

### 3.1 Building for a Specific Platform

To build for a specific platform, use the `make` command with the `PLATFORM` parameter:

```
cd fw
make PLATFORM=CC2652R1F
```

This will generate a `sniffle.hex` file that can be flashed to your device.

### 3.2 Using the Build Script

Sniffle includes a script to build firmware for all supported platforms:

```
cd fw
./build_all_platforms.sh
```

The script will:
1. Create a `builds` directory
2. Build firmware for each supported platform
3. Copy the resulting hex files to the `builds` directory with platform-specific names

The hex files will be named according to their target platform, for example:
- `sniffle_cc2652r1.hex`
- `sniffle_cc1352r1.hex`
- `sniffle_cc2652rb.hex`

Sources: [fw/build_all_platforms.sh:1-52]()

## 4. Build Configuration Details

```mermaid
flowchart TD
    subgraph "Sniffle Build Configuration"
        syscfg["sniffle.syscfg\nSystem Configuration"]
        app["Source Code"]
        linker["Linker Scripts"]
        platform["Platform Definitions"]
    end
    
    subgraph "Build Process"
        make["make command"]
        compiler["TI Compiler"]
        output["sniffle.hex"]
    end
    
    syscfg --> make
    app --> make
    linker --> make
    platform --> make
    make --> compiler
    compiler --> output
```

### 4.1 System Configuration

The `sniffle.syscfg` file configures the TI-RTOS environment and RF settings:

- **Power Management**: Configured for efficient operation
- **RF Configuration**: Specific BLE radio settings
- **Device Configuration**: Bootloader settings for firmware updates
- **I/O Configuration**: LED and UART settings

Key elements include:

```
// BLE radio configuration
var ble5 = scripting.addModule("/ti/devices/radioconfig/custom");
ble5.ble = ["bt5le1m"];
ble5.radioConfigbt5le1m.codeExportConfig.symGenMethod = "Legacy";
ble5.radioConfigbt5le1m.codeExportConfig.appOverride = "sniffle_overrides.h";
ble5.radioConfigbt5le1m.codeExportConfig.appOverrideMacro = "BLE_APP_OVERRIDES";
```

```
// Enable bootloader for firmware updates
device.enableBootloader = true;
device.enableBootloaderBackdoor = true;
```

Sources: [fw/sniffle.syscfg:34-117]()

### 4.2 Platform-Specific Configurations

The build process uses different settings based on the target platform:

- **Standard Platforms**: Default UART baud rate settings
- **High-Baud Variants**: Modified for 921600 baud rate (optimized for CP2102-based dongles)
- **PA-Enabled Platforms**: Special configuration for platforms with Power Amplifiers (like CC1352P)

Platform-specific differences are handled in the `sniffle.syscfg` file:

```
if (system.deviceData.deviceId[6] == "P") {
    // PA-enabled platform configuration
    ble5.radioConfigbt5le1m.codeExportConfig.cmdList_ble = [
        "cmdBle5GenericRx",
        "cmdBle5Master",
        "cmdBle5RadioSetupPa",  // PA-specific command
        ...
    ];
} else {
    // Standard platform configuration
    ble5.radioConfigbt5le1m.codeExportConfig.cmdList_ble = [
        "cmdBle5GenericRx",
        "cmdBle5Master",
        "cmdBle5RadioSetup",   // Standard command
        ...
    ];
}
```

Sources: [fw/sniffle.syscfg:59-81]()

## 5. Flashing the Firmware

After building, you'll need to flash the firmware to your device:

1. Connect your TI LaunchPad or development board via USB
2. Open Code Composer Studio
3. Import the project or open the built hex file
4. Select the appropriate target configuration (CCXML) for your device
5. Use the "Program" function to flash the firmware

For the CC1354P10 platform, there's a specific CCXML configuration file included in the repository at `fw/ccxml/CC1354P10.ccxml`.

Sources: [fw/ccxml/CC1354P10.ccxml]()

## 6. Building Outputs

When the build process completes successfully, it generates:

1. `sniffle.obj`: Object files
2. `sniffle.map`: Memory map file
3. `sniffle.out`: Output binary
4. `sniffle.hex`: Intel HEX file (used for flashing)

During the build process, several generated files are created by the SysConfig tool, as indicated in the `.gitignore` file:

- `ti_devices_config.c`
- `ti_drivers_config.c`
- `ti_drivers_config.h`
- `ti_radio_config.c`
- `ti_radio_config.h`

These files are automatically generated based on your `sniffle.syscfg` configuration.

Sources: [fw/.gitignore:1-22]()

## 7. Troubleshooting

Common build issues and solutions:

| Issue | Potential Solution |
|-------|-------------------|
| Missing SDK components | Ensure you've installed the complete SimpleLink CC13xx/CC26xx SDK |
| Build fails for specific platform | Verify the platform is supported and correctly specified |
| Linker errors | Check SDK version compatibility with your CCS version |
| "Command not found" errors | Ensure TI compiler is in your PATH or use CCS built-in terminal |

If you encounter persistent issues, check that your development environment matches the project requirements and that all necessary components are installed correctly.

Sources: [fw/build_all_platforms.sh](), [fw/sniffle.syscfg]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [fw/RadioWrapper.c](fw/RadioWrapper.c)
- [fw/RadioWrapper.h](fw/RadioWrapper.h)
- [python_cli/sniffle/packet_decoder.py](python_cli/sniffle/packet_decoder.py)
- [python_cli/sniffle/pcap.py](python_cli/sniffle/pcap.py)
- [python_cli/sniffle/sniffer_state.py](python_cli/sniffle/sniffer_state.py)
- [python_cli/sniffle/sniffle_hw.py](python_cli/sniffle/sniffle_hw.py)

</details>



This document provides a detailed reference for the key APIs in the Sniffle Bluetooth Low Energy sniffer codebase. It covers both the firmware APIs that run on the TI CC1352/CC26x2 hardware and the Python client APIs that communicate with the hardware and process the captured data.

For information about building the firmware from source, see [Building from Source](#5.1).

## 1. Firmware APIs Overview

The firmware components provide the core functionality for BLE packet capture, device impersonation, and connection following.

### 1.1 API Architecture Diagram

```mermaid
graph TD
    subgraph "Firmware APIs"
        RadioTask["RadioTask API"] --> RadioWrapper["RadioWrapper API"]
        RadioTask --> PacketTask["PacketTask"]
        RadioTask --> TXQueue["TXQueue"]
        RadioTask --> AuxAdvScheduler["AuxAdvScheduler"]
        RadioTask --> DelayHopTrigger["DelayHopTrigger"]
        RadioWrapper --> RF_Driver["TI RF Driver"]
        RF_Driver --> Radio["Radio Hardware"]
    end
    
    subgraph "Interface"
        CommandTask["CommandTask"] --> RadioTask
        Messenger["messenger"] --> |"UART"| Host["Host Python API"]
        PacketTask --> Messenger
        RadioTask --> Messenger
    end
```

Sources: [fw/RadioTask.c:1-589](), [fw/RadioWrapper.c:1-150]()

### 1.2 Command and Data Flow

```mermaid
sequenceDiagram
    participant PC as "Python Client"
    participant SHW as "SniffleHW"
    participant RT as "RadioTask"
    participant RW as "RadioWrapper"
    participant Radio as "Radio Hardware"
    
    PC->>SHW: Command
    SHW->>RT: UART Message
    RT->>RW: Configure Radio
    RW->>Radio: RF Command
    
    Radio-->>RW: Packet/Event
    RW-->>RT: Callback
    RT-->>SHW: Packet Data
    SHW-->>PC: Decoded Packet
```

Sources: [fw/RadioTask.c:342-589](), [fw/RadioWrapper.c:1-110](), [python_cli/sniffle/sniffle_hw.py:101-457]()

## 2. RadioTask API

The RadioTask is the central controller of the firmware, managing the overall operating mode and state of the sniffer.

### 2.1 Core Functions

| Function | Description |
|----------|-------------|
| `RadioTask_init()` | Initializes the RadioTask and creates all TI-RTOS objects |
| `inDataState()` | Reports if Sniffle is in a connected (data) state |
| `reactToPDU(frame)` | Updates radio state/configuration based on received PDU |
| `setChanAAPHYCRCI(chan, aa, phy, crcInit)` | Configures channel, access address, PHY, and CRC initialization |
| `pauseAfterSniffDone(do_pause)` | Sets whether sniffer should pause after disconnect |
| `advHopSeekMode()` | Enters mode to hop along with advertisements |
| `setFollowConnections(follow)` | Enables/disables connection following |
| `setAuxAdvEnabled(enable)` | Enables/disables hopping to auxiliary advertisements |

Sources: [fw/RadioTask.h:16-44]()

### 2.2 Device Role Functions

| Function | Description |
|----------|-------------|
| `setAddr(isRandom, addr)` | Sets Sniffle's MAC address for advertising/scanning/initiating |
| `initiateConn(isRandom, peerAddr, llData)` | Enters initiating state to establish connection |
| `advertise(mode, advData, advLen, scanRspData, scanRspLen)` | Enters legacy advertising state |
| `advertiseExtended(mode, advData, advLen, primaryPhy, secondaryPhy, adi)` | Enters extended advertising state |
| `scan()` | Enters active scanning state |
| `setAdvInterval(intervalMs)` | Sets advertising interval (for advertising state) in milliseconds |

Sources: [fw/RadioTask.h:45-62]()

### 2.3 Connection Management

| Function | Description |
|----------|-------------|
| `setInstaHop(enable)` | Enables/disables immediate channel hopping for encrypted connections |
| `setChanMap(map)` | Manually overrides the channel map for the current connection |
| `preloadConnParamUpdates(pairs, numPairs)` | Preloads encrypted connection parameter updates |
| `preloadPhyUpdate(ignore, phy)` | Preloads encrypted PHY update |
| `setCrcValidation(validate)` | Enables/disables discarding PDUs with invalid CRC |

Sources: [fw/RadioTask.h:63-78]()

### 2.4 Sniffer States

The RadioTask manages the sniffer state machine with the following states:

```mermaid
graph TD
    STATIC["STATIC"] --> ADVERT_SEEK["ADVERT_SEEK"]
    STATIC --> PAUSED["PAUSED"]
    STATIC --> SCANNING["SCANNING"]
    STATIC --> INITIATING["INITIATING"]
    
    ADVERT_SEEK --> ADVERT_HOP["ADVERT_HOP"]
    ADVERT_HOP --> DATA["DATA"]
    
    ADVERT_HOP --> ADVERTISING["ADVERTISING"]
    ADVERT_HOP --> ADVERTISING_EXT["ADVERTISING_EXT"]
    
    INITIATING --> CENTRAL["CENTRAL"]
    ADVERTISING --> PERIPHERAL["PERIPHERAL"]
    ADVERTISING_EXT --> PERIPHERAL
    
    DATA --> PAUSED
    DATA --> STATIC
    
    CENTRAL --> STATIC
    PERIPHERAL --> STATIC
```

Sources: [fw/RadioTask.c:47-60](), [python_cli/sniffle/sniffer_state.py:7-18]()

## 3. RadioWrapper API

The RadioWrapper API provides an abstraction layer for the radio hardware, handling low-level RF operations.

### 3.1 Core Functions

| Function | Description |
|----------|-------------|
| `RadioWrapper_init()` | Initializes the radio subsystem |
| `RadioWrapper_close()` | Closes the radio subsystem |
| `RadioWrapper_stop()` | Stops ongoing radio operations |
| `RadioWrapper_setTxPower(power)` | Sets the transmit power (in dBm), range -20 to +5 |

Sources: [fw/RadioWrapper.h:58-120](), [fw/RadioWrapper.c:62-88]()

### 3.2 Packet Reception Functions

| Function | Description |
|----------|-------------|
| `RadioWrapper_recvFrames(phy, chan, accessAddr, crcInit, timeout, forever, validateCrc, callback)` | Configures radio to receive BLE packets |
| `RadioWrapper_recvAdv3(delay1, delay2, validateCrc, callback)` | Sniffs on channels 37, 38, and 39 in sequence |
| `RadioWrapper_trigAdv3()` | Triggers switch from chan 37 to 38 for `recvAdv3` |

Sources: [fw/RadioWrapper.h:62-73](), [fw/RadioWrapper.c:90-259]()

### 3.3 Active Scanning Functions

| Function | Description |
|----------|-------------|
| `RadioWrapper_scan(phy, chan, timeout, forever, scanAddr, scanRandom, validateCrc, callback)` | Performs active scanning with extended advertising support |
| `RadioWrapper_scanLegacy(chan, timeout, forever, scanAddr, scanRandom, validateCrc, callback)` | Performs active scanning for legacy advertisements only |

Sources: [fw/RadioWrapper.h:76-83](), [fw/RadioWrapper.c:275-426]()

### 3.4 Connection Functions

| Function | Description |
|----------|-------------|
| `RadioWrapper_central(phy, chan, accessAddr, crcInit, timeout, callback, txQueue, startTime, numSent)` | Operates in central (master) mode |
| `RadioWrapper_peripheral(phy, chan, accessAddr, crcInit, timeout, callback, txQueue, startTime, numSent)` | Operates in peripheral (slave) mode |
| `RadioWrapper_initiate(phy, chan, timeout, forever, callback, initAddr, initRandom, peerAddr, peerRandom, connReqData, connTime, connPhy)` | Initiates a connection to a peer device |
| `RadioWrapper_resetSeqStat()` | Resets sequence numbers for central/peripheral modes |

Sources: [fw/RadioWrapper.h:86-96](), [fw/RadioWrapper.c:444-619]()

### 3.5 Advertising Functions

| Function | Description |
|----------|-------------|
| `RadioWrapper_advertise3(callback, advAddr, advRandom, advData, advLen, scanRspData, scanRspLen, mode)` | Advertises on all three primary channels (37/38/39) |
| `RadioWrapper_advertiseExt3(callback, advAddr, advRandom, advData, advLen, mode, primaryPhy, secondaryPhy, secondaryChan, adi)` | Performs extended advertising |

Sources: [fw/RadioWrapper.h:105-113](), [fw/RadioWrapper.c:756-900]()

### 3.6 Data Structures

#### 3.6.1 BLE_Frame Structure

This structure represents a received BLE packet:

```c
typedef struct {
    uint32_t timestamp;    // 4 MHz radio ticks
    uint16_t length:14;    // Length of pData
    uint16_t crcError:1;   // CRC error flag
    uint16_t direction:1;  // 0 is C->P, 1 is P->C
    uint16_t eventCtr;     // Connection event counter
    int8_t rssi;           // RSSI value
    uint8_t channel:6;     // BLE channel (0-39)
    PHY_Mode phy:2;        // PHY mode used
    uint8_t *pData;        // Packet data
} BLE_Frame;
```

Sources: [fw/RadioWrapper.h:42-53]()

#### 3.6.2 Enumeration Types

```c
typedef enum {
    PHY_1M = 0,
    PHY_2M,
    PHY_CODED_S8,
    PHY_CODED_S2
} PHY_Mode;

typedef enum {
    LEGACY_CONNECTABLE = 0,   // ADV_IND
    LEGACY_DIRECT,            // ADV_DIRECT_IND
    LEGACY_NON_CONNECTABLE,   // ADV_NONCONN_IND
    LEGACY_SCANNABLE          // ADV_SCAN_IND
} ADV_Mode;

typedef enum {
    EXT_NON_CONNECTABLE,
    EXT_CONNECTABLE,
    EXT_SCANNABLE
} ADV_EXT_Mode;
```

Sources: [fw/RadioWrapper.h:19-40]()

## 4. Python Client APIs

The Python client APIs provide the interface between the host computer and the Sniffle hardware.

### 4.1 API Architecture

```mermaid
graph TD
    subgraph "Python Client API"
        SniffleHW["SniffleHW"] --> |"Command Methods"| Hardware["Sniffle Hardware"]
        Hardware --> |"Packet Data"| SniffleHW
        SniffleHW --> |"Raw Packet"| PacketDecoder["Packet Decoder"]
        PacketDecoder --> |"Decoded Packet"| Client["Client Application"]
        PacketDecoder --> PcapWriter["PCAP Writer"]
        PcapWriter --> |"Write to File"| PcapFile["PCAP File"]
        PcapReader["PCAP Reader"] --> |"Read from File"| PcapFile
    end
```

Sources: [python_cli/sniffle/sniffle_hw.py:101-457](), [python_cli/sniffle/packet_decoder.py:37-603]()

### 4.2 SniffleHW Interface

The `SniffleHW` class provides the primary interface to the Sniffle hardware device.

#### 4.2.1 Device Configuration

| Method | Description |
|--------|-------------|
| `cmd_chan_aa_phy(chan=37, aa=BLE_ADV_AA, phy=PhyMode.PHY_1M, crci=BLE_ADV_CRCI)` | Sets channel, access address, PHY, and CRC init |
| `cmd_rssi(rssi=-128)` | Sets minimum RSSI threshold |
| `cmd_pause_done(pause_when_done=False)` | Controls behavior after connection ends |
| `cmd_follow(enable=True)` | Sets whether to follow connections |
| `cmd_auxadv(enable=True)` | Sets whether to follow auxiliary advertisements |
| `cmd_instahop(enable=True)` | Enables immediate hop after connection event |
| `cmd_crc_valid(validate=True)` | Controls CRC validation |
| `cmd_tx_power(power=5)` | Sets TX power in dBm |

Sources: [python_cli/sniffle/sniffle_hw.py:133-316]()

#### 4.2.2 Filtering and Connection Parameters

| Method | Description |
|--------|-------------|
| `cmd_mac(mac_bytes=None, hop3=True)` | Sets MAC address filter |
| `cmd_irk(irk=None, hop3=True)` | Sets Identity Resolving Key for RPA resolution |
| `cmd_setaddr(addr, is_random=True)` | Sets device's own MAC address |
| `cmd_setmap(chmap=b'\xFF\xFF\xFF\xFF\x1F')` | Sets channel map for connections |
| `cmd_interval_preload(pairs=[])` | Preloads connection interval changes |
| `cmd_phy_preload(phy=PhyMode.PHY_1M)` | Preloads PHY change for encrypted connections |

Sources: [python_cli/sniffle/sniffle_hw.py:154-287]()

#### 4.2.3 Device Roles

| Method | Description |
|--------|-------------|
| `cmd_scan()` | Switches to active scanning mode |
| `cmd_advertise(advData, scanRspData=b'', mode=0)` | Configures legacy advertising |
| `cmd_adv_interval(intervalMs)` | Sets advertising interval |
| `cmd_advertise_ext(advData, mode=1, phy1=PhyMode.PHY_1M, phy2=PhyMode.PHY_2M, adi=b'\x00\x00')` | Configures extended advertising |
| `cmd_connect(peerAddr, llData, is_random=True)` | Initiates connection to peer |
| `cmd_transmit(llid, pdu, event=0)` | Queues PDU for transmission |

Sources: [python_cli/sniffle/sniffle_hw.py:189-308]()

#### 4.2.4 Helper Methods

| Method | Description |
|--------|-------------|
| `setup_sniffer(mode=SnifferMode.CONN_FOLLOW, chan=37, ...)` | Configure sniffer with comprehensive settings |
| `initiate_conn(peerAddr, is_random=True, interval=24, latency=1)` | Initiate connection with auto-generated parameters |
| `random_addr()` | Generate random static address |
| `mark_and_flush()` | Reset time offset and clear packet buffer |
| `probe_fw_version()` | Query firmware version |

Sources: [python_cli/sniffle/sniffle_hw.py:415-535]()

### 4.3 Packet Decoder API

The packet decoder API converts raw packet data into structured packet objects.

#### 4.3.1 Packet Hierarchy

```mermaid
classDiagram
    PacketMessage <|-- DPacketMessage
    DPacketMessage <|-- AdvertMessage
    DPacketMessage <|-- DataMessage
    AdvertMessage <|-- AdvaMessage
    AdvertMessage <|-- ScanReqMessage
    AdvertMessage <|-- ConnectIndMessage
    AdvertMessage <|-- AdvExtIndMessage
    AdvaMessage <|-- AdvIndMessage
    AdvaMessage <|-- AdvNonconnIndMessage
    AdvaMessage <|-- ScanRspMessage
    AdvaMessage <|-- AdvScanIndMessage
    DataMessage <|-- LlDataMessage
    DataMessage <|-- LlDataContMessage
    DataMessage <|-- LlControlMessage
    AdvExtIndMessage <|-- AuxAdvIndMessage
    AuxAdvIndMessage <|-- AuxScanRspMessage
    AuxAdvIndMessage <|-- AuxChainIndMessage
    
    class PacketMessage {
        +ts
        +aa
        +rssi
        +chan
        +phy
        +body
        +data_dir
        +crc_err
        +crc_rev
    }
    
    class DPacketMessage {
        +pdutype
        +str_decode()
    }
```

Sources: [python_cli/sniffle/packet_decoder.py:37-160](), [python_cli/sniffle/packet_decoder.py:170-229](), [python_cli/sniffle/packet_decoder.py:232-314]()

#### 4.3.2 Base Packet Classes

| Class | Description |
|-------|-------------|
| `PacketMessage` | Base class for all packets with raw data and common attributes |
| `DPacketMessage` | Adds PDU type and decoding functionality |
| `AdvertMessage` | Base class for advertisement channel packets |
| `DataMessage` | Base class for data channel packets |

Sources: [python_cli/sniffle/packet_decoder.py:37-170](), [python_cli/sniffle/packet_decoder.py:231-262]()

#### 4.3.3 Advertisement Packet Types

| Class | PDU Type |
|-------|----------|
| `AdvIndMessage` | ADV_IND (Connectable undirected advertising) |
| `AdvDirectIndMessage` | ADV_DIRECT_IND (Connectable directed advertising) |
| `AdvNonconnIndMessage` | ADV_NONCONN_IND (Non-connectable undirected advertising) |
| `ScanReqMessage` | SCAN_REQ (Scan request) |
| `ScanRspMessage` | SCAN_RSP (Scan response) |
| `ConnectIndMessage` | CONNECT_IND (Connection request) |
| `AdvScanIndMessage` | ADV_SCAN_IND (Scannable undirected advertising) |
| `AdvExtIndMessage` | ADV_EXT_IND (Extended advertising) |

Sources: [python_cli/sniffle/packet_decoder.py:193-201](), [python_cli/sniffle/packet_decoder.py:320-421]()

#### 4.3.4 Extended Advertisement Types

| Class | PDU Type |
|-------|----------|
| `AuxAdvIndMessage` | AUX_ADV_IND (Auxiliary advertising) |
| `AuxScanReqMessage` | AUX_SCAN_REQ (Auxiliary scan request) |
| `AuxScanRspMessage` | AUX_SCAN_RSP (Auxiliary scan response) |
| `AuxConnectReqMessage` | AUX_CONNECT_REQ (Auxiliary connection request) |
| `AuxChainIndMessage` | AUX_CHAIN_IND (Auxiliary chain indication) |
| `AuxConnectRspMessage` | AUX_CONNECT_RSP (Auxiliary connection response) |

Sources: [python_cli/sniffle/packet_decoder.py:207-227](), [python_cli/sniffle/packet_decoder.py:453-555]()

#### 4.3.5 Data Packet Types

| Class | PDU Type |
|-------|----------|
| `LlDataMessage` | LL DATA (Link Layer data) |
| `LlDataContMessage` | LL DATA CONT (Link Layer data continuation) |
| `LlControlMessage` | LL CONTROL (Link Layer control) |

Sources: [python_cli/sniffle/packet_decoder.py:264-314]()

### 4.4 PCAP Writer/Reader API

The PCAP API provides interfaces for writing and reading packet captures in the Wireshark-compatible PCAP format.

#### 4.4.1 PcapBleWriter

```python
class PcapBleWriter:
    def __init__(self, output=None)
    def write_header()
    def write_packet(ts_usec, aa, chan, rssi, packet, phy=0, pdu_type=0, aux_type=0, crc_rev=0, crc_err=False)
    def write_packet_message(pkt: DPacketMessage)
    def close()
```

Sources: [python_cli/sniffle/pcap.py:64-186]()

#### 4.4.2 PcapBleReader

```python
class PcapBleReader:
    def __init__(self, _input=None)
    def read_header()
    def read_packet()
    # Implements iterator interface
```

Sources: [python_cli/sniffle/pcap.py:188-266]()

## 5. API Usage Examples

### 5.1 Basic Sniffing Setup

```python
from sniffle.sniffle_hw import make_sniffle_hw, SnifferMode

# Create a Sniffle hardware interface (auto-detects device)
sniffle = make_sniffle_hw()

# Configure for advertisement scanning with connection following
sniffle.setup_sniffer(
    mode=SnifferMode.CONN_FOLLOW,  # Follow connections
    chan=37,                        # Start on advertising channel 37
    ext_adv=True,                   # Support extended advertising
    rssi_min=-80                    # Filter out weak signals
)

# Receive and process packets
while True:
    pkt = sniffle.recv_and_decode()
    if pkt:
        print(pkt)
```

### 5.2 Active Scanning Example

```python
from sniffle.sniffle_hw import make_sniffle_hw, SnifferMode

# Create a Sniffle hardware interface
sniffle = make_sniffle_hw()

# Generate a random static address for the scanner
addr = sniffle.random_addr()

# Configure for active scanning
sniffle.setup_sniffer(
    mode=SnifferMode.ACTIVE_SCAN,
    chan=37,
    ext_adv=True
)

# Receive and process packets
while True:
    pkt = sniffle.recv_and_decode()
    if pkt:
        print(pkt)
```

### 5.3 Capture to PCAP File

```python
from sniffle.sniffle_hw import make_sniffle_hw, SnifferMode
from sniffle.pcap import PcapBleWriter

# Create a Sniffle hardware interface
sniffle = make_sniffle_hw()

# Configure for advertisement scanning with connection following
sniffle.setup_sniffer(mode=SnifferMode.CONN_FOLLOW)

# Create a PCAP writer
pcap = PcapBleWriter("capture.pcap")

try:
    # Receive packets and write to PCAP
    while True:
        pkt = sniffle.recv_and_decode()
        if pkt:
            pcap.write_packet_message(pkt)
except KeyboardInterrupt:
    # Close PCAP file on interrupt
    pcap.close()
```

Sources: [python_cli/sniffle/sniffle_hw.py:444-504](), [python_cli/sniffle/pcap.py:64-186]()