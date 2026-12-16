<!-- source: DeepWiki mcp.deepwiki.com · repo Cr4sh/qc_debug_monitor · page 3 Modem Subsystems · fetched 2026-11-16 -->

# Modem Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)

</details>



This document provides an overview of the various subsystems within Qualcomm cellular modems that can be monitored using the QC Debug Monitor tool. It explains the organization of modem firmware into subsystems, their identification, and the types of information each subsystem provides.

## Purpose and Scope

Qualcomm modem firmware is organized into numerous subsystems, each responsible for specific functionality within the modem. This document covers:

- The concept of subsystems and their identification
- How to discover available subsystems on a target modem
- Key subsystems and their functions
- How to monitor specific subsystems

For information about the DIAG protocol used to communicate with these subsystems, see [DIAG Protocol](#2.1). For details on message processing, see [Message Processing](#2.2).

## Subsystem Overview

Qualcomm modem firmware consists of dozens of subsystems responsible for various tasks including power management, AT command handling, radio control, and cellular protocol stack implementation. Each subsystem is identified by a 16-bit Subsystem ID (SSID).

```mermaid
graph TB
    subgraph "Qualcomm Modem Firmware"
        direction TB
        
        subgraph "Hardware Control"
            direction LR
            RSSI["SSID: 0x0005<br>Signal Strength"]
            RF["SSID: 0x000e<br>RF Transceiver"]
            TCXO["SSID: 0x0020<br>TCXO Control"]
            PWR["SSID: 0x0040<br>Power Management"]
        end
        
        subgraph "Interface & Services"
            direction LR
            SIM["SSID: 0x0015<br>SIM Interface"]
            QMI["SSID: 0x0041<br>QMI Interface"]
            AT["SSID: 0x1394<br>AT Commands"]
            PDN["SSID: 0x13a1<br>PDN Connectivity"]
        end
        
        subgraph "LTE Protocol Stack"
            direction LR
            SEC["SSID: 0x251c<br>LTE Security"]
            RRC["SSID: 0x251d<br>LTE RRC Layer"]
            RLC_UL["SSID: 0x2521<br>LTE RLC Uplink"]
            RLC_DL["SSID: 0x2522<br>LTE RLC Downlink"]
            PDCP_UL["SSID: 0x2523<br>LTE PDCP Uplink"]
            PDCP_DL["SSID: 0x2524<br>LTE PDCP Downlink"]
            MEAS["SSID: 0x2525<br>LTE Cell Measurement"]
        end
    end
```

Sources: [README.MD:52-124]()

## Subsystem Discovery

The QC Debug Monitor tool provides functionality to discover all available subsystems on a target modem using the `--find-subsystems` option. This performs a brute-force search to identify valid SSID ranges.

```mermaid
flowchart TD
    Start["Start Subsystem Discovery"] --> Connect["Connect to Modem"]
    Connect --> SendCmd["Send DIAG Commands"]
    SendCmd --> BruteForce["Brute Force SSID Range"]
    BruteForce --> ValidSSID{Valid SSID?}
    ValidSSID -->|Yes| Record["Record SSID Range"]
    ValidSSID -->|No| NextSSID["Try Next SSID"]
    NextSSID --> ValidSSID
    Record --> Complete["Complete Discovery"]
    Complete --> Display["Display SSID Ranges"]
```

Example output from a Quectel EC25 modem (based on Qualcomm MDM9607):

```
0x0000:0x00c8
0x01f4:0x02bc
0x03e8:0x04b0
0x07d0:0x0898
0x0bb8:0x0c80
0x0fa0:0x1068
0x1194:0x12c0
0x1388:0x1450
0x157c:0x1644
0x1770:0x1838
0x1964:0x1a2c
0x1b58:0x1ce8
0x1f40:0x2008
0x2134:0x21fc
0x2328:0x23f0
0x251c:0x25e4
```

Sources: [README.MD:58-85]()

## Key Subsystems and Their Functions

The following table describes key subsystems commonly found in Qualcomm modems, with their respective SSIDs and primary functions:

| SSID    | Subsystem Description | Primary Function |
|---------|----------------------|------------------|
| 0x0005  | RSSI Measurements | Monitors and reports signal strength indicators |
| 0x000e  | RF Transceiver Control | Manages radio frequency transceiver operations |
| 0x0015  | MMSGDI (SIM Interface) | Handles SIM card communications |
| 0x0020  | TCXO Control | Controls Temperature Compensated Crystal Oscillator |
| 0x0040  | Power Management | Manages power states and consumption |
| 0x0041  | QMI Interface | Implements Qualcomm MSM Interface protocol |
| 0x1394  | AT Commands | Processes AT command requests and responses |
| 0x13a1  | PDN Connectivity | Manages Packet Data Network connections |
| 0x251c  | LTE Security | Handles encryption and security functions |
| 0x251d  | LTE RRC | Implements Radio Resource Control layer |
| 0x2521  | LTE RLC Uplink | Manages Radio Link Control for uplink |
| 0x2522  | LTE RLC Downlink | Manages Radio Link Control for downlink |
| 0x2523  | LTE PDCP Uplink | Implements Packet Data Convergence Protocol for uplink |
| 0x2524  | LTE PDCP Downlink | Implements Packet Data Convergence Protocol for downlink |
| 0x2525  | LTE Cell Measurement | Monitors and reports serving cell measurements |

Sources: [README.MD:94-123]()

## Subsystem Message Flow

The QC Debug Monitor captures debug messages from these subsystems through the DIAG protocol interface. Messages flow from the modem subsystems through the serial interface to the monitoring tool.

```mermaid
sequenceDiagram
    participant Modem as "Modem Subsystems"
    participant DIAG as "DIAG Interface"
    participant Serial as "Serial Port"
    participant QCMonitor as "QC Debug Monitor"
    participant Output as "Output Files"
    
    Modem->>DIAG: Generate debug message
    DIAG->>Serial: Format as DIAG packet
    Serial->>QCMonitor: Transmit over serial
    QCMonitor->>QCMonitor: Process message
    QCMonitor->>QCMonitor: Identify subsystem
    QCMonitor->>QCMonitor: Apply filters
    
    alt Single file output
        QCMonitor->>Output: Write to single log file
    else Directory output
        QCMonitor->>Output: Write to subsystem-specific file
    end
```

Sources: [README.MD:44-57]()

## Monitoring Specific Subsystems

The QC Debug Monitor allows filtering debug messages by specific subsystems using the `-s` or `--subsystems` option. This is particularly useful when you're interested in specific aspects of the modem's operation.

### Examples of Subsystem Monitoring

To monitor a single subsystem (e.g., LTE RRC layer):

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x251d
```

To monitor multiple subsystem ranges:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x1388:0x1450 0x251c:0x25e4"
```

To log messages from all subsystems into separate files by subsystem:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output
```

Sources: [README.MD:126-150]()

## Subsystem Message Types

Each subsystem can generate two types of debug messages:

1. **Regular text messages**: Human-readable debug information
2. **Terse messages**: 32-bit hash-based messages that require a hash database for decoding

```mermaid
classDiagram
    class DiagMessage {
        +uint16_t subsystem_id
        +uint8_t type
        +process()
    }
    
    class RegularMessage {
        +char* text
        +process()
    }
    
    class TerseMessage {
        +uint32_t hash
        +void* args
        +process()
        +decode(hash_db)
    }
    
    DiagMessage <|-- RegularMessage
    DiagMessage <|-- TerseMessage
```

Sources: [README.MD:44-46]()

## Practical Applications

Understanding modem subsystems enables several practical applications:

1. **Firmware Reverse Engineering**: Analyzing subsystem messages helps understand internal modem operations
2. **Security Analysis**: Monitoring security-related subsystems (0x251c) can reveal encryption and authentication processes
3. **Network Troubleshooting**: Subsystems like RSSI (0x0005) and LTE Cell Measurement (0x2525) provide insights into connection issues
4. **Protocol Analysis**: LTE stack subsystems (0x251d-0x2525) reveal protocol behavior and potential implementation issues

For more detailed use cases, see [Reverse Engineering](#4.1), [IMSI Catcher Detection](#4.2), and [Network Monitoring](#4.3).

Sources: [README.MD:8-8](), [README.MD:94-123]()

## Subsystem Data Volume

Qualcomm modems generate substantial debug data. According to the documentation, a typical modem can produce 3-4 MB of debug messages within less than a minute of normal operation. This high verbosity makes the QC Debug Monitor particularly valuable for in-depth analysis.

Sources: [README.MD:91-91]()

---

