<!-- source: DeepWiki mcp.deepwiki.com · repo Cr4sh/qc_debug_monitor · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [qc_debug_monitor.py](qc_debug_monitor.py)

</details>



This document describes the high-level architecture of the QC Debug Monitor tool, explaining its core components and how they interact to capture, process, and display debug messages from Qualcomm cellular modems. For information about the specific DIAG protocol implementation, see [DIAG Protocol](#2.1), and for details on message processing, see [Message Processing](#2.2).

## System Overview

The QC Debug Monitor is designed with a modular architecture that separates concerns between serial communication, protocol handling, message processing, and output management. The system follows a layered approach where each component builds upon the functionality provided by lower layers.

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface"]
    CLI --> DiagLogger["DiagLogger"]
    DiagLogger --> DiagProt["DiagProt"]
    DiagProt --> DiagSerial["DiagSerial"]
    DiagSerial --> Modem["Qualcomm Modem"]
    
    DiagLogger --> OutputSingle["Single Output File"]
    DiagLogger --> OutputDir["Subsystem-Specific Files"]
    
    HashDB["Hash Database"] --> DiagLogger
    
    subgraph "Threading Model"
        ReceiveThread["ReceiveThread"] --> Queue["Message Queue"]
        Queue --> DispatchThread["DispatchThread"]
    end
    
    DispatchThread --> DiagProt
    DiagSerial --> ReceiveThread
```

Sources: [qc_debug_monitor.py:113-137](), [qc_debug_monitor.py:139-162](), [qc_debug_monitor.py:163-479](), [qc_debug_monitor.py:530-703]()

## Core Components

The architecture consists of several key components that work together to provide the tool's functionality:

### DiagSerial

The `DiagSerial` class serves as the lowest layer of the architecture, providing direct communication with the modem's serial port using the pySerial library. It handles basic operations such as:

- Opening and configuring the serial port
- Reading raw data from the port
- Writing data to the port
- Flushing the port buffer

Sources: [qc_debug_monitor.py:139-162]()

### DiagProt

The `DiagProt` class builds upon `DiagSerial` to implement the DIAG protocol used by Qualcomm modems. It handles:

- Packet formation and CRC calculation
- Packet escaping and unescaping
- Command sending and response handling
- Message parsing for both regular and terse messages
- Threading model for asynchronous communication

This class defines the core protocol constants and implements the packet handling logic required to communicate with the modem.

Sources: [qc_debug_monitor.py:163-479]()

### DiagLogger

The `DiagLogger` class extends `DiagProt` to provide logging functionality. It processes debug messages received from the modem and handles:

- Filtering messages by subsystem ID
- Formatting messages with timestamps and location information
- Writing messages to output files
- Decoding terse messages using a hash database

Sources: [qc_debug_monitor.py:530-703]()

### DiagSubsystemsFinder

The `DiagSubsystemsFinder` class is a specialized extension of `DiagProt` that helps discover valid subsystem IDs supported by the modem. It systematically tests all possible subsystem IDs and reports those that are valid.

Sources: [qc_debug_monitor.py:480-529]()

## Class Hierarchy

The following diagram illustrates the inheritance relationships between the core classes:

```mermaid
classDiagram
    class DiagSerial {
        +port: Serial
        +flush()
        +read(size)
        +write(data)
    }
    
    class DiagProt {
        +q: Queue
        +logger: Logger
        +crc_table[]
        +make_packet(data)
        +send_verno()
        +recv_msg(data)
        +recv_msg_terse(data)
        +handle_packet(packet)
        +start_threads()
    }
    
    class DiagLogger {
        +subsystems
        +output_dir
        +output_fd{}
        +terse_hash_db
        +handle_message(ssid, message, file_name, line)
        +handle_message_terse(ssid, line, message, args)
        +start(subsystems)
    }
    
    class DiagSubsystemsFinder {
        +known_subsystems[]
        +ssid_start
        +ssid_end
        +start()
    }
    
    DiagSerial <|-- DiagProt
    DiagProt <|-- DiagLogger
    DiagProt <|-- DiagSubsystemsFinder
```

Sources: [qc_debug_monitor.py:139-162](), [qc_debug_monitor.py:163-479](), [qc_debug_monitor.py:480-529](), [qc_debug_monitor.py:530-703]()

## Threading Model

The QC Debug Monitor uses a multi-threaded architecture to efficiently handle communication with the modem. For more details on the threading implementation, see [Threading Model](#2.3).

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant RT as "ReceiveThread"
    participant Q as "Queue"
    participant DT as "DispatchThread"
    participant DP as "DiagProt"
    
    Main->>DP: start_threads()
    DP->>RT: start()
    DP->>DT: start()
    
    loop Continuous Reading
        RT->>DiagSerial: read(CMD_MAX_SIZE)
        DiagSerial-->>RT: raw_data
        RT->>RT: split by 0x7e delimiter
        RT->>Q: q.put(packet)
    end
    
    loop Continuous Processing
        DT->>Q: q.get()
        Q-->>DT: packet
        DT->>DP: handle_packet(packet)
        DP->>DP: unescape(packet)
        DP->>DP: verify CRC
        DP->>DP: handle_command(cmd, data)
        DT->>Q: q.task_done()
    end
```

Sources: [qc_debug_monitor.py:113-137](), [qc_debug_monitor.py:232-238](), [qc_debug_monitor.py:400-432]()

## Message Flow

The following diagram illustrates how messages flow through the system, from the modem to the output files:

```mermaid
flowchart TD
    Modem["Qualcomm Modem"] --> Serial["Serial Port"]
    Serial --> RT["ReceiveThread"]
    RT --> Queue["Message Queue"]
    Queue --> DT["DispatchThread"]
    DT --> DiagProt["DiagProt.handle_packet()"]
    
    DiagProt --> MsgType{"Message Type?"}
    MsgType -->|"Regular (0x79)"| RegularMsg["recv_msg()"]
    MsgType -->|"Terse (0x92)"| TerseMsg["recv_msg_terse()"]
    
    RegularMsg --> HandleMsg["DiagLogger.handle_message()"]
    TerseMsg --> TerseProcess{"Hash DB Available?"}
    
    TerseProcess -->|"Yes"| Lookup["Lookup Hash"]
    TerseProcess -->|"No"| ShowTerse{"Show Terse Flag?"}
    
    Lookup --> Found{"Hash Found?"}
    Found -->|"Yes"| Decode["Decode Message"]
    Found -->|"No"| ShowTerse
    
    Decode --> HandleMsg
    ShowTerse -->|"Yes"| HandleRaw["Handle Raw Hash"]
    ShowTerse -->|"No"| Skip["Skip Message"]
    
    HandleRaw --> HandleMsg
    
    HandleMsg --> Filter{"Subsystem Filter?"}
    Filter -->|"Pass"| Output["Write to Output"]
    Filter -->|"Fail"| Skip
    
    Output --> OutputType{"Output Type?"}
    OutputType -->|"Single File"| SingleFile["Write to Single Log"]
    OutputType -->|"Directory"| MultiFile["Write to Subsystem File"]
```

Sources: [qc_debug_monitor.py:347-398](), [qc_debug_monitor.py:567-631]()

## Configuration and Initialization

The initialization process of the QC Debug Monitor follows these steps:

1. Parse command-line arguments
2. Create appropriate DiagProt subclass instance (DiagLogger or DiagSubsystemsFinder)
3. Open and configure the serial port
4. Start the receive and dispatch threads
5. Send version request to verify connection
6. Configure subsystem message filtering
7. Begin processing messages

The following table shows the key configuration options and their corresponding code entities:

| Configuration Option | Command Line Flag | Code Entity |
|----------------------|-------------------|-------------|
| Device Path | `-d, --device-name` | `options.device_name` |
| Baudrate | `-b, --baudrate` | `options.baudrate` |
| Output File | `-o, --output-file` | `options.output_file` |
| Output Directory | `-u, --output-dir` | `options.output_dir` |
| Find Subsystems | `-f, --find-subsystems` | `options.find_subsystems` |
| Subsystem Filter | `-s, --subsystems` | `options.subsystems` |
| Show Terse Messages | `-t, --show-terse` | `options.show_terse` |
| Hash Database | `-a, --hash-db` | `options.hash_db` |
| Run as Daemon | `--daemon` | `options.daemon` |
| Stop Daemon | `--stop` | `options.stop` |

Sources: [qc_debug_monitor.py:766-803](), [qc_debug_monitor.py:850-883]()

## Data Structures

### Message Queue

The system uses a thread-safe `Queue` to pass packets between the receive and dispatch threads. This queue serves as a buffer between the I/O-bound receive operation and the CPU-bound packet processing.

Sources: [qc_debug_monitor.py:22](), [qc_debug_monitor.py:220]()

### Subsystem List

Subsystems are represented as tuples of `(ssid_start, ssid_end)`, defining a range of subsystem IDs. The `KNOWN_SUBSYSTEMS` global variable contains a predefined list of subsystem ranges.

Sources: [qc_debug_monitor.py:43-53]()

### Hash Database

The hash database for decoding terse messages is implemented as a dictionary mapping 32-bit hash values to tuples of `(file_name, message_text)`.

Sources: [qc_debug_monitor.py:646-678]()

## Error Handling

The QC Debug Monitor implements several error handling mechanisms:

1. CRC verification for received packets
2. Timeout handling for command responses
3. Exception handling for message formatting errors
4. Graceful termination on keyboard interrupt

Sources: [qc_debug_monitor.py:435-446](), [qc_debug_monitor.py:305-313](), [qc_debug_monitor.py:368-376](), [qc_debug_monitor.py:885-893]()

## Summary

The QC Debug Monitor architecture is designed with a clear separation of concerns, allowing for efficient handling of debug messages from Qualcomm modems. The layered approach, with `DiagSerial` at the bottom and `DiagLogger` at the top, provides a clean abstraction of the different aspects of the system. The multi-threaded design ensures that I/O operations do not block message processing, resulting in a responsive tool capable of handling high-volume debug message streams.

---

