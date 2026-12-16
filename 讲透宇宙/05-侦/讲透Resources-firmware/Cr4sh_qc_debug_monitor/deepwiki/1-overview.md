<!-- source: DeepWiki mcp.deepwiki.com · repo Cr4sh/qc_debug_monitor · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [qc_debug_monitor.py](qc_debug_monitor.py)

</details>



QC Debug Monitor is a Python-based tool designed to capture and analyze debug messages from Qualcomm cellular modems in real time. It communicates with baseband firmware over the DIAG protocol via a serial port connection, making it compatible with rooted Android phones or USB dongles.

This document provides a high-level overview of the QC Debug Monitor system, its architecture, and its primary components. For detailed installation instructions, see [Installation and Setup](#1.1). For command-line usage, see [Command-Line Interface](#1.2).

Sources: [README.MD:4-9]()

## Purpose and Use Cases

QC Debug Monitor serves several key purposes:

1. **Modem Firmware Reverse Engineering**: Analyzing debug messages to understand internal operations
2. **IMSI Catcher Detection**: Identifying potential cellular surveillance devices
3. **Network Monitoring**: Observing commercial cellular network behavior
4. **Troubleshooting**: Diagnosing issues in DIY cellular networks

The tool captures two types of debug messages from Qualcomm modems:
- **Regular text messages**: Human-readable debug information
- **Terse messages**: 32-bit hash-based messages that require a hash database for decoding

Sources: [README.MD:6-9](), [README.MD:44-46]()

## System Architecture

```mermaid
graph TD
    User["User"] --> CLI["qc_debug_monitor.py CLI"]
    CLI --> DiagSerial["DiagSerial Class"]
    DiagSerial --> DIAG["DIAG Protocol"]
    DIAG --> Modem["Qualcomm Modem Firmware"]
    
    CLI --> HashDB["Hash Database File"]
    CLI --> OutputSingle["Single Output File"]
    CLI --> OutputDir["Output Directory<br/>Separate Files per Subsystem"]
    
    subgraph "Core Components"
        DiagSerial --> DiagProt["DiagProt Class"]
        DiagProt --> DiagLogger["DiagLogger Class"]
        DiagProt --> DiagSubsystemsFinder["DiagSubsystemsFinder Class"]
    end
    
    subgraph "Threading Model"
        DiagProt --> ReceiveThread["ReceiveThread Class"]
        DiagProt --> DispatchThread["DispatchThread Class"]
        ReceiveThread --> Queue["Message Queue"]
        Queue --> DispatchThread
    end
    
    Modem --> Subsystems["Modem Subsystems (SSIDs)"]
```

Sources: [qc_debug_monitor.py:139-704]()

## Core Components

The QC Debug Monitor consists of several key components that work together to capture, process, and display debug messages:

### Class Hierarchy

```mermaid
classDiagram
    class DiagSerial {
        +port: Serial
        +baudrate: int
        +flush()
        +read(size)
        +write(data)
    }
    
    class DiagProt {
        +q: Queue
        +logger: Logger
        +crc_table[]
        +make_packet()
        +send_verno()
        +recv_msg()
        +recv_msg_terse()
        +handle_packet()
        +start_threads()
    }
    
    class DiagLogger {
        +subsystems: list
        +output_dir: string
        +output_fd: dict
        +terse_hash_db: dict
        +handle_message()
        +handle_message_terse()
        +start()
    }
    
    class DiagSubsystemsFinder {
        +known_subsystems: list
        +ssid_start: int
        +ssid_end: int
        +start()
    }
    
    DiagSerial <|-- DiagProt
    DiagProt <|-- DiagLogger
    DiagProt <|-- DiagSubsystemsFinder
```

Sources: [qc_debug_monitor.py:139-162](), [qc_debug_monitor.py:163-479](), [qc_debug_monitor.py:480-529](), [qc_debug_monitor.py:530-704]()

### Component Descriptions

1. **DiagSerial**: Base class that handles serial port communication with the modem
   - Manages the physical connection to the DIAG port
   - Provides methods for reading and writing data

2. **DiagProt**: Implements the DIAG protocol
   - Handles packet formatting, CRC calculation, and command processing
   - Manages message queuing and threading
   - Processes both regular and terse messages

3. **DiagLogger**: Captures and logs debug messages
   - Filters messages by subsystem ID
   - Handles output to single file or separate files by subsystem
   - Decodes terse messages using hash database

4. **DiagSubsystemsFinder**: Discovers available subsystems on the modem
   - Brute-forces subsystem ID ranges to find valid ones
   - Helps users identify which subsystems are available for monitoring

Sources: [qc_debug_monitor.py:139-704]()

## Message Processing Pipeline

```mermaid
flowchart TD
    Start["Start qc_debug_monitor.py"] --> Connect["Connect to Serial Port"]
    Connect --> Listen["Listen for Debug Messages"]
    
    Listen --> MsgType{"Message Type?"}
    MsgType -->|"Regular Text"| RegularMsg["Regular Text Message"]
    MsgType -->|"Terse"| TerseMsg["Terse Message<br/>32-bit Hash + Args"]
    
    TerseMsg --> HashCheck{"Hash DB Available?"}
    HashCheck -->|"Yes"| Lookup["Lookup Hash in DB"]
    HashCheck -->|"No"| ShowTerse{"Show Terse Flag?"}
    
    Lookup --> Found{"Hash Found?"}
    Found -->|"Yes"| Decode["Decode to Human Text"]
    Found -->|"No"| ShowTerse
    
    ShowTerse -->|"Yes"| DisplayRaw["Display Raw Hash"]
    ShowTerse -->|"No"| Skip["Skip Message"]
    
    RegularMsg --> Filter["Apply Subsystem Filter"]
    Decode --> Filter
    DisplayRaw --> Filter
    
    Filter --> SSIDCheck{"SSID in Filter List?"}
    SSIDCheck -->|"Yes"| Output["Route to Output"]
    SSIDCheck -->|"No"| Skip
    
    Output --> OutputType{"Output Type?"}
    OutputType -->|"Single File"| SingleFile["Write to Single Log File"]
    OutputType -->|"Directory"| MultiFile["Write to Subsystem-Specific File"]
```

Sources: [qc_debug_monitor.py:472-478](), [qc_debug_monitor.py:567-632]()

## Threading Model

QC Debug Monitor uses a multi-threaded approach to efficiently handle message reception and processing:

```mermaid
sequenceDiagram
    participant Serial as "Serial Port"
    participant RT as "ReceiveThread"
    participant Queue as "Message Queue"
    participant DT as "DispatchThread"
    participant DP as "DiagProt"
    participant DL as "DiagLogger"
    
    RT->>Serial: read(CMD_MAX_SIZE)
    Serial-->>RT: raw_data
    RT->>RT: split by 0x7e delimiter
    RT->>Queue: q.put(packet)
    
    DT->>Queue: q.get()
    Queue-->>DT: packet
    DT->>DP: handle_packet(packet)
    DP->>DP: unescape(packet)
    DP->>DP: verify CRC
    DP->>DP: handle_command(cmd, data)
    DP->>DL: recv_msg() / recv_msg_terse()
    DL->>DL: handle_message() / handle_message_terse()
    DT->>Queue: q.task_done()
```

1. **ReceiveThread**: Continuously reads data from the serial port
   - Splits incoming data by 0x7e delimiter (DIAG packet boundary)
   - Places packets into a queue for processing

2. **DispatchThread**: Processes packets from the queue
   - Unescapes packet data
   - Verifies packet CRC
   - Handles commands based on packet type
   - Dispatches messages to appropriate handlers

Sources: [qc_debug_monitor.py:114-137](), [qc_debug_monitor.py:400-432]()

## Modem Subsystems

Qualcomm modem firmware consists of numerous subsystems, each responsible for specific functionality. QC Debug Monitor can capture messages from all or selected subsystems:

| Subsystem ID | Description |
|--------------|-------------|
| 0x0005 | Received Signal Strength Indicator (RSSI) measurements |
| 0x000e | RF transceiver control |
| 0x0015 | Multi Mode Generic SIM Driver Interface (MMSGDI) |
| 0x0020 | Temperature Compensated Crystal Oscillator (TCXO) control |
| 0x0040 | Power management |
| 0x0041 | Qualcomm MSM Interface (QMI) |
| 0x1394 | AT commands handling |
| 0x13a1 | PDN connectivity |
| 0x251c | LTE security and encryption |
| 0x251d | LTE Radio Resource Control (RRC) layer |
| 0x2521 | LTE Radio Link Control (RLC) layer, uplink |
| 0x2522 | LTE Radio Link Control (RLC) layer, downlink |
| 0x2523 | LTE Packet Data Convergence Protocol (PDCP) layer, uplink |
| 0x2524 | LTE Packet Data Convergence Protocol (PDCP) layer, downlink |
| 0x2525 | LTE serving cell measurement |

For detailed information about specific subsystems, see [Modem Subsystems](#3).

Sources: [README.MD:52-123](), [qc_debug_monitor.py:43-53]()

## Command-Line Interface

QC Debug Monitor provides a comprehensive command-line interface with various options:

| Option | Description |
|--------|-------------|
| `-d, --device-name` | DIAG serial port device path |
| `-b, --baudrate` | Serial port baudrate (default: 115200) |
| `-o, --output-file` | Output file path for captured messages |
| `-u, --output-dir` | Output directory for subsystem-specific logs |
| `-f, --find-subsystems` | Find valid subsystem IDs on the target modem |
| `-s, --subsystems` | Subsystem IDs list to capture messages for |
| `-t, --show-terse` | Show undecoded terse messages |
| `-a, --hash-db` | Hash database file path for decoding terse messages |
| `--daemon` | Run in the background (non-Windows platforms) |
| `--stop` | Stop background process (non-Windows platforms) |

For detailed usage instructions, see [Command-Line Interface](#1.2).

Sources: [README.MD:16-42](), [qc_debug_monitor.py:768-802]()

## Example Usage

```
# Monitor all messages and log them to a single file
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -o output.log

# Monitor all messages and log them to separate files by subsystem
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output

# Monitor messages from a specific subsystem (LTE RRC layer)
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x251d

# Find all available subsystems on the modem
sudo qc_debug_monitor.py -d /dev/ttyUSB0 --find-subsystems
```

Sources: [README.MD:126-150]()

---

