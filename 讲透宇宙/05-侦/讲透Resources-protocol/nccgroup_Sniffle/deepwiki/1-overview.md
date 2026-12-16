<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/Sniffle · page 1 Overview · fetched 2026-11-16 -->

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

