<!-- source: DeepWiki mcp.deepwiki.com · repo virtualabs/btlejack · page 1 BTLEjack Overview · fetched 2026-11-16 -->

# BTLEjack Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.rst](README.rst)

</details>



## Purpose and Scope

BTLEjack is a Bluetooth Low Energy (BLE) security analysis and penetration testing tool designed to enable sniffing, jamming, and hijacking of BLE connections. It serves as a "Swiss-army knife" for BLE security researchers and penetration testers, providing capabilities for analyzing and manipulating BLE communications. This document provides an introduction to BTLEjack, its capabilities, key features, and typical use cases. For detailed installation instructions, see [Installation and Setup](#2), and for specific functionality details, see [Core Functionality](#3).

Sources: [README.rst:1-7]()

## What is BTLEjack?

BTLEjack is a command-line tool that allows users to interact with BLE devices in various ways:

1. **Sniffing** - Capture and analyze BLE packets between communicating devices
2. **Jamming** - Disrupt ongoing BLE communications between devices 
3. **Hijacking** - Take over an existing BLE connection and interact with devices

The tool relies primarily on BBC Micro:Bit devices running custom firmware as hardware interfaces, though it also supports Adafruit's Bluefruit LE sniffer and nRF51822 Eval Kit with appropriate firmware.

BTLEjack supports both BLE 4.x and BLE 5.x standards, though BLE 5.x support is limited to the 1Mbps Uncoded PHY and does not include channel map updates.

Sources: [README.rst:1-7](), [README.rst:320-328]()

## System Architecture

BTLEjack follows a layered architecture design that separates concerns between user interface, operational logic, hardware abstraction, and physical device interaction.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface<br>(btlejack command)"]
    end
    
    subgraph "Supervisor Layer"
        AAS["AccessAddressSniffer<br>(Discover connections)"]
        CR["ConnectionRecovery<br>(Follow connections)"]
        CS["ConnectionSniffer<br>(Detect new connections)"]
    end
    
    subgraph "Interface Layer"
        SSI["SingleSnifferInterface<br>(One Micro:Bit)"]
        MSI["MultiSnifferInterface<br>(Multiple Micro:Bits)"]
    end
    
    subgraph "Link Layer"
        Link["Serial Link<br>(Communication Protocol)"]
        PR["PacketRegistry<br>(Packet Processing)"]
    end
    
    subgraph "Hardware Layer"
        MBFW["Micro:Bit Firmware"]
        BLERadio["BLE Radio Hardware"]
    end

    CLI --> AAS & CR & CS
    AAS & CR & CS --> SSI & MSI
    SSI & MSI --> Link
    Link <--> PR
    Link <--> MBFW
    MBFW --> BLERadio
```

The architecture demonstrates separation of concerns through distinct layers:

1. **User Interface Layer**: Command-line interface for user interaction
2. **Supervisor Layer**: Houses the business logic for different BLE operations
3. **Interface Layer**: Abstracts hardware interaction, supporting single or multiple devices
4. **Link Layer**: Manages serial communication with the hardware
5. **Hardware Layer**: Physical BLE radio devices running BTLEjack firmware

Sources: [README.rst:45-53]()

## Key Features and Capabilities

### BLE Connection Sniffing

BTLEjack can detect and sniff BLE traffic in two primary ways:

1. **Existing Connection Sniffing**: Discover and follow ongoing BLE connections using their access addresses
2. **New Connection Sniffing**: Capture the establishment of new connections, including the connection parameters

```mermaid
sequenceDiagram
    participant User
    participant BTLEjack
    participant MicroBit
    participant BLEDevices

    Note over User,BLEDevices: Existing Connection Sniffing
    User->>BTLEjack: btlejack -s (scan)
    BTLEjack->>MicroBit: Configure for scanning
    MicroBit->>BLEDevices: Monitor for BLE packets
    BLEDevices-->>MicroBit: BLE traffic
    MicroBit-->>BTLEjack: Access addresses and signal strength
    BTLEjack-->>User: Display connection candidates
    
    User->>BTLEjack: btlejack -f 0xACCESSADDR (follow)
    BTLEjack->>MicroBit: Configure for following
    BTLEjack->>User: Display connection parameters
    
    Note over User,BLEDevices: New Connection Sniffing
    User->>BTLEjack: btlejack -c any (or specific address)
    BTLEjack->>MicroBit: Monitor for CONNECT_REQ
    MicroBit-->>BTLEjack: Connection establishment packets
    BTLEjack-->>User: Display connection parameters
```

Sources: [README.rst:70-142]()

### Connection Parameter Recovery

When tracking an existing connection, BTLEjack recovers the following parameters:

| Parameter | Description | Usage |
|-----------|-------------|-------|
| Access Address | 32-bit identifier for the connection | Used to filter relevant packets |
| CRCInit | Initial value for the CRC calculator | Used for packet integrity verification |
| Channel Map | 37-bit value defining used channels | Used to determine frequency hopping pattern |
| Hop Interval | Time between channel switches | Used in calculating timing of channel switches |
| Hop Increment | Value used in hop sequence calculation | Used in determining the channel sequence |
| PRNG Counter (BLE 5.x) | Counter for Channel Selection Algorithm #2 | Used for BLE 5.x channel hopping |

These parameters are crucial for successfully following a connection and are recovered sequentially:

```mermaid
graph LR
    AA["Access Address<br>(User Input)"] --> CRC["CRCInit<br>Recovery"]
    CRC --> CHM["Channel Map<br>Recovery"]
    CHM --> HI["Hop Interval<br>Recovery"]
    HI --> HINC["Hop Increment<br>Recovery"]
    
    subgraph "BLE 5.x Only"
        HINC --> PRNG["PRNG Counter<br>Recovery"]
    end
```

Sources: [README.rst:94-106](), [README.rst:348-368]()

### Connection Jamming and Hijacking

After parameter recovery, BTLEjack can:

- **Jam** connections by transmitting interference on the same channels
- **Hijack** connections by taking over the master role in the communication

When a connection is hijacked, BTLEjack provides an interactive prompt for communication with the slave device:

| Command | Description |
|---------|-------------|
| `discover` | Enumerate BLE services and characteristics |
| `write <handle> <format> <data>` | Write data to a specific characteristic |
| `read <handle>` | Read data from a specific characteristic |
| `ll <data>` | Send raw Link Layer packets (advanced) |

Sources: [README.rst:148-185](), [README.rst:189-257]()

## Data Export and Analysis

BTLEjack supports real-time and post-capture analysis through:

1. **PCAP Export**: Save captured packets in various formats:
   - DLT_BLUETOOTH_LE_LL_WITH_PHDR (compatible with crackle for encrypted connections)
   - DLT_NORDIC_BLE (format used by Nordic's sniffer)
   - DLT_BLUETOOTH_LE_LL (supported by recent Wireshark versions)

2. **Wireshark Integration**: Live packet analysis through FIFO pipes:

```mermaid
graph LR
    BTLEjack["BTLEjack<br>Capture Process"] -->|"Write packets"| FIFO["FIFO<br>(/tmp/blepipe)"]
    FIFO -->|"Read packets"| Wireshark["Wireshark<br>Analysis"]
    BTLEjack -->|"Optional<br>simultaneous export"| PCAP["PCAP File<br>(permanent storage)"]
```

Sources: [README.rst:260-286](), [README.rst:300-314]()

## BLE 5.x Support

BTLEjack has extended its capabilities to support Bluetooth Low Energy 5.x:

- Supports the Channel Selection Algorithm #2 (CSA #2) introduced in BLE 5
- Limited to the 1Mbps Uncoded PHY (does not support 2Mbps or Coded PHYs)
- Does not support channel map updates
- Provides specific command-line options for BLE 5 connections

For BLE 5 connections, the parameter recovery process includes an additional step to determine the CSA #2 PRNG counter value, which is essential for predicting the channel hopping sequence.

Sources: [README.rst:320-328](), [README.rst:329-388](), [CHANGELOG.md:1-5]()

## Hardware Requirements

BTLEjack is designed to work with:

1. **Primary Hardware**: BBC Micro:Bit devices
   - Optimal setup: Three Micro:Bits (one for each advertising channel)
   - Minimal setup: One Micro:Bit (limited functionality)

2. **Alternative Hardware**:
   - Adafruit Bluefruit LE sniffer
   - nRF51822 Eval Kit (such as Waveshare BLE400)

All hardware requires specific firmware to be compatible with BTLEjack. The firmware can be installed using the BTLEjack command-line tool for Micro:Bit devices, while alternative hardware requires external SWD programmers.

Sources: [README.rst:10-16](), [README.rst:26-39]()

## Data Flow

The following diagram illustrates the typical data flow when using BTLEjack to capture and analyze BLE connections:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Supervisor as "Supervisor (AAS/CR/CS)"
    participant Interface as "Interface Layer"
    participant MicroBit as "Micro:Bit Hardware"
    participant BLEDevices as "BLE Devices"
    participant Wireshark
    
    User->>CLI: Issue command (scan/follow/hijack)
    CLI->>Supervisor: Create appropriate supervisor
    Supervisor->>Interface: Configure for operation
    Interface->>MicroBit: Send configuration commands
    MicroBit->>BLEDevices: Monitor/interact with BLE traffic
    BLEDevices-->>MicroBit: BLE packets
    MicroBit-->>Interface: Forward captured packets
    Interface-->>Supervisor: Process and decode packets
    Supervisor-->>CLI: Present results
    CLI-->>User: Display information
    
    alt PCAP Export Enabled
        Supervisor->>Wireshark: Write to FIFO or file
    end
    
    alt Hijacking Mode
        User->>CLI: Interactive commands
        CLI->>Supervisor: Process commands
        Supervisor->>Interface: Create and send packets
        Interface->>MicroBit: Transmit packets
        MicroBit->>BLEDevices: Modified BLE traffic
        BLEDevices-->>MicroBit: Response packets
        MicroBit-->>Interface: Forward responses
        Interface-->>Supervisor: Process responses
        Supervisor-->>CLI: Format results
        CLI-->>User: Display results
    end
```

Sources: [README.rst:70-142](), [README.rst:189-257]()

## Command Line Interface Overview

BTLEjack provides a comprehensive command-line interface with various options:

| Option | Description |
|--------|-------------|
| `-s` | Scan for existing connections |
| `-f <addr>` | Follow a specific connection by access address |
| `-c <bdaddr/any>` | Capture new connections (specific or any) |
| `-j` | Jam a connection |
| `-t` | Hijack a connection |
| `-o <file>` | Export to PCAP file |
| `-x <format>` | Specify export format (ll_phdr, nordic, pcap) |
| `-w <fifo>` | Output to FIFO for live Wireshark analysis |
| `-d <device>` | Specify device path for sniffer(s) |
| `-z` | Flush the connection cache |
| `-i` | Install firmware on connected Micro:Bit devices |
| `-5` | Specify BLE 5.x connection mode |
| `-m <map>` | Specify channel map (optimization) |
| `-p <interval>` | Specify hop interval (optimization) |
| `-n <timeout>` | Control channel map recovery timeout |

Sources: [README.rst:45-53](), [README.rst:70-142](), [README.rst:300-314](), [CHANGELOG.md:1-5](), [CHANGELOG.md:8-10]()

## Conclusion

BTLEjack represents a powerful and flexible tool for BLE security analysis and research. By leveraging affordable hardware like BBC Micro:Bit devices, it provides capabilities previously available only in expensive commercial tools. The modular architecture allows for different operational modes, from passive monitoring to active manipulation of BLE connections.

For detailed installation instructions, see [Installation and Setup](#2), and for specific usage details of each feature, refer to the corresponding sections in [Core Functionality](#3).

Sources: [README.rst:1-7](), [README.rst:45-53]()

---

