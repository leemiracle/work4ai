# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)

</details>



This page provides instructions for installing and setting up the QC Debug Monitor tool for Qualcomm cellular modems. For information about using the command-line interface after installation, see [Command-Line Interface](#1.2).

## Prerequisites

Before installing QC Debug Monitor, ensure you have:

1. Python installed on your system
2. Access to a Qualcomm modem via a serial port (either through a rooted Android phone or USB dongle)
3. Appropriate permissions to access the serial port (typically requires root/administrator privileges)

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B{"Python\nInstalled?"}
    B -->|Yes| C{"Serial Port\nAccess?"}
    B -->|No| D["Install Python"]
    C -->|Yes| E["Proceed to Installation"]
    C -->|No| F["Configure Device Access"]
    D --> B
    F --> C
```

Sources: [README.MD:10-14]()

## Installation

QC Debug Monitor requires the PySerial library to communicate with the modem's DIAG interface.

### Step 1: Install PySerial

```bash
sudo pip install pyserial
```

### Step 2: Download QC Debug Monitor

Clone the repository or download it from GitHub:

```bash
git clone https://github.com/Cr4sh/qc_debug_monitor.git
cd qc_debug_monitor
```

### Step 3: Make the Script Executable (Linux/macOS)

```bash
chmod +x qc_debug_monitor.py
```

```mermaid
flowchart TD
    A["Start Installation"] --> B["Install PySerial\n`sudo pip install pyserial`"]
    B --> C["Download QC Debug Monitor\nfrom GitHub"]
    C --> D["Make Script Executable\n`chmod +x qc_debug_monitor.py`"]
    D --> E["Installation Complete"]
```

Sources: [README.MD:10-14]()

## Optional: Hash Database Setup

To decode terse messages (which consist of a 32-bit hash and arguments), you'll need a hash database file.

### Step 1: Download the Hash Database

A hash database containing over 300,000 debug message hashes can be downloaded from the link provided in the README.

### Step 2: Place the Hash Database File

Place the downloaded hash database file in a location accessible to the script. You'll reference this file using the `-a` or `--hash-db` option when running the tool.

```mermaid
graph TD
    A["Hash Database Setup"] --> B["Download Hash Database File"]
    B --> C["Place File in Accessible Location"]
    C --> D["Reference with `-a` Option\nWhen Running the Tool"]
```

Sources: [README.MD:44-46]()

## Hardware Setup

The QC Debug Monitor communicates with Qualcomm modems through the DIAG protocol over a serial connection.

### Supported Hardware

1. **Rooted Android Phones**: Access the modem's DIAG port through the device's serial interface
2. **USB Cellular Modems**: Direct connection to the modem's DIAG port
3. **Development Boards**: With exposed Qualcomm modem interfaces

### Serial Port Configuration

The tool connects to the modem's DIAG interface through a serial port:

1. **Device Path**: Typically `/dev/ttyUSB0` on Linux systems
2. **Baudrate**: Default is 115200 bps, but can be configured with the `-b` option

```mermaid
graph TD
    A["Hardware Setup"] --> B{"Device Type"}
    B -->|"Rooted Android"| C["Enable DIAG Port\nAccess"]
    B -->|"USB Modem"| D["Connect via\nSerial Port"]
    B -->|"Development Board"| E["Connect to\nExposed DIAG Interface"]
    C --> F["Identify Serial Port\n(e.g., /dev/ttyUSB0)"]
    D --> F
    E --> F
    F --> G["Configure Baudrate\n(Default: 115200)"]
```

Sources: [README.MD:6-8](), [README.MD:24-26]()

## System Architecture

The QC Debug Monitor connects to the Qualcomm modem's DIAG interface and processes two types of debug messages:

1. **Regular Text Messages**: Human-readable debug information
2. **Terse Messages**: 32-bit hash-based messages that require a hash database for decoding

```mermaid
graph LR
    A["QC Debug Monitor"] --> B["pySerial Library"]
    B --> C["DIAG Protocol"]
    C --> D["Qualcomm Modem"]
    A --> E["Hash Database\n(Optional)"]
    A --> F["Output Files"]
    
    subgraph "Message Types"
        G["Regular Text Messages"]
        H["Terse Messages\n(32-bit Hash + Args)"]
    end
```

Sources: [README.MD:6-10](), [README.MD:44-46]()

## Basic Usage

After installation, you can run the QC Debug Monitor with various options. The most basic command is:

```bash
sudo ./qc_debug_monitor.py -d /dev/ttyUSB0
```

This will connect to the modem via the specified device path and display debug messages from all known subsystems.

### Common Usage Scenarios

1. **Monitor all messages and log to a single file**:
   ```bash
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -o output.log
   ```

2. **Log messages to separate files by subsystem**:
   ```bash
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output
   ```

3. **Monitor specific subsystem(s)**:
   ```bash
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x251d
   ```

4. **Monitor multiple subsystem ranges**:
   ```bash
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x1388:0x1450 0x251c:0x25e4"
   ```

```mermaid
flowchart TD
    A["Basic Usage"] --> B["Connect to Device\n`-d /dev/ttyUSB0`"]
    B --> C{"Hash Database\nAvailable?"}
    C -->|Yes| D["Add Hash DB Option\n`-a hash_db.txt`"]
    C -->|No| E["Limited to Regular\nText Messages"]
    D --> F{"Output Type?"}
    E --> F
    F -->|"Single File"| G["Add Output File\n`-o output.log`"]
    F -->|"By Subsystem"| H["Add Output Directory\n`-u ./output`"]
    F -->|"Terminal Only"| I["No Additional Options"]
    G --> J["Run Command"]
    H --> J
    I --> J
```

Sources: [README.MD:16-20](), [README.MD:127-150]()

## Verifying Installation

To verify that the installation is working correctly:

1. Connect your Qualcomm modem device
2. Run the tool with the find subsystems option:
   ```bash
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 --find-subsystems
   ```
3. The tool should display available subsystem ID ranges, confirming communication with the modem

### Expected Output

```
[+] Opening /dev/ttyUSB0
[+] Device model: 9607.gen
[+] Revision: 100
[+] Finding all available subsystem IDs, it may take a while...

0x0000:0x00c8
0x01f4:0x02bc
...
[+] DONE
```

Sources: [README.MD:58-85]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Permission denied | Insufficient privileges | Run with `sudo` or add user to appropriate group |
| Device not found | Incorrect device path | Verify the correct path (e.g., `/dev/ttyUSB0`) |
| No messages displayed | Incorrect baudrate | Try different baudrate with `-b` option |
| Terse messages not decoded | Missing hash database | Provide hash database with `-a` option |
| Connection errors | Hardware issues | Check physical connections and device status |

For more detailed troubleshooting information, see [Troubleshooting](#5).

Sources: [README.MD:24-26](), [README.MD:44-46]()

## Next Steps

After successful installation and setup, you can:

1. Explore the [Command-Line Interface](#1.2) for more advanced usage options
2. Learn about the [DIAG Protocol](#2.1) for deeper understanding
3. Discover the various [Modem Subsystems](#3) that can be monitored
4. Check out practical [Use Cases](#4) for the tool

Sources: [README.MD:52-124]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [qc_debug_monitor.py](qc_debug_monitor.py)

</details>



This document provides a comprehensive guide to the command-line interface of the QC Debug Monitor tool. The tool allows users to monitor debug messages from Qualcomm cellular modems in real-time through the DIAG protocol.

For information about the overall architecture of the tool, see [Architecture](#2).

## Overview

The QC Debug Monitor CLI provides various options for connecting to a modem, filtering messages by subsystem, configuring output formats, and managing background processes. The tool is invoked using the following basic syntax:

```
sudo qc_debug_monitor.py -d <device_path> [options]
```

Sources: [README.MD:16-20](), [qc_debug_monitor.py:766-802]()

## Command-Line Arguments

The following table summarizes all available command-line options:

| Option | Long Form | Description | Default |
|--------|-----------|-------------|---------|
| `-d` | `--device-name <device_path>` | DIAG serial port device path | None (Required) |
| `-b` | `--baudrate <baudrate>` | Serial port baudrate | 115200 |
| `-o` | `--output-file <file_path>` | Output file path to record captured messages | None |
| `-u` | `--output-dir <dir_path>` | Output directory for separate log files per subsystem | None |
| `-f` | `--find-subsystems` | Find all valid subsystem IDs of the target modem | False |
| `-s` | `--subsystems <id_list>` | Subsystem IDs list to capture debug messages for | All known subsystems |
| `-t` | `--show-terse` | Show undecoded terse messages | False |
| `-a` | `--hash-db <db_file_path>` | Hash DB file path to decode terse messages | None |
| `--daemon` | | Run in the background (non-Windows only) | False |
| `--stop` | | Stop background process (non-Windows only) | False |

Sources: [README.MD:22-42](), [qc_debug_monitor.py:768-802]()

## Command-Line Arguments Flow

The following diagram illustrates how command-line arguments are processed and how they affect the program flow:

```mermaid
flowchart TD
    Start["qc_debug_monitor.py"] --> ParseArgs["OptionParser.parse_args()"]
    ParseArgs --> CheckStop{"options.stop?"}
    CheckStop -->|Yes| StopDaemon["pid_stop()"]
    StopDaemon --> Exit1["Exit"]
    
    CheckStop -->|No| CheckDevice{"options.device_name?"}
    CheckDevice -->|No| Error["ERROR: Device name not specified"]
    Error --> Exit2["Exit with error"]
    
    CheckDevice -->|Yes| ParseSubsystems["Parse subsystems if specified"]
    ParseSubsystems --> CheckFindSubsys{"options.find_subsystems?"}
    
    CheckFindSubsys -->|Yes| CreateFinder["Create DiagSubsystemsFinder"]
    CreateFinder --> StartFinder["diag.start()"]
    StartFinder --> Exit3["Exit"]
    
    CheckFindSubsys -->|No| CreateLogger["Create DiagLogger"]
    CreateLogger --> CheckDaemon{"options.daemon?"}
    CheckDaemon -->|Yes| Daemonize["Daemon()"]
    Daemonize --> WritePID["pid_write(os.getpid())"]
    WritePID --> StartLogger["diag.start(subsystems)"]
    
    CheckDaemon -->|No| StartLogger
    StartLogger --> MainLoop["Main loop"]
    MainLoop --> Exit4["Exit"]
```

Sources: [qc_debug_monitor.py:766-895]()

## Key Components Interaction

The following diagram shows how the command-line interface interacts with the core components of the system:

```mermaid
classDiagram
    class OptionParser {
        +parse_args()
    }
    
    class DiagLogger {
        +subsystems
        +output_dir
        +output_fd
        +terse_hash_db
        +start(subsystems)
    }
    
    class DiagSubsystemsFinder {
        +known_subsystems
        +ssid_start
        +ssid_end
        +start()
    }
    
    class DiagProt {
        +send_verno()
        +send_msg_config_set_rt_mask()
        +start_threads()
    }
    
    class DiagSerial {
        +port
        +baudrate
        +read(size)
        +write(data)
    }
    
    class main {
        +process_options
        +create_diag_instance
        +run_main_loop
    }
    
    main --> OptionParser: uses
    main --> DiagLogger: creates if not finding subsystems
    main --> DiagSubsystemsFinder: creates if finding subsystems
    DiagLogger --|> DiagProt: inherits
    DiagSubsystemsFinder --|> DiagProt: inherits
    DiagProt --|> DiagSerial: inherits
```

Sources: [qc_debug_monitor.py:139-704]()

## Required and Optional Arguments

The only required argument is `-d/--device-name`, which specifies the path to the DIAG serial port. All other arguments are optional and provide additional functionality or configuration options.

### Device Connection Options

- `-d/--device-name <device_path>`: Specifies the DIAG serial port device path.
- `-b/--baudrate <baudrate>`: Sets the serial port baudrate (default: 115200).

Sources: [qc_debug_monitor.py:770-774](), [README.MD:24-26]()

### Output Configuration

The tool provides two main output options:

1. `-o/--output-file <file_path>`: Writes all captured messages to a single output file.
2. `-u/--output-dir <dir_path>`: Creates separate log files for each modem subsystem in the specified directory.

These options can be used individually or together. If neither is specified, output is displayed only on the console.

Sources: [qc_debug_monitor.py:776-780](), [README.MD:28-30](), [README.MD:56-57]()

## Subsystem Management

### Finding Subsystems

The `-f/--find-subsystems` option allows users to discover all valid subsystem IDs supported by the target modem. This is useful for identifying which subsystems are available for monitoring.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "qc_debug_monitor.py"
    participant Finder as "DiagSubsystemsFinder"
    participant Modem as "Qualcomm Modem"
    
    User->>CLI: -f/--find-subsystems
    CLI->>Finder: create(device_name)
    Finder->>Modem: send_verno()
    Modem-->>Finder: model, revision
    Finder->>CLI: log model and revision
    
    loop For each possible SSID (0 to MAX_SSID)
        Finder->>Modem: send_msg_config_set_rt_mask(ssid, ssid)
        Modem-->>Finder: response
        Finder->>Finder: check if valid subsystem
    end
    
    Finder->>CLI: return valid SSID ranges
    CLI->>User: display valid SSID ranges
```

Sources: [qc_debug_monitor.py:480-528](), [README.MD:32-33](), [README.MD:58-85]()

### Filtering Subsystems

The `-s/--subsystems <id_list>` option allows users to specify which subsystem IDs to monitor. The format can be:

- A single subsystem: `0x251d`
- A range of subsystems: `0x251c:0x25e4`
- Multiple ranges: `0x1388:0x1450 0x251c:0x25e4`

If this option is not specified, the tool monitors all known subsystems defined in the `KNOWN_SUBSYSTEMS` global variable.

Sources: [qc_debug_monitor.py:785-786](), [qc_debug_monitor.py:819-848](), [README.MD:34-35](), [README.MD:140-150]()

## Message Handling

### Terse Messages

Qualcomm modems use two types of debug messages:
1. Regular text messages
2. Terse messages (consisting of a 32-bit hash of the format string plus arguments)

The following options help with terse message handling:

- `-t/--show-terse`: Shows undecoded terse messages (displayed as raw hashes).
- `-a/--hash-db <db_file_path>`: Specifies a hash database file to decode terse messages into human-readable text.

Sources: [qc_debug_monitor.py:788-792](), [README.MD:36-38](), [README.MD:44-46]()

## Background Process Management

On non-Windows platforms, the tool provides options for running as a background process:

- `--daemon`: Runs the tool in the background.
- `--stop`: Stops a running background process.

When running as a daemon, the process ID is stored in a PID file at `tempfile.gettempdir()/diag_msg.pid`.

```mermaid
flowchart TD
    Start["qc_debug_monitor.py --daemon"] --> Daemonize["Daemon()"]
    Daemonize --> Fork1["First fork()"]
    Fork1 --> Setsid["os.setsid()"]
    Setsid --> Fork2["Second fork()"]
    Fork2 --> Umask["os.umask()"]
    Umask --> Redirect["Redirect stdin/stdout/stderr"]
    Redirect --> WritePID["Write PID to file"]
    WritePID --> StartDiag["Start DiagLogger"]
    
    StopCmd["qc_debug_monitor.py --stop"] --> ReadPID["Read PID from file"]
    ReadPID --> SendSIGINT["Send SIGINT to process"]
    SendSIGINT --> RemovePID["Remove PID file"]
```

Sources: [qc_debug_monitor.py:55-100](), [qc_debug_monitor.py:705-764](), [qc_debug_monitor.py:796-800](), [README.MD:40-42]()

## Usage Examples

### Basic Usage

To monitor all messages and log them to a single file:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -o output.log
```

Sources: [README.MD:130-132]()

### Separate Files Per Subsystem

To monitor all messages and log them to separate files for each subsystem:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output
```

Sources: [README.MD:136-138]()

### Monitoring Specific Subsystems

To monitor messages from a single subsystem (e.g., LTE RRC layer with SSID 0x251d):

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x251d
```

To monitor messages from multiple subsystem ranges:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x1388:0x1450 0x251c:0x25e4"
```

Sources: [README.MD:142-150]()

## Error Handling

The CLI performs basic error checking:

1. Verifies that the required device name is specified
2. Validates the subsystem ID format when `-s/--subsystems` is used
3. Checks for proper connection to the modem via the DIAG protocol

If errors occur, appropriate error messages are displayed, and the program exits with a non-zero status code.

Sources: [qc_debug_monitor.py:814-848]()

## Internal Command Processing

The following diagram illustrates how command-line arguments are processed internally:

```mermaid
flowchart TD
    CLI["qc_debug_monitor.py CLI"] --> OptionParser["OptionParser"]
    OptionParser --> Options["Parsed Options"]
    
    Options --> DeviceName["device_name"]
    Options --> Baudrate["baudrate"]
    Options --> OutputFile["output_file"]
    Options --> OutputDir["output_dir"]
    Options --> FindSubsystems["find_subsystems"]
    Options --> Subsystems["subsystems"]
    Options --> ShowTerse["show_terse"]
    Options --> HashDB["hash_db"]
    Options --> Daemon["daemon"]
    Options --> Stop["stop"]
    
    DeviceName --> DiagInstance["DiagLogger or DiagSubsystemsFinder"]
    Baudrate --> DiagInstance
    OutputFile --> DiagInstance
    OutputDir --> DiagInstance
    ShowTerse --> DiagInstance
    HashDB --> DiagInstance
    
    FindSubsystems -->|Yes| CreateFinder["Create DiagSubsystemsFinder"]
    FindSubsystems -->|No| CreateLogger["Create DiagLogger"]
    
    Subsystems --> ParseSubsystems["Parse subsystem ranges"]
    ParseSubsystems --> SubsystemsList["List of (start, end) tuples"]
    SubsystemsList --> CreateLogger
    
    CreateFinder --> StartFinder["finder.start()"]
    CreateLogger --> StartLogger["logger.start(subsystems)"]
```

Sources: [qc_debug_monitor.py:766-895]()

---

# Page: Architecture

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

# Page: DIAG Protocol

# DIAG Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qc_debug_monitor.py](qc_debug_monitor.py)

</details>



This document explains how the QC Debug Monitor tool communicates with Qualcomm modems using the DIAG protocol. For information about message processing after the DIAG protocol layer, see [Message Processing](#2.2).

## Overview

The DIAG protocol is a serial communication protocol used by Qualcomm cellular modems for diagnostic purposes. In the QC Debug Monitor tool, this protocol is implemented in the `DiagProt` class, which handles the low-level communication with the modem, including packet formatting, CRC calculation, and command handling.

Sources: [qc_debug_monitor.py:163-470]()

## Protocol Structure

The DIAG protocol uses a simple packet-based structure with escape sequences and CRC validation.

### Packet Format

```mermaid
graph LR
    A["Command Byte"] --> B["Sub-Command Byte (optional)"]
    B --> C["Payload Data"]
    C --> D["CRC-16 (2 bytes)"]
    D --> E["End Marker (0x7E)"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [qc_debug_monitor.py:280-291]()

### Escape Sequences

The DIAG protocol uses escape sequences to handle special characters in the data stream:
- `0x7D 0x5D` represents `0x7D` (escape character)
- `0x7D 0x5E` represents `0x7E` (end marker)

Sources: [qc_debug_monitor.py:266-272]()

## Command Types

The QC Debug Monitor implements several DIAG protocol commands:

| Command | Value | Description |
|---------|-------|-------------|
| `VERNO_F` | 0x00 | Request version information from the modem |
| `PEEKB_F` | 0x02 | Read memory from the modem |
| `POKEB_F` | 0x05 | Write memory to the modem |
| `EXT_MSG_F` | 0x79 | Regular text debug messages |
| `EXT_MSG_CONFIG_F` | 0x7D | Configure message filtering |
| `EXT_MSG_TERSE_F` | 0x92 | Terse (hash-based) debug messages |

Sources: [qc_debug_monitor.py:168-174]()

## Communication Flow

```mermaid
sequenceDiagram
    participant "QC Debug Monitor" as QC
    participant "Serial Port" as SP
    participant "Qualcomm Modem" as Modem
    
    QC->>Modem: VERNO_F (Request Version)
    Modem-->>QC: VERNO_F Response (Model, Revision)
    
    QC->>Modem: EXT_MSG_CONFIG_F (Configure Subsystems)
    Modem-->>QC: EXT_MSG_CONFIG_F Response
    
    loop Message Reception
        Modem-->>QC: EXT_MSG_F (Regular Messages)
        Modem-->>QC: EXT_MSG_TERSE_F (Terse Messages)
    end
```

Sources: [qc_debug_monitor.py:297-319](), [qc_debug_monitor.py:347-398]()

## Implementation Details

### DiagProt Class

The `DiagProt` class is the core implementation of the DIAG protocol in the QC Debug Monitor tool. It inherits from `DiagSerial` and provides methods for sending and receiving DIAG protocol packets.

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
        +crc_table: list
        +make_packet(data)
        +send_verno()
        +recv_msg(data)
        +recv_msg_terse(data)
        +handle_packet(packet)
        +start_threads()
    }
    
    DiagSerial <|-- DiagProt
```

Sources: [qc_debug_monitor.py:139-162](), [qc_debug_monitor.py:163-470]()

### CRC Calculation

The DIAG protocol uses a 16-bit CRC for packet validation. The CRC is calculated using a lookup table and is appended to each packet before transmission.

Sources: [qc_debug_monitor.py:181-214](), [qc_debug_monitor.py:256-264]()

### Packet Handling

The packet handling process involves:
1. Reading raw data from the serial port
2. Splitting the data by the end marker (0x7E)
3. Unescaping the packet data
4. Verifying the CRC
5. Processing the command based on its type

```mermaid
flowchart TD
    A["Read Data from Serial Port"] --> B["Split by End Marker (0x7E)"]
    B --> C["Queue Packets"]
    C --> D["Unescape Packet Data"]
    D --> E["Verify CRC"]
    E --> F["Process Command"]
    F --> G{Command Type?}
    G -->|VERNO_F| H["Process Version Info"]
    G -->|EXT_MSG_F| I["Process Regular Message"]
    G -->|EXT_MSG_TERSE_F| J["Process Terse Message"]
    G -->|EXT_MSG_CONFIG_F| K["Process Config Message"]
```

Sources: [qc_debug_monitor.py:400-470]()

## Message Types

### Regular Messages (EXT_MSG_F)

Regular messages contain human-readable debug information with format strings and arguments. The structure of a regular message is:

| Field | Size | Description |
|-------|------|-------------|
| Command | 1 byte | 0x79 (EXT_MSG_F) |
| Number of Arguments | 1 byte | Count of arguments in the message |
| Reserved | 1 byte | Reserved field |
| Timestamp | 8 bytes | Message timestamp |
| Line Number | 2 bytes | Source code line number |
| Subsystem ID | 2 bytes | Identifies the modem subsystem |
| Reserved | 4 bytes | Reserved field |
| Arguments | Variable | Array of 4-byte arguments |
| Message Text | Variable | Null-terminated format string |
| File Name | Variable | Null-terminated source file name |

Sources: [qc_debug_monitor.py:347-379]()

### Terse Messages (EXT_MSG_TERSE_F)

Terse messages use a 32-bit hash to identify the message text, which must be looked up in a hash database for decoding. The structure of a terse message is:

| Field | Size | Description |
|-------|------|-------------|
| Command | 1 byte | 0x92 (EXT_MSG_TERSE_F) |
| Number of Arguments | 1 byte | Count of arguments in the message |
| Reserved | 1 byte | Reserved field |
| Timestamp | 8 bytes | Message timestamp |
| Line Number | 2 bytes | Source code line number |
| Subsystem ID | 2 bytes | Identifies the modem subsystem |
| Reserved | 4 bytes | Reserved field |
| Message Hash | 4 bytes | 32-bit hash of the message text |
| Arguments | Variable | Array of 4-byte arguments |

Sources: [qc_debug_monitor.py:381-398]()

## Subsystem Configuration

The DIAG protocol allows configuring which subsystems' messages are received using the `EXT_MSG_CONFIG_F` command with the `EXT_MSG_SUBCMD_SET_RT_MASK` subcommand. This allows filtering messages by subsystem ID.

```mermaid
graph TD
    A["send_msg_config_set_rt_mask()"] --> B["Create Masks for Subsystems"]
    B --> C["Send EXT_MSG_CONFIG_F Command"]
    C --> D["Modem Applies Filter"]
    D --> E["Only Selected Subsystems' Messages Received"]
```

Sources: [qc_debug_monitor.py:330-341]()

## Threading Model

The DIAG protocol implementation uses two threads:
1. `ReceiveThread`: Continuously reads data from the serial port and queues packets
2. `DispatchThread`: Processes queued packets by parsing and handling commands

For more details on the threading model, see [Threading Model](#2.3).

Sources: [qc_debug_monitor.py:114-137](), [qc_debug_monitor.py:232-238]()

## Initialization Process

When the QC Debug Monitor starts, it performs the following initialization steps:

1. Open the serial port
2. Start the receive and dispatch threads
3. Send a version request (VERNO_F) to verify the connection
4. Configure message filtering for the desired subsystems
5. Begin processing incoming messages

```mermaid
flowchart TD
    A["Create DiagLogger Instance"] --> B["Open Serial Port"]
    B --> C["Start Receive and Dispatch Threads"]
    C --> D["Send VERNO_F Command"]
    D --> E["Receive Model and Revision"]
    E --> F["Configure Subsystem Filtering"]
    F --> G["Process Incoming Messages"]
```

Sources: [qc_debug_monitor.py:680-703]()

## Error Handling

The DIAG protocol implementation includes error handling for:
- CRC validation failures
- Unknown commands
- Format string errors in messages
- Timeouts when waiting for responses

Sources: [qc_debug_monitor.py:434-470]()

---

# Page: Message Processing

# Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qc_debug_monitor.py](qc_debug_monitor.py)

</details>



This document details how the QC Debug Monitor processes debug messages received from Qualcomm modems. It covers the handling of both regular text messages and terse (hash-based) messages, including message parsing, decoding, and output routing.

For information about the threading model used to receive and process these messages, see [Threading Model](#2.3).

## Message Types Overview

The QC Debug Monitor handles two distinct types of debug messages from Qualcomm modems:

1. **Regular Text Messages** - Human-readable debug information with complete text
2. **Terse Messages** - Compact messages identified by a 32-bit hash that require a hash database for decoding

```mermaid
flowchart TD
    subgraph "Message Types"
        RegularMsg["Regular Text Message"]
        TerseMsg["Terse Message"]
    end
    
    RegularMsg -->|"recv_msg()"| RegularParsing["Parse message text,<br/>file name, line number,<br/>and arguments"]
    TerseMsg -->|"recv_msg_terse()"| TerseParsing["Parse hash value<br/>and arguments"]
    
    RegularParsing --> FormatMsg["Format message<br/>with arguments"]
    TerseParsing --> HashLookup{"Hash DB<br/>available?"}
    
    HashLookup -->|"Yes"| LookupHash["Look up hash<br/>in database"]
    HashLookup -->|"No"| ShowTerse{"Show terse<br/>flag enabled?"}
    
    LookupHash --> HashFound{"Hash found?"}
    HashFound -->|"Yes"| DecodeMsg["Decode to<br/>human-readable text"]
    HashFound -->|"No"| ShowTerse
    
    ShowTerse -->|"Yes"| DisplayRaw["Display raw hash<br/>and arguments"]
    ShowTerse -->|"No"| SkipMsg["Skip message"]
    
    FormatMsg --> HandleMsg["handle_message()"]
    DecodeMsg --> HandleMsg
    DisplayRaw --> HandleMsg
    
    HandleMsg --> OutputRouting["Route to appropriate<br/>output destination"]
```

Sources: [qc_debug_monitor.py:347-376](), [qc_debug_monitor.py:381-398](), [qc_debug_monitor.py:567-631]()

## Regular Message Processing

Regular text messages contain complete debug information and are processed by the `recv_msg()` method in the `DiagProt` class.

### Message Structure

Regular messages (command type `EXT_MSG_F` or `0x79`) have the following structure:

| Field | Size | Description |
|-------|------|-------------|
| Command type | 1 byte | `0x79` for regular messages |
| Number of arguments | 1 byte | Count of arguments in the message |
| Reserved | 1 byte | Not used |
| Timestamp | 8 bytes | Message timestamp |
| Line number | 2 bytes | Source code line number |
| Subsystem ID (SSID) | 2 bytes | Identifies the modem subsystem |
| Reserved | 4 bytes | Not used |
| Arguments | Variable | Array of 4-byte arguments |
| Message text | Variable | Null-terminated format string |
| File name | Variable | Null-terminated source file name |

### Processing Flow

1. The message header is parsed to extract metadata (subsystem ID, line number, etc.)
2. Arguments are extracted from the binary data
3. The message format string is processed with the arguments using `msg_format()`
4. The formatted message is passed to `handle_message()` for output

```mermaid
sequenceDiagram
    participant DP as DiagProt
    participant DL as DiagLogger
    
    DP->>DP: recv_msg(data)
    Note over DP: Parse header (timestamp, line, ssid)
    Note over DP: Extract arguments array
    Note over DP: Split message text and file name
    DP->>DP: msg_format(message, args_list)
    Note over DP: Format message with arguments
    DP->>DL: handle_message(ssid, message, file_name, line)
    Note over DL: Apply subsystem filtering
    Note over DL: Route to appropriate output
```

Sources: [qc_debug_monitor.py:347-379](), [qc_debug_monitor.py:274-278]()

## Terse Message Processing

Terse messages are compact and identified by a 32-bit hash value. They require a hash database for decoding into human-readable text.

### Message Structure

Terse messages (command type `EXT_MSG_TERSE_F` or `0x92`) have the following structure:

| Field | Size | Description |
|-------|------|-------------|
| Command type | 1 byte | `0x92` for terse messages |
| Number of arguments | 1 byte | Count of arguments in the message |
| Reserved | 1 byte | Not used |
| Timestamp | 8 bytes | Message timestamp |
| Line number | 2 bytes | Source code line number |
| Subsystem ID (SSID) | 2 bytes | Identifies the modem subsystem |
| Reserved | 4 bytes | Not used |
| Message hash | 4 bytes | 32-bit hash identifying the message |
| Arguments | Variable | Array of 4-byte arguments |

### Hash Database

The hash database is a text file containing mappings between hash values and their corresponding message texts. Each line in the database has the format:

```
<hash_value>,<file_name>,<message_text>
```

For example:
```
0x12345678,lte_rrc.c,Connected to cell %d with RSRP %d dBm
```

The hash database is loaded using the `terse_load_hash_db()` method, which parses each line and builds a dictionary mapping hash values to tuples of (file_name, message_text).

### Processing Flow

1. The message header is parsed to extract metadata (subsystem ID, line number, hash value)
2. Arguments are extracted from the binary data
3. If a hash database is available, the system attempts to look up the hash value
4. If found, the message text is formatted with the arguments using `msg_format()`
5. If not found (or no database available), the system either displays the raw hash and arguments (if `terse_show` is enabled) or skips the message
6. The processed message is passed to `handle_message()` for output

```mermaid
sequenceDiagram
    participant DP as DiagProt
    participant DL as DiagLogger
    
    DP->>DP: recv_msg_terse(data)
    Note over DP: Parse header (timestamp, line, ssid, hash)
    Note over DP: Extract arguments array
    DP->>DL: handle_message_terse(ssid, line, msg, args_list)
    
    alt Hash database available
        DL->>DL: Check if hash exists in database
        
        alt Hash found
            DL->>DL: msg_format(msg_text, args)
            DL->>DL: handle_message(ssid, msg_text, msg_file, line)
        else Hash not found
            alt Show terse enabled
                DL->>DL: Format raw hash and arguments
                DL->>DL: handle_message(ssid, raw_message)
            end
        end
    else No hash database
        alt Show terse enabled
            DL->>DL: Format raw hash and arguments
            DL->>DL: handle_message(ssid, raw_message)
        end
    end
```

Sources: [qc_debug_monitor.py:381-398](), [qc_debug_monitor.py:605-631](), [qc_debug_monitor.py:646-678]()

## Message Formatting

Both regular and terse messages use the `msg_format()` method to format message strings with their arguments. This method handles C-style format specifiers, with special handling for pointer values (`%p` is converted to `%x`).

```mermaid
flowchart LR
    subgraph "Message Formatting"
        direction TB
        Input["Input:<br/>- Format string<br/>- Arguments array"]
        Process["Process:<br/>1. Replace %p with %x<br/>2. Apply arguments to format string"]
        Output["Output:<br/>Formatted message string"]
        
        Input --> Process --> Output
    end
```

Sources: [qc_debug_monitor.py:274-278]()

## Subsystem Filtering

The QC Debug Monitor can filter messages based on subsystem IDs (SSIDs). This allows users to focus on specific components of the modem firmware.

### Filtering Process

1. When initializing the logger, users can specify a list of subsystem ID ranges
2. The `handle_message()` method checks if the message's SSID falls within any of the specified ranges
3. Messages from subsystems outside the specified ranges are suppressed

```mermaid
flowchart TD
    Message["Incoming Message<br/>with SSID"] --> FilterCheck{"Subsystem<br/>filtering enabled?"}
    
    FilterCheck -->|"No"| ShowMessage["Display Message"]
    FilterCheck -->|"Yes"| CheckSSID{"SSID in<br/>filter list?"}
    
    CheckSSID -->|"Yes"| ShowMessage
    CheckSSID -->|"No"| SupressMessage["Suppress Message"]
```

Sources: [qc_debug_monitor.py:580-590]()

## Output Routing

The QC Debug Monitor supports multiple output destinations for processed messages:

1. **Console Output** - Messages are displayed in the terminal
2. **Single Log File** - All messages are written to a single file
3. **Subsystem-Specific Files** - Messages are separated into different files based on their SSID

### Output Routing Process

1. The `handle_message()` method in `DiagLogger` determines if the message should be displayed based on subsystem filtering
2. If not suppressed, the message is logged to the console and/or main log file
3. If subsystem-specific output is enabled, the message is also written to the appropriate file

```mermaid
flowchart TD
    Message["Processed Message"] --> Filter{"Apply Subsystem<br/>Filter"}
    
    Filter -->|"Show"| Console["Log to Console"]
    Filter -->|"Show"| MainLog["Log to Main File<br/>(if configured)"]
    Filter -->|"Show"| SSIDCheck{"Subsystem-specific<br/>output enabled?"}
    
    SSIDCheck -->|"Yes"| GetFD["Get or create file<br/>for this SSID"]
    GetFD --> SSIDLog["Write to subsystem-<br/>specific file"]
```

Sources: [qc_debug_monitor.py:546-565](), [qc_debug_monitor.py:592-603]()

## Class Relationships

The message processing functionality is implemented across several classes in the QC Debug Monitor:

```mermaid
classDiagram
    class DiagProt {
        +recv_msg(data)
        +recv_msg_terse(data)
        +msg_format(message, args)
        +handle_message(ssid, message, file_name, line)
        +handle_message_terse(ssid, message, args)
    }
    
    class DiagLogger {
        +terse_show: bool
        +terse_hash_db: dict
        +subsystems: list
        +output_dir: string
        +output_fd: dict
        +handle_message(ssid, message, file_name, line)
        +handle_message_terse(ssid, line, message, args)
        +terse_enable(on, hash_db_path)
        +terse_load_hash_db(file_path)
        +get_ssid_log_fd(ssid)
    }
    
    DiagProt <|-- DiagLogger
```

Sources: [qc_debug_monitor.py:163-478](), [qc_debug_monitor.py:530-678]()

## Complete Message Processing Pipeline

The following diagram illustrates the complete message processing pipeline, from receiving raw data to outputting formatted messages:

```mermaid
flowchart TD
    subgraph "Message Reception"
        RawData["Raw Serial Data"] --> PacketExtraction["Split by 0x7e delimiter"]
        PacketExtraction --> Queue["Queue packet"]
        Queue --> Dispatch["Dispatch thread processes packet"]
        Dispatch --> Unescape["Unescape packet data"]
        Unescape --> CRCCheck["Verify CRC"]
        CRCCheck --> CommandHandler["handle_command()"]
    end
    
    subgraph "Message Type Handling"
        CommandHandler --> TypeCheck{"Command type?"}
        TypeCheck -->|"0x79 (EXT_MSG_F)"| RegularMsg["recv_msg()"]
        TypeCheck -->|"0x92 (EXT_MSG_TERSE_F)"| TerseMsg["recv_msg_terse()"]
    end
    
    subgraph "Regular Message Processing"
        RegularMsg --> ParseRegular["Parse header and extract arguments"]
        ParseRegular --> FormatRegular["Format message with arguments"]
        FormatRegular --> HandleRegular["handle_message()"]
    end
    
    subgraph "Terse Message Processing"
        TerseMsg --> ParseTerse["Parse header and extract arguments"]
        ParseTerse --> HandleTerse["handle_message_terse()"]
        HandleTerse --> HashCheck{"Hash DB available?"}
        HashCheck -->|"Yes"| LookupHash["Lookup hash in DB"]
        HashCheck -->|"No"| ShowCheck{"Show terse enabled?"}
        
        LookupHash --> FoundCheck{"Hash found?"}
        FoundCheck -->|"Yes"| FormatTerse["Format message with arguments"]
        FoundCheck -->|"No"| ShowCheck
        
        ShowCheck -->|"Yes"| FormatRaw["Format raw hash and arguments"]
        ShowCheck -->|"No"| Skip["Skip message"]
        
        FormatTerse --> HandleDecoded["handle_message()"]
        FormatRaw --> HandleRaw["handle_message()"]
    end
    
    subgraph "Output Processing"
        HandleRegular --> FilterCheck{"Apply subsystem filter"}
        HandleDecoded --> FilterCheck
        HandleRaw --> FilterCheck
        
        FilterCheck -->|"Show"| LogConsole["Log to console"]
        FilterCheck -->|"Show"| LogFile["Log to main file (if configured)"]
        FilterCheck -->|"Show"| SSIDCheck{"Subsystem-specific output?"}
        
        SSIDCheck -->|"Yes"| GetFD["Get file for this SSID"]
        GetFD --> LogSSID["Log to subsystem-specific file"]
    end
```

Sources: [qc_debug_monitor.py:347-398](), [qc_debug_monitor.py:567-631](), [qc_debug_monitor.py:400-470]()

## Command-Line Options for Message Processing

The QC Debug Monitor provides several command-line options related to message processing:

| Option | Description |
|--------|-------------|
| `-s, --subsystems` | Filter messages by specific subsystem IDs |
| `-t, --show-terse` | Show undecoded terse messages (raw hash values) |
| `-a, --hash-db` | Specify a hash database file for decoding terse messages |
| `-o, --output-file` | Specify a single output file for all messages |
| `-u, --output-dir` | Specify a directory for subsystem-specific log files |

Sources: [qc_debug_monitor.py:768-792]()

## Practical Example

When a message is received from the modem:

1. The `recv_msg()` or `recv_msg_terse()` method parses the message data
2. For regular messages, the format string is applied to the arguments
3. For terse messages, the hash is looked up in the database (if available)
4. The `handle_message()` method applies subsystem filtering
5. The formatted message is written to the appropriate output destination(s)

For example, a regular message might be processed as follows:
```
Raw data → Parse header (SSID=0x251d, line=1234) → 
Extract message "Connected to cell %d" and argument 42 → 
Format to "Connected to cell 42" → 
Apply subsystem filter (LTE RRC is enabled) → 
Output "[12:34:56] 0x251d : lte_rrc.c(1234) : Connected to cell 42"
```

Sources: [qc_debug_monitor.py:347-379](), [qc_debug_monitor.py:567-603]()

---

# Page: Threading Model

# Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qc_debug_monitor.py](qc_debug_monitor.py)

</details>



This document explains the threading architecture used in the QC Debug Monitor tool for receiving and processing debug messages from Qualcomm modems. The threading model enables efficient handling of incoming data from the serial port while maintaining responsive message processing.

For information about the message processing pipeline itself, see [Message Processing](#2.2).

## Overview

The QC Debug Monitor employs a multi-threaded architecture to separate the concerns of receiving raw data from the serial port and processing the received packets. This separation allows the tool to continuously read from the serial port without blocking while packets are being processed.

```mermaid
flowchart TD
    subgraph "Threading Model"
        SerialPort["Serial Port"]
        RT["ReceiveThread"]
        Queue["Queue"]
        DT["DispatchThread"]
        Handlers["Message Handlers"]
        
        SerialPort -->|"raw data"| RT
        RT -->|"split packets"| Queue
        Queue -->|"get packet"| DT
        DT -->|"process packet"| Handlers
    end
```

Sources: [qc_debug_monitor.py:114-137](), [qc_debug_monitor.py:400-432]()

## Thread Classes

The QC Debug Monitor implements two main thread classes that inherit from a common base class:

```mermaid
classDiagram
    class Thread {
        +start()
        +join()
        +daemon
    }
    
    class DiagThread {
        +__init__(diag)
        +diag
        +daemon = True
    }
    
    class ReceiveThread {
        +run()
        +Singleton
    }
    
    class DispatchThread {
        +run()
        +Singleton
    }
    
    Thread <|-- DiagThread
    DiagThread <|-- ReceiveThread
    DiagThread <|-- DispatchThread
```

Sources: [qc_debug_monitor.py:114-137]()

### DiagThread

`DiagThread` is the base class for both thread types in the system. It inherits from Python's standard `Thread` class and sets the `daemon` attribute to `True`, ensuring that these threads will automatically terminate when the main program exits.

Key characteristics:
- Initialized with a reference to the `DiagProt` instance
- Runs as a daemon thread
- Serves as the parent class for specialized thread types

Sources: [qc_debug_monitor.py:114-122]()

### ReceiveThread

`ReceiveThread` is responsible for continuously reading data from the serial port. It implements the Singleton pattern to ensure only one instance exists.

Key responsibilities:
- Reads raw data from the serial port
- Splits the data stream by the 0x7e delimiter (packet boundary marker)
- Places complete packets into a shared queue
- Stores incomplete packets for processing with the next chunk of data

Sources: [qc_debug_monitor.py:123-129](), [qc_debug_monitor.py:400-420]()

### DispatchThread

`DispatchThread` processes packets from the queue filled by the `ReceiveThread`. It also implements the Singleton pattern.

Key responsibilities:
- Retrieves packets from the shared queue
- Unescapes the packet data
- Verifies the packet CRC
- Dispatches the packet to the appropriate handler based on the command type
- Marks the queue task as done after processing

Sources: [qc_debug_monitor.py:131-137](), [qc_debug_monitor.py:421-432]()

## Thread Communication

The threads communicate through a shared queue that acts as a buffer between the receiving and processing operations.

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant RT as "ReceiveThread"
    participant Q as "Queue"
    participant DT as "DispatchThread"
    participant Handlers as "Message Handlers"
    
    Main->>RT: start()
    Main->>DT: start()
    
    loop Continuous Reading
        RT->>RT: read(CMD_MAX_SIZE)
        RT->>RT: split by 0x7e delimiter
        RT->>Q: q.put(packet)
    end
    
    loop Continuous Processing
        DT->>Q: q.get()
        Q-->>DT: packet
        DT->>DT: unescape(packet)
        DT->>DT: verify CRC
        DT->>Handlers: handle_command(cmd, data)
        DT->>Q: q.task_done()
    end
```

Sources: [qc_debug_monitor.py:400-432]()

## Thread Initialization

The threads are initialized and started through the `start_threads()` method in the `DiagProt` class:

```mermaid
flowchart TD
    Start["start_threads()"]
    CreateDT["Create DispatchThread"]
    StartDT["Start DispatchThread"]
    CreateRT["Create ReceiveThread"]
    StartRT["Start ReceiveThread"]
    
    Start --> CreateDT
    CreateDT --> StartDT
    StartDT --> CreateRT
    CreateRT --> StartRT
```

Sources: [qc_debug_monitor.py:232-238]()

## Data Flow Details

### ReceiveThread Data Flow

The `ReceiveThread` continuously reads data from the serial port and processes it as follows:

1. Reads a chunk of data (up to `CMD_MAX_SIZE` bytes)
2. Appends the new data to any incomplete data from the previous read
3. Splits the combined data by the packet delimiter (0x7e)
4. Places complete packets into the shared queue
5. Stores the last incomplete chunk (if any) for the next iteration

```mermaid
flowchart TD
    Start["do_receive()"]
    Read["read(CMD_MAX_SIZE)"]
    Combine["data = old_data + data"]
    Split["Split data by 0x7e delimiter"]
    Store["Store last chunk as old_data"]
    Queue["Queue complete packets"]
    
    Start --> Read
    Read --> Combine
    Combine --> Split
    Split --> Store
    Split --> Queue
    Queue --> Read
```

Sources: [qc_debug_monitor.py:400-420]()

### DispatchThread Data Flow

The `DispatchThread` processes packets from the queue:

1. Gets a packet from the queue
2. Checks if the packet is valid (at least 3 bytes long)
3. Unescapes the packet data
4. Passes the packet to the `handle_packet()` method
5. Marks the queue task as done
6. Repeats the process

```mermaid
flowchart TD
    Start["do_dispatch()"]
    Get["q.get()"]
    Check["Check packet length"]
    Process["handle_packet(unescape(packet))"]
    Done["q.task_done()"]
    
    Start --> Get
    Get --> Check
    Check -->|"len >= 3"| Process
    Check -->|"len < 3"| Done
    Process --> Done
    Done --> Get
```

Sources: [qc_debug_monitor.py:421-432]()

## Packet Processing Pipeline

Once a packet is retrieved by the `DispatchThread`, it goes through the following processing pipeline:

1. The packet is unescaped to convert escaped sequences back to their original form
2. The packet header is parsed to extract the command type
3. The packet CRC is verified
4. The packet is dispatched to the appropriate handler based on the command type
5. The handler processes the packet data according to its specific format

```mermaid
flowchart TD
    Start["handle_packet(packet)"]
    Unescape["unescape(packet)"]
    Parse["Parse packet header"]
    VerifyCRC["Verify packet CRC"]
    CRCCheck{CRC valid?}
    Error["Log error and stop"]
    Dispatch["handle_command(cmd, data)"]
    
    Start --> Unescape
    Unescape --> Parse
    Parse --> VerifyCRC
    VerifyCRC --> CRCCheck
    CRCCheck -->|No| Error
    CRCCheck -->|Yes| Dispatch
```

Sources: [qc_debug_monitor.py:434-450]()

## Thread Synchronization

The QC Debug Monitor uses Python's `Queue` class for thread synchronization, which provides built-in locking mechanisms to ensure thread safety. The main synchronization points are:

1. When `ReceiveThread` puts packets into the queue
2. When `DispatchThread` gets packets from the queue
3. When `DispatchThread` marks tasks as done

This approach eliminates the need for explicit locks or semaphores in the code.

Sources: [qc_debug_monitor.py:22](), [qc_debug_monitor.py:400-432]()

## Singleton Pattern Implementation

Both thread classes implement the Singleton pattern using a metaclass to ensure only one instance of each thread type exists:

```mermaid
classDiagram
    class Singleton {
        +_instances
        +__call__(*args, **kwargs)
    }
    
    class ReceiveThread {
        +__metaclass__ = Singleton
    }
    
    class DispatchThread {
        +__metaclass__ = Singleton
    }
    
    Singleton --> ReceiveThread: metaclass
    Singleton --> DispatchThread: metaclass
```

Sources: [qc_debug_monitor.py:102-112](), [qc_debug_monitor.py:125](), [qc_debug_monitor.py:133]()

## Thread Termination

The threads are created as daemon threads, which means they will automatically terminate when the main program exits. The main program handles termination through:

1. Catching `KeyboardInterrupt` exceptions (Ctrl+C)
2. Monitoring the `running` flag in the `DiagProt` class
3. Joining the queue to ensure all pending tasks are completed before exit

Sources: [qc_debug_monitor.py:121](), [qc_debug_monitor.py:885-893]()

## Summary

The threading model in QC Debug Monitor provides an efficient way to handle continuous data reception and processing from Qualcomm modems. By separating these concerns into different threads and using a queue for communication, the tool can maintain high responsiveness while processing debug messages in real-time.

The key components of this model are:
- `ReceiveThread`: Continuously reads from the serial port
- `DispatchThread`: Processes packets from the queue
- `Queue`: Provides thread-safe communication between the threads
- Singleton pattern: Ensures only one instance of each thread type exists

This architecture allows the tool to handle high volumes of debug messages without missing data or blocking the serial port.

---

# Page: Modem Subsystems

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

# Page: Signal Strength (RSSI)

# Signal Strength (RSSI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/subsystems/ssid_0005.log](examples/subsystems/ssid_0005.log)

</details>



## Purpose and Scope

This document details the Signal Strength subsystem (SSID 0x0005) in Qualcomm cellular modems. It explains how the QC Debug Monitor tool captures, processes, and displays signal strength measurements including RSSI (Received Signal Strength Indicator), RSRP (Reference Signal Received Power), RSRQ (Reference Signal Received Quality), and SINR (Signal-to-Interference-plus-Noise Ratio) values. This subsystem is critical for monitoring cellular network quality and diagnosing connection issues.

## Overview of Signal Strength Metrics

The Signal Strength subsystem (0x0005) provides real-time measurements of various signal quality metrics in cellular networks, particularly for LTE connections. These metrics include:

| Metric | Description | Typical Range | Good Values |
|--------|-------------|---------------|-------------|
| RSSI | Received Signal Strength Indicator - measures the total received power | -51 to -113 dBm | > -85 dBm |
| RSRP | Reference Signal Received Power - power of reference signals | -44 to -140 dBm | > -100 dBm |
| RSRQ | Reference Signal Received Quality - quality of reference signals | -3 to -20 dB | > -10 dB |
| SINR | Signal-to-Interference-plus-Noise Ratio | -10 to +30 dB | > 10 dB |

Sources: [examples/subsystems/ssid_0005.log:1-10](), [README.MD:95-96]()

## Signal Strength Reporting Flow

```mermaid
flowchart TD
    subgraph "Modem Firmware"
        Measurement["Signal Measurement\nHardware"]
        CMSS["cmss_report_rssi()\nFunction"]
        EventGen["CM SS Event\nGeneration"]
        ClientNotify["Client Notification"]
    end
    
    subgraph "QC Debug Monitor"
        DIAG["DIAG Protocol\nInterface"]
        Parser["Message Parser"]
        Filter["Subsystem Filter\n(SSID 0x0005)"]
        Output["Output Handler"]
    end
    
    Measurement --> |"Raw measurements"| CMSS
    CMSS --> |"Compare with thresholds"| CMSS
    CMSS --> |"Signal change detected"| EventGen
    EventGen --> |"Generate event ID 1"| ClientNotify
    ClientNotify --> |"Notify registered clients"| DIAG
    DIAG --> |"DIAG protocol messages"| Parser
    Parser --> |"Parsed messages"| Filter
    Filter --> |"SSID 0x0005 messages"| Output
    Output --> |"Log to file/console"| User["User"]
```

Sources: [examples/subsystems/ssid_0005.log:1-20]()

## Signal Strength Measurement Process

The Qualcomm modem firmware continuously measures signal strength parameters and reports them through the DIAG interface. The process follows these steps:

1. The modem measures RSSI, RSRP, RSRQ, and SINR values
2. The `cmss_report_rssi()` function compares current values with previous ones
3. If the difference exceeds a threshold (delta), a signal strength change event is generated
4. The event is propagated to registered clients
5. QC Debug Monitor captures these events through the DIAG protocol

```mermaid
sequenceDiagram
    participant HW as RF Hardware
    participant CMSS as cmss.c Functions
    participant Event as Event System
    participant Client as Client Modules
    participant DIAG as DIAG Interface
    participant QDM as QC Debug Monitor
    
    HW->>CMSS: Raw signal measurements
    CMSS->>CMSS: cmss_report_rssi()
    Note over CMSS: Compare with previous values<br/>Check against delta thresholds
    CMSS->>Event: Signal strength changed (Event 1)
    Event->>CMSS: CMSS Signal Strength Changed
    CMSS->>Client: Notify registered clients
    Client->>DIAG: Send debug messages
    DIAG->>QDM: Transmit via DIAG protocol
    QDM->>QDM: Filter by SSID 0x0005
    QDM->>QDM: Format and display/log
```

Sources: [examples/subsystems/ssid_0005.log:1-30]()

## Key Functions and Messages

The Signal Strength subsystem primarily operates through functions in the `cmss.c` file. Key functions include:

| Function | Purpose | Example Log Line |
|----------|---------|-----------------|
| `cmss_report_rssi()` | Reports and compares RSSI values | `LTE:cmss_report_rssi(), rssi=81, current_rssi=80, rssi_delta=5` |
| `CM SS Event: 1` | Signal strength change event | `=CM= CM SS Event: 1` |
| `CMSS Signal Strength Changed` | Event notification | `=CM= CMSS Signal Strength Changed 0x0 0x10` |

Sources: [examples/subsystems/ssid_0005.log:1-20](), [examples/subsystems/ssid_0005.log:40-50]()

## Signal Strength Parameters

### RSSI Reporting

The RSSI (Received Signal Strength Indicator) is reported in the format:

```
LTE:cmss_report_rssi(), rssi=81, current_rssi=80, rssi_delta=5
```

Where:
- `rssi` is the newly measured value
- `current_rssi` is the previously stored value
- `rssi_delta` is the threshold for reporting changes

The modem firmware uses a delta-based reporting mechanism to avoid excessive messages during minor fluctuations. A change is only reported when the difference between the new and current values exceeds the delta threshold.

Sources: [examples/subsystems/ssid_0005.log:1-5](), [examples/subsystems/ssid_0005.log:40-45]()

### RSRP Reporting

Reference Signal Received Power (RSRP) is reported similarly:

```
LTE:cmss_report_rssi(), rsrp=4294967198, current_rsrp=4294967199, rsrp_delta=5
```

The large values (near 2^32) likely represent negative values using two's complement representation. These would translate to negative dBm values in the typical RSRP range.

Sources: [examples/subsystems/ssid_0005.log:2-6](), [examples/subsystems/ssid_0005.log:121-125]()

### RSRQ Reporting

Reference Signal Received Quality (RSRQ) follows the same pattern:

```
LTE:cmss_report_rssi(), rsrq=0, current_rsrq=4294967293, rsrq_delta=5
```

Sources: [examples/subsystems/ssid_0005.log:3-7](), [examples/subsystems/ssid_0005.log:122-126]()

### SINR Reporting

Signal-to-Interference-plus-Noise Ratio (SINR) is reported as:

```
LTE:cmss_report_rssi(),sinr=214, current_sinr=214
```

Unlike the other parameters, SINR reporting doesn't include a delta value in the log messages.

Sources: [examples/subsystems/ssid_0005.log:4-8](), [examples/subsystems/ssid_0005.log:123-127]()

## Event Notification System

When signal strength changes exceed the threshold, the modem generates events to notify registered clients:

```mermaid
flowchart TD
    RSSI["Signal Strength\nChange Detected"]
    Event["CM SS Event: 1"]
    CMSS["CMSS Signal Strength\nChanged 0x0 0x10"]
    HybrGW["Hybr GW CMSS Signal\nStrength Changed"]
    Change["CMSS Change\n0x0 0x0"]
    HybrChange["CMSS Hybr GW\nChange"]
    
    subgraph "Client Notifications"
        Client1["Client Type 1\nID 1"]
        Client2["Client Type 2\nID 2"]
        Client4["Client Type 4\nID 4"]
        Client11["Client Type 11\nID 11"]
        Client30["Client Type 30\nID 22"]
        Client17a["Client Type 17\nID 28"]
        Client17b["Client Type 17\nID 29"]
        Client17c["Client Type 17\nID 30"]
    end
    
    RSSI --> Event
    Event --> CMSS
    Event --> HybrGW
    CMSS --> Change
    HybrGW --> HybrChange
    
    Change --> Client1
    Change --> Client2
    Change --> Client4
    Change --> Client11
    Change --> Client30
    Change --> Client17a
    Change --> Client17b
    Change --> Client17c
```

Sources: [examples/subsystems/ssid_0005.log:40-55](), [examples/subsystems/ssid_0005.log:105-120]()

## System Mode Reporting

The Signal Strength subsystem also reports the current system mode when reporting signal strength:

```
=CM= sys mode at the time of reporting rssi 9
```

The value `9` likely corresponds to LTE mode, as these messages appear in the context of LTE signal reporting.

Additionally, the subsystem periodically reports the status of different service systems:

```
=CM= CMSS: ss:0 srv:2 mode:9
=CM= CMSS: ss:1 srv:0 mode:4
=CM= CMSS: ss:2 srv:0 mode:0
=CM= CMSS: ss:3 srv:0 mode:0
```

Where:
- `ss` is the subsystem index
- `srv` indicates service status (2 likely means active service)
- `mode` indicates the network mode (9 for LTE, 4 possibly for 3G, 0 for inactive)

Sources: [examples/subsystems/ssid_0005.log:24-28](), [examples/subsystems/ssid_0005.log:40-45]()

## Monitoring Signal Strength with QC Debug Monitor

To specifically monitor signal strength information using the QC Debug Monitor tool, you can filter for the SSID 0x0005:

```
$ sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x0005
```

This command will display only the signal strength related messages, making it easier to track signal quality in real-time.

For continuous monitoring and logging of signal strength data:

```
$ sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x0005 -o signal_strength.log
```

Sources: [README.MD:95-96](), [README.MD:140-144]()

## Practical Applications

The Signal Strength subsystem data is valuable for several use cases:

1. **Network Quality Assessment**: Monitoring RSSI, RSRP, RSRQ, and SINR values to evaluate cellular network quality
2. **Troubleshooting Connection Issues**: Identifying poor signal conditions that may cause connectivity problems
3. **IMSI Catcher Detection**: Unusual signal strength patterns may indicate the presence of an IMSI catcher
4. **Cellular Network Optimization**: Using signal data to optimize antenna placement and network configuration
5. **Modem Firmware Analysis**: Understanding how the modem processes and reports signal information

Sources: [README.MD:8-9](), [README.MD:95-96]()

## Integration with Other Subsystems

The Signal Strength subsystem interacts with several other modem subsystems:

```mermaid
flowchart TD
    RSSI["Signal Strength\n(SSID 0x0005)"]
    RF["RF Transceiver Control\n(SSID 0x000e)"]
    RRC["LTE RRC Layer\n(SSID 0x251d)"]
    MEAS["LTE Cell Measurement\n(SSID 0x2525)"]
    PDCP["LTE PDCP\n(SSID 0x2523/0x2524)"]
    
    RSSI <--> |"Signal quality\nfeedback"| RF
    RSSI --> |"Signal quality\nreports"| RRC
    MEAS --> |"Cell measurement\ndata"| RSSI
    RRC --> |"RRC state\nchanges"| RSSI
    RSSI --> |"Signal quality\nfor bearer selection"| PDCP
```

Sources: [README.MD:95-123]()

## Conclusion

The Signal Strength (RSSI) subsystem provides critical information about cellular network quality through various metrics. By monitoring these values with the QC Debug Monitor tool, users can gain insights into network performance, troubleshoot connectivity issues, and analyze modem behavior. The delta-based reporting mechanism ensures that only significant changes are reported, reducing noise in the debug output.

For related information about RF transceiver control, see [RF Transceiver Control](#3.2), and for LTE cell measurements, see [LTE Protocol Stack](#3.9).

---

# Page: RF Transceiver Control

# RF Transceiver Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/subsystems/ssid_000e.log](examples/subsystems/ssid_000e.log)

</details>



This document describes the RF Transceiver Control subsystem (SSID 0x000e) in Qualcomm cellular modems. This subsystem is responsible for managing the radio frequency (RF) transceiver hardware, controlling power states, frequency bands, and temperature compensation for the modem's radio components.

For information about signal strength measurements, see [Signal Strength (RSSI)](#3.1). For details about LTE protocol stack components, see [LTE Protocol Stack](#3.9).

## Overview

The RF Transceiver Control subsystem manages the physical radio hardware that enables cellular communication. It handles power state transitions, band selection, channel configuration, and hardware-specific settings for components like the WTR1605 transceiver.

```mermaid
graph TD
    subgraph "RF Transceiver Control Subsystem"
        RFCM["rfcommon_core_device_manager"]
        RFCM -->|"Power voting"| VREG["rfc_vreg_mgr_wtr1605_sv"]
        VREG -->|"Power state control"| NPA["NPA Resource Manager"]
        
        RFGNSS["rfgnss_core"] -->|"Band/channel monitoring"| IMD["IMD Management"]
        
        RFLTE_CORE["rflte_core_temp_comp"] -->|"Temperature compensation"| TXLM["Transmit Power Limiting"]
        
        RFLTE_MSM["rflte_msm"] -->|"TX buffer management"| TXBUF["TX Buffer Control"]
    end
    
    NPA -->|"Power state commands"| HW["RF Hardware (WTR1605)"]
    TXLM -->|"Power limits"| HW
    TXBUF -->|"TX configuration"| HW
```

Sources: [examples/subsystems/ssid_000e.log:1-740]()

## Key Components

The RF Transceiver Control subsystem consists of several key components that work together to manage the RF hardware:

| Component | Description | Primary Functions |
|-----------|-------------|-------------------|
| `rfc_vreg_mgr_wtr1605_sv` | WTR1605 voltage regulator manager | Controls power states of RF paths |
| `rfcommon_core_device_manager` | Core device power management | Handles power voting for RF devices |
| `rfgnss_core` | GNSS RF interface | Monitors band/channel changes |
| `rflte_core_temp_comp` | Temperature compensation | Adjusts parameters based on temperature |
| `rflte_msm` | LTE MSM interface | Manages TX buffer configuration |
| `rfm_resources` | RF resource management | Manages resource requests |

Sources: [examples/subsystems/ssid_000e.log:1-740]()

## RF Power Management

The RF Transceiver Control subsystem implements a sophisticated power management system to control the power states of RF components, optimizing power consumption while maintaining connectivity.

### Power State Transitions

```mermaid
stateDiagram-v2
    direction LR
    
    SLEEP: "RF_SLEEP"
    AWAKE: "RF_AWAKE"
    
    SLEEP --> AWAKE: "Power Vote (dev_stat=1)"
    AWAKE --> SLEEP: "Power Vote (dev_stat=0)"
    
    note right of SLEEP "PMIC_NPA_MODE_ID_RF_SLEEP"
    note right of AWAKE "Active RF transmission/reception"
```

Sources: [examples/subsystems/ssid_000e.log:23-28](), [examples/subsystems/ssid_000e.log:52-54]()

### Power Voting Mechanism

The RF subsystem uses a voting mechanism to determine the power state of RF components. The `rfcommon_core_device_manager` component manages these votes:

1. Components request power state changes through the `rfcmn_core_dev_power_vote()` function
2. Votes are validated through `vote_validate()`
3. The voltage regulator manager (`rfc_vreg_mgr_wtr1605_sv`) applies the power state changes

Sources: [examples/subsystems/ssid_000e.log:3-4](), [examples/subsystems/ssid_000e.log:11-12]()

## RF Path Management

The RF Transceiver Control subsystem manages multiple RF paths for different transmission and reception scenarios.

```mermaid
graph TD
    subgraph "RF Path Management"
        PATH0["Path 0 (Primary)"]
        PATH1["Path 1 (Secondary)"]
        
        VREG["rfc_vreg_mgr_wtr1605_sv"]
        
        VREG -->|"Controls state"| PATH0
        VREG -->|"Controls state"| PATH1
        
        PATH0 -->|"rf_state=0/1/2"| STATE0["Sleep/Awake/Active"]
        PATH1 -->|"rf_state=0/1/2"| STATE1["Sleep/Awake/Active"]
    end
```

Sources: [examples/subsystems/ssid_000e.log:1-2](), [examples/subsystems/ssid_000e.log:8-9]()

### Path State Management

Each RF path can be in one of several states:
- `rf_state=0`: Sleep state
- `rf_state=1`: Awake state
- `rf_state=2`: Active transmission state

The WTR1605 voltage regulator manager (`rfc_vreg_mgr_wtr1605_sv`) controls these state transitions for each path independently.

Sources: [examples/subsystems/ssid_000e.log:716-718]()

## Band and Channel Configuration

The RF Transceiver Control subsystem manages the configuration of frequency bands and channels for cellular communication.

```mermaid
graph TD
    subgraph "Band/Channel Configuration"
        RFGNSS["rfgnss_core"]
        RFGNSS_MC["rfgnss_mc"]
        
        RFGNSS_MC -->|"GNSS IMD LTE Band chan"| RFGNSS
        RFGNSS -->|"Band/chan change event"| EVENT["WWAN band/chan change"]
        
        EVENT -->|"Updates"| CONFIG["RF Configuration"]
        CONFIG -->|"mode=8, band=6, chan=3400"| WTR["WTR1605_SV"]
    end
```

Sources: [examples/subsystems/ssid_000e.log:5-7](), [examples/subsystems/ssid_000e.log:33-35]()

### LTE Band Configuration

The subsystem logs show the RF transceiver being configured for LTE FDD Band 6 with channel 3400. This information is propagated through the system to configure the appropriate hardware settings:

```
RFGNSS IMD WWAN band/chan change event: LTE FDD, band=6, chan=3400!
```

Sources: [examples/subsystems/ssid_000e.log:6]()

## Temperature Compensation

The RF Transceiver Control subsystem includes temperature compensation mechanisms to adjust RF parameters based on the current temperature of the hardware.

```mermaid
graph TD
    subgraph "Temperature Compensation"
        TEMP["Temperature Sensor"]
        COMP["rflte_core_temp_comp"]
        LIM["LIM_vs_TEMP"]
        TXPWR["TX Power Control"]
        
        TEMP -->|"Temperature readings"| COMP
        COMP -->|"Calculates"| LIM
        LIM -->|"Adjusts limits"| TXPWR
    end
```

Sources: [examples/subsystems/ssid_000e.log:720-739]()

### Temperature-Based Power Limiting

The `rflte_core_temp_comp` component calculates temperature-based limits for transmit power. The log shows periodic updates of the `LIM_vs_TEMP` value, which is used to adjust power limits based on the current temperature:

```
LIM_vs_TEMP value: 0
```

These adjustments help prevent overheating and ensure optimal RF performance across different temperature conditions.

Sources: [examples/subsystems/ssid_000e.log:720-739]()

## TX Buffer Management

The RF Transceiver Control subsystem manages transmit (TX) buffers for efficient data transmission.

```
TxLM dynamic update for buffer index=2 completed
```

The `rflte_msm` component handles dynamic updates to the TX buffers, ensuring proper configuration for data transmission.

Sources: [examples/subsystems/ssid_000e.log:719]()

## Interaction with NPA Resource Manager

The RF Transceiver Control subsystem interacts with the Node Power Architecture (NPA) resource manager to control power states of hardware components.

```mermaid
sequenceDiagram
    participant RFC as "rfc_vreg_mgr_wtr1605_sv"
    participant NPA as "NPA Resource Manager"
    participant HW as "RF Hardware"
    
    RFC->>RFC: "Enter WTR1605_SV"
    RFC->>RFC: "Determine power state"
    RFC->>NPA: "Issue command with mode:PMIC_NPA_MODE_ID_RF_SLEEP"
    NPA->>HW: "Apply power state"
    RFC->>RFC: "Exit WTR1605_SV"
    RFC->>RFC: "get_awake_resource_request()"
```

Sources: [examples/subsystems/ssid_000e.log:24-28](), [examples/subsystems/ssid_000e.log:52-56]()

### NPA Resource Handling

The subsystem uses NPA resource IDs and handles to manage power resources:

```
Exiting rfc_vreg_mgr_wtr1605_sv::get_awake_resource_request() npa_id=1, npa_handle=2257289192
Exiting rfm_get_awake_resource_request() npa_id=1, npa_handle=2257289192
```

These resource requests ensure proper power management for the RF hardware components.

Sources: [examples/subsystems/ssid_000e.log:27-28]()

## Monitoring and Debugging

The RF Transceiver Control subsystem provides detailed logging information that can be captured using the QC Debug Monitor tool. This information is valuable for:

1. Troubleshooting RF connectivity issues
2. Monitoring power state transitions
3. Verifying band and channel configurations
4. Analyzing temperature compensation behavior

To monitor the RF Transceiver Control subsystem specifically, use the following command:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x000e
```

Sources: [README.MD:143-144]()

---

# Page: SIM Interface (MMSGDI)

# SIM Interface (MMSGDI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/subsystems/ssid_0015.log](examples/subsystems/ssid_0015.log)

</details>



The SIM Interface subsystem, identified by subsystem ID `0x0015`, implements the Multi Mode Generic SIM Driver Interface (MMSGDI) in Qualcomm modems. This subsystem is responsible for handling communications between the modem and the SIM card, managing SIM card operations, and processing SIM-related data.

## Overview

The MMSGDI subsystem handles various SIM card operations including:

- SIM card initialization and detection
- Reading and writing to SIM card files
- Processing SIM commands and responses
- Managing SIM security operations
- Handling IMSI and other subscriber identity information
- Supporting SIM Application Toolkit (STK) operations

This subsystem is critical for cellular connectivity as it manages the interface with the SIM card that contains subscriber identity, authentication keys, and network access parameters.

Sources: [README.MD:99-99]()

## Architecture

The MMSGDI subsystem consists of several components that work together to provide SIM card functionality:

```mermaid
flowchart TD
    subgraph "MMSGDI Subsystem (0x0015)"
        MMGSDI["mmgsdi.c
        Main MMGSDI Interface"]
        CACHE["mmgsdicache.c
        SIM Data Caching"]
        UTIL["mmgsdiutil.c
        Utility Functions"]
        CARD_INIT["mmgsdi_card_init.c
        Card Initialization"]
        EONS["mmgsdi_eons.c
        Enhanced Operator Name Service"]
        GEN_RSP["mmgsdi_gen_rsp.c
        Response Processing"]
        CNF["mmgsdi_cnf.c
        Confirmation Handling"]
        NV["mmgsdi_nv.c
        Non-Volatile Storage"]
        
        GSTK["gstk.c
        SIM Application Toolkit"]
        GSTK_LIB["gstklib.c
        STK Library Functions"]
        GSTK_UTIL["gstkutil.c
        STK Utilities"]
        GSTK_IDLE["gstk_s_idle.c
        STK Idle State Handler"]
        
        MMGSDI --> CACHE
        MMGSDI --> UTIL
        MMGSDI --> CARD_INIT
        MMGSDI --> EONS
        MMGSDI --> GEN_RSP
        MMGSDI --> CNF
        MMGSDI --> NV
        
        GSTK_LIB --> GSTK
        GSTK --> GSTK_UTIL
        GSTK --> GSTK_IDLE
    end
```

Sources: [examples/subsystems/ssid_0015.log:1-49]()

## Key Components

### MMGSDI Core

The MMGSDI core components handle the primary SIM card operations:

1. **mmgsdi.c**: Main interface for processing commands and confirmations
   - `MMGSDI_PROCESS_COMMAND`: Processes incoming SIM commands
   - `MMGSDI_PROCESS_CNF`: Processes confirmation responses

2. **mmgsdicache.c**: Manages caching of SIM card data
   - `mmgsdi_cache_read_item`: Reads cached SIM file data
   - `mmgsdi_cache_read_item_len`: Gets length of cached SIM file data

3. **mmgsdi_card_init.c**: Handles SIM card initialization
   - Extracts MCC (Mobile Country Code) from IMSI

4. **mmgsdi_eons.c**: Enhanced Operator Name Service
   - Processes SPN (Service Provider Name) data
   - Handles PLMN (Public Land Mobile Network) identification

5. **mmgsdi_gen_rsp.c**: Processes general responses from SIM
   - `MMGSDI PROCESS GEN RSP`: Processes general responses

6. **mmgsdi_cnf.c**: Handles confirmation messages
   - `MMGSDI_CNF_BUILD_GET_EONS_DATA`: Builds EONS data responses

7. **mmgsdi_nv.c**: Manages non-volatile storage related to SIM
   - Checks status of external features

8. **mmgsdiutil.c**: Utility functions for MMGSDI operations
   - Handles data buffer operations for SIM data

Sources: [examples/subsystems/ssid_0015.log:1-20]()

### SIM Application Toolkit (STK)

The GSTK components implement the SIM Application Toolkit functionality:

1. **gstklib.c**: Library functions for STK
   - `gstk_io_ctrl()`: Handles I/O control commands

2. **gstk.c**: Main STK processing
   - Queues and processes STK commands
   - Manages STK instances

3. **gstkutil.c**: Utility functions for STK
   - Dumps and processes array data
   - Handles system RAT (Radio Access Technology) information

4. **gstk_s_idle.c**: Handles STK idle state
   - Processes location status information
   - Handles MM_IDLE events with PLMN, LAC, and Cell ID information

Sources: [examples/subsystems/ssid_0015.log:21-49]()

## Data Flow

The following diagram illustrates the typical data flow within the MMSGDI subsystem:

```mermaid
sequenceDiagram
    participant Modem as "Modem Processor"
    participant MMGSDI as "MMGSDI Core"
    participant Cache as "MMGSDI Cache"
    participant SIM as "SIM Card"
    participant GSTK as "GSTK (SIM Toolkit)"
    
    Modem->>MMGSDI: MMGSDI_PROCESS_COMMAND
    MMGSDI->>Cache: mmgsdi_cache_read_item
    Cache-->>MMGSDI: Cached data (if available)
    
    alt Cache miss
        MMGSDI->>SIM: Read SIM file
        SIM-->>MMGSDI: SIM file data
        MMGSDI->>Cache: Update cache
    end
    
    MMGSDI->>MMGSDI: Process data
    MMGSDI->>Modem: MMGSDI_PROCESS_CNF
    
    Modem->>GSTK: gstk_io_ctrl()
    GSTK->>GSTK: Queue command
    GSTK->>GSTK: Process command
    GSTK->>Modem: Response/Event
```

Sources: [examples/subsystems/ssid_0015.log:1-49]()

## SIM File Operations

The MMGSDI subsystem accesses various files on the SIM card, identified by file IDs. Some of the key files observed in the logs include:

| File ID | Description | Access Function |
|---------|-------------|-----------------|
| 0x4012  | Unknown SIM file | `mmgsdi_cache_read_item` |
| 0x4001  | IMSI (International Mobile Subscriber Identity) | `mmgsdi_cache_read_item` |
| 0x400C  | Service Provider Name (SPN) | `mmgsdi_cache_read_item` |

The subsystem reads these files to extract important information such as:
- IMSI for subscriber identification
- MCC (Mobile Country Code) from IMSI
- SPN display information

Sources: [examples/subsystems/ssid_0015.log:5-13]()

## PLMN and Location Information

The MMGSDI subsystem, particularly through the GSTK component, processes and maintains location information:

1. **PLMN Information**: Public Land Mobile Network identification
   - Format: MCC (Mobile Country Code) and MNC (Mobile Network Code)
   - Example from logs: PLMN ID `0x9 0xf1 0x7` (corresponds to MCC 901)

2. **Location Area Code (LAC)**:
   - Example from logs: LAC ID `0x0 0x7`

3. **Cell ID**:
   - Example from logs: Cell ID `0x0 0x19 0xb0 0x1f`

This information is used for network registration and location-based services.

Sources: [examples/subsystems/ssid_0015.log:39-48]()

## Enhanced Operator Name Service (EONS)

The EONS functionality within MMGSDI provides operator name information:

1. Retrieves SPN (Service Provider Name) information
   - Processes SPN display byte and encoding
   - Example: `spn display byte: 0x0`, `spn length: 0x0 encoding: 0x0`

2. Gets Operator Name String (ONS) for specific PLMN IDs
   - Example: `Get ONS for plmn id: 0x9, 0xf1, 0x7`

3. Processes long and short name data buffers
   - Long name data buffer example: `D3 B7 99 7E 0F CB CB 20 69 98...`
   - Short name data buffer example: `73 F9 9C 49 2D 02`

Sources: [examples/subsystems/ssid_0015.log:12-20]()

## SIM Application Toolkit (STK) Processing

The GSTK component handles SIM Application Toolkit operations:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> ProcessCommand: gstk_io_ctrl()
    ProcessCommand --> QueueCommand: "gstk.c: Queuing cmd"
    QueueCommand --> CompareCommands: "gstk_compare_specific_cmds()"
    CompareCommands --> ProcessWithoutSkipping: "Process command without skipping"
    ProcessWithoutSkipping --> SwitchInstance: "switches to instance"
    SwitchInstance --> HandleLocationStatus: "Location Status"
    HandleLocationStatus --> ProcessMMIdleEvent: "MM_IDLE Evt"
    ProcessMMIdleEvent --> [*]
```

Key STK operations include:
1. Command processing through `gstk_io_ctrl()`
2. Command queuing and comparison
3. Instance switching
4. Location status handling
5. MM_IDLE event processing with PLMN, LAC, and Cell ID information

Sources: [examples/subsystems/ssid_0015.log:21-49]()

## Debugging Information

The MMSGDI subsystem provides extensive debugging information through the Qualcomm Debug Monitor. The log messages include:

1. Function entry/exit points
2. Command and response processing
3. SIM file access operations
4. Data buffer contents
5. Location and network information

This information is valuable for troubleshooting SIM card issues, network registration problems, and understanding the modem's interaction with the SIM card.

Sources: [README.MD:99-99](), [examples/subsystems/ssid_0015.log:1-49]()

## Integration with Other Subsystems

The MMSGDI subsystem interacts with several other modem subsystems:

1. **LTE RRC Layer (0x251d)**: For network registration and cell selection
2. **AT Commands (0x1394)**: For SIM-related AT commands
3. **QMI Interface (0x0041)**: For exposing SIM functionality to higher layers
4. **Power Management (0x0040)**: For SIM power control

For more information about these subsystems, see their respective documentation pages:
- LTE RRC Layer [Modem Subsystems](#3.9)
- AT Commands [AT Commands](#3.7)
- QMI Interface [QMI Interface](#3.6)
- Power Management [Power Management](#3.5)

Sources: [README.MD:95-123]()

---

# Page: TCXO Control

# TCXO Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/subsystems/ssid_0020.log](examples/subsystems/ssid_0020.log)

</details>



This document describes the Temperature Compensated Crystal Oscillator (TCXO) control subsystem in Qualcomm modems, identified by subsystem ID 0x0020. The TCXO is a critical component that provides stable frequency reference for the modem's operation across varying temperature conditions.

## Overview

The TCXO control subsystem manages the calibration and operation of the Temperature Compensated Crystal Oscillator in Qualcomm cellular modems. This subsystem is responsible for ensuring frequency stability across temperature variations, which is essential for maintaining reliable cellular connectivity.

The subsystem primarily handles:
- Field calibration of the oscillator
- Temperature compensation
- Frequency drift monitoring and correction
- Calibration coefficient management

Sources: [README.MD:101-101]()

## TCXO Architecture

The TCXO subsystem uses a calibration mechanism that involves two primary coefficients:
- C0: A base frequency calibration value
- C1: A temperature compensation coefficient

```mermaid
flowchart TD
    subgraph "TCXO Control Subsystem"
        TCXO["TCXO Hardware"]
        TEMP["Temperature Sensor"]
        CALC["Calibration Calculator"]
        COEF["Coefficient Storage"]
        
        TEMP -->|"Temperature Data"| CALC
        CALC -->|"Calculate Compensation"| COEF
        COEF -->|"C0/C1 Values"| TCXO
    end
    
    subgraph "Modem Systems"
        RF["RF Transceiver"]
        TIMING["Timing Subsystem"]
    end
    
    TCXO -->|"Stable Clock Reference"| RF
    TCXO -->|"Stable Clock Reference"| TIMING
```

Sources: [examples/subsystems/ssid_0020.log:7-8]()

## Field Calibration Process

The TCXO subsystem implements a field calibration process that dynamically adjusts the oscillator parameters based on real-world conditions. This process is managed by the `tcxomgr_fastfield` component.

```mermaid
sequenceDiagram
    participant Modem as "Modem System"
    participant TCXO as "TCXO Manager"
    participant Calc as "Calibration Calculator"
    participant Storage as "Coefficient Storage"
    
    Modem->>TCXO: Initiate field calibration
    TCXO->>Calc: Collect temperature samples
    loop For each sample point
        Calc->>Calc: Calculate standard deviation
        Calc->>Calc: Compare with threshold
    end
    Calc->>Storage: Update C0 coefficient
    Calc->>Storage: Update C1 coefficient
    TCXO->>Modem: Calibration complete
```

Sources: [examples/subsystems/ssid_0020.log:1-8]()

## Calibration Parameters

The field calibration process uses several key parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| Stdev Calc | Standard deviation calculation | 12758-23621 |
| Threshold | Minimum acceptable deviation | 7858-15716 |
| Temp Range | Temperature range for calibration | 22016 |
| Points | Number of calibration data points | 39-44 |
| C0 | Base frequency coefficient | Old: 99, New: 94 |
| C1 | Temperature compensation coefficient | Old: 4289357284, New: 4289358932 |

Sources: [examples/subsystems/ssid_0020.log:1-8]()

## Standard Deviation Calculation

The TCXO field calibration process uses standard deviation calculations to determine when calibration is complete. The system compares the calculated standard deviation against a threshold value:

```mermaid
flowchart TD
    Start["Start Field Calibration"] --> Collect["Collect Temperature Samples"]
    Collect --> Calculate["Calculate Standard Deviation"]
    Calculate --> Compare{"Stdev < Threshold?"}
    Compare -->|"No"| Collect
    Compare -->|"Yes"| Complete["Complete Calibration"]
    Complete --> UpdateC1["Update C1 Coefficient"]
    UpdateC1 --> UpdateC0["Update C0 Coefficient"]
    UpdateC0 --> End["End Calibration"]
```

Sources: [examples/subsystems/ssid_0020.log:1-8]()

## Implementation Details

The TCXO control subsystem is implemented in the `tcxomgr_fastfield.c` file. Key functions include:

1. Standard deviation calculation and threshold comparison (line 1323)
2. C1 coefficient calibration completion handling (line 1725)
3. C0 coefficient calibration completion handling (line 1480)

The log messages show the progression of the calibration process:
- Standard deviation calculations with decreasing point counts (44 down to 39)
- Threshold comparisons at each step
- Final updates to C0 and C1 coefficients

Sources: [examples/subsystems/ssid_0020.log:1-8]()

## Relationship to Other Subsystems

The TCXO control subsystem interacts with several other modem subsystems:

```mermaid
flowchart LR
    TCXO["TCXO Control\n(0x0020)"]
    
    RF["RF Transceiver Control\n(0x000e)"]
    PWR["Power Management\n(0x0040)"]
    RSSI["RSSI Measurements\n(0x0005)"]
    LTE["LTE Protocol Stack"]
    
    TCXO -->|"Provides stable\nclock reference"| RF
    TCXO -->|"Provides stable\nclock reference"| LTE
    PWR -->|"Temperature\ndata"| TCXO
    TCXO -->|"Affects signal\nquality"| RSSI
```

Sources: [README.MD:95-123]()

## Monitoring TCXO Messages

To monitor TCXO-related debug messages, you can use the qc_debug_monitor tool with the specific subsystem ID:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x0020
```

This will display all messages from the TCXO control subsystem, allowing you to observe calibration processes in real-time.

Sources: [README.MD:142-144]()

## Conclusion

The TCXO control subsystem (0x0020) plays a critical role in maintaining frequency stability in Qualcomm modems. Through continuous field calibration and temperature compensation, it ensures reliable operation across varying environmental conditions. The calibration process involves sophisticated standard deviation calculations and coefficient adjustments to optimize performance.

For information about related RF systems, see [RF Transceiver Control](#3.2).

---

# Page: Power Management

# Power Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/subsystems/ssid_0040.log](examples/subsystems/ssid_0040.log)

</details>



This page documents the Power Management subsystem (SSID 0x0040) in Qualcomm cellular modems. The subsystem is responsible for controlling power states of various modem components, particularly the A2 processor, to optimize power consumption during cellular operations.

For information about other hardware-related subsystems, see [RF Transceiver Control](#3.2) and [TCXO Control](#3.4).

## Overview

The Power Management subsystem monitors and controls the power states of various modem components. It handles power requests from different clients, processes these requests, and manages the transitions between power states (ON/OFF). The subsystem is critical for optimizing battery life in mobile devices while maintaining cellular connectivity.

Based on the debug logs, the primary focus of this subsystem appears to be managing the A2 processor, which is a key component in Qualcomm modems responsible for signal processing tasks.

Sources: [README.MD:103-103](), [examples/subsystems/ssid_0040.log:1-170]()

## Architecture

The Power Management subsystem follows a client-request model where various components (clients) can request power state changes. The subsystem processes these requests and determines the appropriate power state based on the collective needs of all clients.

```mermaid
flowchart TD
    subgraph "Power Management Subsystem (0x0040)"
        PowerReq["Power Request Handler"]
        PowerProc["Request Processor"]
        PowerState["Power State Controller"]
    end

    Client1["Client 1 (INT)"] --> PowerReq
    Client2["Client 2 (LTE UL)"] --> PowerReq
    Client3["Client 3 (LTE DL)"] --> PowerReq
    Client4["Client 11 (APPS)"] --> PowerReq
    Client5["Client 12/13 (A2PER)"] --> PowerReq
    Client6["Client 14 (DL_INACT)"] --> PowerReq

    PowerReq --> PowerProc
    PowerProc --> PowerState
    PowerState --> A2["A2 Processor"]
```

Sources: [examples/subsystems/ssid_0040.log:1-170]()

## Key Components

### A2 Power Management

The A2 processor appears to be the main component managed by this subsystem. The logs show frequent power state transitions (ON/OFF) for the A2 processor based on client requests.

```mermaid
stateDiagram-v2
    [*] --> OFF
    OFF --> ON: "a2_power.c:process_req(client, req=1)"
    ON --> OFF: "a2_power.c:process_req(client, req=0)"
    
    state ON {
        [*] --> Active
        Active --> Inactive: "No active tasks"
        Inactive --> Active: "New task received"
    }
```

Sources: [examples/subsystems/ssid_0040.log:1-170]()

### Client Request System

The power management subsystem handles requests from multiple clients, each identified by a numeric ID. These clients represent different components or subsystems of the modem that may need the A2 processor to be powered on or off.

| Client ID | Description |
|-----------|-------------|
| 0, 1      | INT (Interrupt) |
| 2, 4, 7, 9 | L/W/TD/DO UL (Uplink) |
| 3, 5, 8, 10 | L/W/TD/DO DL (Downlink) |
| 11 | APPS |
| 12, 13 | A2PER (A2 Peripheral) |
| 14 | DL_INACT (Downlink Inactivity) |

Sources: [examples/subsystems/ssid_0040.log:1-170]()

## Power Request Processing

The power management subsystem follows a specific workflow for processing power requests:

1. A client sends a power request (req=1 for ON, req=0 for OFF)
2. The request is processed by the power management subsystem
3. The power state is changed if necessary
4. Statistics are updated (number of wakeups/shutdowns)

```mermaid
sequenceDiagram
    participant Client as Client
    participant PowerMgr as "Power Management (0x0040)"
    participant A2 as "A2 Processor"
    
    Client->>PowerMgr: "a2_power.c:902 - A2 power req(client, req=1)"
    PowerMgr->>PowerMgr: "a2_power.c:3433 - Process A2 power req"
    PowerMgr->>A2: Power ON
    PowerMgr->>PowerMgr: "a2_power.c:1927 - A2 turned ON, update stats"
    
    Note over Client,A2: A2 processor is used
    
    Client->>PowerMgr: "a2_power.c:902 - A2 power req(client, req=0)"
    PowerMgr->>PowerMgr: "a2_power.c:3433 - Process A2 power req"
    PowerMgr->>A2: Power OFF
    PowerMgr->>PowerMgr: "a2_power.c:2128 - A2 turned OFF, update stats"
```

Sources: [examples/subsystems/ssid_0040.log:1-170]()

## A2 Processor Components

The A2 processor appears to have several components that are managed separately:

### A2 DL PHY (Downlink Physical Layer)

The A2 DL PHY component can be configured for different interrupt modes:
- IMMEDIATE INT: Immediate interrupt mode
- PERIODIC INT: Periodic interrupt mode

### A2 DL PER (Downlink Peripheral)

This component handles tag tasks and message processing. It reports statistics such as:
- Number of probable messages sent
- Number of actual messages sent

### A2 Task

This component receives and processes messages, reporting statistics similar to A2 DL PER.

Sources: [examples/subsystems/ssid_0040.log:156-169]()

## Power State Transitions

The logs show a pattern of power state transitions for the A2 processor. Each transition includes:

1. A power request from a client
2. Processing of the request
3. Actual power state change
4. Statistics update

For example:

```
[19:58:45] 0x0040 : a2_power.c(902) : A2 power req from client=3, req=1, timetick=0x531a294c
[19:58:45] 0x0040 : a2_power.c(3433) : Process A2 power req from client=3, req=1, timetick=0x531a2a05
[19:58:45] 0x0040 : a2_power.c(1927) : A2 turned ON by client=3, req_bmask=0x8, num_wakeups=374, timetick=0x531a9194
```

This pattern repeats throughout the logs, showing the A2 processor being turned on and off as needed.

Sources: [examples/subsystems/ssid_0040.log:1-170]()

## Power Management Statistics

The power management subsystem maintains statistics on power state transitions:

- `num_wakeups`: Number of times the A2 processor has been powered on
- `num_shutdowns`: Number of times the A2 processor has been powered off

These statistics can be useful for monitoring the power efficiency of the modem and identifying potential issues with power management.

Sources: [examples/subsystems/ssid_0040.log:1-170]()

## Monitoring Power Management

To monitor the power management subsystem using the QC Debug Monitor tool, use the following command:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x0040
```

This will capture and display all messages from the power management subsystem (SSID 0x0040).

Sources: [README.MD:103-103](), [README.MD:140-144]()

## Integration with Other Subsystems

The power management subsystem interacts with various other subsystems in the modem, particularly those that require the A2 processor for their operation. These include:

- RF Transceiver Control (0x000e)
- LTE Uplink and Downlink processing
- Application processors (APPS)

Understanding these interactions is crucial for diagnosing power-related issues in the modem.

Sources: [README.MD:95-123]()

---

# Page: QMI Interface

# QMI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/subsystems/ssid_0041.log](examples/subsystems/ssid_0041.log)

</details>



This document describes the Qualcomm MSM Interface (QMI) subsystem with SSID 0x0041 in the Qualcomm modem firmware. The QMI interface provides a communication channel between the application processor and the modem processor, enabling various services such as network registration, data connection management, and device configuration.

Sources: [README.MD:105-105]()

## Overview

The QMI subsystem (SSID 0x0041) is responsible for handling communications between the application processor and the modem using the Qualcomm MSM Interface protocol. This protocol enables applications to access various modem services through a standardized interface. The QMI debug messages captured by the qc_debug_monitor tool provide insights into the internal operations of this interface.

```mermaid
graph TD
    subgraph "QMI Interface Architecture"
        AP["Application Processor"]
        MP["Modem Processor"]
        QMI["QMI Interface (SSID 0x0041)"]
        
        AP <--> QMI
        QMI <--> MP
        
        subgraph "QMI Services"
            NAS["Network Access Service"]
            WDS["Wireless Data Service"]
            DMS["Device Management Service"]
            QOS["Quality of Service"]
            WMS["Wireless Messaging Service"]
            PDS["Position Determination Service"]
            AUTH["Authentication Service"]
            AT["AT Command Processor"]
            VOICE["Voice Service"]
            UIM["UIM Service"]
            PBM["Phonebook Management"]
            LOC["Location Service"]
            SAR["Specific Absorption Rate"]
            IMSA["IMS Application"]
        end
    end
```

Sources: [README.MD:105-105](), [examples/subsystems/ssid_0041.log:1-28]()

## Message Types and Processing

The QMI subsystem processes various types of messages, including indications from different services and network-related events. The debug messages show how these messages are received, processed, and dispatched to appropriate handlers.

```mermaid
sequenceDiagram
    participant NAS as "NAS Service"
    participant QMI as "QMI Interface"
    participant CM as "Connection Manager"
    participant MSGR as "QMI Messenger"
    
    NAS->>QMI: "qmi_nas_ind()"
    QMI->>CM: "qcmap_cm_qmi_nas_ind()"
    CM->>CM: "Process indication"
    CM->>MSGR: "Forward to main()"
    MSGR->>MSGR: "Handle message"
    MSGR->>CM: "qcmap_cm_process_qmi_nas_ind()"
```

Sources: [examples/subsystems/ssid_0041.log:4-15]()

## Key Components

The QMI subsystem consists of several key components that work together to provide the interface functionality:

### Connection Manager (qcmap_cm)

The Connection Manager handles QMI service indications and processes them according to their message IDs. It maintains user handles to track different service instances.

### QMI Messenger (ds_qmi_qcmap_msgr)

The QMI Messenger component is responsible for the main message loop that receives and dispatches messages from various sources, including socket file descriptors and QMI service contexts.

### Netlink Interface (qcmap_netlink)

The Netlink interface handles network-related events, particularly for IPv6 functionality such as Neighbor Discovery (ND) packets.

```mermaid
classDiagram
    class qcmap_cm {
        +qcmap_cm_qmi_nas_ind()
        +qcmap_cm_process_qmi_nas_ind()
    }
    
    class ds_qmi_qcmap_msgr {
        +main()
        -qcmap_dsi_sockfd
        -qcmap_nl_sockfd
    }
    
    class qcmap_netlink {
        +qcmap_packet_sock_recv_msg()
    }
    
    class qcmap_utils {
        +qcmap_listener_start()
    }
    
    ds_qmi_qcmap_msgr --> qcmap_cm: "Dispatches to"
    qcmap_netlink --> ds_qmi_qcmap_msgr: "Reports to"
    qcmap_utils --> ds_qmi_qcmap_msgr: "Supports"
```

Sources: [examples/subsystems/ssid_0041.log:1-28]()

## Message Flow

The debug messages reveal a typical message flow within the QMI subsystem:

1. QMI indications are received from services like NAS (Network Access Service)
2. These indications are processed by the Connection Manager
3. Messages are dispatched through the main message loop
4. Socket and netlink events are handled for network connectivity

```mermaid
flowchart TD
    Start["QMI Service Indication"] --> NASInd["qcmap_cm_qmi_nas_ind()"]
    NASInd --> MainLoop["ds_qmi_qcmap_msgr.main()"]
    MainLoop --> CheckFD{"Check File Descriptors"}
    CheckFD -->|"Socket FD"| SocketHandler["Handle Socket Message"]
    CheckFD -->|"Netlink FD"| NetlinkHandler["Handle Netlink Message"]
    CheckFD -->|"NAS Context"| NASHandler["Process NAS Message"]
    NASHandler --> ProcessInd["qcmap_cm_process_qmi_nas_ind()"]
    
    NetlinkHandler --> PacketRecv["qcmap_packet_sock_recv_msg()"]
    PacketRecv --> PacketType{"Packet Type?"}
    PacketType -->|"ND Packet"| NDHandler["Handle ND Packet"]
    PacketType -->|"Other"| IgnorePacket["Ignore Packet"]
```

Sources: [examples/subsystems/ssid_0041.log:1-28]()

## Common Debug Messages

The QMI subsystem generates several types of debug messages that can be observed in the logs:

| Message Type | Description | Example |
|--------------|-------------|---------|
| QMI Indications | Messages from QMI services | `qcmap_cm_qmi_nas_ind: user_handle 2 msg_id 262 ind_buf_len 4` |
| Socket Events | Socket-related activities | `some fd set, 16, qcmap_dsi_sockfd:14, qcmap_nl_sockfd:19` |
| Netlink Messages | Network-related events | `ND packet received` |
| Error Messages | Error conditions | `Error on read callback[1] fd=23` |

Sources: [examples/subsystems/ssid_0041.log:1-28]()

## Interaction with Other Subsystems

The QMI interface interacts with several other subsystems in the modem firmware:

```mermaid
graph TD
    QMI["QMI Interface (0x0041)"]
    AT["AT Commands (0x1394)"]
    PDN["PDN Connectivity (0x13a1)"]
    RRC["LTE RRC Layer (0x251d)"]
    
    QMI <--> AT: "Command translation"
    QMI <--> PDN: "Data connection management"
    QMI <--> RRC: "Network registration"
```

Sources: [README.MD:105-123]()

## Monitoring QMI Messages

To specifically monitor QMI interface messages using the qc_debug_monitor tool, you can use the following command:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x0041
```

This will capture and display only the messages from the QMI subsystem (SSID 0x0041).

Sources: [README.MD:139-144]()

## Practical Applications

Monitoring QMI interface messages can be useful for:

1. Troubleshooting data connection issues
2. Understanding how applications interact with the modem
3. Reverse engineering modem functionality
4. Analyzing network registration procedures
5. Debugging QMI-based applications

Sources: [README.MD:6-8]()

---

# Page: AT Commands

# AT Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/subsystems/ssid_1394.log](examples/subsystems/ssid_1394.log)

</details>



## Purpose and Scope

This document details the AT command processing subsystem (SSID 0x1394) in Qualcomm cellular modems. It explains how the modem processes AT commands, the debug messages generated during AT command handling, and how to monitor these messages using the QC Debug Monitor tool.

Sources: [README.MD:107-107]()

## Overview of AT Commands Subsystem

The AT command subsystem (SSID 0x1394) is responsible for processing AT commands sent to the modem. AT commands (Attention commands) are instructions used to control modems and are a standard interface for communicating with cellular devices. The subsystem handles parsing, validation, execution, and response generation for these commands.

```mermaid
flowchart TD
    subgraph "AT Command Processing Flow"
        Input["AT Command Input"] --> Parser["Command Parser"]
        Parser --> Validator["Command Validator"]
        Validator --> Executor["Command Executor"]
        Executor --> ResponseGen["Response Generator"]
        ResponseGen --> Output["Command Response"]
    end

    subgraph "Debug Monitoring"
        Parser --> DebugMsg1["Debug Messages"]
        Validator --> DebugMsg2["Debug Messages"]
        Executor --> DebugMsg3["Debug Messages"]
        ResponseGen --> DebugMsg4["Debug Messages"]
        
        DebugMsg1 --> DiagPort["DIAG Port (0x1394)"]
        DebugMsg2 --> DiagPort
        DebugMsg3 --> DiagPort
        DebugMsg4 --> DiagPort
        
        DiagPort --> QCMonitor["QC Debug Monitor"]
    end
```

Sources: [README.MD:107-107]()

## Types of AT Commands Monitored

The AT command subsystem logs various types of operations, including:

1. **Command Reception** - Logs when AT commands are received
2. **Command Parsing** - Details about how commands are interpreted
3. **Command Execution** - Information about command execution process
4. **Response Generation** - Data about responses sent back to the client
5. **Error Handling** - Information about invalid commands or execution failures

## Monitoring AT Commands with QC Debug Monitor

To specifically monitor AT command processing, you can use the QC Debug Monitor tool with the subsystem ID 0x1394:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x1394
```

This command will display only the debug messages related to AT command processing.

Sources: [README.MD:107-107](), [README.MD:142-144]()

## Sample AT Command Debug Messages

The AT command subsystem generates detailed debug messages that can provide insights into how the modem processes commands. Below is a table showing examples of common debug message types:

| Message Type | Description | Example Debug Message |
|--------------|-------------|----------------------|
| Command Reception | Logs when an AT command is received | "AT command received: AT+CSQ" |
| Command Parsing | Details about command interpretation | "Parsing AT+CSQ, parameter count: 0" |
| Command Execution | Information about execution process | "Executing CSQ command, measuring signal quality" |
| Response Generation | Data about responses | "Sending response: +CSQ: 24,0" |
| Error Handling | Information about failures | "Invalid command format: AT+UNKNOWN" |

## Integration with Other Subsystems

The AT command subsystem interacts with various other modem subsystems to execute commands. For example, signal strength queries (AT+CSQ) interact with the RSSI subsystem (0x0005), while network registration commands may interact with the LTE RRC layer (0x251d).

```mermaid
graph TD
    subgraph "Subsystem Interactions"
        AT["AT Commands Subsystem (0x1394)"]
        RSSI["RSSI Subsystem (0x0005)"]
        RRC["LTE RRC Layer (0x251d)"]
        SIM["SIM Interface (0x0015)"]
        QMI["QMI Interface (0x0041)"]
        
        AT <--> RSSI
        AT <--> RRC
        AT <--> SIM
        AT <--> QMI
    end
```

Sources: [README.MD:95-123]()

## Common AT Commands and Their Debug Patterns

Different AT commands generate distinct patterns in the debug logs. Understanding these patterns can help in troubleshooting and analysis:

| AT Command | Purpose | Related Debug Messages |
|------------|---------|------------------------|
| AT+CSQ | Query Signal Quality | Signal strength measurements, RSSI calculations |
| AT+CREG | Network Registration Status | Registration state changes, network information |
| AT+COPS | PLMN Selection | Network scanning, operator selection process |
| AT+CGDCONT | Define PDP Context | PDP context configuration, APN settings |
| AT+CGACT | PDP Context Activation | Connection establishment, IP address assignment |

## Analyzing AT Command Logs

When analyzing AT command debug logs, look for:

1. **Command Sequence** - The order of commands can reveal the higher-level operations
2. **Error Patterns** - Repeated errors may indicate configuration issues
3. **Timing Information** - Delays between commands and responses can identify performance issues
4. **Cross-Subsystem Interactions** - How AT commands trigger activities in other subsystems

For comprehensive analysis, it's often useful to correlate AT command logs with logs from other subsystems. For example, when troubleshooting network connectivity issues, combine AT command logs with logs from the LTE RRC layer (0x251d) and PDN connectivity subsystem (0x13a1).

Sources: [README.MD:107-107](), [README.MD:113-113]()

## Use Cases for AT Command Monitoring

Monitoring AT command processing is valuable for:

1. **Modem Firmware Reverse Engineering** - Understanding internal command processing
2. **Network Troubleshooting** - Identifying why certain network operations fail
3. **Application Development** - Debugging applications that interact with the modem
4. **Security Analysis** - Detecting unusual command patterns that might indicate security issues

For more information about using QC Debug Monitor for reverse engineering, see [Reverse Engineering](#4.1).

Sources: [README.MD:8-8]()

## Example Log Analysis

Below is a simplified example of how to interpret AT command debug logs:

```
[SSID: 0x1394] AT command received: AT+CGDCONT=1,"IP","internet"
[SSID: 0x1394] Parsing CGDCONT command, parameters: 3
[SSID: 0x1394] Setting PDP context 1, protocol: IP, APN: internet
[SSID: 0x1394] PDP context 1 configuration successful
[SSID: 0x1394] Sending response: OK
```

This log shows:
1. Reception of an AT+CGDCONT command to configure a PDP context
2. Parsing of the command with 3 parameters
3. Setting of the PDP context with the specified parameters
4. Successful configuration
5. Sending of an "OK" response

By monitoring these logs in real-time, you can gain insights into how the modem processes AT commands and identify any issues that may arise.

---

# Page: PDN Connectivity

# PDN Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/subsystems/ssid_13a1.log](examples/subsystems/ssid_13a1.log)

</details>



This page documents the PDN (Packet Data Network) Connectivity subsystem in Qualcomm modems, identified by subsystem ID 0x13a1. The PDN Connectivity subsystem is responsible for establishing, maintaining, and terminating data connections between the modem and cellular networks.

For information about the LTE Protocol Stack that works alongside PDN Connectivity, see [LTE Protocol Stack](#3.9).

## Overview

The PDN Connectivity subsystem manages the lifecycle of packet data connections, including:

1. Processing dial strings for packet data calls
2. Establishing IP connectivity through PPP (Point-to-Point Protocol)
3. Managing APN (Access Point Name) configurations
4. Handling IP address assignment and DNS server information
5. Monitoring data transfer statistics
6. Managing connection teardown

```mermaid
flowchart TD
    subgraph "PDN Connectivity Subsystem (0x13a1)"
        DialString["Dial String Processing"] --> RMSM["Radio Manager State Machine"]
        RMSM --> PPP["PPP Configuration"]
        PPP --> IPConfig["IP Configuration"]
        IPConfig --> DataTransfer["Data Transfer"]
        DataTransfer --> Teardown["Connection Teardown"]
    end

    subgraph "External Components"
        AT["AT Command Subsystem\n(0x1394)"] --> DialString
        RRC["LTE RRC Layer\n(0x251d)"] --> RMSM
        Bearer["Bearer Context"] <--> RMSM
        PDNContext["PDN Context"] <--> RMSM
    end
```

Sources: [examples/subsystems/ssid_13a1.log:1-10](), [README.MD:109-110]()

## State Machine Architecture

The PDN Connectivity subsystem implements a state machine architecture to manage the lifecycle of data connections. The primary state machine is the Radio Manager State Machine (RMSM), which coordinates the establishment and teardown of data connections.

```mermaid
stateDiagram-v2
    [*] --> IDLE: "Initialize"
    IDLE --> BRINGING_UP_IFACE: "RM_BRING_UP_UM_IFACE_EV"
    BRINGING_UP_IFACE --> CONFIGURING_PPP: "UM_IFACE_UP_EV"
    CONFIGURING_PPP --> CONNECTED: "PPP Configuration Successful"
    CONNECTED --> DISCONNECTING: "PPP Down Event"
    DISCONNECTING --> IDLE: "UM_IFACE_DOWN_EV"
    
    BRINGING_UP_IFACE --> IDLE: "Error"
    CONFIGURING_PPP --> IDLE: "Error"
    CONNECTED --> IDLE: "Error"
```

Sources: [examples/subsystems/ssid_13a1.log:20-26](), [examples/subsystems/ssid_13a1.log:162-172](), [examples/subsystems/ssid_13a1.log:240-276]()

## Key Components

### RMSM (Radio Manager State Machine)

The RMSM is the core component of the PDN Connectivity subsystem, responsible for managing the state transitions during connection establishment and teardown.

#### RMSM IP Common

This component provides common functionality for IP-based connections, including:
- Parsing IPCP (Internet Protocol Control Protocol) configuration requests
- Handling IP address assignment
- Managing DNS server information
- Coordinating with the PPP layer

#### RMSM IP

This component implements the IP-specific state machine for managing IP connections.

```mermaid
classDiagram
    class ds_3gpp_rmsm_ip_common {
        +handle_packet()
        +parse_ipcp_config_request()
        +configure_ppp_callback()
        +handle_um_iface_up()
        +handle_um_iface_down()
        +handle_ppp_up()
        +handle_ppp_down()
    }
    
    class dsumts_rmsm_ip {
        +state
        +transition_state()
        +handle_rm_bring_up_um_iface_ev()
        +handle_um_iface_up_ev()
        +handle_um_iface_down_ev()
        +handle_rm_ppp_up_ev()
        +handle_rm_ppp_down_ev()
    }
    
    ds_3gpp_rmsm_ip_common <|-- dsumts_rmsm_ip
```

Sources: [examples/subsystems/ssid_13a1.log:20-26](), [examples/subsystems/ssid_13a1.log:162-172](), [examples/subsystems/ssid_13a1.log:195-199]()

### PDN Context

The PDN Context manages the context information for a Packet Data Network connection, including:
- APN (Access Point Name) information
- IP address assignment
- Bearer context associations
- Data transfer statistics

```mermaid
classDiagram
    class ds_3gpp_pdn_context {
        +apn_name
        +ip_support
        +v4_iface_ptr
        +v6_iface_ptr
        +bearer_contexts[]
        +get_iface_stats()
        +setup_bridge_interface()
        +handle_iface_in_use()
        +handle_iface_out_use()
    }
    
    class ds_3gpp_bearer_context {
        +cm_call_id
        +eps_bearer_id
        +phys_link_ptr
        +handle_phys_link_up_cmd()
        +handle_phys_link_flow_enabled()
        +handle_rab_reestab_indication()
    }
    
    ds_3gpp_pdn_context "1" --> "1..*" ds_3gpp_bearer_context
```

Sources: [examples/subsystems/ssid_13a1.log:147-148](), [examples/subsystems/ssid_13a1.log:155-161](), [examples/subsystems/ssid_13a1.log:247-251]()

### APN Table and Route ACL

The APN Table and Route ACL (Access Control List) components manage APN configurations and routing decisions:
- APN resolution
- IP support determination
- Interface sharing decisions

```mermaid
classDiagram
    class ds_3gpp_apn_table {
        +resolve_apn_name()
        +get_apn_entry()
    }
    
    class ds_3gpp_rt_acl {
        +find_apn_entry()
        +check_iface_shareable()
        +check_iface_bound_to_pdn()
        +post_proc_for_ds_iface()
    }
    
    ds_3gpp_rt_acl --> ds_3gpp_apn_table
```

Sources: [examples/subsystems/ssid_13a1.log:25-29](), [examples/subsystems/ssid_13a1.log:30-44](), [examples/subsystems/ssid_13a1.log:177-194]()

## Connection Establishment Process

The connection establishment process involves several steps, from receiving a dial string to establishing a fully functional data connection.

### 1. Dial String Processing

The process begins when the modem receives a dial string for a packet data call, typically from the AT command subsystem.

```
[19:58:48] 0x13a1 : dsumts_rmsm.c(451) : Received dial string for Pkt data call
[19:58:48] 0x13a1 : dsumts_rmsmi.c(1764) : HANDLE_ATD_ON_RM: Rcvd dial string for Pkt data call
[19:58:48] 0x13a1 : dsumts_rmsmi.c(1818) : Pkt dial string recvd, posting RM_WANTS_PKT_CALL_EV
```

Sources: [examples/subsystems/ssid_13a1.log:1-3]()

### 2. Profile Selection and State Machine Initialization

The system selects an appropriate profile and initializes the state machine for an IP-type call.

```
[19:58:48] 0x13a1 : dsumts_rmsmi.c(1891) : Profile:1 valid & primary: using it
[19:58:48] 0x13a1 : dsumts_rmsmi.c(1910) : UMTS RMSM : PDP-IP type call/State machine
[19:58:48] 0x13a1 : ds_3gpp_rmsm_ip_common.c(3986) : Handle pkt call, rm_dev_instance: 0, sm_instance: 4294967295
```

Sources: [examples/subsystems/ssid_13a1.log:4-6]()

### 3. IPCP Configuration

The system processes IPCP (Internet Protocol Control Protocol) configuration requests to establish IP parameters.

```
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1535) : Parsing IPCP Config Request Packet, rmsmi_info_ptr: 86ffd330
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1574) : ipcp id:1
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1633) : IP address in opt:0
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1644) : primary DNS address in opt:0
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1655) : secondary DNS address in opt:0
```

Sources: [examples/subsystems/ssid_13a1.log:13-17]()

### 4. Interface Bring-Up

The system initiates the process to bring up the UMTS interface.

```
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1321) : Rx IPCP CReq: posting UMTS_RMSM_RM_BRING_UP_UM_IFACE_EV, RmSM IP Common State: 2
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(4997) : Recvd Rm Bring UP Um iface EV, Rm instance: 0 state:2
[19:58:49] 0x13a1 : dsumts_rmsm_ip.c(370) : Recd RM_BRING_UP_UM_IFACE_EV, sm instance:0 state:0
[19:58:49] 0x13a1 : dsumts_rmsm_ip.c(1425) : DSUMTS_RMSM:86ffd9d0 state change from 0 to 1
```

Sources: [examples/subsystems/ssid_13a1.log:20-23]()

### 5. APN Resolution and Interface Allocation

The system resolves the APN and allocates the interface for the connection.

```
[19:58:49] 0x13a1 : ds_3gpp_rt_acl.c(477) : Resolved APN in APN table is srsapn,APN in Pdn Cntx is
[19:58:49] 0x13a1 : dsumts_rmsmi.c(3939) : um iface allocated: 843d2f20
[19:58:49] 0x13a1 : dsumts_rmsm_ip.c(1493) : route lookup ret Um Iface [0x8004:0], try to bring-up by policy
```

Sources: [examples/subsystems/ssid_13a1.log:28-29](), [examples/subsystems/ssid_13a1.log:84-86]()

### 6. Interface Up and PPP Configuration

The interface comes up, and the system configures PPP with the assigned IP address and DNS servers.

```
[19:58:49] 0x13a1 : dsumts_rmsmi.c(2852) : UMTS iface up, posting UM_IFACE_UP_EV
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(945) : Configure PPP callback invoked, this_ptr: 86ffd330
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1009) : IP addr::ac100004
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1013) : P DNS:8080808 S DNS:0
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(1148) : ppp pkt injected
[19:58:49] 0x13a1 : dsumts_rmsm_ip.c(695) : PPP Configuration successful
[19:58:49] 0x13a1 : dsumts_rmsm_ip.c(1425) : DSUMTS_RMSM:86ffd9d0 state change from 1 to 2
```

Sources: [examples/subsystems/ssid_13a1.log:151-152](), [examples/subsystems/ssid_13a1.log:164-170]()

### 7. Connection Established

The PPP connection is established, and the state machine transitions to the connected state.

```
[19:58:49] 0x13a1 : dsumts_rmsmi.c(3388) : Recd 1 ppp event
[19:58:49] 0x13a1 : ds_3gpp_rmsm_ip_common.c(4772) : Handle PPP Up, rm_dev_instance: 0, sm_instance: 0
[19:58:49] 0x13a1 : dsumts_rmsm_ip.c(967) : Received Rm PPP Up EV
[19:58:49] 0x13a1 : dsumts_rmsm_ip.c(1425) : DSUMTS_RMSM:86ffd9d0 state change from 2 to 5
```

Sources: [examples/subsystems/ssid_13a1.log:194-198]()

## Connection Monitoring

During an active connection, the PDN Connectivity subsystem monitors various aspects of the connection.

### Data Transfer Statistics

The system tracks data transfer statistics, including bytes sent and received.

```
[19:58:49] 0x13a1 : ds_3gpp_pdn_context.c(18736) : V4: Rx bytes returned is 0
[19:58:49] 0x13a1 : ds_3gpp_pdn_context.c(18752) : V4: Tx bytes returned is 0
[19:58:49] 0x13a1 : ds_3gpp_pdn_context.c(18762) : V6 iface ptr for pdn context 0x848230d0 is NULL
[19:58:49] 0x13a1 : ds_3gpp_pdn_context.c(18803) : Cumulative byte count: Tx: 0; Rx: 0
```

Sources: [examples/subsystems/ssid_13a1.log:158-161](), [examples/subsystems/ssid_13a1.log:248-251]()

### Bearer Context Management

The system manages bearer contexts, which represent the radio resources allocated for the data connection.

```
[19:58:53] 0x13a1 : ds_3gpp_bearer_context.c(6991) : Each enqueue function call back. Posting re-orig command to DS
[19:58:53] 0x13a1 : ds_3gpp_bearer_context.c(7034) : Setting the reorig_cmd_enqueued flag to TRUE for bearer: 0
[19:58:53] 0x13a1 : ds_3gpp_bearer_context.c(5586) : Disabling flow and Reoriginating PDP Call on bearer ID: 0
```

Sources: [examples/subsystems/ssid_13a1.log:218-220]()

## Connection Teardown Process

The connection teardown process involves several steps to gracefully terminate the data connection.

### 1. PPP Down Event

The process begins when the PPP connection goes down.

```
[19:58:58] 0x13a1 : dsumts_rmsmi.c(3388) : Recd 0 ppp event
[19:58:58] 0x13a1 : ds_3gpp_rmsm_ip_common.c(4629) : Handle PPP Down, rm_dev_instance: 0, sm_instance: 0
[19:58:58] 0x13a1 : dsumts_rmsm_ip.c(1098) : Received Rm PPP down EV
[19:58:58] 0x13a1 : dsumts_rmsm_ip.c(1425) : DSUMTS_RMSM:86ffd9d0 state change from 5 to 4
```

Sources: [examples/subsystems/ssid_13a1.log:240-243]()

### 2. Interface Out of Use

The system marks the interface as out of use and collects final statistics.

```
[19:58:58] 0x13a1 : ds_3gpp_pdn_context.c(4096) : DSUMTSPS IFACE OUT_USE cmd UMTSPS Iface Ptr:0x843d2f20
[19:58:58] 0x13a1 : ds_3gpp_pdn_context.c(18736) : V4: Rx bytes returned is 252
[19:58:58] 0x13a1 : ds_3gpp_pdn_context.c(18752) : V4: Tx bytes returned is 252
[19:58:58] 0x13a1 : ds_3gpp_pdn_context.c(18803) : Cumulative byte count: Tx: 252; Rx: 252
```

Sources: [examples/subsystems/ssid_13a1.log:244-251]()

### 3. Interface Down and State Reset

The interface goes down, and the state machine returns to the idle state.

```
[19:58:58] 0x13a1 : ds_3gpp_rmsm_ip_common.c(4235) : Handle Um Iface Down, rm_dev_instance: 0, sm_instance: 0
[19:58:58] 0x13a1 : dsumts_rmsm_ip.c(805) : Recd UM_IFACE_DOWN_EV, sm instance: 0 state:4
[19:58:58] 0x13a1 : dsumts_rmsm_ip.c(1425) : DSUMTS_RMSM:86ffd9d0 state change from 4 to 0
```

Sources: [examples/subsystems/ssid_13a1.log:273-275]()

### 4. Bridge Interface Cleanup

The system cleans up any bridge interfaces that were set up for the connection.

```
[19:58:58] 0x13a1 : ds_3gpp_pdn_context.c(3142) : setupBridgeInterface Iface state: 0
[19:58:58] 0x13a1 : ds_3gpp_pdn_context.c(3146) : Setting bridge Iface Ptr to NULL
```

Sources: [examples/subsystems/ssid_13a1.log:294-297]()

## Integration with Other Subsystems

The PDN Connectivity subsystem integrates with several other subsystems in the Qualcomm modem firmware.

```mermaid
flowchart TD
    subgraph "PDN Connectivity (0x13a1)"
        RMSM["Radio Manager\nState Machine"]
        PDNContext["PDN Context"]
        BearerContext["Bearer Context"]
    end

    subgraph "AT Commands (0x1394)"
        ATDial["Dial Command\nProcessor"]
    end

    subgraph "LTE RRC (0x251d)"
        RRCConn["RRC Connection\nManagement"]
    end

    subgraph "LTE Security (0x251c)"
        Security["Security\nProtocols"]
    end

    ATDial --> RMSM
    RMSM <--> PDNContext
    PDNContext <--> BearerContext
    BearerContext <--> RRCConn
    BearerContext <--> Security
```

Sources: [README.MD:95-123]()

### AT Command Subsystem (0x1394)

The AT Command subsystem initiates packet data calls by sending dial strings to the PDN Connectivity subsystem.

### LTE RRC Layer (0x251d)

The LTE Radio Resource Control (RRC) layer manages the radio resources used for the data connection, coordinating with the bearer contexts managed by the PDN Connectivity subsystem.

### LTE Security Subsystem (0x251c)

The LTE Security subsystem handles encryption and security for the data connection, working with the PDN Connectivity subsystem to secure the data transfer.

## Debugging and Monitoring

The PDN Connectivity subsystem provides detailed debug messages that can be captured using the QC Debug Monitor tool. These messages provide insights into the connection establishment, data transfer, and teardown processes.

To monitor PDN Connectivity messages:

```
$ sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x13a1
```

This command will capture and display debug messages from the PDN Connectivity subsystem (SSID 0x13a1).

Sources: [README.MD:109-110](), [README.MD:142-144]()

## Common Issues and Troubleshooting

### APN Resolution Failures

If the APN cannot be resolved, the connection establishment will fail. Check the APN configuration and ensure it matches the network requirements.

### Bearer Context Reestablishment

If the bearer context needs to be reestablished, the system will attempt to reoriginate the PDP call. This can happen due to network issues or radio resource management.

```
[19:58:53] 0x13a1 : ds_3gpp_bearer_context.c(6991) : Each enqueue function call back. Posting re-orig command to DS
[19:58:53] 0x13a1 : ds_3gpp_bearer_context.c(7034) : Setting the reorig_cmd_enqueued flag to TRUE for bearer: 0
[19:58:53] 0x13a1 : ds_3gpp_bearer_context.c(5586) : Disabling flow and Reoriginating PDP Call on bearer ID: 0
```

Sources: [examples/subsystems/ssid_13a1.log:218-220]()

### Physical Link Flow Issues

If the physical link flow is disabled, data transfer will be interrupted. The system will attempt to reenable the flow.

```
[19:58:53] 0x13a1 : ds_3gpp_bearer_context.c(5605) : max_rab_reestab_req_retry_cnt: 3 is not invalid Not disabling phys_link_flow
[19:58:53] 0x13a1 : ds_3gpp_bearer_context.c(2564) : DSUMTSPS PHYS LINK up cmd Bearer Inst:0
```

Sources: [examples/subsystems/ssid_13a1.log:221-222]()

## Summary

The PDN Connectivity subsystem (0x13a1) is a critical component of Qualcomm modem firmware, responsible for establishing, maintaining, and terminating data connections. It implements a state machine architecture to manage the connection lifecycle, coordinates with other subsystems like AT Commands and LTE RRC, and provides detailed debug information for troubleshooting.

Understanding the PDN Connectivity subsystem is essential for diagnosing data connection issues, monitoring network performance, and reverse engineering Qualcomm modem behavior.

---

# Page: LTE Protocol Stack

# LTE Protocol Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/full.log](examples/full.log)

</details>



## Purpose and Scope

This document provides a technical overview of the LTE Protocol Stack subsystems monitored by the QC Debug Monitor tool. It covers the various LTE protocol layers that can be observed through the Qualcomm modem's DIAG interface, including Radio Resource Control (RRC), Radio Link Control (RLC), and Packet Data Convergence Protocol (PDCP) layers. This page focuses specifically on the protocol stack components and their debug messages, not the general cellular connectivity or security aspects which are covered in other sections.

For information about PDN connectivity, see [PDN Connectivity](#3.8).
For information about LTE security and encryption, see section [Modem Subsystems](#3).

## LTE Protocol Stack Overview

The LTE protocol stack in Qualcomm modems consists of several layers that handle different aspects of cellular communication. The QC Debug Monitor tool can capture debug messages from these layers, providing insights into the modem's operation.

```mermaid
graph TD
    subgraph "LTE Protocol Stack Subsystems"
        RRC["RRC (0x251d)
        Radio Resource Control"]
        
        PDCP_UL["PDCP UL (0x2523)
        Packet Data Convergence Protocol
        Uplink"]
        
        PDCP_DL["PDCP DL (0x2524)
        Packet Data Convergence Protocol
        Downlink"]
        
        RLC_UL["RLC UL (0x2521)
        Radio Link Control
        Uplink"]
        
        RLC_DL["RLC DL (0x2522)
        Radio Link Control
        Downlink"]
        
        MEAS["Cell Measurement (0x2525)
        LTE Serving Cell Measurement"]
    end
    
    RRC --> PDCP_UL
    RRC --> PDCP_DL
    PDCP_UL --> RLC_UL
    PDCP_DL --> RLC_DL
    RRC --> MEAS
```

Sources: [README.MD:111-123]()

## Subsystem Identifiers

The LTE protocol stack components are identified by specific Subsystem IDs (SSIDs) in the Qualcomm modem firmware:

| SSID    | Component                                        | Description                                      |
|---------|--------------------------------------------------|--------------------------------------------------|
| 0x251d  | Radio Resource Control (RRC)                     | Manages radio resources and connections          |
| 0x2521  | Radio Link Control (RLC) - Uplink                | Handles uplink data reliability                  |
| 0x2522  | Radio Link Control (RLC) - Downlink              | Handles downlink data reliability                |
| 0x2523  | Packet Data Convergence Protocol (PDCP) - Uplink | Processes uplink user and control plane data     |
| 0x2524  | Packet Data Convergence Protocol (PDCP) - Downlink| Processes downlink user and control plane data   |
| 0x2525  | LTE Serving Cell Measurement                     | Monitors and measures serving cell parameters    |

Sources: [README.MD:111-123]()

## Protocol Layer Functions

```mermaid
flowchart TD
    subgraph "User Equipment"
        direction TB
        APP["Application Layer"]
        IP["IP Layer"]
        PDCP["PDCP Layer
        - Header Compression
        - Ciphering
        - Integrity Protection"]
        RLC["RLC Layer
        - Segmentation/Concatenation
        - ARQ Error Correction"]
        MAC["MAC Layer
        - Scheduling
        - HARQ"]
        PHY["Physical Layer"]
    end
    
    subgraph "eNodeB"
        direction TB
        ENB_PHY["Physical Layer"]
        ENB_MAC["MAC Layer"]
        ENB_RLC["RLC Layer"]
        ENB_PDCP["PDCP Layer"]
        S1["S1 Interface"]
    end
    
    APP --> IP
    IP --> PDCP
    PDCP --> RLC
    RLC --> MAC
    MAC --> PHY
    
    PHY <--> ENB_PHY
    ENB_PHY --> ENB_MAC
    ENB_MAC --> ENB_RLC
    ENB_RLC --> ENB_PDCP
    ENB_PDCP --> S1
```

Sources: [README.MD:111-123]()

### Radio Resource Control (RRC) Layer

The RRC layer (SSID 0x251d) is responsible for managing radio resources and establishing, maintaining, and releasing connections between the user equipment (UE) and the network.

Key functions monitored in debug messages:
- RRC connection establishment and release
- Cell selection and reselection
- Handover procedures
- System information acquisition
- Measurement configuration and reporting

Example debug messages from this subsystem include RRC state transitions, connection setup parameters, and measurement reports.

Sources: [README.MD:113]()

### Radio Link Control (RLC) Layer

The RLC layer is divided into uplink (SSID 0x2521) and downlink (SSID 0x2522) components. This layer ensures reliable data transfer over the radio interface.

Key functions monitored in debug messages:
- Segmentation and reassembly of data packets
- Error detection and correction through Automatic Repeat Request (ARQ)
- In-sequence delivery of packets
- Duplicate detection and elimination
- Flow control

The debug messages from these subsystems typically include information about packet transmission status, retransmission events, and buffer status.

Sources: [README.MD:115-117]()

### Packet Data Convergence Protocol (PDCP) Layer

The PDCP layer is also divided into uplink (SSID 0x2523) and downlink (SSID 0x2524) components. This layer handles the processing of user and control plane data.

Key functions monitored in debug messages:
- Header compression and decompression
- Ciphering and deciphering of user and control plane data
- Integrity protection and verification
- In-sequence delivery and reordering
- Handover support and duplication avoidance

Debug messages from these subsystems typically include information about security context, header compression statistics, and data transfer status.

Sources: [README.MD:119-121]()

### LTE Serving Cell Measurement

The LTE Serving Cell Measurement subsystem (SSID 0x2525) monitors and reports various parameters of the serving cell.

Key measurements monitored in debug messages:
- Reference Signal Received Power (RSRP)
- Reference Signal Received Quality (RSRQ)
- Signal-to-Interference-plus-Noise Ratio (SINR)
- Channel Quality Indicator (CQI)
- Timing measurements

These measurements are crucial for maintaining connection quality and making handover decisions.

Sources: [README.MD:123]()

## Data Flow in LTE Protocol Stack

```mermaid
sequenceDiagram
    participant App as Application
    participant PDCP as PDCP Layer
    participant RLC as RLC Layer
    participant MAC as MAC Layer
    participant PHY as Physical Layer
    participant eNB as eNodeB
    
    Note over App, eNB: Downlink Data Flow
    eNB->>PDCP: PDCP PDU
    PDCP->>RLC: RLC SDU
    RLC->>MAC: MAC SDU
    MAC->>PHY: Transport Block
    PHY->>App: Application Data
    
    Note over App, eNB: Uplink Data Flow
    App->>PHY: Application Data
    PHY->>MAC: Transport Block
    MAC->>RLC: MAC SDU
    RLC->>PDCP: RLC SDU
    PDCP->>eNB: PDCP PDU
```

Sources: [README.MD:111-123]()

## Monitoring LTE Protocol Stack with QC Debug Monitor

To monitor specific LTE protocol stack subsystems, you can use the following command:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x251d 0x2521 0x2522 0x2523 0x2524 0x2525"
```

This command will capture debug messages from all LTE protocol stack subsystems. To monitor only a specific layer, you can specify just that subsystem's SSID.

For example, to monitor only the RRC layer:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x251d
```

Sources: [README.MD:140-149]()

## Example Debug Messages

The debug messages from the LTE protocol stack subsystems provide valuable insights into the modem's operation. Here are some examples of the types of information that can be observed:

### RRC Layer (0x251d)
- RRC connection establishment and release events
- System information acquisition
- Measurement reports
- Cell selection and reselection decisions
- Handover procedures

### RLC Layer (0x2521, 0x2522)
- Packet segmentation and reassembly operations
- Retransmission events
- Buffer status reports
- Flow control information

### PDCP Layer (0x2523, 0x2524)
- Header compression statistics
- Ciphering and integrity protection operations
- Handover-related data forwarding
- Sequence number management

### Cell Measurement (0x2525)
- RSRP and RSRQ measurements
- Channel quality indicators
- Timing measurements
- Cell identification information

Sources: [README.MD:111-123]()

## Relationship with Other Subsystems

The LTE protocol stack interacts with several other subsystems in the Qualcomm modem firmware:

```mermaid
graph TD
    subgraph "LTE Protocol Stack"
        RRC["RRC (0x251d)"]
        RLC["RLC (0x2521/0x2522)"]
        PDCP["PDCP (0x2523/0x2524)"]
        MEAS["Cell Measurement (0x2525)"]
    end
    
    subgraph "Related Subsystems"
        SEC["LTE Security (0x251c)"]
        RSSI["RSSI (0x0005)"]
        RF["RF Control (0x000e)"]
        PDN["PDN Connectivity (0x13a1)"]
        PWR["Power Management (0x0040)"]
    end
    
    RRC <--> SEC
    RRC <--> RSSI
    RRC <--> RF
    PDCP <--> SEC
    PDCP <--> PDN
    RLC <--> PDN
    MEAS <--> RSSI
    MEAS <--> RF
    RRC <--> PWR
```

Sources: [README.MD:94-123]()

## Conclusion

The LTE protocol stack subsystems provide detailed insights into the operation of the cellular modem at various protocol layers. By monitoring these subsystems with the QC Debug Monitor tool, users can gain a deep understanding of the modem's behavior, troubleshoot connectivity issues, and analyze network performance.

For more information on specific use cases, see [Use Cases](#4) section.

---

# Page: Use Cases

# Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)

</details>



This document outlines the primary use cases for the QC Debug Monitor tool. It describes how the tool can be applied in various scenarios to extract valuable information from Qualcomm cellular modems. For information about specific subsystems that can be monitored, see [Modem Subsystems](#3).

## Overview of Use Cases

The QC Debug Monitor tool provides real-time access to debug messages from Qualcomm cellular modem firmware. These messages contain detailed information about the modem's operation, making the tool valuable for several key applications.

```mermaid
flowchart TD
    qcDebug["QC Debug Monitor"]
    
    qcDebug --> revEng["Reverse Engineering"]
    qcDebug --> imsiCatch["IMSI Catcher Detection"]
    qcDebug --> netMon["Network Monitoring"]
    qcDebug --> trouble["Troubleshooting"]
    
    revEng --> firmwareAnalysis["Firmware Analysis"]
    revEng --> protocolReverse["Protocol Reverse Engineering"]
    
    imsiCatch --> abnormalBehavior["Abnormal Cell Behavior Detection"]
    imsiCatch --> securityAnalysis["Security Analysis"]
    
    netMon --> signalQuality["Signal Quality Assessment"]
    netMon --> cellInfo["Cell Information Gathering"]
    netMon --> handoverAnalysis["Handover Analysis"]
    
    trouble --> diyNetworks["DIY Cellular Networks"]
    trouble --> modemIssues["Modem Issues"]
    trouble --> connectivityProblems["Connectivity Problems"]
```

Sources: [README.MD:6-8]()

## Reverse Engineering

The QC Debug Monitor is a powerful tool for reverse engineering Qualcomm modem firmware, providing insights into internal operations that would otherwise be inaccessible.

### Firmware Analysis

By capturing and analyzing debug messages, researchers can:

- Understand the internal architecture of the modem firmware
- Identify subsystem interactions and dependencies
- Map out message flows between different components
- Discover undocumented features and capabilities

```mermaid
graph TD
    subgraph "Reverse Engineering Process"
        capture["Capture Debug Messages"]
        filter["Filter by Subsystem"]
        analyze["Analyze Message Patterns"]
        map["Map Internal Functions"]
        document["Document Findings"]
    end
    
    capture --> filter
    filter --> analyze
    analyze --> map
    map --> document
    
    subgraph "Command Example"
        cmd["qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output"]
    end
    
    cmd -.-> capture
```

Sources: [README.MD:8](), [README.MD:134-138]()

### Protocol Reverse Engineering

The tool is particularly valuable for understanding cellular protocol implementations:

- LTE Radio Resource Control (RRC) layer messages (subsystem 0x251d)
- Security and encryption mechanisms (subsystem 0x251c)
- Radio Link Control (RLC) layer operations (subsystems 0x2521, 0x2522)
- Packet Data Convergence Protocol (PDCP) layer (subsystems 0x2523, 0x2524)

Example command for protocol analysis:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x251c:0x25e4"
```

This command captures messages from the LTE protocol stack subsystems, which are particularly useful for understanding how the modem implements cellular standards.

Sources: [README.MD:109-123](), [README.MD:146-150]()

## IMSI Catcher Detection

IMSI catchers (also known as cell-site simulators or Stingrays) are devices that mimic legitimate cell towers to intercept mobile communications. The QC Debug Monitor can help detect these devices by revealing abnormal behavior in cellular connections.

```mermaid
flowchart TD
    subgraph "IMSI Catcher Detection"
        monitor["Monitor Debug Messages"]
        analyze["Analyze Cell Behavior"]
        detect["Detect Anomalies"]
        alert["Generate Alerts"]
    end
    
    monitor --> analyze
    analyze --> detect
    detect --> alert
    
    subgraph "Key Subsystems"
        rssi["RSSI (0x0005)"]
        rrc["LTE RRC (0x251d)"]
        security["LTE Security (0x251c)"]
        measurement["Cell Measurement (0x2525)"]
    end
    
    rssi -.-> analyze
    rrc -.-> analyze
    security -.-> analyze
    measurement -.-> analyze
```

Sources: [README.MD:8](), [README.MD:95](), [README.MD:111-113](), [README.MD:123]()

### Detection Indicators

The following subsystems provide valuable information for IMSI catcher detection:

1. **Signal Strength (RSSI) Subsystem (0x0005)**
   - Unusual signal strength patterns
   - Rapid changes in signal levels

2. **LTE RRC Layer (0x251d)**
   - Suspicious cell selection/reselection behavior
   - Unusual system information blocks (SIBs)
   - Non-standard RRC connection procedures

3. **LTE Security Subsystem (0x251c)**
   - Downgraded security algorithms
   - Missing or unusual encryption parameters

4. **Cell Measurement Subsystem (0x2525)**
   - Inconsistent neighboring cell information
   - Unusual serving cell parameters

Example command for IMSI catcher detection:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x251c 0x251d 0x2525" -o imsi_detection.log
```

Sources: [README.MD:95](), [README.MD:111-113](), [README.MD:123]()

## Network Monitoring

The QC Debug Monitor provides detailed insights into cellular network operations, making it an excellent tool for monitoring commercial networks.

```mermaid
graph TD
    subgraph "Network Monitoring Components"
        signalMonitor["Signal Quality Monitoring"]
        cellInfo["Cell Information Gathering"]
        handover["Handover Analysis"]
        protocol["Protocol Analysis"]
    end
    
    subgraph "Relevant Subsystems"
        rssi["RSSI (0x0005)"]
        rf["RF Transceiver (0x000e)"]
        rrc["LTE RRC (0x251d)"]
        measurement["Cell Measurement (0x2525)"]
        rlcDl["RLC Downlink (0x2522)"]
        pdcpDl["PDCP Downlink (0x2524)"]
    end
    
    rssi --> signalMonitor
    rf --> signalMonitor
    
    rrc --> cellInfo
    measurement --> cellInfo
    
    rrc --> handover
    
    rlcDl --> protocol
    pdcpDl --> protocol
```

Sources: [README.MD:8](), [README.MD:95-97](), [README.MD:113-123]()

### Signal Quality Assessment

The tool provides real-time information about signal quality through:

- RSSI measurements (subsystem 0x0005)
- RF transceiver status (subsystem 0x000e)
- Cell measurements (subsystem 0x2525)

This information is valuable for:
- Network coverage mapping
- Identifying areas with poor reception
- Troubleshooting connectivity issues
- Optimizing antenna placement

### Cell Information and Handover Analysis

The LTE RRC layer messages (subsystem 0x251d) provide detailed information about:

- Cell selection and reselection
- Handover procedures
- System information blocks (SIBs)
- Measurement reports

This data helps in understanding network behavior during cell transitions and can identify issues with handover procedures.

Example command for network monitoring:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x000e 0x251d 0x2525" -o network_monitoring.log
```

Sources: [README.MD:95-97](), [README.MD:113](), [README.MD:123]()

## Troubleshooting

The QC Debug Monitor is an invaluable tool for troubleshooting various cellular connectivity issues.

```mermaid
flowchart TD
    subgraph "Troubleshooting Process"
        identify["Identify Issue"]
        monitor["Monitor Relevant Subsystems"]
        analyze["Analyze Debug Messages"]
        diagnose["Diagnose Root Cause"]
        resolve["Implement Solution"]
    end
    
    identify --> monitor
    monitor --> analyze
    analyze --> diagnose
    diagnose --> resolve
    
    subgraph "Common Issues"
        connection["Connection Problems"]
        performance["Performance Issues"]
        handover["Handover Failures"]
        authentication["Authentication Errors"]
    end
    
    connection -.-> identify
    performance -.-> identify
    handover -.-> identify
    authentication -.-> identify
```

Sources: [README.MD:8]()

### DIY Cellular Networks

For those operating DIY cellular networks (like srsLTE-based eNodeBs), the tool provides detailed insights into:

- UE attachment procedures
- RRC connection establishment
- Security setup
- Data bearer establishment

This information is crucial for diagnosing issues with home or experimental cellular networks.

Example command for troubleshooting DIY networks:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./troubleshooting
```

This command captures all subsystem messages into separate files, allowing for comprehensive analysis of the modem's interaction with the DIY network.

Sources: [README.MD:89](), [README.MD:134-138]()

### Modem Connectivity Issues

The tool can help diagnose various modem connectivity problems:

1. **AT Command Issues (Subsystem 0x1394)**
   - Track AT command processing
   - Identify command failures or unexpected responses

2. **QMI Interface Problems (Subsystem 0x0041)**
   - Monitor QMI message exchanges
   - Diagnose driver or interface issues

3. **PDN Connectivity Issues (Subsystem 0x13a1)**
   - Track data connection establishment
   - Identify APN configuration problems

Example command for troubleshooting connectivity:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0041 0x1394 0x13a1" -o connectivity.log
```

Sources: [README.MD:105-109]()

## Integration with Other Tools

The QC Debug Monitor can be integrated with other analysis tools to enhance its capabilities.

```mermaid
graph TD
    qcDebug["QC Debug Monitor"]
    
    qcDebug --> logFiles["Log Files"]
    
    logFiles --> wireshark["Wireshark/Protocol Analyzers"]
    logFiles --> customScripts["Custom Analysis Scripts"]
    logFiles --> databases["Database Storage"]
    logFiles --> visualization["Visualization Tools"]
    
    subgraph "Output Options"
        singleFile["Single Output File"]
        multiFile["Multiple Files by Subsystem"]
    end
    
    qcDebug --> singleFile
    qcDebug --> multiFile
    
    singleFile -.-> logFiles
    multiFile -.-> logFiles
```

Sources: [README.MD:28-30]()

### Data Processing Workflow

A typical workflow for integrating QC Debug Monitor with other tools:

1. **Capture Data**: Use QC Debug Monitor to capture debug messages
   ```
   sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output
   ```

2. **Process Logs**: Use custom scripts to extract relevant information
   ```
   python process_logs.py ./output/ssid_251d.log
   ```

3. **Analyze Results**: Import processed data into analysis tools
   - Import into databases for long-term storage
   - Use visualization tools to identify patterns
   - Correlate with other network data

This integration allows for more sophisticated analysis than would be possible with the QC Debug Monitor alone.

Sources: [README.MD:134-138]()

## Summary of Use Cases

| Use Case | Key Subsystems | Example Command |
|----------|----------------|-----------------|
| Reverse Engineering | All subsystems | `sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output` |
| IMSI Catcher Detection | 0x0005, 0x251c, 0x251d, 0x2525 | `sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x251c 0x251d 0x2525" -o imsi_detection.log` |
| Network Monitoring | 0x0005, 0x000e, 0x251d, 0x2525 | `sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x000e 0x251d 0x2525" -o network_monitoring.log` |
| DIY Network Troubleshooting | All subsystems | `sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./troubleshooting` |
| Connectivity Troubleshooting | 0x0041, 0x1394, 0x13a1 | `sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0041 0x1394 0x13a1" -o connectivity.log` |

Sources: [README.MD:130-150]()

---

# Page: Reverse Engineering

# Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/full.log](examples/full.log)

</details>



This page explains how to use the QC Debug Monitor tool for reverse engineering Qualcomm cellular modems. It covers techniques for capturing, analyzing, and interpreting debug messages to understand the internal workings of modem firmware.

For information about using the tool for IMSI catcher detection, see [IMSI Catcher Detection](#4.2). For network monitoring applications, see [Network Monitoring](#4.3).

## Overview of Reverse Engineering Capabilities

The QC Debug Monitor provides powerful capabilities for reverse engineering Qualcomm modem firmware by exposing internal debug messages that would otherwise be inaccessible. These messages reveal details about the modem's operation, protocol implementations, and state transitions.

Key reverse engineering capabilities include:

- Capturing real-time debug messages from all modem subsystems
- Decoding terse messages using hash databases
- Filtering messages by specific subsystems
- Organizing captured data into subsystem-specific logs
- Discovering available subsystems through brute-force scanning

Sources: [README.MD:4-9](), [README.MD:44-46]()

## Capturing Debug Messages

The first step in reverse engineering is capturing comprehensive debug messages from the modem. The tool communicates with the baseband firmware over the DIAG protocol via a serial port.

```mermaid
flowchart TD
    A["Start Capture Session"] --> B["Connect to DIAG Port"]
    B --> C["Send Version Request"]
    C --> D["Enable Message Logging"]
    D --> E["Capture Messages"]
    E --> F{{"Message Type"}}
    F -->|"Regular Text"| G["Process Text Message"]
    F -->|"Terse (Hashed)"| H["Lookup in Hash DB"]
    G --> I["Write to Output"]
    H --> I
    I --> J["Continue Capture"]
    J --> E
```

To capture the most useful data for reverse engineering:

1. Use the hash database to decode terse messages:
   ```
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -o output.log
   ```

2. Capture messages from all subsystems into separate files for easier analysis:
   ```
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output
   ```

3. Discover all available subsystems on your specific modem:
   ```
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 --find-subsystems
   ```

Sources: [README.MD:16-42](), [README.MD:58-85](), [README.MD:127-138]()

## Subsystem Analysis

For effective reverse engineering, it's crucial to understand which subsystems handle specific functionality. The table below shows key subsystems and their functions:

| SSID | Hex Value | Function | Reverse Engineering Value |
|------|-----------|----------|---------------------------|
| 5 | 0x0005 | RSSI Measurements | Signal strength analysis, cell tower identification |
| 14 | 0x000E | RF Transceiver Control | Radio frequency operations, transmission parameters |
| 21 | 0x0015 | SIM Interface (MMSGDI) | SIM card communication, authentication procedures |
| 32 | 0x0020 | TCXO Control | Clock synchronization mechanisms |
| 64 | 0x0040 | Power Management | Power state transitions, sleep modes |
| 65 | 0x0041 | QMI Interface | Communication with application processor |
| 5012 | 0x1394 | AT Commands | Command parsing, modem control interfaces |
| 5025 | 0x13A1 | PDN Connectivity | Network connection establishment |
| 9500 | 0x251C | LTE Security | Encryption/decryption operations, key management |
| 9501 | 0x251D | LTE RRC Layer | Radio Resource Control protocol implementation |
| 9505 | 0x2521 | LTE RLC Uplink | Radio Link Control for uplink data |
| 9506 | 0x2522 | LTE RLC Downlink | Radio Link Control for downlink data |
| 9509 | 0x2525 | LTE Cell Measurement | Cell signal measurements, neighbor cell detection |

Sources: [README.MD:93-123]()

## Modem Firmware Structure

Understanding the hierarchical structure of the modem firmware is essential for reverse engineering. The diagram below illustrates the relationship between different subsystems:

```mermaid
graph TD
    subgraph "Qualcomm Modem Firmware"
        subgraph "Hardware Control Layer"
            RF["RF Transceiver (0x000E)"]
            RSSI["RSSI Measurements (0x0005)"]
            TCXO["TCXO Control (0x0020)"]
            PWR["Power Management (0x0040)"]
        end
        
        subgraph "Interface Layer"
            SIM["SIM Interface (0x0015)"]
            QMI["QMI Interface (0x0041)"]
            AT["AT Commands (0x1394)"]
        end
        
        subgraph "Network Layer"
            PDN["PDN Connectivity (0x13A1)"]
            SEC["LTE Security (0x251C)"]
        end
        
        subgraph "LTE Protocol Stack"
            RRC["LTE RRC (0x251D)"]
            RLC_UL["LTE RLC Uplink (0x2521)"]
            RLC_DL["LTE RLC Downlink (0x2522)"]
            PDCP_UL["LTE PDCP Uplink (0x2523)"]
            PDCP_DL["LTE PDCP Downlink (0x2524)"]
            MEAS["LTE Cell Measurement (0x2525)"]
        end
    end
```

Sources: [README.MD:52-56](), [README.MD:93-123]()

## Message Types and Decoding

Qualcomm modems use two types of debug messages that must be understood for effective reverse engineering:

```mermaid
classDiagram
    class "DiagMessage" {
        +header
        +payload
        +trailer
    }
    
    class "RegularTextMessage" {
        +subsystem_id
        +timestamp
        +text_content
    }
    
    class "TerseMessage" {
        +subsystem_id
        +timestamp
        +format_hash
        +arguments[]
    }
    
    DiagMessage <|-- RegularTextMessage
    DiagMessage <|-- TerseMessage
```

1. **Regular Text Messages**: Human-readable strings that directly show what the modem is doing.

2. **Terse Messages**: Consist of a 32-bit hash of the format string plus arguments. These are used for frequent messages to save bandwidth.
   - Require a hash database for decoding
   - Can be viewed in raw form with the `--show-terse` option
   - The project provides a hash database with over 300,000 message formats

The hash database is crucial for reverse engineering as it allows decoding of otherwise cryptic terse messages into meaningful text.

Sources: [README.MD:44-46]()

## Reverse Engineering Workflow

The following diagram illustrates an effective workflow for reverse engineering Qualcomm modems using the QC Debug Monitor:

```mermaid
flowchart TD
    A["Discover Available Subsystems"] --> B["Capture Comprehensive Logs"]
    B --> C["Identify Subsystems of Interest"]
    C --> D["Filter and Focus on Target Subsystems"]
    D --> E["Analyze Message Patterns"]
    E --> F["Identify State Transitions"]
    F --> G["Map Protocol Implementations"]
    G --> H["Document Findings"]
    H --> I["Validate Through Targeted Tests"]
    I --> J["Refine Understanding"]
    J --> D
```

Practical steps for this workflow:

1. **Initial Discovery**: Run with `--find-subsystems` to identify all available subsystems on your specific modem.

2. **Comprehensive Capture**: Collect logs during various operations (connecting to network, data transfer, etc.) using:
   ```
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -u ./output
   ```

3. **Targeted Analysis**: Focus on specific subsystems relevant to your research:
   ```
   sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x251c:0x25e4"
   ```

4. **Pattern Recognition**: Look for recurring message patterns that indicate specific operations or state transitions.

5. **Protocol Mapping**: Use the logs to reconstruct the implementation of cellular protocols within the modem.

Sources: [README.MD:58-85](), [README.MD:127-150]()

## Case Study: LTE RRC Analysis

The LTE Radio Resource Control (RRC) layer (subsystem 0x251D) is particularly valuable for reverse engineering cellular network interactions. This subsystem handles connection establishment, maintenance, and release between the device and the network.

To focus specifically on RRC messages:

```
sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x251d
```

Key events to look for in RRC logs:

- Cell search and selection procedures
- RRC connection establishment sequences
- Security activation messages
- Measurement report handling
- Handover procedures
- RRC connection reconfiguration

By analyzing these messages, you can understand how the modem implements the 3GPP specifications and potentially identify deviations or vulnerabilities.

Sources: [README.MD:113](), [README.MD:143-144]()

## Advanced Techniques

### Correlating Multiple Subsystems

For complex reverse engineering tasks, correlating messages across multiple subsystems provides deeper insights:

```mermaid
sequenceDiagram
    participant RRC as "RRC Layer (0x251D)"
    participant SEC as "Security (0x251C)"
    participant PDCP as "PDCP (0x2523/0x2524)"
    participant RLC as "RLC (0x2521/0x2522)"
    
    RRC->>SEC: "Security Mode Command"
    SEC->>SEC: "Key Derivation"
    SEC->>PDCP: "Configure Security"
    PDCP->>PDCP: "Enable Encryption"
    RRC->>RRC: "Security Mode Complete"
    RRC->>PDCP: "RRC Connection Reconfiguration"
    PDCP->>RLC: "Configure Data Radio Bearers"
    RLC->>RLC: "Establish Logical Channels"
```

To capture related subsystems together:

```
sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x251c 0x251d 0x2521 0x2522 0x2523 0x2524"
```

Sources: [README.MD:145-149]()

### Identifying Undocumented Subsystems

The `--find-subsystems` option performs a brute-force search to discover all available subsystems, including those that might not be documented:

```
sudo ./qc_debug_monitor.py -d /dev/ttyUSB0 --find-subsystems
```

This can reveal proprietary or undocumented subsystems that might be of interest for reverse engineering.

Sources: [README.MD:58-85]()

## Practical Applications

Reverse engineering Qualcomm modems using the QC Debug Monitor can be applied to:

1. **Security Research**: Identifying vulnerabilities in modem firmware or cellular protocol implementations.

2. **Protocol Analysis**: Understanding how standards are implemented in practice, including proprietary extensions.

3. **Baseband Firmware Development**: Gaining insights for custom firmware development or modification.

4. **Network Compatibility Testing**: Analyzing how modems interact with different network configurations.

5. **Forensic Analysis**: Investigating cellular communication patterns for security or legal purposes.

Sources: [README.MD:4-9]()

## Conclusion

The QC Debug Monitor provides powerful capabilities for reverse engineering Qualcomm cellular modems through the capture and analysis of debug messages. By understanding the modem's subsystem structure and message formats, researchers can gain deep insights into the internal workings of these complex systems.

For related use cases, see [IMSI Catcher Detection](#4.2) and [Network Monitoring](#4.3).

---

# Page: IMSI Catcher Detection

# IMSI Catcher Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/full.log](examples/full.log)

</details>



## Purpose and Scope

This document explains how to use the QC Debug Monitor tool to detect IMSI catchers (also known as cell-site simulators or stingrays). IMSI catchers are surveillance devices that mimic legitimate cellular base stations to intercept mobile phone traffic and track user locations. This guide focuses on identifying suspicious cellular network behavior through analysis of Qualcomm modem debug messages.

For general information about the QC Debug Monitor tool, see [Overview](#1). For network monitoring beyond IMSI catcher detection, see [Network Monitoring](#4.3).

## Understanding IMSI Catchers

IMSI catchers work by exploiting vulnerabilities in cellular protocols to force nearby mobile devices to connect to them instead of legitimate cell towers. They can:

1. Collect International Mobile Subscriber Identity (IMSI) numbers
2. Track device locations
3. Intercept communications
4. Perform downgrade attacks (forcing devices to use less secure protocols)

```mermaid
flowchart LR
    subgraph "Normal Operation"
        Phone1["Mobile Phone"] <--> Tower["Legitimate Tower"]
    end
    
    subgraph "IMSI Catcher Attack"
        Phone2["Mobile Phone"] <--> Catcher["IMSI Catcher"]
        Catcher <--> Tower2["Legitimate Tower"]
    end
```

Sources: [README.MD:6-8]()

## Key Indicators of IMSI Catchers

The following network behaviors may indicate the presence of an IMSI catcher:

| Indicator | Description | Relevant Subsystem |
|-----------|-------------|-------------------|
| Sudden signal strength changes | Abnormal RSSI fluctuations | 0x0005 (RSSI) |
| Unexpected cell ID changes | Cell ID changes without physical movement | 0x251d (LTE RRC) |
| Protocol downgrade | Forced switch from 4G/LTE to 3G/2G | 0x251d (LTE RRC) |
| Missing or invalid authentication | Lack of proper network authentication | 0x251c (LTE Security) |
| Unusual cell broadcast messages | Non-standard system information blocks | 0x251d (LTE RRC) |
| Inconsistent neighboring cell info | Missing or suspicious neighbor cells | 0x2525 (LTE Cell Measurement) |

Sources: [README.MD:95-123]()

## Monitoring Setup for IMSI Catcher Detection

To effectively monitor for IMSI catchers, you should focus on specific modem subsystems that provide the most relevant information:

```mermaid
graph TD
    Start["Start QC Debug Monitor"] --> Config["Configure for IMSI Catcher Detection"]
    Config --> SubsystemSelect["Select Key Subsystems"]
    SubsystemSelect --> RSSI["0x0005: RSSI Measurements"]
    SubsystemSelect --> RRC["0x251d: LTE RRC Layer"]
    SubsystemSelect --> Security["0x251c: LTE Security"]
    SubsystemSelect --> CellMeas["0x2525: LTE Cell Measurements"]
    SubsystemSelect --> RFControl["0x000e: RF Transceiver Control"]
    
    RSSI --> Analysis["Analyze Debug Messages"]
    RRC --> Analysis
    Security --> Analysis
    CellMeas --> Analysis
    RFControl --> Analysis
    
    Analysis --> Detection["Detect Anomalies"]
    Detection --> Report["Report Findings"]
```

Sources: [README.MD:95-123](), [README.MD:128-150]()

### Command Line Setup

To monitor for IMSI catchers, use the following command to focus on the most relevant subsystems:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x000e 0x251c 0x251d 0x2525" -o imsi_catcher_detection.log
```

This command monitors:
- Signal strength measurements (0x0005)
- RF transceiver control (0x000e)
- LTE security subsystem (0x251c)
- LTE RRC layer (0x251d)
- LTE cell measurements (0x2525)

Sources: [README.MD:128-150]()

## Analysis Techniques

### Signal Strength Analysis

Monitor the RSSI subsystem (0x0005) for unusual patterns:

```mermaid
graph LR
    subgraph "Normal RSSI Behavior"
        N1["Gradual Signal Changes"] --> N2["Consistent with Movement"]
        N2 --> N3["Expected Cell Handovers"]
    end
    
    subgraph "Suspicious RSSI Behavior"
        S1["Sudden Signal Boost"] --> S2["Unexpected Cell Change"]
        S2 --> S3["Forced Connection"]
    end
```

Normal RSSI changes should correlate with physical movement. Sudden dramatic improvements in signal strength without movement may indicate an IMSI catcher.

Sources: [README.MD:95]()

### Cell Information Analysis

The LTE RRC subsystem (0x251d) provides critical information about cell connections:

```mermaid
sequenceDiagram
    participant UE as "Mobile Device"
    participant Network as "Cellular Network"
    
    Note over UE, Network: Normal Connection
    UE->>Network: RRC Connection Request
    Network->>UE: RRC Connection Setup
    UE->>Network: RRC Connection Setup Complete
    Network->>UE: RRC Security Mode Command
    UE->>Network: RRC Security Mode Complete
    
    Note over UE, Network: IMSI Catcher Connection
    UE->>Network: RRC Connection Request
    Network->>UE: RRC Connection Setup
    UE->>Network: RRC Connection Setup Complete
    Network->>UE: RRC Security Mode Command (weak/missing)
    UE->>Network: RRC Security Mode Complete
```

Watch for:
- Unexpected cell ID changes
- Missing or incomplete security procedures
- Unusual system information blocks (SIBs)
- Inconsistent neighboring cell information

Sources: [README.MD:113]()

### Security Parameter Analysis

The LTE security subsystem (0x251c) provides insights into authentication and encryption:

```mermaid
graph TD
    subgraph "Security Parameters"
        Auth["Authentication Procedures"]
        Cipher["Ciphering Algorithms"]
        Integrity["Integrity Protection"]
        Keys["Key Generation"]
    end
    
    subgraph "Suspicious Indicators"
        NoAuth["Missing Authentication"]
        WeakCipher["Weak Ciphering (EEA0)"]
        NoIntegrity["Disabled Integrity Protection"]
        KeyIssues["Key Derivation Problems"]
    end
    
    Auth --> NoAuth
    Cipher --> WeakCipher
    Integrity --> NoIntegrity
    Keys --> KeyIssues
```

Look for:
- Null encryption (EEA0) being used
- Missing integrity protection
- Authentication failures or bypasses
- Unusual key derivation procedures

Sources: [README.MD:111]()

## Practical Detection Workflow

```mermaid
flowchart TD
    Start["Start Monitoring"] --> Baseline["Establish Baseline"]
    Baseline --> Monitor["Continuous Monitoring"]
    Monitor --> Anomaly{{"Anomaly Detected?"}}
    
    Anomaly -->|"No"| Monitor
    Anomaly -->|"Yes"| Analyze["Analyze Anomaly"]
    
    Analyze --> CellID["Check Cell ID Changes"]
    Analyze --> SignalStrength["Analyze Signal Strength"]
    Analyze --> SecurityParams["Verify Security Parameters"]
    Analyze --> NeighborCells["Check Neighbor Cell List"]
    
    CellID --> Evaluate["Evaluate Evidence"]
    SignalStrength --> Evaluate
    SecurityParams --> Evaluate
    NeighborCells --> Evaluate
    
    Evaluate --> Conclusion{{"IMSI Catcher Present?"}}
    Conclusion -->|"Yes"| Report["Document and Report"]
    Conclusion -->|"No"| Monitor
    Conclusion -->|"Uncertain"| GatherMore["Gather More Data"]
    
    GatherMore --> Monitor
```

Sources: [README.MD:6-8]()

## Interpreting Key Debug Messages

### RSSI and Signal Measurements

The RSSI subsystem (0x0005) provides signal strength measurements. Look for messages containing:
- RSSI values (in dBm)
- Signal-to-noise ratio
- Reference signal received power (RSRP)
- Reference signal received quality (RSRQ)

Example message patterns:
```
RSSI: -75 dBm, RSRP: -95 dBm, RSRQ: -12 dB
```

Sources: [README.MD:95]()

### LTE RRC Messages

The LTE RRC subsystem (0x251d) contains critical connection information. Key messages include:
- RRC connection establishment
- System information blocks (SIBs)
- Measurement reports
- Cell reselection parameters

Example suspicious patterns:
```
RRC: Cell ID changed from 12345 to 54321
RRC: Unexpected SIB1 received with MCC/MNC: 310/410
RRC: Missing neighbor cells in measurement report
```

Sources: [README.MD:113]()

### Security Subsystem Messages

The LTE security subsystem (0x251c) provides insights into authentication and encryption. Watch for:
- Security mode command messages
- Authentication procedure messages
- Ciphering algorithm negotiation

Example suspicious patterns:
```
Security: Using NULL encryption (EEA0)
Security: Authentication skipped
Security: Integrity protection disabled
```

Sources: [README.MD:111]()

## Case Study: Detecting a Downgrade Attack

One common IMSI catcher technique is forcing devices to connect using older, less secure protocols:

```mermaid
sequenceDiagram
    participant UE as "Mobile Device"
    participant IMSI as "IMSI Catcher"
    
    Note over UE: Initially on LTE
    UE->>IMSI: LTE Connection Attempt
    IMSI->>UE: Force 3G/2G Connection
    Note over UE: Downgraded to 3G/2G
    UE->>IMSI: 3G/2G Connection Established
    Note over IMSI: Weaker Encryption Available
    IMSI->>UE: Request IMSI/Identity
    UE->>IMSI: Provide IMSI/Identity
```

To detect this:
1. Monitor the RRC subsystem (0x251d) for unexpected RAT (Radio Access Technology) changes
2. Watch for messages indicating a switch from LTE to UMTS/GSM
3. Check if the switch occurs without normal causes (like poor LTE coverage)

Sources: [README.MD:113]()

## Practical Tips for IMSI Catcher Detection

1. **Establish a baseline**: Monitor normal network behavior in trusted locations to understand typical patterns.

2. **Continuous monitoring**: Run the QC Debug Monitor tool regularly to detect changes over time.

3. **Location awareness**: Be aware of your physical location when analyzing results, as legitimate cell changes occur during movement.

4. **Multiple indicators**: Look for multiple suspicious indicators rather than relying on a single anomaly.

5. **Log analysis**: Save logs for later analysis and comparison using the `-o` option:
   ```
   sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x000e 0x251c 0x251d 0x2525" -o imsi_catcher_detection.log
   ```

6. **Separate subsystem logs**: For detailed analysis, use the `-u` option to create separate log files for each subsystem:
   ```
   sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x000e 0x251c 0x251d 0x2525" -u ./imsi_detection_logs
   ```

Sources: [README.MD:128-150]()

## Limitations and Considerations

- **False positives**: Network anomalies can occur for legitimate reasons (maintenance, congestion, etc.)
- **Sophisticated attackers**: Advanced IMSI catchers may use techniques to avoid detection
- **Device compatibility**: Not all Qualcomm modems expose the same debug information
- **Legal considerations**: Be aware of local laws regarding network monitoring and security research

Sources: [README.MD:6-8]()

## Conclusion

The QC Debug Monitor tool provides valuable insights into cellular modem behavior that can help detect IMSI catchers. By focusing on key subsystems and understanding normal versus suspicious patterns, users can identify potential surveillance activities. Remember that IMSI catcher detection is not foolproof, and multiple indicators should be considered before drawing conclusions.

For more general network monitoring techniques, see [Network Monitoring](#4.3).

---

# Page: Network Monitoring

# Network Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [examples/full.log](examples/full.log)

</details>



## Purpose and Scope

This document explains how to use the QC Debug Monitor tool for network monitoring purposes. It covers the key subsystems relevant to cellular network monitoring, how to capture and interpret network-related debug messages, and practical examples for monitoring network parameters, signal quality, and cellular protocol operations.

For information about using the tool for reverse engineering, see [Reverse Engineering](#4.1). For IMSI catcher detection, see [IMSI Catcher Detection](#4.2).

## Overview of Network Monitoring Capabilities

The QC Debug Monitor tool provides extensive visibility into the cellular network operations of Qualcomm modems. By capturing and analyzing debug messages from various subsystems, users can monitor network parameters, signal quality, connection status, and protocol operations in real-time.

```mermaid
flowchart TD
    subgraph "Network Monitoring Capabilities"
        A["Signal Quality Monitoring"] --> A1["RSSI Measurements"]
        A --> A2["Signal Strength Indicators"]
        
        B["Cell Information"] --> B1["Serving Cell Parameters"]
        B --> B2["Neighboring Cells"]
        
        C["Protocol Operations"] --> C1["RRC State Transitions"]
        C --> C2["Security/Encryption"]
        C --> C3["PDCP/RLC Operations"]
        
        D["Connection Management"] --> D1["PDN Connectivity"]
        D --> D2["AT Command Responses"]
    end
```

Sources: [README.MD:94-123]()

## Key Subsystems for Network Monitoring

The following subsystems are particularly useful for network monitoring:

| Subsystem ID | Description | Primary Use in Network Monitoring |
|--------------|-------------|-----------------------------------|
| 0x0005 | RSSI Measurements | Monitor signal strength and quality |
| 0x000e | RF Transceiver Control | Track RF parameters and configurations |
| 0x251d | LTE RRC Layer | Monitor RRC state transitions and cell selection |
| 0x251c | LTE Security/Encryption | Observe security procedures |
| 0x2525 | LTE Serving Cell Measurement | Track serving cell parameters |
| 0x2521/0x2522 | LTE RLC (Up/Downlink) | Monitor radio link control operations |
| 0x2523/0x2524 | LTE PDCP (Up/Downlink) | Track packet data convergence protocol |
| 0x13a1 | PDN Connectivity | Monitor data connection establishment |

Sources: [README.MD:94-123]()

## Signal Quality Monitoring

One of the primary uses of the QC Debug Monitor for network monitoring is tracking signal quality parameters. The RSSI subsystem (0x0005) provides detailed information about signal strength measurements.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Tool as "QC Debug Monitor"
    participant Modem as "Qualcomm Modem"
    participant Network as "Cellular Network"
    
    User->>Tool: Start monitoring RSSI (0x0005)
    Tool->>Modem: Enable RSSI subsystem logging
    Network->>Modem: Signal transmission
    Modem->>Tool: RSSI measurements
    Tool->>User: Display/log signal strength data
```

Example command to monitor signal quality:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s 0x0005 -o signal_quality.log
```

This command captures only RSSI-related messages, making it easier to focus on signal quality without the noise of other subsystems.

Sources: [README.MD:95](), [README.MD:143-144]()

## LTE Protocol Stack Monitoring

For more comprehensive network monitoring, you can observe the LTE protocol stack operations by monitoring multiple related subsystems simultaneously.

```mermaid
graph TD
    subgraph "LTE Protocol Stack Monitoring"
        RRC["RRC (0x251d)"]
        SEC["Security (0x251c)"]
        PDCP_UL["PDCP Uplink (0x2523)"]
        PDCP_DL["PDCP Downlink (0x2524)"]
        RLC_UL["RLC Uplink (0x2521)"]
        RLC_DL["RLC Downlink (0x2522)"]
        MEAS["Cell Measurement (0x2525)"]
        
        RRC --- SEC
        RRC --- MEAS
        RRC --- PDCP_UL
        RRC --- PDCP_DL
        PDCP_UL --- RLC_UL
        PDCP_DL --- RLC_DL
    end
```

Example command to monitor the complete LTE protocol stack:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x251c:0x2525" -u ./lte_logs
```

This command captures messages from all LTE protocol-related subsystems (from 0x251c to 0x2525) and organizes them into separate files for easier analysis.

Sources: [README.MD:111-123](), [README.MD:147-149]()

## Practical Network Monitoring Scenarios

### Scenario 1: Basic Network Quality Assessment

To perform basic network quality assessment, focus on the RSSI subsystem and cell measurement subsystem:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x2525" -o network_quality.log
```

This captures signal strength measurements and serving cell parameters, providing a comprehensive view of network quality.

### Scenario 2: Comprehensive Network Analysis

For detailed network analysis, monitor all relevant subsystems:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x000e 0x251c:0x2525 0x13a1" -u ./network_analysis
```

This captures data from signal strength, RF control, all LTE protocol layers, and PDN connectivity subsystems, providing a complete picture of network operations.

### Scenario 3: Continuous Network Monitoring

For long-term network monitoring, run the tool as a daemon:

```
sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -s "0x0005 0x251d 0x2525" -u ./network_logs --daemon
```

This runs the monitoring process in the background, continuously logging network parameters to separate files in the specified directory.

Sources: [README.MD:40-42](), [README.MD:126-150]()

## Interpreting Network Monitoring Data

### Signal Strength Messages

The RSSI subsystem (0x0005) provides messages in the following format:

```
[SSID: 0x0005] RSSI: -85 dBm, RSRP: -105 dBm, RSRQ: -12 dB, SINR: 5.2 dB
```

Key parameters to monitor:
- RSSI (Received Signal Strength Indicator): Overall received power
- RSRP (Reference Signal Received Power): Power of reference signals
- RSRQ (Reference Signal Received Quality): Quality of reference signals
- SINR (Signal to Interference plus Noise Ratio): Signal quality metric

### RRC State Messages

The LTE RRC subsystem (0x251d) provides messages about RRC state transitions:

```
[SSID: 0x251d] RRC state change: RRC_IDLE -> RRC_CONNECTED
[SSID: 0x251d] Cell selection: EARFCN 3400, PCI 42, RSRP -98 dBm
```

These messages indicate changes in the Radio Resource Control state and cell selection/reselection events.

### Cell Measurement Messages

The serving cell measurement subsystem (0x2525) provides detailed information about the current serving cell:

```
[SSID: 0x2525] Serving cell: EARFCN 3400 (Band 7, 2685 MHz), PCI 42, TAC 10
[SSID: 0x2525] Measurement report: RSRP -98 dBm, RSRQ -10 dB
```

These messages provide information about the current serving cell's frequency, physical cell ID, tracking area code, and measurement reports.

Sources: [README.MD:89-90](), [README.MD:94-123]()

## Network Monitoring Data Flow

```mermaid
flowchart LR
    subgraph "Network Monitoring Data Flow"
        A["Cellular Network"] -->|"RF Signals"| B["Qualcomm Modem"]
        B -->|"DIAG Protocol"| C["DiagSerial"]
        C -->|"Raw Packets"| D["DiagProt"]
        D -->|"Decoded Messages"| E["DiagLogger"]
        E -->|"Filtered by Subsystem"| F["Log Files"]
        
        subgraph "Key Network Subsystems"
            G1["RSSI (0x0005)"]
            G2["RF Control (0x000e)"]
            G3["RRC (0x251d)"]
            G4["Cell Measurement (0x2525)"]
        end
        
        B --- G1
        B --- G2
        B --- G3
        B --- G4
    end
```

Sources: [README.MD:6-10](), [README.MD:94-123]()

## Best Practices for Network Monitoring

1. **Focus on relevant subsystems**: For network monitoring, focus on subsystems 0x0005 (RSSI), 0x000e (RF), 0x251d (RRC), and 0x2525 (Cell Measurement) to reduce noise.

2. **Use separate log files**: Use the `-u` option to create separate log files for each subsystem, making analysis easier.

3. **Decode terse messages**: Always use a hash database with the `-a` option to decode terse messages, as many network-related messages use the terse format.

4. **Continuous monitoring**: For detecting intermittent issues, use the `--daemon` option to run the tool in the background for extended periods.

5. **Combine with other tools**: Use the output logs with other analysis tools or scripts to extract trends and patterns in network behavior.

Sources: [README.MD:40-46](), [README.MD:126-150]()

## Conclusion

The QC Debug Monitor tool provides powerful capabilities for monitoring cellular network operations through Qualcomm modems. By capturing and analyzing debug messages from various subsystems, users can gain deep insights into network parameters, signal quality, and protocol operations. This information is valuable for network troubleshooting, performance optimization, and research purposes.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [qc_debug_monitor.py](qc_debug_monitor.py)

</details>



This page provides solutions for common issues encountered when using the QC Debug Monitor tool. For information about installation and setup, see [Installation and Setup](#1.1). For command-line interface details, see [Command-Line Interface](#1.2).

## Common Connection Issues

When connecting to Qualcomm modems via the DIAG protocol, several issues may arise that prevent proper communication.

### Serial Port Access Problems

```mermaid
flowchart TD
    Start["Connection Attempt"] --> Check1{"Serial Port\nAccessible?"}
    Check1 -->|No| Permission["Permission Denied\n(Error 13)"]
    Check1 -->|Yes| Check2{"Correct\nDevice Path?"}
    Check2 -->|No| NoDevice["Device Not Found\n(Error 2)"]
    Check2 -->|Yes| Check3{"Correct\nBaudrate?"}
    Check3 -->|No| Timeout["Command Timeout\n(VERNO_F reply timeout)"]
    Check3 -->|Yes| Success["Successful Connection\n[+] Device model: xxx\n[+] Revision: xxx"]
    
    Permission --> Fix1["Run with sudo or\nadd user to dialout group"]
    NoDevice --> Fix2["Check device path with\nls /dev/tty*"]
    Timeout --> Fix3["Try different baudrate\n(-b option)"]
```

Sources: [qc_debug_monitor.py:140-162](), [qc_debug_monitor.py:297-318]()

#### Permission Issues
- **Symptom**: "Permission denied" error when opening the serial port
- **Solution**: Run the tool with sudo privileges or add your user to the dialout group:
  ```bash
  sudo usermod -a -G dialout $USER
  ```
  (Requires logout/login to take effect)

#### Device Path Issues
- **Symptom**: "No such file or directory" error
- **Solution**: Verify the correct device path using:
  ```bash
  ls /dev/tty*
  ```
  Common paths include `/dev/ttyUSB0`, `/dev/ttyACM0`, or `/dev/ttyHS0` depending on your hardware

#### Baudrate Issues
- **Symptom**: "VERNO_F reply timeout" error
- **Solution**: Try different baudrates with the `-b` option. The default is 115200, but some modems use different rates:
  ```bash
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -b 9600
  ```

Sources: [qc_debug_monitor.py:297-318](), [README.MD:24-26]()

## Message Decoding Issues

### Terse Message Problems

```mermaid
flowchart TD
    Start["Terse Message Received"] --> Check1{"Hash DB\nSpecified?"}
    Check1 -->|No| NoHashDB["Terse Messages\nNot Decoded"]
    Check1 -->|Yes| Check2{"Hash Found\nin Database?"}
    Check2 -->|No| NotFound["Hash Not Found\nMessage Not Decoded"]
    Check2 -->|Yes| Check3{"Format String\nError?"}
    Check3 -->|Yes| FormatError["EXT_MSG_TERSE_F format\nstring error"]
    Check3 -->|No| Success["Successfully Decoded\nTerse Message"]
    
    NoHashDB --> Fix1["Use -a option with\nhash database file"]
    NotFound --> Fix2["Update hash database\nor use -t to show raw hashes"]
    FormatError --> Fix3["Check hash database\nfor correct format strings"]
```

Sources: [qc_debug_monitor.py:605-631](), [qc_debug_monitor.py:633-645]()

#### Missing Hash Database
- **Symptom**: Terse messages not appearing in output
- **Solution**: Download the hash database file and specify it with the `-a` option:
  ```bash
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt
  ```
  The hash database can be downloaded from the link in the README.

#### Hash Not Found
- **Symptom**: Some terse messages still not decoded
- **Solution**: Use the `-t` option to show undecoded terse messages:
  ```bash
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -t
  ```
  This will display raw hash values and arguments for messages not found in the database.

#### Format String Errors
- **Symptom**: Error messages like "EXT_MSG_TERSE_F format string error"
- **Solution**: This indicates an issue with the format string in the hash database. Check if the hash database entry has the correct number of format specifiers for the arguments provided.

Sources: [qc_debug_monitor.py:605-631](), [README.MD:36-46]()

## Subsystem Filtering Issues

### Missing Subsystem Messages

```mermaid
flowchart TD
    Start["Debug Messages"] --> Check1{"Subsystem Filter\nSpecified?"}
    Check1 -->|Yes| Check2{"Correct SSID\nFormat?"}
    Check1 -->|No| AllMessages["All Known Subsystems\nMessages Displayed"]
    Check2 -->|No| FormatError["Bad subsystems list\nerror"]
    Check2 -->|Yes| Check3{"SSID Range\nValid?"}
    Check3 -->|No| NoMessages["No Messages\nDisplayed"]
    Check3 -->|Yes| FilteredMessages["Filtered Subsystem\nMessages Displayed"]
    
    FormatError --> Fix1["Use correct format:\n0xXXXX or 0xXXXX:0xYYYY"]
    NoMessages --> Fix2["Use --find-subsystems\nto discover valid SSIDs"]
```

Sources: [qc_debug_monitor.py:819-848](), [qc_debug_monitor.py:480-528]()

#### Incorrect Subsystem Format
- **Symptom**: "Bad subsystems list" error
- **Solution**: Use the correct format for specifying subsystems:
  ```bash
  # Single subsystem
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -s 0x251d
  
  # Range of subsystems
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -s "0x251c:0x25e4"
  
  # Multiple ranges
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -s "0x1388:0x1450 0x251c:0x25e4"
  ```

#### No Messages for Specified Subsystem
- **Symptom**: No messages displayed despite specifying subsystems
- **Solution**: The specified subsystem ID might not be valid for your modem. Use the `--find-subsystems` option to discover valid subsystem IDs:
  ```bash
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 --find-subsystems
  ```
  Then use the discovered ranges with the `-s` option.

Sources: [qc_debug_monitor.py:480-528](), [README.MD:57-85]()

## Output and Logging Issues

### File Output Problems

```mermaid
sequenceDiagram
    participant User as "User"
    participant QCM as "QC Debug Monitor"
    participant OS as "Operating System"
    participant Files as "Log Files"
    
    User->>QCM: Start with -o option
    QCM->>OS: Check if file exists
    OS-->>QCM: File exists status
    alt File exists
        QCM->>OS: Delete old file
        QCM->>OS: Create new file
    else File doesn't exist
        QCM->>OS: Create new file
    end
    QCM->>Files: Write log messages
    
    User->>QCM: Start with -u option
    QCM->>OS: Check if directory exists
    alt Directory doesn't exist
        QCM->>User: Error: Directory not found
    else Directory exists
        QCM->>Files: Create separate files per subsystem
        QCM->>Files: Write subsystem-specific logs
    end
```

Sources: [qc_debug_monitor.py:240-254](), [qc_debug_monitor.py:546-566]()

#### Output File Permission Issues
- **Symptom**: Unable to write to output file
- **Solution**: Ensure you have write permissions for the specified output file path:
  ```bash
  # Check if directory is writable
  touch /path/to/directory/test && rm /path/to/directory/test
  
  # If not, change permissions or use a different location
  sudo chmod 755 /path/to/directory
  ```

#### Output Directory Issues
- **Symptom**: No subsystem-specific log files created
- **Solution**: Ensure the specified output directory exists and is writable:
  ```bash
  # Create directory if it doesn't exist
  mkdir -p /path/to/output/dir
  
  # Set appropriate permissions
  chmod 755 /path/to/output/dir
  ```

Sources: [qc_debug_monitor.py:546-566](), [README.MD:28-30]()

## Background Process Issues

```mermaid
stateDiagram-v2
    [*] --> Running: Start with --daemon
    Running --> Stopped: Use --stop
    Running --> Orphaned: Abnormal termination
    Stopped --> [*]
    Orphaned --> CleanupNeeded
    CleanupNeeded --> [*]: Delete PID file
    
    note right of Running
        PID stored in temp file
    end note
    
    note right of Orphaned
        PID file exists but
        process not running
    end note
```

Sources: [qc_debug_monitor.py:705-764](), [qc_debug_monitor.py:55-100]()

### Daemon Mode Problems
- **Symptom**: Unable to start in daemon mode
- **Solution**: Ensure you have permissions to write to the temporary directory:
  ```bash
  # Check if temp directory is writable
  touch /tmp/test && rm /tmp/test
  ```

### Stopping Background Process
- **Symptom**: "Background process is not running" message when using `--stop`
- **Solution**: The PID file might be missing or the process might have terminated abnormally. Check if the process is still running:
  ```bash
  # Find QC Debug Monitor processes
  ps aux | grep qc_debug_monitor
  
  # If process exists but --stop doesn't work, kill manually
  kill -INT <pid>
  
  # Clean up orphaned PID file
  rm /tmp/diag_msg.pid
  ```

Sources: [qc_debug_monitor.py:705-764](), [README.MD:40-42]()

## Performance and Resource Issues

### High CPU Usage

- **Symptom**: The tool consumes excessive CPU resources
- **Solution**: This is often due to a high volume of debug messages. Try filtering to specific subsystems of interest:
  ```bash
  # Example: Monitor only LTE RRC messages
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -s 0x251d
  ```

### Memory Usage Growth

- **Symptom**: The tool's memory usage grows over time
- **Solution**: This can happen when capturing a large volume of messages. Consider:
  1. Using output files instead of keeping everything in memory
  2. Running for shorter periods
  3. Filtering to specific subsystems

Sources: [qc_debug_monitor.py:819-848](), [README.MD:34-35]()

## Troubleshooting Diagram

```mermaid
flowchart TD
    Start["Start QC Debug Monitor"] --> Connection{"Connection\nIssues?"}
    Connection -->|Yes| ConnectionFix["Check Serial Port\nPermissions & Settings"]
    Connection -->|No| Decoding{"Message Decoding\nIssues?"}
    
    Decoding -->|Yes| DecodingCheck{"Terse Messages?"}
    Decoding -->|No| Subsystems{"Subsystem\nFiltering Issues?"}
    
    DecodingCheck -->|Yes| TerseHashDB["Check Hash DB\n(-a option)"]
    DecodingCheck -->|No| RegularMsg["Check Message\nFormat Handling"]
    
    Subsystems -->|Yes| SubsystemCheck{"No Messages\nfor Subsystem?"}
    Subsystems -->|No| Output{"Output\nIssues?"}
    
    SubsystemCheck --> FindSubsystems["Run --find-subsystems\nto discover valid SSIDs"]
    
    Output -->|Yes| OutputCheck{"File or Directory\nIssues?"}
    Output -->|No| Background{"Background\nProcess Issues?"}
    
    OutputCheck --> OutputPermissions["Check File/Directory\nPermissions"]
    
    Background -->|Yes| BackgroundCheck{"Can't Stop\nDaemon?"}
    Background -->|No| Performance{"Performance\nIssues?"}
    
    BackgroundCheck --> ManualKill["Check Process List\nand Kill Manually"]
    
    Performance --> FilterSubsystems["Filter Specific\nSubsystems"]
```

Sources: [qc_debug_monitor.py:140-162](), [qc_debug_monitor.py:605-631](), [qc_debug_monitor.py:480-528](), [qc_debug_monitor.py:546-566](), [qc_debug_monitor.py:705-764]()

## Error Messages Reference Table

| Error Message | Possible Cause | Solution |
|---------------|----------------|----------|
| `Permission denied` | Insufficient permissions to access serial port | Run with sudo or add user to dialout group |
| `No such file or directory` | Incorrect device path | Check available devices with `ls /dev/tty*` |
| `VERNO_F reply timeout` | Wrong baudrate or device not responding | Try different baudrate with `-b` option |
| `EXT_MSG_F format string error` | Issue with regular message format | Internal firmware issue, can't be fixed by user |
| `EXT_MSG_TERSE_F format string error` | Issue with terse message format in hash DB | Check hash database for correct format strings |
| `Bad subsystems list` | Incorrect syntax for subsystem specification | Use correct format: `0xXXXX` or `0xXXXX:0xYYYY` |
| `Bad diag packet control sum` | Corrupted data received from modem | Check physical connection, try reconnecting |
| `Unknown command` | Unexpected command code from modem | Modem firmware might be incompatible |
| `Background process is not running` | No PID file found or process terminated | Check if process is running with `ps` |

Sources: [qc_debug_monitor.py:297-318](), [qc_debug_monitor.py:369-376](), [qc_debug_monitor.py:617-621](), [qc_debug_monitor.py:819-848](), [qc_debug_monitor.py:442-446](), [qc_debug_monitor.py:463-465](), [qc_debug_monitor.py:705-764]()

## Debugging the Debugger

When the QC Debug Monitor itself is not working as expected, you can add additional debugging:

1. **Check Serial Communication**: Use a tool like `minicom` or `screen` to verify the serial port is working:
   ```bash
   minicom -D /dev/ttyUSB0 -b 115200
   ```

2. **Inspect Raw Data**: Modify the code to print raw data received from the serial port by adding debug prints in the `do_receive` method.

3. **Check System Logs**: Look for USB or serial port errors:
   ```bash
   dmesg | grep tty
   ```

4. **Verify USB Connection**: If using a USB modem, check if it's properly recognized:
   ```bash
   lsusb
   ```

Sources: [qc_debug_monitor.py:400-420]()