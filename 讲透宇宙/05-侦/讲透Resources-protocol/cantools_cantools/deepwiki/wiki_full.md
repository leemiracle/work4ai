# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/index.rst](docs/index.rst)

</details>



This document provides a comprehensive introduction to the CANtools Python library, explaining its purpose, key features, and architectural components. CANtools is a Python 3 library for working with Controller Area Network (CAN) bus data, offering a rich set of functionality for automotive and embedded systems developers.

For installation instructions, see [Installation & Setup](#1.1), and for basic usage examples, see [Basic Usage](#1.2).

Sources: [README.rst:4-26]()

## What is CANtools?

CANtools is a Python library that provides tools for working with CAN bus systems. It focuses on parsing CAN database files, encoding and decoding CAN messages, monitoring CAN bus traffic, and generating C code for embedded applications. The library supports multiple standard CAN database formats, making it versatile for various automotive and industrial applications.

Key capabilities include:
- Parsing CAN database formats (DBC, KCD, SYM, ARXML, and CDD)
- Encoding and decoding CAN messages
- Supporting simple and extended signal multiplexing
- Processing diagnostic data
- Decoding candump output
- Testing CAN nodes
- Generating C source code
- Monitoring CAN bus traffic
- Creating graphical plots of CAN signals

Sources: [README.rst:6-26]()

## System Architecture

### Core Components Diagram

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface"]
    User --> API["Python API"]
    
    CLI --> DB_Load["database.load_file()"]
    CLI --> Monitor["monitor subcommand"]
    CLI --> Plot["plot subcommand"]
    CLI --> Decode["decode subcommand"]
    CLI --> CodeGen["generate_c_source subcommand"]
    CLI --> Convert["convert subcommand"]
    CLI --> Dump["dump subcommand"]
    
    API --> DB_Load
    API --> MsgEncode["Message.encode()"]
    API --> MsgDecode["Database.decode_message()"]
    API --> Tester["Tester class"]
    
    DB_Load --> DBC["DBC Parser"]
    DB_Load --> KCD["KCD Parser"]
    DB_Load --> SYM["SYM Parser"]
    DB_Load --> ARXML["ARXML Parser"]
    DB_Load --> CDD["CDD Parser"]
```

This diagram shows how users interact with CANtools through either the Command Line Interface (CLI) or the Python API. The CLI provides various subcommands for specific tasks, while the API offers programmatic access to the library's functionality.

Sources: [README.rst:38-81](), [README.rst:84-390]()

### Database Handling System

```mermaid
graph LR
    LoadFile["database.load_file()"] --> Format{"Format Detection"}
    LoadString["database.load_string()"] --> Format
    
    Format -->|DBC| DBCParser["dbc.load()"]
    Format -->|KCD| KCDParser["kcd.load()"]
    Format -->|SYM| SYMParser["sym.load()"]
    Format -->|ARXML| ARXMLParser["arxml.load()"]
    Format -->|CDD| CDDParser["cdd.load()"]
    
    DBCParser --> DB["can.Database"]
    KCDParser --> DB
    SYMParser --> DB
    ARXMLParser --> DB
    CDDParser --> DiagDB["diagnostics.Database"]
    
    DB --> Messages["can.Message objects"]
    DB --> Signals["can.Signal objects"]
    DB --> Nodes["can.Node objects"]
    
    DB --> DumpFile["database.dump_file()"]
    DB --> DumpString["database.dump_string()"]
```

The database system handles multiple file formats and maintains a unified internal representation. The `Database` class serves as the central container for messages, signals, and nodes.

Sources: [docs/index.rst:17-24](), [docs/index.rst:25-32]()

## Usage Modes

CANtools can be used in two primary ways:

### 1. Python API

The Python API allows developers to integrate CANtools into their Python applications. Here's a simplified workflow:

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant DB as "cantools.database"
    participant Msg as "can.Message"
    participant Bus as "CAN Bus (python-can)"
    
    App->>DB: load_file('example.dbc')
    DB-->>App: Database object
    App->>DB: get_message_by_name('ExampleMessage')
    DB-->>App: Message object
    App->>Msg: encode({'Signal1': value, ...})
    Msg-->>App: Encoded bytes
    App->>Bus: Send encoded message
    Bus-->>App: Receive message
    App->>DB: decode_message(msg.arbitration_id, msg.data)
    DB-->>App: Decoded signals dictionary
```

Key APIs include:
- `database.load_file()` - Load a CAN database from a file
- `database.load_string()` - Load a CAN database from a string
- `Database.get_message_by_name()` - Get a message by its name
- `Database.get_message_by_frame_id()` - Get a message by its frame ID
- `Message.encode()` - Encode a message
- `Database.decode_message()` - Decode a message

Sources: [README.rst:38-81](), [docs/index.rst:17-32]()

### 2. Command Line Interface

CANtools provides a rich command line interface with several subcommands:

```mermaid
graph TD
    CLI["cantools CLI"] --> Decode["decode: Decode CAN frames"]
    CLI --> Plot["plot: Visualize CAN data"]
    CLI --> Dump["dump: Human-readable format"]
    CLI --> List["list: Database information"]
    CLI --> GenC["generate_c_source: C code generation"]
    CLI --> Monitor["monitor: CAN bus traffic viewer"]
    
    Decode --> DecodedOutput["Human-readable signal values"]
    Plot --> GraphicalOutput["Matplotlib visualization"]
    Dump --> TextOutput["Text representation of database"]
    List --> ParseableOutput["Shell-parseable output"]
    GenC --> CCode[".c and .h files"]
    Monitor --> TUI["Text-based UI"]
```

Key command line tools:
- `decode` - Decode CAN frames captured with candump
- `plot` - Visualize CAN bus data using matplotlib
- `dump` - Dump database in a human-readable format
- `list` - List database information in a shell-parseable format
- `generate_c_source` - Generate C source code from a database
- `monitor` - Monitor CAN bus traffic in a text-based UI

Sources: [README.rst:84-390]()

## Message Encoding and Decoding

```mermaid
graph LR
    DB["can.Database"] --> GetMsg["get_message_by_name()"]
    GetMsg --> Msg["can.Message"]
    
    Msg --> Encode["encode()"]
    DataDict["Signal Values Dict"] --> Encode
    Encode --> RawData["Raw Bytes"]
    
    RawData --> Decode["decode()"]
    Decode --> DecodedData["Decoded Values"]
    
    DB --> EncodeMsg["encode_message()"]
    DataDict --> EncodeMsg
    MsgName["Message Name"] --> EncodeMsg
    EncodeMsg --> RawData
    
    DB --> DecodeMsg["decode_message()"]
    RawData --> DecodeMsg
    MsgID["Frame ID"] --> DecodeMsg
    DecodeMsg --> DecodedData
```

CANtools provides comprehensive support for encoding and decoding CAN messages, including:
- Regular (non-multiplexed) messages
- Multiplexed messages where signals depend on a multiplexer value
- Container messages that contain other messages
- Security features like SecOC and E2E protection

Sources: [README.rst:58-79]()

## C Code Generation

```mermaid
graph TD
    DB["can.Database"] --> CodeGen["generate_c_source()"]
    
    Options["Options"] --> CodeGen
    BitFields["--bit-fields"] --> Options
    Node["--node"] --> Options
    DBName["--database-name"] --> Options
    GenFuzz["--generate-fuzzer"] --> Options
    UseFloat["--use-float"] --> Options
    NoFloat["--no-floating-point-numbers"] --> Options
    
    CodeGen --> HFile[".h Header File"]
    CodeGen --> CFile[".c Source File"]
    
    HFile --> Defines["Frame IDs & Constants"]
    HFile --> Structs["Message Structs"]
    HFile --> FnDecl["Function Declarations"]
    
    CFile --> Pack["Pack Functions"]
    CFile --> Unpack["Unpack Functions"]
    CFile --> Init["Init Functions"]
    CFile --> EncDec["Encode/Decode Functions"]
```

The C code generation feature allows embedded developers to generate C source code from a CAN database. The generated code includes:
- Message structures
- Pack and unpack functions
- Signal encode and decode functions
- Frame ID, length, type, and cycle time defines
- Signal choices defines

Various options are available to customize the generated code, such as using bit fields, targeting specific nodes, and configuring floating-point number handling.

Sources: [README.rst:282-356]()

## Supported Database Formats

CANtools supports multiple file formats for CAN databases:

| Format | Description | Extension |
|--------|-------------|-----------|
| DBC    | Vector CANdb format, the most common format | .dbc |
| KCD    | KAYAK CAN Definition | .kcd |
| SYM    | Vector CANdb++ Symbol File | .sym |
| ARXML  | AUTOSAR XML (versions 3 and 4) | .arxml |
| CDD    | Diagnostic data | .cdd |

Each format has its own parser that converts the format-specific data into CANtools' unified internal representation, allowing seamless conversion between formats.

For details about specific formats, see:
- [DBC Format](#2.1.1)
- [KCD Format](#2.1.2)
- [SYM Format](#2.1.3)
- [ARXML Format](#2.1.4)
- [Diagnostics (CDD)](#2.1.5)

Sources: [README.rst:8]()

## Advanced Features

CANtools includes several advanced features:

1. **Node Testing**: The `Tester` class allows for functional testing of CAN nodes.

2. **Visualization**: The `plot` command creates graphical representations of CAN bus data using matplotlib.

3. **Bus Monitoring**: The `monitor` command provides a real-time view of CAN bus traffic in a text-based user interface.

4. **Security Features**: Support for SecOC (Secure OnBoard Communication) and E2E (End-to-End) protection.

5. **Database Caching**: Improves performance by caching parsed database information.

These advanced features are covered in more detail in dedicated wiki sections:
- For testing, see [CAN Bus Testing](#6)
- For security features, see [Security Features](#7.1)
- For database caching, see [Database Caching](#7.3)

Sources: [README.rst:18-24](), [README.rst:122-182](), [README.rst:368-390]()

## Getting Started

To get started with CANtools, see:
- [Installation & Setup](#1.1) for installation instructions
- [Basic Usage](#1.2) for simple examples
- [Database Handling](#2) for working with CAN databases
- [Message Encoding & Decoding](#3) for encoding and decoding messages
- [Command Line Interface](#4) for using the command line tools

Sources: [README.rst:30-79]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonpackage.yml](.github/workflows/pythonpackage.yml)
- [LICENSE](LICENSE)
- [README.rst](README.rst)
- [docs/conf.py](docs/conf.py)
- [pyproject.toml](pyproject.toml)
- [src/cantools/__init__.py](src/cantools/__init__.py)
- [src/cantools/database/__init__.py](src/cantools/database/__init__.py)
- [src/cantools/database/diagnostics/database.py](src/cantools/database/diagnostics/database.py)
- [tox.ini](tox.ini)

</details>



This page provides instructions for installing CANtools and setting up a development environment. For information about using CANtools after installation, see [Basic Usage](#1.2).

## System Requirements

Before installing CANtools, ensure your system meets the following requirements:

- **Python**: Version 3.9 or higher (tested up to Python 3.13)
- **Operating Systems**: Linux, Windows, or macOS
- **Optional**: For plotting features, a system capable of running matplotlib

Sources: [pyproject.toml:12-12](), [.github/workflows/pythonpackage.yml:13-35]()

## Installation Methods

### Basic Installation

The simplest way to install CANtools is using pip:

```bash
python3 -m pip install cantools
```

This installs the core functionality, which includes database parsing, message encoding/decoding, and the command-line interface.

Sources: [README.rst:33-35]()

### Optional Components

CANtools offers optional components that can be installed based on your needs:

#### Plot Support

To enable visualization features (the `plot` subcommand), install with the plot extra:

```bash
python3 -m pip install cantools[plot]
```

#### Windows Terminal Support

For Windows users who need curses support (required for the monitor subcommand):

```bash
python3 -m pip install cantools[windows-all]
```

#### Development Environment

For contributors who want to develop CANtools:

```bash
python3 -m pip install -e .[dev]
```

Sources: [README.rst:193-195](), [README.rst:395-401](), [pyproject.toml:38-48]()

## Installation Architecture

The following diagram illustrates the components installed with CANtools and how they relate to each other:

```mermaid
flowchart TB
    subgraph "Core Installation"
        direction TB
        CLI["Command Line Interface"]
        API["Python API"]
        DB["Database Handling"]
        MsgCodec["Message Encoding/Decoding"]
        
        CLI --- API
        API --- DB
        API --- MsgCodec
    end
    
    subgraph "Dependencies"
        direction TB
        bitstruct["bitstruct"]
        pythoncan["python-can"]
        textparser["textparser"]
        diskcache["diskcache"]
        argparse["argparse_addons"]
        crccheck["crccheck"]
        
        DB --> textparser
        DB --> diskcache
        MsgCodec --> bitstruct
        MsgCodec --> crccheck
        CLI --> argparse
        API --> pythoncan
    end
    
    subgraph "Optional Components"
        direction TB
        matplotlib["matplotlib (Plot)"]
        wincurses["windows-curses (Windows Only)"]
        devtools["Development Tools (mypy, ruff, tox)"]
        
        CLI -.- matplotlib
        CLI -.- wincurses
        devtools -.- API
        devtools -.- CLI
    end
```

Sources: [pyproject.toml:25-48]()

## Verifying Installation

After installation, verify that CANtools is installed correctly by checking the version:

```bash
python3 -m cantools --version
```

You should see the version number of CANtools displayed.

Sources: [src/cantools/__init__.py:65-68]()

## Initial Setup

### Import CANtools in Python

To use CANtools as a Python library:

```python
import cantools
```

For specific components, you can import them directly:

```python
from cantools import database, tester, j1939
```

### Basic Configuration

CANtools has minimal configuration requirements. The main configuration options include:

#### Environment Variables

- `CANTOOLS_CACHE_DIR`: Optional path to cache parsed databases for faster loading times

```bash
# Example: Enable caching
export CANTOOLS_CACHE_DIR="/path/to/cache"
```

Sources: [src/cantools/database/__init__.py:130-137](), [src/cantools/database/__init__.py:158]()

## Setup Scenarios

The following diagram shows common setup paths for different use cases:

```mermaid
flowchart TD
    start["Install CANtools"] --> decision1{"What's your use case?"}
    
    decision1 -->|"CAN Database Parsing"| basic["Basic Installation"]
    decision1 -->|"CAN Bus Monitoring"| monitor["Basic Installation"]
    decision1 -->|"Data Visualization"| plot["Install with [plot]"]
    decision1 -->|"Windows Terminal UI"| windows["Install with [windows-all]"]
    decision1 -->|"Development"| dev["Install with [dev]"]
    
    basic --> verify["Verify installation"]
    monitor --> verify
    plot --> verify
    windows --> verify
    dev --> verify
    
    verify --> python_use["Import in Python projects\nimport cantools"]
    verify --> cli_use["Use CLI\npython -m cantools"]
    
    python_use --> load_db["Load a CAN database\ndb = cantools.database.load_file('file.dbc')"]
    cli_use --> decode["Decode CAN frames\ncantools decode file.dbc"]
```

Sources: [README.rst:41-80](), [README.rst:86-120]()

## Dependencies

CANtools relies on the following Python packages:

| Package | Purpose | Required |
|---------|---------|----------|
| bitstruct | Bit-level data packing/unpacking | Yes |
| python-can | CAN bus interface | Yes |
| textparser | Parsing text formats | Yes |
| diskcache | Database caching | Yes |
| argparse_addons | Command-line argument handling | Yes |
| crccheck | CRC calculation | Yes |
| matplotlib | Plotting and visualization | No (Optional) |
| windows-curses | Terminal UI on Windows | No (Windows only) |
| mypy, ruff, tox | Development tools | No (Development only) |

Sources: [pyproject.toml:25-48]()

## Python Version Compatibility

CANtools is tested with the following Python versions:

- Python 3.9
- Python 3.10
- Python 3.11
- Python 3.12
- Python 3.13
- PyPy 3.10 (except on Windows)

Sources: [.github/workflows/pythonpackage.yml:13-38]()

## Troubleshooting Installation Issues

### ImportError for Optional Components

If you encounter an ImportError related to matplotlib when using the plot command:

```
error: Command "plot" is unavailable: "No module named 'matplotlib'"
```

Install the plotting dependencies:

```bash
python3 -m pip install cantools[plot]
```

### Windows Terminal Issues

If you encounter issues with the monitor command on Windows:

```
error: No module named '_curses'
```

Install the Windows curses support:

```bash
python3 -m pip install cantools[windows-all]
```

Sources: [src/cantools/__init__.py:47-55]()

## License Information

CANtools is licensed under the MIT License, which allows for free use, modification, and distribution.

Sources: [LICENSE:1-22]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [tests/test_database.py](tests/test_database.py)

</details>



This page provides a quick start guide for using the cantools library. We'll cover the fundamental operations: loading CAN databases, inspecting messages and signals, and encoding/decoding CAN messages. For command line interface usage, see [Command Line Interface](#4).

## Loading CAN Databases

The first step in working with cantools is loading a CAN database file. The library supports multiple formats including DBC, KCD, SYM, ARXML, and CDD.

```python
import cantools

# Load a database from a file
db = cantools.database.load_file('path/to/file.dbc')

# Alternatively, load from a string
db_string = """VERSION "1.0"

NS_ :
    NS_DESC_
    CM_
    BA_DEF_
    BA_
    VAL_
    CAT_DEF_
    CAT_
    FILTER
    BA_DEF_DEF_
    EV_DATA_
    ENVVAR_DATA_
    SGTYPE_
    SGTYPE_VAL_
    BA_DEF_SGTYPE_
    BA_SGTYPE_
    SIG_TYPE_REF_
    VAL_TABLE_
    SIG_GROUP_
    SIG_VALTYPE_
    SIGTYPE_VALTYPE_

BS_:

BU_: PCM1

BO_ 496 ExampleMessage: 8 PCM1
 SG_ Enable : 7|1@0+ (1,0) [0|0] "" Vector__XXX
 SG_ AverageRadius : 6|6@0+ (0.1,0) [0|5] "m" Vector__XXX
 SG_ Temperature : 0|12@0- (0.01,250) [229.53|270.47] "degK" Vector__XXX

CM_ BO_ 496 "Example message used as template in MotoHawk models.";
VAL_ 496 Enable 0 "Disabled" 1 "Enabled";
"""
db = cantools.database.load_string(db_string)
```

Sources: [README.rst:42-52]()

## Database Structure

Here's a diagram showing the key components of a database and their relationships:

```mermaid
graph TD
    subgraph "Database Structure"
        DB["Database Object"]
        MSG["Message Objects"]
        SIG["Signal Objects"]
        NOD["Node Objects"]
        BUS["Bus Objects"]
        
        DB -->|"contains"| MSG
        DB -->|"contains"| NOD
        DB -->|"contains"| BUS
        MSG -->|"contains"| SIG
    end
    
    subgraph "Access Methods"
        GET_MSG_NAME["get_message_by_name()"]
        GET_MSG_ID["get_message_by_frame_id()"]
        GET_SIG["get_signal_by_name()"]
    end
    
    DB -->|"provides"| GET_MSG_NAME
    DB -->|"provides"| GET_MSG_ID
    MSG -->|"provides"| GET_SIG
```

Sources: [tests/test_database.py:79-97](), [tests/test_database.py:270-304]()

## Working with Databases

After loading a database, you can explore its contents and access specific messages and signals.

### Listing Messages and Signals

```python
# List all messages in the database
for message in db.messages:
    print(f"Message: {message.name}, ID: 0x{message.frame_id:x}, Length: {message.length} bytes")
    
    # List all signals in the message
    for signal in message.signals:
        print(f"  Signal: {signal.name}, Start bit: {signal.start}, Length: {signal.length}")
```

### Accessing Specific Messages and Signals

```python
# Get a message by name
message = db.get_message_by_name('ExampleMessage')

# Get a message by frame ID
message = db.get_message_by_frame_id(0x1f0)

# Get a signal from a message
signal = message.get_signal_by_name('Temperature')
```

Sources: [tests/test_database.py:1293-1313]()

## Message Structure

Here's a diagram illustrating the structure of a CAN message and its signals:

```mermaid
graph TD
    subgraph "Message"
        MSG_ID["Frame ID: 0x1f0"]
        MSG_NAME["Name: ExampleMessage"]
        MSG_LEN["Length: 8 bytes"]
        MSG_SEND["Senders: [PCM1]"]
        
        subgraph "Signals"
            SIG1["Enable (1 bit)"]
            SIG2["AverageRadius (6 bits)"]
            SIG3["Temperature (12 bits)"]
        end
    end
    
    subgraph "Data Operations"
        ENCODE["encode()"]
        DECODE["decode()"]
    end
    
    MSG_ID --- MSG_NAME
    MSG_NAME --- MSG_LEN
    MSG_LEN --- MSG_SEND
    MSG_SEND --- SIG1
    SIG1 --- SIG2
    SIG2 --- SIG3
    
    ENCODE -->|"produces"| CAN_FRAME["CAN Frame (bytes)"]
    CAN_FRAME -->|"inputs to"| DECODE
    DECODE -->|"produces"| SIG_VALUES["Signal Values (dict)"]
```

Sources: [tests/test_database.py:313-351](), [tests/test_database.py:393-404]()

## Encoding Messages

Encoding converts a dictionary of signal values to a CAN frame's raw bytes:

```python
# Get a message by name
message = db.get_message_by_name('ExampleMessage')

# Create a dictionary of signal values
signal_values = {
    'Enable': 1,             # Using integer value
    'AverageRadius': 3.2,    # Using float value
    'Temperature': 250.1     # Using float value
}

# Encode the message (returns bytes)
encoded_data = message.encode(signal_values)
# OR encode using the database object
encoded_data = db.encode_message('ExampleMessage', signal_values)
# OR encode using frame ID
encoded_data = db.encode_message(0x1f0, signal_values)

print(f"Encoded data: {encoded_data.hex()}")
```

Sources: [tests/test_database.py:313-351](), [tests/test_database.py:393-404](), [README.rst:59-68]()

### Encoding Options

The encode method supports several options:

| Parameter | Type | Description |
|-----------|------|-------------|
| `scaling` | bool | If `False`, values are not scaled and offset. Default: `True` |
| `strict`  | bool | If `True`, check that all signal values are within their valid ranges. Default: `True` |
| `decode_choices` | bool | Whether to convert signal values to their string representations for signals with choices. Default: `True` |

```python
# Encode without scaling
encoded_data = message.encode(signal_values, scaling=False)

# Encode without strict signal value checking
encoded_data = message.encode(signal_values, strict=False)
```

Sources: [tests/test_database.py:758-784](), [tests/test_database.py:612-631]()

## Decoding Messages

Decoding converts a CAN frame's raw bytes to a dictionary of signal values:

```python
# Get a message by name
message = db.get_message_by_name('ExampleMessage')

# Example raw CAN data (bytes)
can_data = b'\xc0\x06\xe0\x00\x00\x00\x00\x00'

# Decode the message
decoded_signals = message.decode(can_data)
# OR decode using the database object and message name
decoded_signals = db.decode_message('ExampleMessage', can_data)
# OR decode using frame ID
decoded_signals = db.decode_message(0x1f0, can_data)

print("Decoded signals:", decoded_signals)
# Output: {'Enable': 'Enabled', 'AverageRadius': 3.2, 'Temperature': 250.55}
```

Sources: [tests/test_database.py:313-351](), [tests/test_database.py:354-391](), [README.rst:73-79]()

### Decoding Options

The decode method also supports several options:

| Parameter | Type | Description |
|-----------|------|-------------|
| `scaling` | bool | If `False`, values are not scaled and offset. Default: `True` |
| `decode_choices` | bool | If `True`, convert signal values to their string representations for signals with choices. Default: `True` |
| `allow_truncated` | bool | If `True`, allow decoding messages with less data than expected. Default: `False` |

```python
# Decode without scaling
decoded_signals = message.decode(can_data, scaling=False)

# Decode without converting choice values to strings
decoded_signals = message.decode(can_data, decode_choices=False)

# Allow decoding of truncated messages
decoded_signals = message.decode(can_data[:4], allow_truncated=True)
```

Sources: [tests/test_database.py:712-730](), [tests/test_database.py:681-710]()

## Basic Workflow

This diagram shows the typical workflow when using cantools:

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant D as "Database Object"
    participant M as "Message Object"
    participant C as "CAN Bus"
    
    U->>D: "load_file('file.dbc')"
    D-->>U: "Database Object"
    U->>D: "get_message_by_name('MsgName')"
    D-->>U: "Message Object"
    
    U->>M: "encode({'Signal1': value, ...})"
    M-->>U: "bytes"
    U->>C: "Send bytes to CAN bus"
    
    C->>U: "Receive bytes from CAN bus"
    U->>D: "decode_message(frame_id, bytes)"
    D-->>U: "{'Signal1': value, ...}"
```

Sources: [README.rst:42-79]()

## Working with Python-CAN

Here's an example of how to use cantools with the python-can library to send and receive CAN messages:

```python
import can
import cantools

# Load the database
db = cantools.database.load_file('example.dbc')

# Create a connection to the CAN bus
can_bus = can.interface.Bus('vcan0', bustype='socketcan')

# Get a message from the database
message = db.get_message_by_name('ExampleMessage')

# Create signal values
signal_values = {
    'Temperature': 250.1,
    'AverageRadius': 3.2,
    'Enable': 1
}

# Encode the message
data = message.encode(signal_values)

# Create a CAN message
can_message = can.Message(
    arbitration_id=message.frame_id,
    data=data
)

# Send the message
can_bus.send(can_message)

# Receive a message
received_msg = can_bus.recv()

# Decode the received message
decoded = db.decode_message(received_msg.arbitration_id, received_msg.data)
print(decoded)
```

Sources: [README.rst:59-79]()

## Special Message Types

### Multiplexed Messages

Cantools supports multiplexed messages where some signals are only present based on the value of a multiplexer signal:

```python
# For a multiplexed message, the multiplexer signal value determines which other signals are present
multiplexed_values = {
    'MultiplexerSignal': 1,  # This is the multiplexer signal
    'Signal_for_mux_1': 42,  # This signal is only valid when MultiplexerSignal=1
    # 'Signal_for_mux_2': 43  # This would cause an error as it's only valid when MultiplexerSignal=2
}

# Encode and decode as normal
encoded = db.encode_message('MultiplexedMessage', multiplexed_values)
decoded = db.decode_message('MultiplexedMessage', encoded)
```

Sources: [tests/test_database.py:973-1013](), [tests/test_database.py:1017-1064]()

### Container Messages

Cantools also supports container messages that can contain other messages:

```python
# Container messages require special handling
container_data = [
    ('ContainedMsg1', {'Signal1': 123, 'Signal2': 456}),
    ('ContainedMsg2', {'Signal3': 789})
]

# Encode a container message
encoded = db.encode_message('ContainerMessage', container_data)

# Decode a container message
decoded = db.decode_message('ContainerMessage', encoded, decode_containers=True)
```

Sources: [tests/test_database.py:1067-1169](), [tests/test_database.py:1170-1287]()

## Command Line Interface Basics

Cantools also includes a command line interface. Here are some basic commands:

```bash
# Decode CAN frames from candump
candump vcan0 | cantools decode database.dbc

# Dump database in human-readable format
cantools dump database.dbc

# Monitor CAN bus traffic in a text UI
cantools monitor database.dbc
```

For more details on the command line interface, see [Command Line Interface](#4).

Sources: [README.rst:86-119](), [README.rst:196-239](), [README.rst:368-390]()

---

# Page: Database Handling

# Database Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/autosar/secoc.py](src/cantools/autosar/secoc.py)
- [src/cantools/database/can/database.py](src/cantools/database/can/database.py)
- [src/cantools/database/can/formats/arxml/system_loader.py](src/cantools/database/can/formats/arxml/system_loader.py)
- [tests/test_database.py](tests/test_database.py)

</details>



## Purpose and Scope

This document provides an overview of the database functionality in cantools, covering how to load, manipulate, and store CAN databases in various formats. It explains the internal representation of CAN databases and the operations available for working with them, such as accessing messages and signals, encoding/decoding CAN frames, and converting between database formats.

For information about specific database formats, see [Database Formats](#2.1). For details on working with messages and signals, see [Working with Messages & Signals](#2.3).

## Database Class Overview

The central component of the database handling system is the `Database` class, which represents a complete CAN network specification. This class maintains collections of messages, signals, nodes, and buses, along with methods for loading, manipulating, and exporting databases.

```mermaid
classDiagram
    class Database {
        -_messages: List[Message]
        -_nodes: List[Node]
        -_buses: List[Bus]
        -_name_to_message: Dict[str, Message]
        -_frame_id_to_message: Dict[int, Message]
        -_version: str
        -_dbc: DbcSpecifics
        -_autosar: AutosarDatabaseSpecifics
        -_frame_id_mask: int
        +messages: List[Message]
        +nodes: List[Node]
        +buses: List[Bus]
        +version: str
        +add_dbc_file(filename)
        +add_kcd_file(filename)
        +add_sym_file(filename)
        +add_arxml_file(filename)
        +as_dbc_string(): str
        +as_kcd_string(): str
        +as_sym_string(): str
        +get_message_by_name(name): Message
        +get_message_by_frame_id(frame_id): Message
        +encode_message(frame_id_or_name, data): bytes
        +decode_message(frame_id_or_name, data): dict
        +refresh()
    }
```

Sources: [src/cantools/database/can/database.py:30-629]()

## Loading Databases

The `Database` class provides various methods for loading CAN databases from different sources and formats. The library supports multiple file formats including DBC, KCD, SYM, ARXML, and CDD.

```mermaid
graph TD
    User[User] --> Factory["Factory Functions<br>(load_file, load_string, load)"]
    User --> Direct["Direct Methods<br>(add_*_file, add_*, add_*_string)"]
    
    Factory --> FormatDetect["Format Detection"]
    FormatDetect --> Parser["Appropriate Parser"]
    Direct --> Parser
    
    Parser --> DB["Database Object"]
    
    subgraph "Supported Formats"
        DBC["DBC Format"]
        KCD["KCD Format"]
        SYM["SYM Format"]
        ARXML["ARXML Format"]
        CDD["CDD Format (Diagnostics)"]
    end
    
    Parser --> DBC
    Parser --> KCD
    Parser --> SYM
    Parser --> ARXML
    Parser --> CDD
```

### Loading Methods

There are two primary approaches to loading databases:

1. **Factory Functions** (from the `cantools.database` module):
   - `load_file(filename)`: Load a database from a file
   - `load_string(string)`: Load a database from a string
   - `load(fp)`: Load a database from a file-like object

2. **Direct Loading Methods** (on a `Database` instance):
   - DBC format: `add_dbc_file()`, `add_dbc()`, `add_dbc_string()`
   - KCD format: `add_kcd_file()`, `add_kcd()`, `add_kcd_string()`
   - SYM format: `add_sym_file()`, `add_sym()`, `add_sym_string()`
   - ARXML format: `add_arxml_file()`, `add_arxml()`, `add_arxml_string()`

### Loading Example

```python
import cantools

# Load a database from a file with automatic format detection
db = cantools.database.load_file('example.dbc')

# Or create an empty database and add files
db = cantools.database.Database()
db.add_dbc_file('example1.dbc')
db.add_kcd_file('example2.kcd')

# Load from a string
with open('example.dbc', 'r') as f:
    dbc_string = f.read()
db = cantools.database.load_string(dbc_string)
```

Sources: [src/cantools/database/can/database.py:232-386]()

## Database Structure

A CAN database in cantools consists of four main components: messages, signals, nodes, and buses.

```mermaid
graph TD
    DB["Database"] --> Messages["Messages Collection"]
    DB --> Nodes["Nodes Collection"]
    DB --> Buses["Buses Collection"]
    
    Messages --> Msg1["Message: id=0x123, name='Msg1'"]
    Messages --> Msg2["Message: id=0x456, name='Msg2'"]
    
    Msg1 --> Sig1["Signal: 'Speed'"]
    Msg1 --> Sig2["Signal: 'Temperature'"]
    Msg2 --> Sig3["Signal: 'Status'"]
    
    Nodes --> Node1["Node: 'ECU1'"]
    Nodes --> Node2["Node: 'ECU2'"]
    
    Buses --> Bus1["Bus: 'CAN1'"]
    
    Node1 -->|"sender"| Msg1
    Node2 -->|"sender"| Msg2
    Sig1 -->|"receiver"| Node2
    
    Msg1 -->|"on bus"| Bus1
    Msg2 -->|"on bus"| Bus1
```

### Messages

Messages represent CAN frames and contain:
- A unique name
- A frame ID (arbitration ID)
- A list of signals that define the data within the frame
- Length in bytes
- A list of sender nodes
- Optional properties like cycle time, send type, etc.

### Signals

Signals represent individual pieces of data within a message and contain:
- Name
- Start bit position
- Length in bits
- Byte order (little_endian or big_endian)
- Sign information (is_signed)
- Scaling parameters (scale and offset)
- Physical value range (minimum and maximum)
- Optional unit, comment, and other properties

### Nodes

Nodes represent Electronic Control Units (ECUs) on the CAN network and contain:
- Name
- Optional comment and other properties

### Buses

Buses represent physical CAN buses and contain:
- Name
- Optional comment
- Optional properties like baudrate

Sources: [src/cantools/database/can/database.py:76-102]()

## Database Operations

The `Database` class provides various operations for working with CAN databases.

### Accessing Database Elements

```python
# Access all messages, nodes, and buses
all_messages = db.messages
all_nodes = db.nodes
all_buses = db.buses

# Find a message by name
message = db.get_message_by_name('EngineStatus')

# Find a message by frame ID
message = db.get_message_by_frame_id(0x123)

# Find a node by name
node = db.get_node_by_name('ECU1')

# Find a bus by name
bus = db.get_bus_by_name('CAN1')
```

Sources: [src/cantools/database/can/database.py:466-500]()

### Encoding and Decoding Messages

One of the primary functions of the database handling system is to encode and decode CAN messages.

```mermaid
graph LR
    subgraph "Encoding Process"
        Data["Signal Values Dictionary"] --> Encode["encode_message()"]
        Encode --> RawData["Raw Message Bytes"]
    end
    
    subgraph "Decoding Process"
        RawData2["Raw Message Bytes"] --> Decode["decode_message()"]
        Decode --> DecodedData["Decoded Signal Values"]
    end
```

#### Encoding Example

```python
# Encode a message by name
signal_values = {
    'Speed': 100.0,
    'Temperature': 25.5
}
encoded_data = db.encode_message('EngineStatus', signal_values)

# Encode a message by frame ID
encoded_data = db.encode_message(0x123, signal_values)
```

#### Decoding Example

```python
# Decode a message by name
decoded_signals = db.decode_message('EngineStatus', encoded_data)

# Decode a message by frame ID
decoded_signals = db.decode_message(0x123, encoded_data)
print(decoded_signals)  # {'Speed': 100.0, 'Temperature': 25.5}
```

Sources: [src/cantools/database/can/database.py:502-593]()

### Dumping Databases

The database can be exported to different formats:

```python
# Export to DBC format
dbc_string = db.as_dbc_string()
with open('output.dbc', 'w') as f:
    f.write(dbc_string)

# Export to KCD format
kcd_string = db.as_kcd_string()

# Export to SYM format
sym_string = db.as_sym_string()
```

Sources: [src/cantools/database/can/database.py:412-464]()

## Advanced Features

### Multiplexed Messages

Multiplexed messages use a special multiplexer signal to indicate how to interpret the other signals in the message. This allows different sets of signals to share the same message ID, providing more efficient use of the CAN bandwidth.

```mermaid
graph TD
    Msg["Multiplexed Message"] --> MuxSig["Multiplexer Signal (Selector)"]
    Msg --> Signals["Other Signals"]
    
    MuxSig -->|"Value=0"| Group1["Signal Group 1"]
    MuxSig -->|"Value=1"| Group2["Signal Group 2"]
    MuxSig -->|"Value=2"| Group3["Signal Group 3"]
    
    Group1 --> Sig1A["Signal A (when mux=0)"]
    Group1 --> Sig1B["Signal B (when mux=0)"]
    
    Group2 --> Sig2A["Signal C (when mux=1)"]
    Group2 --> Sig2B["Signal D (when mux=1)"]
    
    Group3 --> Sig3A["Signal E (when mux=2)"]
    Group3 --> Sig3B["Signal F (when mux=2)"]
```

When encoding or decoding a multiplexed message, the library automatically handles the multiplexer logic based on the provided or extracted multiplexer value.

Sources: [tests/test_database.py:1017-1065]()

### Container Messages

Container messages can hold multiple other messages, with a header that identifies the contained message. This is particularly useful in AUTOSAR systems where different types of data need to be sent with the same frame ID.

```mermaid
graph TD
    Container["Container Message"] --> Header["Container Header (identifies content)"]
    Container --> Payload["Payload (contains the actual message)"]
    
    Header -->|"ID=1"| Msg1["Contained Message 1"]
    Header -->|"ID=2"| Msg2["Contained Message 2"]
    Header -->|"ID=3"| Msg3["Contained Message 3"]
```

Container messages require special handling when encoding and decoding:

```python
# Encoding a container message requires a list of tuples
contained_messages = [
    ('message1', {'signal1': 5.2, 'signal2': 3.14})
]
encoded_data = db.encode_message('ContainerMsg', contained_messages)

# Decoding requires decode_containers=True
decoded_containers = db.decode_message('ContainerMsg', encoded_data, decode_containers=True)
```

Sources: [tests/test_database.py:1067-1168]()

### Security Features

The library supports various security features for CAN communication:

#### Secure OnBoard Communication (SecOC)

SecOC provides message authentication to protect against unauthorized message injection. It works by adding an authenticator to messages calculated from the message content and a freshness value.

```mermaid
graph LR
    Message["Original Message"] --> SecuredMsg["Secured Message"]
    
    SecuredMsg --> Payload["Payload"]
    SecuredMsg --> Freshness["Truncated Freshness Value"]
    SecuredMsg --> Auth["Truncated Authenticator"]
    
    Payload -->|"Input to"| AuthCalc["Authenticator Calculation"]
    Freshness -->|"Input to"| AuthCalc
    DataID["Data ID"] -->|"Input to"| AuthCalc
    
    AuthCalc --> Auth
```

Sources: [src/cantools/autosar/secoc.py:20-103]()

#### End-to-End Protection

End-to-End protection adds checksums or CRCs to detect data corruption during transmission.

## Database Caching

The Database class supports internal caching to improve performance when accessing messages and other elements. When the database is modified, the `refresh()` method must be called to update the internal lookup tables used for encoding and decoding.

```python
# After modifying a message or signal
message.signals.append(new_signal)
db.refresh()  # Update internal lookup tables
```

Sources: [src/cantools/database/can/database.py:595-610]()

## Implementation Details

The Database class in cantools internally maintains several data structures:
- Lists of messages, nodes, and buses
- Dictionaries for efficient lookup of messages by name and frame ID
- Format-specific metadata (DBC and AUTOSAR specifics)

When a database is loaded, the library parses the input format, creates the appropriate objects, and builds the internal lookup tables. When encoding or decoding messages, it uses these lookup tables to quickly find the correct message definition.

Sources: [src/cantools/database/can/database.py:47-74]()

---

# Page: Database Formats

# Database Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs/make.bat](docs/make.bat)
- [examples/dbc_io/dbc_input.dbc](examples/dbc_io/dbc_input.dbc)
- [tests/files/dbc/motohawk_fd.dbc](tests/files/dbc/motohawk_fd.dbc)
- [tests/test_convert.py](tests/test_convert.py)
- [tests/test_database.py](tests/test_database.py)

</details>



This page documents the various CAN database formats supported by cantools and how they're processed within the library. For information about loading and saving databases, see [Loading & Dumping](#2.2).

## Supported Formats Overview

Cantools supports multiple industry-standard CAN database formats, each with its own structure and capabilities:

```mermaid
graph TD
    subgraph "Supported Database Formats"
        DBC["DBC Format"]
        KCD["KCD Format"]
        SYM["SYM Format"]
        ARXML["ARXML Format"]
        CDD["CDD Format (Diagnostics)"]
    end
    
    subgraph "Format Features"
        Signals["Signal Definitions"]
        Messages["Message Definitions"]
        Nodes["Node Definitions"]
        Multiplexing["Multiplexed Signals"]
        Networks["Network Definitions"]
        Attributes["Attribute Definitions"]
        Comments["Comments/Documentation"]
        Choices["Value Tables/Enumerations"]
        Diagnostics["Diagnostics Support"]
    end
    
    DBC --> Signals
    DBC --> Messages
    DBC --> Nodes
    DBC --> Multiplexing
    DBC --> Attributes
    DBC --> Comments
    DBC --> Choices
    
    KCD --> Signals
    KCD --> Messages
    KCD --> Nodes
    KCD --> Networks
    KCD --> Comments
    
    SYM --> Signals
    SYM --> Messages
    SYM --> Comments
    
    ARXML --> Signals
    ARXML --> Messages
    ARXML --> Nodes
    ARXML --> Networks
    ARXML --> Attributes
    
    CDD --> Diagnostics
```

Sources: [tests/test_database.py:25-27]()

## Format Detection System

Cantools automatically detects and parses the appropriate format when loading a database file or string:

```mermaid
flowchart TD
    Input["Input File/String"] --> Detection["Format Detection"]
    Detection --> IsARXML{"Is ARXML?"}
    Detection --> IsDBC{"Is DBC?"}
    Detection --> IsKCD{"Is KCD?"}
    Detection --> IsSYM{"Is SYM?"}
    Detection --> IsCDD{"Is CDD?"}
    
    IsARXML -->|Yes| ARXMLParser["ARXML Parser"]
    IsDBC -->|Yes| DBCParser["DBC Parser"]
    IsKCD -->|Yes| KCDParser["KCD Parser"]
    IsSYM -->|Yes| SYMParser["SYM Parser"]
    IsCDD -->|Yes| CDDParser["CDD Parser"]
    
    ARXMLParser --> Database["Database Object"]
    DBCParser --> Database
    KCDParser --> Database
    SYMParser --> Database
    CDDParser --> DiagnosticsDB["Diagnostics Database"]
```

Sources: [tests/test_database.py:80-87](), [tests/test_database.py:171-190]()

## Format Comparison

Each format has different capabilities and typical use cases:

| Format | Origin | Strengths | Limitations | Common Tools |
|--------|--------|-----------|-------------|--------------|
| DBC    | Vector CANdb++ | Industry standard, rich features, wide tool support | Text-based, not XML | CANoe, CANalyzer |
| KCD    | Kayak | XML-based, human-readable, network-oriented | Less widespread than DBC | Kayak |
| SYM    | PEAK-System | Simple, compact | Limited features | PCAN tools |
| ARXML  | AUTOSAR | Standardized within AUTOSAR, comprehensive | Complex structure | AUTOSAR tool chain |
| CDD    | Various | Supports diagnostics protocols | Specialized use cases | Diagnostics tools |

Sources: [tests/test_database.py:60-71](), [tests/test_convert.py:207-230]()

## DBC Format

The DBC (Database CAN) format is the most widely used format for CAN network description. It originated with Vector Informatik's CANdb++ tool.

### Key Features

- Defines messages, signals, nodes (ECUs), and their relationships
- Supports signal choices (enumerations)
- Supports signal multiplexing
- Includes attributes for signals, messages, and nodes
- Includes comments for documentation
- Supports CAN FD

### DBC File Structure

The DBC file is a text-based format with specific keywords and sections:

```mermaid
classDiagram
    class DBCFile {
        VERSION
        NS_
        BS_
        BU_: Nodes
        BO_: Messages
        CM_: Comments
        BA_DEF_: AttributeDefs
        BA_: AttributeValues
        VAL_: ValueTables
    }
    
    class Message {
        ID
        Name
        Length
        Sender
        Signals
    }
    
    class Signal {
        Name
        StartBit
        Length
        ByteOrder
        SignType
        Factor
        Offset
        Min/Max
        Unit
        Receivers
    }
    
    DBCFile --> Message: contains
    Message --> Signal: contains
```

Sources: [examples/dbc_io/dbc_input.dbc:1-99](), [tests/files/dbc/motohawk_fd.dbc:1-61]()

### Encoding and Decoding

When working with DBC files, cantools supports both big-endian and little-endian signal encoding. The library handles byte order conversions internally when encoding and decoding messages.

Sources: [tests/test_database.py:712-730](), [tests/test_database.py:732-756]()

## KCD Format

KCD (Kayak CAN Definition) is an XML-based format for describing CAN networks. It was developed for the Kayak CAN analysis application.

### Key Features

- XML-based, structured format
- Support for multiple buses/networks
- Defines messages and signals
- Includes documentation elements

### Structure

KCD files are structured in XML with hierarchical elements:

```mermaid
classDiagram
    class KCDFile {
        NetworkDefinition
    }
    
    class NetworkDefinition {
        Name
        Nodes
        Messages
    }
    
    class Node {
        ID
        Name
    }
    
    class Message {
        ID
        Name
        Producer
        Signals
    }
    
    class Signal {
        Name
        Offset
        Length
        Endianess
        Value
    }
    
    KCDFile --> NetworkDefinition: contains
    NetworkDefinition --> Node: contains
    NetworkDefinition --> Message: contains
    Message --> Signal: contains
```

Sources: [tests/test_database.py:67-71](), [tests/test_convert.py:166-185]()

## SYM Format

SYM (Symbol) format is a simpler format used primarily with PEAK-System CAN tools.

### Key Features

- Simple, compact format
- Basic support for messages and signals
- Limited attribute support compared to DBC
- Comments support

### Converting SYM to DBC

Cantools provides functionality to convert SYM files to the more feature-rich DBC format:

```mermaid
flowchart LR
    SYMFile["SYM File"] -->|"convert command"| Converter["Format Converter"]
    Converter --> DBCFile["DBC File"]
```

Sources: [tests/test_convert.py:207-230]()

## ARXML Format

ARXML (AUTOSAR XML) is the standard format used in AUTOSAR (AUTomotive Open System ARchitecture) for describing automotive electronic systems, including CAN networks.

### Key Features

- XML-based format following AUTOSAR standards
- Comprehensive system description capabilities
- Support for multiple network technologies
- Standardized signal paths and interfaces

Sources: [tests/test_database.py:16]()

## CDD Format (Diagnostics)

CDD format is specialized for automotive diagnostics, particularly for UDS (Unified Diagnostic Services) and other diagnostic protocols.

### Key Features

- Support for diagnostic services and parameters
- Defines diagnostic communication protocols
- Typically used for ECU diagnostics and service tools

Sources: [tests/test_database.py:26]()

## Format Conversion System

Cantools provides utilities for converting between different database formats:

```mermaid
flowchart LR
    Input["Input Database"] --> FormatConverter["Format Converter"]
    FormatConverter --> OutputFormat{"Output Format"}
    OutputFormat -->|DBC| DBCOutput["DBC File"]
    OutputFormat -->|KCD| KCDOutput["KCD File"]
    OutputFormat -->|SYM| SYMOutput["SYM File"]
    
    subgraph "Conversion Options"
        SortSignals["Sort Signals"]
        PruneChoices["Prune Choices"]
    end
    
    SortSignals --> FormatConverter
    PruneChoices --> FormatConverter
```

Sources: [tests/test_convert.py:81-91](), [tests/test_convert.py:94-105]()

## Internal Database Representation

Regardless of the source format, cantools maintains a unified internal database representation:

```mermaid
classDiagram
    class Database {
        messages
        nodes
        buses
        version
        dbc
        load_file()
        load_string()
        dump_file()
        as_dbc_string()
        as_kcd_string()
        as_sym_string()
    }
    
    class Message {
        name
        frame_id
        is_extended_frame
        length
        comment
        signals
        senders
        cycle_time
        is_multiplexed()
        encode()
        decode()
    }
    
    class Signal {
        name
        start
        length
        byte_order
        is_signed
        scale
        offset
        minimum
        maximum
        unit
        choices
        comment
        is_multiplexer
        multiplexer_ids
    }
    
    class Node {
        name
        comment
    }
    
    class Bus {
        name
        comment
        baudrate
    }
    
    Database --> Message: contains
    Database --> Node: contains
    Database --> Bus: contains
    Message --> Signal: contains
```

Sources: [tests/test_database.py:26](), [tests/test_database.py:88-98]()

## Format-Specific Considerations

### DBC Encoding Issues

When working with DBC files, be aware of:
- Character encoding (typically Windows CP1252)
- Special handling for multiplexed signals
- Signal byte order (Intel/Motorola format)

Sources: [tests/test_database.py:52-59]()

### Signal Choices and Enumerations

Different formats handle signal choices (enumerations) in different ways. The DBC format provides robust support for value tables:

Sources: [tests/test_database.py:410-416](), [tests/test_database.py:422-430]()

### Bit Ordering and Padding

Cantools handles various bit ordering schemes that different formats may use:

Sources: [tests/test_database.py:474-553]()

### Format Conversion Limitations

When converting between formats, some information may be lost or transformed:
- SYM to DBC conversions may have issues with minimum/maximum values
- Format-specific attributes may not be preserved across conversions

Sources: [tests/test_convert.py:227-230]()

---

# Page: DBC Format

# DBC Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs/make.bat](docs/make.bat)
- [examples/dbc_io/dbc_input.dbc](examples/dbc_io/dbc_input.dbc)
- [src/cantools/database/can/c_source.py](src/cantools/database/can/c_source.py)
- [src/cantools/database/can/formats/dbc.py](src/cantools/database/can/formats/dbc.py)
- [src/cantools/database/can/message.py](src/cantools/database/can/message.py)
- [src/cantools/subparsers/plot.py](src/cantools/subparsers/plot.py)
- [src/cantools/tester.py](src/cantools/tester.py)
- [tests/files/dbc/issue_636_negative_scaling.dbc](tests/files/dbc/issue_636_negative_scaling.dbc)
- [tests/files/dbc/long_names.dbc](tests/files/dbc/long_names.dbc)

</details>



## Purpose and Scope

This document describes the DBC file format which is a widely used format for CAN bus database files, and how it is handled in the cantools library. The DBC format allows for defining CAN messages, signals, network nodes, and various attributes for automotive and industrial CAN networks. This page covers the structure of DBC files, how cantools parses and generates them, and the key components of the implementation.

For information about other database formats supported by cantools, see:
- [KCD Format](#2.1.2)
- [SYM Format](#2.1.3)
- [ARXML Format](#2.1.4)
- [Diagnostics (CDD)](#2.1.5)

For details on loading and dumping databases, see [Loading & Dumping](#2.2).

Sources: [src/cantools/database/can/formats/dbc.py:1-45]()

## DBC File Format Overview

The DBC format is a text-based file format that originated with Vector Informatik's CANdb++ tool. It has become a de facto standard for describing CAN networks and is widely used in the automotive industry.

A DBC file contains several sections:

- Version information
- Network nodes (ECUs)
- Messages (frames) and their signals
- Value tables (enumerated values)
- Signal multiplexing information
- Attribute definitions and values
- Comments for nodes, messages, and signals

### File Structure

The DBC file follows a specific layout with different sections defined by keywords. The basic structure is represented in the diagram below:

```mermaid
graph TD
    subgraph "DBC File Structure"
        VERSION["VERSION Section"] --> NS["NS_ Section<br/>(New Symbols)"]
        NS --> BS["BS_ Section<br/>(Bus Statistics)"]
        BS --> BU["BU_ Section<br/>(Network Nodes)"]
        BU --> VAL_TABLE["VAL_TABLE_ Section<br/>(Value Tables)"]
        VAL_TABLE --> BO["BO_ Sections<br/>(Messages)"]
        BO --> SG["SG_ Sections<br/>(Signals)"]
        BO --> BO_TX_BU["BO_TX_BU_ Sections<br/>(Message Transmitters)"]
        BO_TX_BU --> CM["CM_ Sections<br/>(Comments)"]
        CM --> BA_DEF["BA_DEF_ Sections<br/>(Attribute Definitions)"]
        BA_DEF --> BA["BA_ Sections<br/>(Attribute Values)"]
        BA --> VAL["VAL_ Sections<br/>(Signal Values)"]
        VAL --> SIG_GROUP["SIG_GROUP_ Sections<br/>(Signal Groups)"]
    end
```

Sources: [src/cantools/database/can/formats/dbc.py:47-103]()

## Key DBC Components

### Messages (BO_)

Messages are defined using the `BO_` keyword followed by the message ID, name, length in bytes, and the sender node name. Each message can contain multiple signals.

Format: `BO_ <id> <name>: <length> <sender>`

### Signals (SG_)

Signals are defined within messages using the `SG_` keyword followed by the signal name and various properties including:
- Start bit
- Length in bits
- Byte order (endianness)
- Value type (signed/unsigned)
- Scale and offset for physical values
- Minimum and maximum values
- Unit
- Receiver nodes

Format: `SG_ <name> [<mux>] : <start>|<length>@<byte_order><sign> (<scale>,<offset>) [<min>|<max>] "<unit>" <receivers>`

### Attribute Definitions (BA_DEF_)

Attribute definitions declare custom attributes that can be assigned to messages, signals, nodes, or the network as a whole.

Format: `BA_DEF_ [BU_|BO_|SG_] "<name>" <type> [<min>|<max>|<enum_values>];`

### Attribute Values (BA_)

Attribute values assign values to the attributes defined by `BA_DEF_` sections.

Format: `BA_ "<name>" [BU_|BO_|SG_] [<id>] [<signal_name>] <value>;`

### Value Tables (VAL_TABLE_)

Value tables define enumeration values for a signal.

Format: `VAL_TABLE_ <name> <value> "<text>" [<value> "<text>"] ... ;`

### Signal Values (VAL_)

Signal values associate enumeration values with specific signals.

Format: `VAL_ <message_id> <signal_name> <value> "<text>" [<value> "<text>"] ... ;`

### Comments (CM_)

Comments provide additional information for nodes, messages, or signals.

Format: `CM_ [BU_|BO_|SG_] [<id>] [<name>] "<comment>";`

Sources: 
- [src/cantools/database/can/formats/dbc.py:285-386]() 
- [src/cantools/database/can/message.py:48-120]()
- [src/cantools/database/can/formats/dbc.py:433-440]()

## DBC Format Implementation in cantools

The cantools library uses a combination of classes and functions to handle DBC files. The following diagram shows the relationship between DBC file elements and corresponding code entities:

```mermaid
classDiagram
    class Parser {
        +tokenize(string)
        +grammar()
    }
    
    class DBC_File {
        VERSION
        NS_
        BS_
        BU_
        BO_
        CM_
        BA_DEF_
        VAL_
    }
    
    class InternalDatabase {
        +messages
        +nodes
        +buses
        +version
        +dbc
    }
    
    class Message {
        +frame_id
        +name
        +length
        +signals
        +comment
        +senders
        +cycle_time
        +is_extended_frame
    }
    
    class Signal {
        +name
        +start
        +length
        +byte_order
        +is_signed
        +scale
        +offset
        +minimum
        +maximum
        +unit
        +receivers
        +comment
    }
    
    class Node {
        +name
        +comment
    }
    
    class DbcSpecifics {
        +attributes
        +attribute_definitions
        +value_tables
    }
    
    DBC_File --> Parser: parsed by
    Parser --> InternalDatabase: creates
    InternalDatabase *-- Message: contains
    InternalDatabase *-- Node: contains
    Message *-- Signal: contains
    InternalDatabase *-- DbcSpecifics: contains
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:187-386]()
- [src/cantools/database/can/message.py:48-102]()

### Loading DBC Files

When loading a DBC file, cantools performs the following steps:

1. The file is tokenized and parsed using the `Parser` class
2. The parser constructs an internal representation of the DBC file
3. The parsed elements are converted into cantools objects (messages, signals, nodes, etc.)
4. Various post-processing steps handle special cases (like long names)

```mermaid
flowchart TD
    A["DBC File"] --> B["Tokenize"]
    B --> C["Parse Grammar"]
    C --> D["Create Messages"]
    C --> E["Create Signals"]
    C --> F["Create Nodes"]
    C --> G["Create Attributes"]
    D --> H["Internal Database"]
    E --> H
    F --> H
    G --> H
    
    subgraph "Parser Class"
        B
        C
    end
    
    subgraph "Object Construction"
        D
        E
        F
        G
    end
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:187-406]()
- [src/cantools/database/can/formats/dbc.py:1018-1344]()

### Dumping to DBC Format

The process of dumping a database to DBC format involves:

1. Converting the internal database representation to DBC format
2. Ensuring all required sections are included
3. Formatting the output according to DBC specifications
4. Writing the formatted output to a file or string

```mermaid
flowchart TD
    A["Internal Database"] --> B["Format Version"]
    A --> C["Format Nodes"]
    A --> D["Format Messages"]
    A --> E["Format Signals"]
    A --> F["Format Attributes"]
    A --> G["Format Comments"]
    B --> H["DBC Formatted Text"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I["DBC File"]
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:456-1018]()

## Special Features and Handling

### Long Names

The DBC format has limitations on name lengths (32 characters maximum). Cantools implements a special conversion mechanism for handling names that exceed this limit:

1. Names that are exactly 32 characters are used as-is
2. Longer names are truncated to 27 characters, and a unique 5-character suffix (underscore + 4 digit index) is added
3. The original long names are stored in special attributes (`SystemMessageLongSymbol`, `SystemSignalLongSymbol`, etc.)

This functionality is handled by the `LongNamesConverter` class.

```python
# Example of how long names are stored
# Original name: VeryLongSignalNameThatExceedsThirtyTwoChars
# Stored as: VeryLongSignalNameThatExceed_0000
# With attribute: BA_ "SystemSignalLongSymbol" SG_ ... "VeryLongSignalNameThatExceedsThirtyTwoChars"
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:409-431]()
- [src/cantools/database/can/formats/dbc.py:120-137]()

### Multiplexed Signals

The DBC format supports multiplexed signals, where the presence or interpretation of signals depends on the value of a multiplexer signal:

1. Multiplexer signals are marked with 'M' after the signal name
2. Multiplexed signals are marked with 'm<value>' indicating which multiplexer value enables them

For extended multiplexing (where signals depend on multiple multiplexer values or need complex conditions), cantools uses the `SG_MUL_VAL_` section:

```
SG_MUL_VAL_ <message_id> <signal_name> <multiplexer_signal_name> <multiplexer_value_ranges>;
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:969-1037]()
- [src/cantools/database/can/formats/dbc.py:485-495]()

## Attributes

The DBC format supports various types of attributes for customizing the behavior and properties of CAN elements:

### Standard Attributes

Cantools provides built-in support for common DBC attributes:

| Attribute | Type | Applied To | Description |
|-----------|------|------------|-------------|
| GenMsgCycleTime | INT | Messages | Message cycle time in milliseconds |
| GenSigStartValue | FLOAT | Signals | Initial value for the signal |
| VFrameFormat | ENUM | Messages | Frame format (standard, extended, CAN-FD) |
| CANFD_BRS | ENUM | Messages | Bit rate switching for CAN-FD |
| BusType | STRING | Network | Type of bus (CAN, CAN-FD, etc.) |
| SystemNodeLongSymbol | STRING | Nodes | Original long node name |
| SystemMessageLongSymbol | STRING | Messages | Original long message name |
| SystemSignalLongSymbol | STRING | Signals | Original long signal name |

Sources: 
- [src/cantools/database/can/formats/dbc.py:120-179]()
- [src/cantools/database/can/formats/dbc.py:622-674]()

### Custom Attributes

Cantools allows defining and using custom attributes through the attribute definition and assignment mechanisms:

```
# Definition
BA_DEF_ BO_ "CustomAttribute" INT 0 100;

# Default value
BA_DEF_DEF_ "CustomAttribute" 50;

# Assignment
BA_ "CustomAttribute" BO_ 123 75;
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:715-751]()

## Working with DBC Files in cantools

### Loading a DBC File

To load a DBC file using cantools:

```python
import cantools

# Load from a file
db = cantools.database.load_file('path/to/file.dbc')

# Or load from a string
dbc_string = """
VERSION ""
...
"""
db = cantools.database.load_string(dbc_string)
```

### Accessing DBC Elements

Once loaded, you can access messages, signals, and other elements:

```python
# Get a message by name
message = db.get_message_by_name('EngineSensors')

# Get a message by frame ID
message = db.get_message_by_frame_id(0x123)

# Access message properties
print(f"Message: {message.name}, ID: {message.frame_id}, Length: {message.length}")

# Access signals in a message
for signal in message.signals:
    print(f"Signal: {signal.name}, Start bit: {signal.start}, Length: {signal.length}")
```

### Dumping to DBC Format

To convert a database to DBC format:

```python
# Dump to a file
cantools.database.dump_file(db, 'output.dbc')

# Or dump to a string
dbc_string = cantools.database.dump_string(db)
```

Sources: 
- [src/cantools/database/can/formats/dbc.py:1344-1464]()

## Common DBC Format Issues and Solutions

### Handling Multiplexed Signals

When working with multiplexed signals, ensure that:
1. The multiplexer signal is properly defined with the 'M' suffix
2. Multiplexed signals refer to the correct multiplexer signal and value
3. For complex multiplexing, check the extended multiplexing definitions

### Long Names

When names exceed 32 characters:
1. cantools will automatically handle the truncation and suffix addition
2. The original name is stored in special attributes
3. Be aware that other tools may not support these extended attributes

### Signal Bit Positioning

DBC files use a specific bit numbering scheme that can be confusing:
1. Bit position depends on the endianness (big_endian or little_endian)
2. The start bit represents the least significant bit in little_endian and the most significant bit in big_endian
3. Pay attention to the byte order indicator in the signal definition

Sources:
- [src/cantools/database/can/formats/dbc.py:754-807]()
- [src/cantools/database/can/message.py:724-733]()

## Summary

The DBC format is a powerful and widely used format for CAN network description. Cantools provides comprehensive support for parsing, manipulating, and generating DBC files through its `database.can.formats.dbc` module.

Key points to remember:
1. DBC files contain definitions for messages, signals, nodes, and attributes
2. cantools can load and parse DBC files into a database object
3. Special handling is provided for features like long names and multiplexed signals
4. The library supports both reading from and writing to DBC files

When working with DBC files in cantools, follow the documented API patterns and be aware of the format's limitations and conventions to ensure compatibility with other tools in the CAN ecosystem.

---

# Page: KCD Format

# KCD Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/files/dbc/motohawk_fd.dbc](tests/files/dbc/motohawk_fd.dbc)
- [tests/files/kcd/dump.kcd](tests/files/kcd/dump.kcd)
- [tests/test_convert.py](tests/test_convert.py)

</details>



## Purpose and Scope

This document describes the KCD (Kayak CAN Definition) format and how it is handled within the CANtools library. KCD is an XML-based format for defining Controller Area Network (CAN) databases, providing a structured way to define nodes, buses, messages, and signals in a CAN network. For information about other database formats supported by CANtools, see [Database Formats](#2.1).

## Overview of KCD Format

KCD (Kayak CAN Definition) is an XML-based format developed for the Kayak CAN analyzer tool. Unlike the proprietary Vector DBC format ([DBC Format](#2.1.1)), KCD is open and based on XML, making it more accessible and easier to parse with standard XML libraries.

The format organizes CAN networks hierarchically, defining nodes, buses, messages, and signals with their associated attributes and relationships.

```mermaid
graph TD
    subgraph "KCD File Structure"
        ND["NetworkDefinition"] --> DOC["Document"]
        ND --> NODE["Node"]
        ND --> BUS["Bus"]
        BUS --> MSG["Message"]
        MSG --> PROD["Producer"]
        MSG --> SIG["Signal"]
        MSG --> MPX["Multiplex"]
        PROD --> NREF["NodeRef"]
        SIG --> CONS["Consumer"]
        SIG --> VAL["Value"]
        SIG --> LS["LabelSet"]
        CONS --> NREF2["NodeRef"]
        LS --> LBL["Label"]
        MPX --> MGRP["MuxGroup"]
        MGRP --> MSIG["Signal"]
    end
```

Sources: [tests/files/kcd/dump.kcd:1-67]()

## Key Elements in KCD Format

### NetworkDefinition

The root element of a KCD file that contains all definitions for a CAN network. It typically includes the XML namespace declaration and schema reference.

```xml
<NetworkDefinition xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" 
                   xmlns="http://kayak.2codeornot2code.org/1.0" 
                   xsi:noNamespaceSchemaLocation="Definition.xsd">
```

### Node

Represents a physical node (ECU) in the network, with attributes for ID and name.

```xml
<Node id="1" name="Node1" />
```

### Bus

Defines a CAN bus containing multiple messages.

```xml
<Bus name="Bus">
  <!-- Messages defined here -->
</Bus>
```

### Message

Defines a CAN message with attributes for ID, name, length, and optional interval.

```xml
<Message id="0x001" name="Message1" length="5">
  <!-- Signals, producers, etc. defined here -->
</Message>
```

Key attributes include:
- `id`: The CAN message ID (in hexadecimal)
- `name`: A human-readable name for the message
- `length`: The message length in bytes
- `interval`: Optional message transmission interval in ms
- `format`: Optional message format (e.g., "extended" for extended frame format)

### Signal

Defines a signal within a message with attributes for name, offset, length, etc.

```xml
<Signal name="Signal1" offset="0" length="8" />
```

Key attributes include:
- `name`: Signal name
- `offset`: Bit offset within the message
- `length`: Signal length in bits (optional, defaults to 1)
- `endianess`: Byte order ("little" or "big", defaults to "little")

### Value

Defines the characteristics of a signal value including type, scaling, unit, etc.

```xml
<Value min="0" max="100" slope="0.05" intercept="-40" unit="Cel" type="signed" />
```

Key attributes include:
- `type`: Data type (e.g., "signed", "unsigned", "single", "double")
- `min`/`max`: Value range
- `slope`/`intercept`: Scaling parameters
- `unit`: Engineering unit

### LabelSet and Label

Defines value-to-text mappings (enumerations) for a signal.

```xml
<LabelSet>
  <Label name="label1" value="0" />
  <Label name="label2" value="1" />
</LabelSet>
```

### Multiplex and MuxGroup

Defines multiplexed signals, where the content of a message depends on a multiplexer value.

```xml
<Multiplex name="Mux1" offset="16" length="2">
  <MuxGroup count="0">
    <!-- Signals for multiplexer value 0 -->
  </MuxGroup>
  <MuxGroup count="1">
    <!-- Signals for multiplexer value 1 -->
  </MuxGroup>
</Multiplex>
```

Sources: [tests/files/kcd/dump.kcd:1-67]()

## KCD Format in CANtools

CANtools provides seamless integration with KCD files, allowing users to load KCD files into the internal database representation and dump databases back to KCD format.

```mermaid
graph TD
    subgraph "KCD Handling in CANtools"
        USER["User/Application"] --> LOAD["load_file()"]
        USER --> DUMP["dump_file()"]
        
        LOAD --> FMT["Format Detection"]
        FMT -->|"KCD Format"| KCD_PARSER["KCD Parser"]
        KCD_PARSER --> DB["Database Object"]
        
        DB --> MSGS["Messages"]
        DB --> SIGS["Signals"]
        DB --> NODES["Nodes"]
        
        DB --> DUMP
        DUMP -->|"KCD Format"| KCD_OUT["KCD File"]
    end
```

The KCD parser in CANtools handles the conversion between the XML structure of KCD files and the unified internal database representation. This allows for consistent handling of CAN network definitions regardless of the source format.

Sources: [tests/test_convert.py:166-203]()

## Loading and Dumping KCD Files

### Loading KCD Files

To load a KCD file in CANtools:

```python
import cantools

# Load a KCD file
db = cantools.database.load_file('path/to/file.kcd')
```

The `load_file` function automatically detects the file format based on extension and content, and uses the appropriate parser.

### Dumping to KCD Format

To dump a database object to a KCD file:

```python
# Dump a database to KCD format
cantools.database.dump_file(db, 'output.kcd')
```

### Signal Ordering in KCD

Unlike with the DBC format, signals in KCD files are not automatically sorted when dumping. The order of signals in the loaded database is preserved by default. However, custom sorting can be applied:

```python
# Sort signals by name when dumping
def sort_signals(signals):
    return sorted(signals, key=lambda sig: sig.name)

cantools.database.dump_file(db, 'output.kcd', sort_signals=sort_signals)
```

Sources: [tests/test_convert.py:166-203]()

## Comparing KCD with Other Formats

The table below compares key features of KCD with other formats supported by CANtools:

| Feature | KCD | DBC | SYM | ARXML |
|---------|-----|-----|-----|-------|
| Format | XML | Text-based | Text-based | XML |
| Origin | Kayak project | Vector CANdb++ | PEAK-System | AUTOSAR |
| Multiplexed signals | Yes | Yes | Limited | Yes |
| Signal data types | Basic + float | Basic + float | Basic | Comprehensive |
| Node definitions | Explicit | Implicit | Limited | Comprehensive |
| Signal value scaling | Yes | Yes | Yes | Yes |
| Extended frames | Attribute | Implicit in ID | Limited | Yes |
| Open format | Yes | No (proprietary) | Yes | Yes |
| Industry adoption | Medium | High | Medium | High |

KCD's XML structure provides advantages for:
1. Human readability with proper XML formatting
2. Easy parsing using standard XML libraries
3. Clear hierarchical organization of network components
4. Explicit producer/consumer relationships between nodes and signals

Sources: [tests/test_convert.py:79-137]()

## Example KCD File Structure

Here's an annotated example of a simple KCD file structure:

```xml
<NetworkDefinition xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns="http://kayak.2codeornot2code.org/1.0">
  <Document version="1.0" />
  
  <!-- Node definitions -->
  <Node id="1" name="Engine" />
  <Node id="2" name="Transmission" />
  
  <!-- Bus definition -->
  <Bus name="Powertrain">
    <!-- Message definition -->
    <Message id="0x100" name="EngineStatus" length="8">
      <Producer>
        <NodeRef id="1" />
      </Producer>
      
      <!-- Simple signal -->
      <Signal name="EngineSpeed" offset="0" length="16">
        <Consumer>
          <NodeRef id="2" />
        </Consumer>
        <Value min="0" max="16383" slope="1" intercept="0" unit="rpm" />
      </Signal>
      
      <!-- Signal with enumeration -->
      <Signal name="EngineRunning" offset="16" length="1">
        <Value type="unsigned" />
        <LabelSet>
          <Label name="Off" value="0" />
          <Label name="Running" value="1" />
        </LabelSet>
      </Signal>
      
      <!-- Multiplexed signals -->
      <Multiplex name="StatusType" offset="24" length="8">
        <MuxGroup count="0">
          <Signal name="OilPressure" offset="32" length="8">
            <Value slope="0.5" unit="kPa" />
          </Signal>
        </MuxGroup>
        <MuxGroup count="1">
          <Signal name="OilTemperature" offset="32" length="8">
            <Value slope="1" intercept="-40" unit="C" />
          </Signal>
        </MuxGroup>
      </Multiplex>
    </Message>
  </Bus>
</NetworkDefinition>
```

Sources: [tests/files/kcd/dump.kcd:1-67]()

## Conversion Between Formats

CANtools provides functionality to convert between different CAN database formats, including KCD to/from other formats like DBC:

```python
# Load a KCD file
db = cantools.database.load_file('input.kcd')

# Dump to DBC format
cantools.database.dump_file(db, 'output.dbc')

# Command-line conversion
# cantools convert input.kcd output.dbc
```

When converting between formats, CANtools maintains the semantic meaning of the network definition while adapting to the target format's syntax and capabilities.

Sources: [tests/test_convert.py:79-137]()

## Summary

The KCD format provides a structured, XML-based approach to defining CAN networks. Its hierarchical organization and explicit node relationships make it particularly useful for systems where these relationships need to be clearly documented. 

CANtools provides comprehensive support for KCD files, allowing them to be loaded, manipulated, and saved with the same API used for other CAN database formats. This enables seamless integration of KCD files into workflows that might also involve other formats like DBC or ARXML.

For more information about working with CAN databases in CANtools, see [Loading & Dumping](#2.2) and [Working with Messages & Signals](#2.3).

---

# Page: SYM Format

# SYM Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/database/can/formats/sym.py](src/cantools/database/can/formats/sym.py)
- [src/cantools/database/can/signal.py](src/cantools/database/can/signal.py)
- [src/cantools/subparsers/dump/formatting.py](src/cantools/subparsers/dump/formatting.py)
- [tests/files/dbc/motohawk_fd.dbc](tests/files/dbc/motohawk_fd.dbc)
- [tests/files/sym/test_multiline_enum.sym](tests/files/sym/test_multiline_enum.sym)
- [tests/test_convert.py](tests/test_convert.py)

</details>



This page documents the SYM format used to define CAN (Controller Area Network) databases within cantools. The SYM format is a text-based file format used primarily with PCAN tools to describe CAN networks, messages, and signals. This document explains the structure of SYM files, how they are parsed and generated by cantools, and how to work with SYM data within the library.

For information about other database formats supported by cantools, see the parent page [Database Formats](#2.1).

## SYM File Structure

A SYM file consists of a header followed by several distinct sections that define different aspects of a CAN network:

1. The file header declares the format version
2. The `{ENUMS}` section defines enumerations for signal values
3. The `{SIGNALS}` section defines the signals that can be used in messages
4. The `{SEND}`, `{RECEIVE}`, and `{SENDRECEIVE}` sections define messages and how signals are mapped within them

Here's a simple example of a SYM file structure:

```
FormatVersion=6.0 // Do not edit this line!
Title="SYM Database"

{ENUMS}
Enum=SampleEnum(0="Off", 1="On", 2="Error")

{SIGNALS}
Sig=Temperature unsigned 12 /u:"degC" /f:0.1 /o:0 /min:-40 /max:215 // Engine temperature

{SEND}
[EngineData]
ID=100h
Len=8
Sig="Temperature" 0
```

Sources: [src/cantools/database/can/formats/sym.py:976-991]()

### Structure Diagram

```mermaid
graph TD
    subgraph "SYM File Structure"
        Header["Header (FormatVersion, Title)"]
        ENUMS["ENUMS Section\n(Value Enumerations)"]
        SIGNALS["SIGNALS Section\n(Signal Definitions)"]
        SEND["SEND Section\n(ECU-transmitted Messages)"]
        RECEIVE["RECEIVE Section\n(ECU-received Messages)"]
        SENDRECEIVE["SENDRECEIVE Section\n(Bidirectional Messages)"]
        
        Header --> ENUMS
        ENUMS --> SIGNALS
        SIGNALS --> SEND
        SEND --> RECEIVE
        RECEIVE --> SENDRECEIVE
    end
```

Sources: [src/cantools/database/can/formats/sym.py:240-255](), [src/cantools/database/can/formats/sym.py:976-991]()

## Parsing SYM Files in cantools

cantools parses SYM files using a specialized parser built with the `textparser` library. The key components involved in parsing are:

1. `Parser60` - Defines the grammar for SYM 6.0 format
2. `load_string()` - Parses a SYM string into an internal database representation
3. Various helper functions that load specific sections

```mermaid
flowchart TD
    subgraph "SYM Parsing Process"
        symFile["SYM File/String"] --> load_string
        load_string --> parser["Parser60.parse()"]
        parser --> tokens["Tokenized SYM Data"]
        
        tokens --> load_version["_load_version()"]
        tokens --> load_enums["_load_enums()"]
        tokens --> load_signals["_load_signals()"]
        tokens --> load_messages["_load_messages()"]
        
        load_enums --> DB["Internal Database\nRepresentation"]
        load_signals --> DB
        load_messages --> DB
    end
```

Sources: [src/cantools/database/can/formats/sym.py:993-1007]()

## SYM Format Sections in Detail

### ENUMS Section

The `{ENUMS}` section defines named value mappings used to interpret signal values. Each enum consists of a name and a set of value-text pairs.

Syntax:
```
Enum=EnumName(ValueNumber1="TextDescription1", ValueNumber2="TextDescription2", ...)
```

Example:
```
Enum=pickled(0="pickle", 1="onion", 2="carrot", 3="banana")
```

In cantools, enums are converted to signal choice dictionaries when loaded.

Sources: [src/cantools/database/can/formats/sym.py:282-304](), [src/cantools/database/can/formats/sym.py:776-796]()

### SIGNALS Section

The `{SIGNALS}` section defines the signals that can be used in messages. Each signal defines its:
- Name
- Data type and length
- Byte order (big or little endian)
- Additional attributes like unit, scaling factor, offset, etc.

Syntax:
```
Sig=SignalName DataType Length [Options] [// Comment]
```

Example:
```
Sig=Engine_Speed unsigned 16 /u:"rpm" /f:0.5 /o:0 /min:0 /max:8000 // Engine rotational speed
```

Signal attributes supported in SYM format:

| Attribute | Format | Description |
|-----------|--------|-------------|
| /u: | /u:"unit" | Signal unit |
| /f: | /f:factor | Scale factor |
| /o: | /o:offset | Offset value |
| /min: | /min:value | Minimum value |
| /max: | /max:value | Maximum value |
| /e: | /e:enum_name | Reference to an enum |
| /spn: | /spn:number | J1939 Suspect Parameter Number |
| -m | -m | Big-endian byte order (default is little-endian) |

Sources: [src/cantools/database/can/formats/sym.py:190-211](), [src/cantools/database/can/formats/sym.py:833-852]()

### Message Sections

Messages are defined in one of three sections:
- `{SEND}` - Messages transmitted by the ECU
- `{RECEIVE}` - Messages received by the ECU
- `{SENDRECEIVE}` - Messages both transmitted and received

Syntax:
```
[MessageName]
ID=IDValue[h] [// Comment]
[Type=Extended]
Len=LengthValue
[CycleTime=TimeValue]
Sig="SignalName" StartBit
```

Example:
```
[EngineStatus]
ID=101h // Engine status message
Len=8
CycleTime=100
Sig="Engine_Speed" 16
Sig="Engine_Temperature" 0
```

Sources: [src/cantools/database/can/formats/sym.py:874-917](), [src/cantools/database/can/formats/sym.py:959-975]()

## Special Features

### Multiplexed Messages

SYM supports multiplexed messages, where one signal (the multiplexer) determines which other signals are present. The multiplexer is defined with a `Mux=` line:

```
[MultiplexedMessage]
ID=200h
Len=8
Mux="MultiplexerSignal" 0,3 0
Sig="Signal1" 3

[MultiplexedMessage]
Len=8
Mux="MultiplexerSignal" 0,3 1
Sig="Signal2" 3
```

Sources: [src/cantools/database/can/formats/sym.py:567-619](), [src/cantools/database/can/formats/sym.py:906-916]()

### CAN ID Ranges

SYM format supports defining a range of CAN IDs for a single message:

```
[RangeMessage]
ID=300h-305h
Len=8
Sig="Signal1" 0
```

This defines a message with IDs from 300h to 305h (inclusive).

Sources: [src/cantools/database/can/formats/sym.py:705-729]()

## Signal Representation in SYM

SYM files represent signals differently from other formats. In SYM, signals are defined once in the `{SIGNALS}` section, then referenced in messages by name and start bit. This differs from formats like DBC where signals are fully defined within each message.

```mermaid
classDiagram
    class SignalDefinition {
        name: string
        data_type: string
        length: int
        byte_order: string
        attributes: map
    }
    
    class Message {
        name: string
        id: int
        length: int
        signals: SignalReference[]
    }
    
    class SignalReference {
        signal_name: string
        start_bit: int
    }
    
    SignalDefinition --o SignalReference : "referenced by"
    Message *-- SignalReference : "contains"
```

Sources: [src/cantools/database/can/formats/sym.py:436-476](), [src/cantools/database/can/formats/sym.py:916-917]()

## Working with SYM Files in cantools

### Loading SYM Files

cantools automatically detects and parses SYM files when you use the `load_file()` function:

```python
import cantools

db = cantools.database.load_file('my_database.sym')
```

Internally, the loader uses the `load_string()` function in the sym.py module.

Sources: [src/cantools/database/can/formats/sym.py:993-1007]()

### Dumping to SYM Format

You can convert a database to SYM format using:

```python
cantools.database.dump_file(db, 'output.sym')
```

Or get a string representation with:

```python
sym_string = cantools.database.dump_string(db, format='sym')
```

Sources: [src/cantools/database/can/formats/sym.py:977-991]()

### Converting Between Formats

The `cantools convert` command can be used to convert between SYM and other formats:

```
cantools convert input.sym output.dbc
```

Sources: [tests/test_convert.py:207-219]()

## SYM Format Limitations

- cantools only supports SYM format version 6.0
- Signal names are limited to 32 characters due to PCAN Symbol Editor limitations
- Some cantools features may not be fully represented in SYM format
- The SYM format has specific ways of representing message directionality (SEND/RECEIVE/SENDRECEIVE)

Sources: [src/cantools/database/can/formats/sym.py:44](), [src/cantools/database/can/formats/sym.py:998-999]()

## Mapping Between SYM and Internal Representation

The following diagram shows how SYM file components map to cantools internal database objects:

```mermaid
graph LR
    subgraph "SYM File"
        symEnums["ENUMS Section"]
        symSignals["SIGNALS Section"]
        symMessages["Message Sections\n(SEND/RECEIVE/SENDRECEIVE)"]
    end
    
    subgraph "cantools Database"
        dbMessage["Message Objects"]
        dbSignal["Signal Objects"]
        dbChoices["Signal Choices"]
    end
    
    symEnums --> dbChoices
    symSignals --> dbSignal
    symMessages --> dbMessage
    dbMessage --> dbSignal
    dbSignal --> dbChoices
```

Sources: [src/cantools/database/can/formats/sym.py:442-476](), [src/cantools/database/can/formats/sym.py:846-852]()

## Signal Bit Representation

SYM has a specific way of representing signal bit positions, especially for big-endian signals. The function `_convert_start()` handles the conversion between SYM bit positions and the internal representation:

```python
def _convert_start(start, byte_order):
    if byte_order == 'big_endian':
        start = (8 * (start // 8) + (7 - (start % 8)))
    return start
```

Sources: [src/cantools/database/can/formats/sym.py:478-481]()

This conversion is crucial to understand when working with signal bit positions in SYM files.

---

# Page: ARXML Format

# ARXML Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/arxml/system-3.2.3.arxml](tests/files/arxml/system-3.2.3.arxml)
- [tests/files/arxml/system-4.2.arxml](tests/files/arxml/system-4.2.arxml)
- [tests/files/dbc/motohawk_fd.dbc](tests/files/dbc/motohawk_fd.dbc)
- [tests/test_convert.py](tests/test_convert.py)
- [tests/test_list.py](tests/test_list.py)

</details>



This document describes the ARXML (AUTOSAR XML) format support in the cantools library. ARXML is the standard exchange format used in AUTOSAR (AUTomotive Open System ARchitecture) that provides a structured way to describe automotive electronic systems, including CAN networks, ECUs, signals, and more. For information about other database formats supported by cantools, see [Database Formats](#2.1).

## Overview

ARXML is an XML-based file format that contains hierarchical definitions of automotive network systems. Cantools supports parsing ARXML files to extract CAN-related information such as messages, signals, nodes (ECUs), and bus properties.

The library supports both AUTOSAR 3.x and 4.x ARXML versions, which have different namespaces and slightly different structures.

```mermaid
graph TD
    Client["User Application"] -->|"load_file('file.arxml')"| Parser["ARXML Parser"]
    Parser --> Loader["Database Loader"]
    Loader --> Database["Database Object"]
    Database --> Messages["Messages"]
    Database --> Signals["Signals"] 
    Database --> Nodes["Nodes"]
    Database --> Buses["Buses"]
```

*Diagram: ARXML parsing flow in cantools*

Sources: [tests/files/arxml/system-4.2.arxml:1-2](tests/files/arxml/system-4.2.arxml:1-2), [tests/test_list.py:107-164](tests/test_list.py:107-164)

## ARXML Structure in Cantools

Cantools extracts CAN-related information from the complex hierarchical structure of ARXML files. Here's a simplified view of the key ARXML elements that cantools processes:

```mermaid
graph TD
    AUTOSAR["AUTOSAR Root"] --> Packages["AR-PACKAGES"]
    Packages --> Cluster["Cluster Package"]
    Packages --> ECU["ECU Package"]
    Packages --> SystemSignals["System Signals"]
    
    Cluster --> CanCluster["CAN-CLUSTER"]
    CanCluster --> PhysicalChannels["PHYSICAL-CHANNELS"]
    PhysicalChannels --> FrameTriggerings["FRAME-TRIGGERINGS"]
    FrameTriggerings --> CanFrames["CAN Frames"]
    
    ECU --> ECUInstances["ECU-INSTANCE"]
    
    SystemSignals --> SignalDefs["Signal Definitions"]
    
    CanFrames --> PDUMappings["PDU-TO-FRAME-MAPPINGS"]
    PDUMappings --> PDUs["PDUs (I-PDUs)"]
    PDUs --> SignalMappings["Signal Mappings"]
    SignalMappings --> ISignals["I-SIGNAL"]
```

*Diagram: Key ARXML elements processed by cantools*

Sources: [tests/files/arxml/system-4.2.arxml:2-395](tests/files/arxml/system-4.2.arxml:2-395)

## Supported Features

### ECU (Node) Information

Cantools extracts ECU/node information from ARXML files, including:
- Node names
- Node comments (potentially in multiple languages)

Example from test files:

```
DJ:
Dancer:
  Comment[FOR-ALL]: Rhythm is a Dancer!
Guard:
```

Sources: [tests/test_list.py:147-164](tests/test_list.py:147-164), [tests/files/arxml/system-4.2.arxml:5-48](tests/files/arxml/system-4.2.arxml:5-48)

### Bus Properties

Cantools can extract bus-level properties:
- Baudrate
- CAN-FD capability
- FD baudrate (if applicable)
- Protocol version

Example from test files:

```
Cluster0:
  Comment[FOR-ALL]: The great CAN cluster
  Baudrate: 500000
  CAN-FD enabled: True
  FD Baudrate: 2000000
```

Sources: [tests/test_list.py:485-503](tests/test_list.py:485-503), [tests/files/arxml/system-4.2.arxml:183-293](tests/files/arxml/system-4.2.arxml:183-293)

### Message Properties

Detailed message properties are extracted from ARXML files:

| Property | Description |
|----------|-------------|
| Name | Message name |
| Frame ID | CAN identifier for the message |
| Size | Message length in bytes |
| Extended frame | Whether the message uses extended CAN ID |
| CAN-FD frame | Whether the message uses CAN-FD format |
| Cycle time | Message transmission interval (if specified) |
| Network management | Whether it's a network management frame |
| Security features | End-to-end protection, authentication |

Sources: [tests/test_list.py:167-225](tests/test_list.py:167-225), [tests/files/arxml/system-4.2.arxml:296-394](tests/files/arxml/system-4.2.arxml:296-394)

### Signal Properties

Cantools extracts detailed signal information:

| Property | Description |
|----------|-------------|
| Name | Signal name |
| Start bit | Bit position where signal starts |
| Length | Size of signal in bits |
| Byte order | Endianness (little_endian/big_endian) |
| Signed | Whether signal is signed |
| Initial value | Default value if specified |
| Scaling | Scaling factor for physical value conversion |
| Offset | Offset for physical value conversion |
| Min/Max | Range limits |
| Unit | Measurement unit |
| Values | Named values (enumeration values) |
| Comments | Signal descriptions |

Sources: [tests/test_list.py:192-222](tests/test_list.py:192-222), [tests/files/arxml/system-4.2.arxml:396-710](tests/files/arxml/system-4.2.arxml:396-710)

### Multiplexed Messages

Cantools supports multiplexed messages defined in ARXML:
- Multiplexer signals (selector signals)
- Dynamically selected signal sets based on multiplexer value
- Static signals that appear in all variants

```mermaid
graph TD
    Message["Multiplexed Message"] --> Static["Static Signals"]
    Message --> Selector["Multiplexer Signal"]
    Message --> Dynamic["Dynamic Signals"]
    
    Selector -->|"value = 0"| DynamicSet0["Signal Set 0"]
    Selector -->|"value = 1"| DynamicSet1["Signal Set 1"]
    Selector -->|"value = n"| DynamicSetN["Signal Set n"]
```

*Diagram: Structure of a multiplexed message in ARXML*

Sources: [tests/files/arxml/system-4.2.arxml:772-780](tests/files/arxml/system-4.2.arxml:772-780)

### Security Features

Cantools can extract security-related features from ARXML files:
- End-to-end protection profiles
- Data IDs for protection
- Authentication information
- Freshness values

Example output from test files:

```
End-to-end properties:
  Category: Profile5
  Data IDs: [321]
  Protected size: 4 bytes
Is secured: True
Security properties:
  Authentication algorithm: KnockKnock
  Freshness algorithm: SmellyCheese
  Data ID: 1337
  Authentication transmit bits: 10
  Freshness counter size: 32 bits
  Freshness counter transmit size: 6 bits
  Secured size: 4 bytes
```

Sources: [tests/test_list.py:407-480](tests/test_list.py:407-480)

## Loading and Using ARXML Files

### Loading ARXML Files

ARXML files can be loaded using the `load_file` or `load_string` functions in the cantools.database module:

```python
import cantools

# Load an ARXML file
db = cantools.database.load_file('path/to/file.arxml')

# List all messages
for message in db.messages:
    print(f"{message.name}: 0x{message.frame_id:x}")
```

### Converting To/From ARXML

Cantools can convert between different CAN database formats:

```python
import cantools

# Load an ARXML file
db = cantools.database.load_file('input.arxml')

# Convert to DBC format
cantools.database.dump_file(db, 'output.dbc')
```

The conversion process preserves most information but may have limitations when converting between formats with different capabilities.

Sources: [tests/test_convert.py:1-235](tests/test_convert.py:1-235)

## ARXML Version Differences

Cantools handles both AUTOSAR 3.x and 4.x ARXML formats:

| Feature | AUTOSAR 3.x | AUTOSAR 4.x |
|---------|-------------|-------------|
| Namespace | `xmlns="http://autosar.org/3.2.3"` | `xmlns="http://autosar.org/schema/r4.0"` |
| Package hierarchy | `TOP-LEVEL-PACKAGES` | `AR-PACKAGES` |
| UUID handling | Less prevalent | More consistent UUID attributes |
| ECU structure | Simpler | More detailed |

Sources: [tests/files/arxml/system-3.2.3.arxml:1-2](tests/files/arxml/system-3.2.3.arxml:1-2), [tests/files/arxml/system-4.2.arxml:1-2](tests/files/arxml/system-4.2.arxml:1-2)

## ARXML to Internal Model Mapping

The following diagram shows how cantools maps ARXML entities to its internal database model:

```mermaid
graph TD
    ARXML["ARXML File"] --> Parser["ARXML Parser"]
    Parser --> Database["Database Object"]
    
    CanCluster["CAN-CLUSTER"] -->|"mapped to"| Bus["Bus Object"]
    ECUInstance["ECU-INSTANCE"] -->|"mapped to"| Node["Node Object"]
    CanFrame["CAN-FRAME"] -->|"mapped to"| Message["Message Object"]
    ISignal["I-SIGNAL"] -->|"mapped to"| Signal["Signal Object"]
    
    FrameTriggering["FRAME-TRIGGERING"] -->|"extracts"| FrameInfo["Frame ID, Properties"]
    PDUtoFrameMapping["PDU-TO-FRAME-MAPPING"] -->|"resolves"| SignalMapping["Signal Layout"]
    
    Database --> Bus
    Database --> Node
    Database --> Message
    Message --> Signal
```

*Diagram: Mapping between ARXML entities and cantools internal model*

Sources: [tests/test_list.py:167-225](tests/test_list.py:167-225), [tests/test_list.py:110-122](tests/test_list.py:110-122)

## Conclusion

Cantools provides robust support for ARXML files, allowing users to extract CAN network information from AUTOSAR specifications. The library handles the complexity of ARXML structures, converting them into a simplified, consistent internal model that can be easily used for CAN bus operations or converted to other formats.

---

# Page: Diagnostics (CDD)

# Diagnostics (CDD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/cdd/example-diddatarefs.cdd](tests/files/cdd/example-diddatarefs.cdd)
- [tests/files/cdd/invalid-bo-example.cdd](tests/files/cdd/invalid-bo-example.cdd)
- [tests/files/cdd/le-example.cdd](tests/files/cdd/le-example.cdd)
- [tests/test_diagnostics_database.py](tests/test_diagnostics_database.py)

</details>



## Purpose and Scope

This page documents the diagnostics capabilities in CANtools using the CDD (CANdela Diagnostic Description) format. The CANtools library provides functionality for loading, parsing, and working with automotive diagnostic data defined in CDD files, including encoding and decoding of diagnostic data for communication with electronic control units (ECUs).

For information about other supported database formats, see [Database Formats](#2.1).

## Overview of Diagnostic Functionality

CANtools provides a dedicated diagnostics framework that enables working with CDD files to perform diagnostic operations. Unlike the standard CAN message handling, diagnostic data is organized around DIDs (Diagnostic IDs) rather than messages and signals.

```mermaid
graph TD
    CDD["CDD File (.cdd)"] --> |"load_file()"| DB["Diagnostics Database"]
    DB --> |"get_did_by_name()"| DID["Diagnostic ID (DID)"]
    DB --> |"get_did_by_identifier()"| DID
    DID --> |"get_data_by_name()"| DATA["Data Element"]
    DID --> |"encode()"| BIN["Binary Data"]
    BIN --> |"decode()"| DICT["Decoded Dictionary"]
    
    subgraph "Data Element Properties"
        DATA --> NAME["name"]
        DATA --> START["start position"]
        DATA --> LENGTH["length (bits)"]
        DATA --> BYTEORDER["byte_order"]
        DATA --> SCALE["scale"]
        DATA --> OFFSET["offset"]
        DATA --> CHOICES["choices (enum)"]
    end
```

Sources: [tests/test_diagnostics_database.py:11-148](). [tests/test_diagnostics_database.py:173-211]()

## Diagnostic Data Structure

The diagnostic database follows a hierarchical structure where the database contains DIDs, and each DID contains one or more data elements.

```mermaid
classDiagram
    class "DiagnosticsDatabase" {
        dids
        get_did_by_name()
        get_did_by_identifier()
    }
    
    class "Did" {
        name
        identifier
        length
        datas
        encode()
        decode()
        get_data_by_name()
    }
    
    class "Data" {
        name
        start
        length
        byte_order
        scale
        offset
        minimum
        maximum
        unit
        choices
    }
    
    "DiagnosticsDatabase" --> "Did" : contains
    "Did" --> "Data" : contains
```

Sources: [tests/test_diagnostics_database.py:34-58](). [tests/test_diagnostics_database.py:173-197]()

## Loading CDD Files

CANtools provides methods to load CDD files into a diagnostics database.

### Loading a CDD File

```python
import cantools

# Load a CDD file
db = cantools.db.load_file('path/to/file.cdd', encoding='iso-8859-1')

# Or create an empty diagnostics database and add CDD file
db = cantools.db.diagnostics.Database()
db.add_cdd_file('path/to/file.cdd', encoding='iso-8859-1')
```

Both little-endian and big-endian formats are supported. The appropriate format is automatically determined from the file.

Sources: [tests/test_diagnostics_database.py:11-13](). [tests/test_diagnostics_database.py:151-152](). [tests/test_diagnostics_database.py:476-478](). [tests/test_diagnostics_database.py:480-482]()

### Byte Order Handling

CDD files support both little-endian and big-endian byte orders. If an invalid byte order is encountered, a `ParseError` is raised.

```python
# This will raise a ParseError with message "Unknown byte order code: 4321"
try:
    db.add_cdd_file('invalid-bo-example.cdd', encoding='iso-8859-1')
except cantools.database.ParseError as e:
    print(str(e))
```

Sources: [tests/test_diagnostics_database.py:485-491]()

## Working with DIDs (Diagnostic IDs)

Once a CDD file is loaded, you can work with the DIDs (Diagnostic IDs) it contains.

### Accessing DIDs

```python
# Get a list of all DIDs
all_dids = db.dids

# Get a DID by name
did = db.get_did_by_name('ECU_Identification')

# Get a DID by identifier
did = db.get_did_by_identifier(144)  # Decimal identifier
```

Sources: [tests/test_diagnostics_database.py:14-32](). [tests/test_diagnostics_database.py:74-76](). [tests/test_diagnostics_database.py:153-171]()

### DID Properties

Each DID has the following properties:

| Property | Description |
|----------|-------------|
| `name` | Name of the DID |
| `identifier` | Numeric identifier |
| `length` | Length in bytes |
| `datas` | List of data elements |

Sources: [tests/test_diagnostics_database.py:34-46](). [tests/test_diagnostics_database.py:173-185]()

### Accessing Data Elements

Each DID contains one or more data elements that can be accessed by name:

```python
# Get a specific data element
data = did.get_data_by_name('Diagnostic_Identification')
```

Sources: [tests/test_diagnostics_database.py:48-49](). [tests/test_diagnostics_database.py:187-188]()

### Data Element Properties

Data elements have the following properties:

| Property | Description |
|----------|-------------|
| `name` | Name of the data element |
| `start` | Start bit position |
| `length` | Length in bits |
| `byte_order` | Byte order ('little_endian' or 'big_endian') |
| `scale` | Scaling factor |
| `offset` | Offset value |
| `minimum` | Minimum value |
| `maximum` | Maximum value |
| `unit` | Unit of measurement (if applicable) |
| `choices` | Dictionary mapping numeric values to string labels (if applicable) |

Sources: [tests/test_diagnostics_database.py:48-58](). [tests/test_diagnostics_database.py:187-197]()

## Encoding and Decoding

DIDs provide methods to encode Python dictionaries to binary data and decode binary data back to dictionaries.

```mermaid
graph LR
    subgraph "Encoding Process"
        DICT["Python Dictionary"] -->|"did.encode()"| BIN["Binary Data (bytes)"]
    end
    
    subgraph "Decoding Process"
        BIN2["Binary Data (bytes)"] -->|"did.decode()"| DICT2["Python Dictionary"]
    end
```

Sources: [tests/test_diagnostics_database.py:60-72](). [tests/test_diagnostics_database.py:199-211]()

### Encoding Example

```python
# Dictionary with data values
decoded_did = {
    'Ident_Number_7_6': 0x1234,
    'Ident_Number_5_4': 0x5678,
    'Ident_Number_3_2': 0x9012,
    'Ident_Number_1_0': 0x3456,
    'Diagnostic_Identification': 0xabcd
}

# Encode to binary data
encoded = did.encode(decoded_did)  # Results in bytes object
```

Sources: [tests/test_diagnostics_database.py:60-70](). [tests/test_diagnostics_database.py:199-208]()

### Decoding Example

```python
# Binary data (bytes object)
encoded_did = b'\x12\x34\x56\x78\x90\x12\x34\x56\xab\xcd'  # Big-endian example
# or
encoded_did = b'\x34\x12\x78\x56\x12\x90\x56\x34\xcd\xab'  # Little-endian example

# Decode to dictionary
decoded = did.decode(encoded_did)
```

Sources: [tests/test_diagnostics_database.py:70-72](). [tests/test_diagnostics_database.py:209-211]()

## Handling Different Value Types

CANtools supports different types of values in diagnostic data including:

### Numeric Values

Simple numeric values use the `scale` and `offset` properties for conversion.

```python
# Example of numeric values
decoded_did = {
    'ampl': 1,
    'period': 40,  # With scale=20, this represents 40*20 = 800
    'value': 3
}
```

Sources: [tests/test_diagnostics_database.py:78-114](). [tests/test_diagnostics_database.py:215-253]()

### Enumerated Values (Choices)

Some data elements have predefined choices, mapping numeric values to string labels.

```python
# Example with enumerated values
decoded_did = {
    'Country_variant': 'Europe',  # Mapped from numeric value 1
    'Vehicle_type': 'Sedan',      # Mapped from numeric value 2
    'Special_setting': 3          # No mapping, kept as numeric
}
```

When a value has choices defined, encoding accepts the string label and decoding returns the string label.

Sources: [tests/test_diagnostics_database.py:117-148](). [tests/test_diagnostics_database.py:256-287]()

## String Representation

The diagnostics database and its components can be represented as strings for debugging or display purposes:

```python
# Print string representation of the database
print(repr(db))
```

The string representation includes all DIDs with their data elements and properties.

Sources: [tests/test_diagnostics_database.py:289-380](). [tests/test_diagnostics_database.py:382-473]()

## Implementation Details

The diagnostics functionality is implemented separately from the regular CAN database functionality, with specialized classes for handling diagnostic data.

```mermaid
graph TD
    subgraph "CANtools Database System"
        DB_MODULE["cantools.db module"]
        DB_MODULE --> CAN_DB["CAN Database"]
        DB_MODULE --> DIAG_DB["Diagnostics Database"]
        
        DIAG_DB --> DIDS["DIDs (Diagnostic IDs)"]
        DIDS --> DATA["Data Elements"]
        
        CAN_DB --> MSGS["Messages"]
        MSGS --> SIGS["Signals"]
    end
```

Sources: [tests/test_diagnostics_database.py:476-482]()

## Error Handling

CANtools includes proper error handling for diagnostic operations:

```python
try:
    # Attempt to load a CDD file with invalid byte order
    db.add_cdd_file('invalid-bo-example.cdd', encoding='iso-8859-1')
except cantools.database.ParseError as e:
    # Handle the error
    print(f"Error: {str(e)}")  # Outputs: "Error: Unknown byte order code: 4321"
```

Sources: [tests/test_diagnostics_database.py:485-491]()

## Advanced Feature: DID Data References

CANtools supports CDD files with DID data references, allowing for more complex diagnostic data structures.

```python
# Load a CDD file with DID data references
db = cantools.db.load_file('example-diddatarefs.cdd', encoding='iso-8859-1')
```

Sources: [tests/test_diagnostics_database.py:493-495]()

---

# Page: Loading & Dumping

# Loading & Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonpackage.yml](.github/workflows/pythonpackage.yml)
- [src/cantools/database/__init__.py](src/cantools/database/__init__.py)
- [tests/test_database.py](tests/test_database.py)
- [tox.ini](tox.ini)

</details>



This page explains how to load CAN databases from files and strings, and how to dump them back to files. For information about the different database formats supported by CANtools, see [Database Formats](#2.1).

## Overview

CANtools provides functions to load CAN bus databases from files or strings in various formats (DBC, KCD, SYM, ARXML, CDD) and to dump these databases back to files. The loading and dumping process is handled by dedicated functions in the `cantools.database` module.

```mermaid
graph TD
    subgraph "Loading Process"
        F["File/String Input"] --> FD["Format Detection"]
        FD --> Parser["Format-specific Parser"]
        Parser --> DB["Database Object"]
    end
    
    subgraph "Dumping Process"
        DB2["Database Object"] --> SF["String Formatting"]
        SF --> FW["File Writing"]
    end
    
    DB --> DB2
```

Sources: [src/cantools/database/__init__.py:53-394]()

## Loading Databases

CANtools provides several functions for loading CAN database files:

```mermaid
flowchart TD
    subgraph "Loading Functions"
        load_file["load_file()"] --> load["load()"]
        load --> load_string["load_string()"]
    end
    
    subgraph "Format-Specific Loading"
        load_string --> FormatDetect{"Format Detection"}
        FormatDetect -->|"ARXML"| ARXML["add_arxml_string()"]
        FormatDetect -->|"DBC"| DBC["add_dbc_string()"]
        FormatDetect -->|"KCD"| KCD["add_kcd_string()"]
        FormatDetect -->|"SYM"| SYM["add_sym_string()"]
        FormatDetect -->|"CDD"| CDD["add_cdd_string()"]
    end
    
    ARXML --> DatabaseObj["Database Object"]
    DBC --> DatabaseObj
    KCD --> DatabaseObj
    SYM --> DatabaseObj
    CDD --> DatabaseObj
```

Sources: [src/cantools/database/__init__.py:70-195](), [src/cantools/database/__init__.py:247-278](), [src/cantools/database/__init__.py:281-395]()

### Loading from a File

To load a database from a file, use the `load_file()` function:

```python
import cantools

# Basic usage
db = cantools.database.load_file('my_database.dbc')

# With explicit format
db = cantools.database.load_file('my_database.arxml', database_format='arxml')

# With custom encoding
db = cantools.database.load_file('my_database.dbc', encoding='utf-8')
```

The `load_file()` function automatically detects the database format based on the file extension if the `database_format` parameter is not specified. It also selects an appropriate encoding based on the database format.

#### Default Encodings

| Database Format | Default Encoding |
|-----------------|------------------|
| ARXML           | utf-8            |
| DBC             | cp1252           |
| KCD             | utf-8            |
| SYM             | cp1252           |
| CDD             | utf-8            |

Sources: [src/cantools/database/__init__.py:70-194]()

### Loading from a String

You can load a database from a string using `load_string()`:

```python
# Load from a string with automatic format detection
db = cantools.database.load_string(database_string)

# Explicit format
db = cantools.database.load_string(database_string, database_format='dbc')
```

Sources: [src/cantools/database/__init__.py:281-395]()

### Loading from a File-like Object

You can also load a database from an already opened file handle using `load()`:

```python
with open('my_database.dbc', 'r', encoding='cp1252') as f:
    db = cantools.database.load(f)
```

This is useful when you need more control over file opening, such as specifying platform-dependent encodings.

Sources: [src/cantools/database/__init__.py:247-278]()

### Database Caching

CANtools supports caching loaded databases to improve performance when repeatedly loading the same database:

```python
# Enable caching by specifying a cache directory
db = cantools.database.load_file('large_database.dbc', cache_dir='/tmp/cantools_cache')
```

You can also enable caching globally by setting the `CANTOOLS_CACHE_DIR` environment variable.

The cache key is constructed from:
- The database file path
- File modification time
- All arguments that may influence the result

Sources: [src/cantools/database/__init__.py:130-137](), [src/cantools/database/__init__.py:158-194]()

## Dumping Databases

To save a database to a file, use the `dump_file()` function:

```mermaid
graph TD
    subgraph "Dumping Process"
        DB["Database Object"] --> FormatSelect["Format Selection"]
        FormatSelect -->|"DBC"| DBC["as_dbc_string()"]
        FormatSelect -->|"KCD"| KCD["as_kcd_string()"]
        FormatSelect -->|"SYM"| SYM["as_sym_string()"]
        
        DBC --> FileWrite["Write to File"]
        KCD --> FileWrite
        SYM --> FileWrite
    end
```

Sources: [src/cantools/database/__init__.py:196-244]()

### Basic Usage

```python
# Load a database
db = cantools.database.load_file('input.dbc')

# Modify the database
# ...

# Dump to a file (format inferred from extension)
cantools.database.dump_file(db, 'output.dbc')

# Explicitly specify the format
cantools.database.dump_file(db, 'output.txt', database_format='dbc')

# Specify encoding
cantools.database.dump_file(db, 'output.dbc', encoding='utf-8')
```

### Supported Output Formats

CANtools supports dumping databases to the following formats:
- DBC
- KCD
- SYM

Note that ARXML and CDD formats are not supported for dumping.

Sources: [src/cantools/database/__init__.py:233-241]()

### Signal Sorting

When dumping databases, signals can be sorted in different ways:

```python
# Default sorting (by start bit for DBC)
cantools.database.dump_file(db, 'output.dbc')

# No sorting
cantools.database.dump_file(db, 'output.dbc', sort_signals=None)

# Custom sorting (by signal name)
cantools.database.dump_file(
    db, 
    'output.dbc', 
    sort_signals=lambda signals: list(sorted(signals, key=lambda sig: sig.name))
)
```

Different formats have different default sorting behaviors:
- DBC: Signals are sorted by start bit in descending order
- KCD: Signals are not sorted by default

Sources: [src/cantools/database/__init__.py:203-209]()

## Additional Options

When loading or dumping databases, several options are available to customize the behavior:

### Frame ID Mask

For CAN networks where not all bits of the frame ID are used for message identification:

```python
# Only use the lowest 8 bits of the frame ID
db = cantools.database.load_file('my_database.dbc', frame_id_mask=0xff)
```

Sources: [src/cantools/database/__init__.py:73](), [tests/test_database.py:393-405]()

### Pruning Choices

Signal choices often include the signal name as a prefix. You can remove this redundancy:

```python
# Enable pruning of choice names (default)
db = cantools.database.load_file('my_database.dbc', prune_choices=True)

# Keep original choice names
db = cantools.database.load_file('my_database.dbc', prune_choices=False)
```

Sources: [src/cantools/database/__init__.py:74](), [src/cantools/database/__init__.py:126-128](), [tests/test_database.py:442-470]()

### Strict Mode

Controls validation during encoding and decoding:

```python
# Enable strict validation (default)
db = cantools.database.load_file('my_database.dbc', strict=True)

# Disable strict validation
db = cantools.database.load_file('my_database.dbc', strict=False)
```

Sources: [src/cantools/database/__init__.py:75](), [tests/test_database.py:857-866]()

## Database Format Detection

When loading databases without specifying a format, CANtools attempts to load the data in each supported format until one succeeds. The detection order is:

1. ARXML
2. DBC
3. KCD
4. SYM
5. CDD

If all formats fail, an `UnsupportedDatabaseFormatError` is raised with information about why each format failed.

Sources: [src/cantools/database/__init__.py:351-395](), [src/cantools/database/__init__.py:14-50]()

## Working with the Database Object

After loading, you can work with the database object directly:

```python
# Load a database
db = cantools.database.load_file('my_database.dbc')

# Get basic information
print(db.version)
print(len(db.messages))
print(len(db.nodes))

# Access a message by name or frame ID
message = db.get_message_by_name('Engine_Status')
message = db.get_message_by_frame_id(0x123)

# Convert database to string format
dbc_string = db.as_dbc_string()
kcd_string = db.as_kcd_string()
sym_string = db.as_sym_string()
```

For more details on working with messages and signals, see [Working with Messages & Signals](#2.3).

Sources: [tests/test_database.py:78-109]()

---

# Page: Working with Messages & Signals

# Working with Messages & Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/database/can/c_source.py](src/cantools/database/can/c_source.py)
- [src/cantools/database/can/formats/dbc.py](src/cantools/database/can/formats/dbc.py)
- [src/cantools/database/can/message.py](src/cantools/database/can/message.py)
- [src/cantools/subparsers/plot.py](src/cantools/subparsers/plot.py)
- [src/cantools/tester.py](src/cantools/tester.py)
- [tests/files/dbc/issue_636_negative_scaling.dbc](tests/files/dbc/issue_636_negative_scaling.dbc)
- [tests/files/dbc/long_names.dbc](tests/files/dbc/long_names.dbc)
- [tests/test_database.py](tests/test_database.py)

</details>



This page explains how to access and manipulate messages and signals within a CAN database using the cantools library. For information about encoding and decoding CAN messages, see [Message Encoding & Decoding](#3). For loading and saving databases, refer to [Loading & Dumping](#2.2).

## Understanding the Database Structure

A CAN database in cantools is organized hierarchically: a `Database` contains multiple `Message` objects, each containing multiple `Signal` objects.

```mermaid
graph TD
    Database["Database"] --> Message1["Message"]
    Database --> Message2["Message"]
    Database --> MessageN["..."]
    
    Message1 --> Signal1_1["Signal"]
    Message1 --> Signal1_2["Signal"]
    Message1 --> Signal1_M["..."]
    
    Message2 --> Signal2_1["Signal"]
    Message2 --> Signal2_2["Signal"]
```

Sources: [src/cantools/database/can/message.py:48-141](). [tests/test_database.py:70-120]()

## Accessing Messages

After loading a database, you can access messages using several methods:

```python
# Get message by name
message = db.get_message_by_name('MotorStatus')

# Get message by frame ID
message = db.get_message_by_frame_id(0x0A1)
```

Sources: [tests/test_database.py:115-116](). [tests/test_database.py:292-301]()

## Message Properties

Messages have various properties that provide information about the CAN message:

| Property | Description | Type |
|----------|-------------|------|
| `name` | Message name | string |
| `frame_id` | Message frame ID | integer |
| `length` | Data length in bytes | integer |
| `comment` | Message comment | string or None |
| `signals` | List of signals | list of Signal |
| `senders` | Sender nodes | list of string |
| `receivers` | Receiver nodes | set of string |
| `cycle_time` | Periodic transmission time | integer or None |
| `is_extended_frame` | Extended frame format | boolean |
| `is_fd` | CAN FD message | boolean |
| `is_multiplexed()` | Has multiplexed signals | boolean |
| `is_container` | Container message | boolean |
| `signal_tree` | Multiplexer hierarchy | list |

Example usage:

```python
print(f"Name: {message.name}")
print(f"Frame ID: 0x{message.frame_id:x}")
print(f"Length: {message.length} bytes")
print(f"Multiplexed: {message.is_multiplexed()}")
```

Sources: [src/cantools/database/can/message.py:228-506](). [tests/test_database.py:84-97]()

## Accessing Signals

Once you have a message, you can access its signals:

```python
# Get all signals in a message
signals = message.signals

# Get a specific signal by name
signal = message.get_signal_by_name('Temperature')
```

Sources: [src/cantools/database/can/message.py:310-318](). [tests/test_database.py:115-117]()

## Signal Properties

Signals also have various properties:

| Property | Description | Type |
|----------|-------------|------|
| `name` | Signal name | string |
| `start` | Start bit position | integer |
| `length` | Length in bits | integer |
| `byte_order` | 'big_endian' or 'little_endian' | string |
| `is_signed` | Signed signal | boolean |
| `is_float` | Floating-point signal | boolean |
| `scale` | Scaling factor | float |
| `offset` | Offset value | float |
| `minimum` | Minimum value | float or None |
| `maximum` | Maximum value | float or None |
| `unit` | Unit of measurement | string or None |
| `comment` | Signal comment | string or None |
| `choices` | Value to text mapping | dict or None |
| `is_multiplexer` | Multiplexer signal | boolean |
| `multiplexer_ids` | Multiplexer values | list or None |
| `initial` | Initial value (scaled) | float or None |
| `raw_initial` | Initial value (unscaled) | integer or None |

Example usage:

```python
print(f"Name: {signal.name}")
print(f"Range: {signal.minimum} to {signal.maximum} {signal.unit}")
print(f"Formula: raw * {signal.scale} + {signal.offset}")
```

Sources: [tests/test_database.py:90-96](). [tests/test_database.py:117-153]()

## Message Structure Types

CANtools supports different types of message structures:

### Regular Messages

Simple messages with a fixed set of signals.

### Multiplexed Messages

Messages where the available signals depend on a multiplexer value. The `signal_tree` property helps visualize this structure:

```mermaid
graph TD
    Message["Message"] -->|"signal_tree"| MultiplexerSignal["Multiplexer Signal"]
    MultiplexerSignal -->|"value 0"| SignalSet0["Signals for Value 0"]
    MultiplexerSignal -->|"value 1"| SignalSet1["Signals for Value 1"]
    
    SignalSet0 --> Signal0_1["Signal"]
    SignalSet0 --> Signal0_2["Signal"]
    
    SignalSet1 --> Signal1_1["Signal"]
    SignalSet1 --> Signal1_2["Signal"]
```

Example of a message's signal tree:

```python
# For a non-multiplexed message
print(message.signal_tree)  # ['Signal1', 'Signal2', 'Signal3']

# For a multiplexed message
print(message.signal_tree)  # [{'MultiplexerSignal': {0: ['Signal1', 'Signal2'], 1: ['Signal3', 'Signal4']}}]
```

Sources: [src/cantools/database/can/message.py:507-522](). [tests/test_database.py:972-996]()

### Container Messages

Messages that can contain other messages. Check for container messages and access contained messages:

```python
if message.is_container:
    contained_messages = message.contained_messages
    for contained in contained_messages:
        print(f"Contains: {contained.name}")
```

Sources: [src/cantools/database/can/message.py:322-335]()

## Signal Groups

Some CAN databases organize signals into groups within a message:

```python
if message.signal_groups:
    for group in message.signal_groups:
        print(f"Group: {group.name}")
        print(f"Signals: {group.signals}")
```

Sources: [src/cantools/database/can/message.py:357-367](). [tests/files/dbc/long_names.dbc:112]()

## Working with Signal Values

### Initial Values

Signals can have initial values, either raw (unscaled) or scaled:

```python
# Get the initial value (scaled)
initial = signal.initial  # 32.767

# Get the raw initial value (unscaled)
raw_initial = signal.raw_initial  # 32767
```

Sources: [tests/test_database.py:128-153]()

### Signal Choices

Some signals have predefined values represented as choices:

```python
if signal.choices:
    for value, text in signal.choices.items():
        print(f"{value}: {text}")
```

Example from tests:

```python
# Checking choice values
signal = message.get_signal_by_name('Enable')
print(signal.choices[1])  # 'Enabled'
```

Sources: [tests/test_database.py:420-430](). [tests/test_database.py:615-618]()

## Example Usage

Here's a complete example showing how to work with messages and signals:

```python
import cantools

# Load a database
db = cantools.database.load_file('my_can_db.dbc')

# Access a message
message = db.get_message_by_name('MotorStatus')
print(f"Message: {message.name}, ID: 0x{message.frame_id:x}, Length: {message.length} bytes")

# Print all signals in the message
for i, signal in enumerate(message.signals):
    print(f"Signal {i+1}: {signal.name}, {signal.length} bits, {signal.unit or 'no unit'}")
    if signal.choices:
        print(f"  Choices: {signal.choices}")

# Get a specific signal
temperature = message.get_signal_by_name('Temperature')
print(f"Temperature signal: {temperature.minimum} to {temperature.maximum} {temperature.unit}")
```

Sources: [tests/test_database.py:80-136]()

## Signal Mapping in Encoding/Decoding

The relationship between signal names and values is crucial for encoding and decoding messages. Here's how signal values are mapped:

```mermaid
graph LR
    subgraph "Encode Process"
        SignalValueMap["Signal Value Map<br>{'Speed': 50, 'Temp': 25}"] -->|"message.encode()"| CANFrame["CAN Frame<br>(Raw Bytes)"]
    end
    
    subgraph "Decode Process"
        CANFrame2["CAN Frame<br>(Raw Bytes)"] -->|"message.decode()"| DecodedSignals["Decoded Signal Values<br>{'Speed': 50, 'Temp': 25}"]
    end
```

Sources: [tests/test_database.py:313-351](). [tests/test_database.py:387-391]()

## Advanced Signals Handling

### Working with Signals in Multiplexed Messages

When working with multiplexed messages, you need to provide the multiplexer signal value to encode/decode the correct signals:

```python
# For a multiplexed message, ensure the multiplexer signal is included
multiplexed_values = {
    'Multiplexor': 0,  # Multiplexer signal and its value
    'Signal1': 42,     # Signal present when multiplexer is 0
    'Signal2': 100     # Signal present when multiplexer is 0
}
```

Sources: [tests/test_database.py:642-653]()

### Handling Container Messages

For container messages, you need to gather the signals for each contained message:

```python
if message.is_container:
    # Get list of contained messages and their signals
    container_data = message.gather_container(
        [contained_msg1, contained_msg2],
        all_signal_values
    )
```

Sources: [src/cantools/database/can/message.py:570-612]()

## Important Considerations

- **Name Uniqueness**: Signal names must be unique within a message
- **Byte Order**: Pay attention to the byte order ('big_endian' or 'little_endian')
- **Range Validation**: Signals often have minimum and maximum values
- **Scaling**: Remember that signal values may be scaled

Sources: [tests/test_database.py:758-866]()

---

# Page: Message Encoding & Decoding

# Message Encoding & Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/database/can/c_source.py](src/cantools/database/can/c_source.py)
- [src/cantools/database/can/formats/dbc.py](src/cantools/database/can/formats/dbc.py)
- [src/cantools/database/can/message.py](src/cantools/database/can/message.py)
- [src/cantools/subparsers/plot.py](src/cantools/subparsers/plot.py)
- [src/cantools/tester.py](src/cantools/tester.py)
- [tests/files/dbc/issue_636_negative_scaling.dbc](tests/files/dbc/issue_636_negative_scaling.dbc)
- [tests/files/dbc/long_names.dbc](tests/files/dbc/long_names.dbc)
- [tests/test_database.py](tests/test_database.py)

</details>



## Introduction

This document explains how to encode and decode CAN messages using the CANtools library. Encoding converts signal values (like temperature, speed, etc.) into CAN frame data (bytes), while decoding performs the reverse operation, transforming CAN frame data back into meaningful signal values.

For information about working with CAN databases, see [Database Handling](#2), and for generating C code from database definitions, see [C Code Generation](#5).

## Core Concepts and Process Flow

The CANtools library provides a robust system for encoding and decoding CAN messages. The encoding and decoding process follows a specific flow to ensure correct data transformation between human-readable values and machine-readable CAN frames.

```mermaid
flowchart LR
    subgraph "Encoding Process"
        SV["Signal Values\n(Dictionary)"] --> |"encode_message()"| VAL["Signal\nValidation"]
        VAL --> CONV["Physical to\nRaw Conversion"]
        CONV --> PACK["Bit Packing"]
        PACK --> CAN["CAN Frame\n(Bytes)"]
    end

    subgraph "Decoding Process"
        CAN2["CAN Frame\n(Bytes)"] --> |"decode_message()"| UNPACK["Bit Unpacking"]
        UNPACK --> DCONV["Raw to Physical\nConversion"]
        DCONV --> SV2["Signal Values\n(Dictionary)"]
    end
```

Sources: [src/cantools/database/can/message.py:717-723](), [src/cantools/database/can/message.py:768-775]()

### Messages and Signals

A CAN message contains multiple signals. Each signal represents a piece of information (like speed or temperature) and has properties such as:

- Position (start bit)
- Length (number of bits)
- Byte order (little_endian/big_endian)
- Value type (signed/unsigned/float)
- Scaling (factor and offset)
- Range (minimum and maximum values)
- Unit
- Choices (enumerated values)

```mermaid
graph TD
    subgraph "Message Structure"
        M["Message"] --> FID["Frame ID"]
        M --> LEN["Length (bytes)"]
        M --> SIG1["Signal 1"]
        M --> SIG2["Signal 2"]
        M --> SIG3["Signal 3"]
        
        SIG1 --> POS1["Position"]
        SIG1 --> LEN1["Length (bits)"]
        SIG1 --> BO1["Byte Order"]
        SIG1 --> SC1["Scaling & Offset"]
        SIG1 --> R1["Range"]
        SIG1 --> CH1["Choices"]
    end
```

Sources: [src/cantools/database/can/message.py:48-140]()

### Signal Value Types

CANtools handles two types of signal values:

1. **Physical values**: Human-readable values with units (e.g., 73.4 mph, 22.5°C)
2. **Raw values**: Integer values as they appear in the CAN frame

The conversion between physical and raw values uses the signal's scaling factor and offset:

- Physical = Raw × Scale + Offset
- Raw = (Physical - Offset) ÷ Scale

Sources: [src/cantools/database/can/message.py:768-775](), [src/cantools/database/can/message.py:717-723]()

## Message Types

CANtools supports three types of CAN messages:

### Regular Messages

Regular messages have a fixed set of signals at fixed positions.

```mermaid
graph LR
    subgraph "Regular Message"
        B1["Byte 0"] --- S1["Signal 1"]
        B2["Byte 1"] --- S1
        B2 --- S2["Signal 2"]
        B3["Byte 2"] --- S2
        B3 --- S3["Signal 3"]
        B4["Byte 3"] --- S3
    end
```

Sources: [src/cantools/database/can/message.py:768-775]()

### Multiplexed Messages

Multiplexed messages contain a multiplexer signal (also called selector) that determines which other signals are present in the message. This allows a single message ID to carry different sets of information based on the multiplexer value.

```mermaid
graph TD
    subgraph "Multiplexed Message"
        MUX["Multiplexer Signal"] --> |"Value = 0"| MS0["Signal Set 0"]
        MUX --> |"Value = 1"| MS1["Signal Set 1"]
        MUX --> |"Value = 2"| MS2["Signal Set 2"]
        
        MS0 --- S01["Signal A"]
        MS0 --- S02["Signal B"]
        
        MS1 --- S11["Signal C"]
        MS1 --- S12["Signal D"]
        
        MS2 --- S21["Signal E"]
        MS2 --- S22["Signal F"]
    end
```

Sources: [src/cantools/database/can/message.py:142-202](), [tests/test_database.py:682-687]()

### Container Messages

Container messages can contain other messages. They have a header that identifies the contained message.

```mermaid
graph TD
    subgraph "Container Message"
        H["Header"] --> |"Header ID 1"| CM1["Contained Message 1"]
        H --> |"Header ID 2"| CM2["Contained Message 2"]
        
        CM1 --> S11["Signal A"]
        CM1 --> S12["Signal B"]
        
        CM2 --> S21["Signal C"]
        CM2 --> S22["Signal D"]
    end
```

Sources: [src/cantools/database/can/message.py:229-252](), [src/cantools/database/can/message.py:570-613]()

## Using the API for Message Encoding & Decoding

### Basic Encoding and Decoding

To encode a message, you need to provide a dictionary of signal values:

```python
# Encode a message
encoded_data = db.encode_message('MessageName', {'SignalA': 123, 'SignalB': 45.6})

# Decode a message
decoded_signals = db.decode_message('MessageName', encoded_data)
```

You can also use the message's frame ID instead of its name:

```python
# Encode using frame ID
encoded_data = db.encode_message(0x123, {'SignalA': 123, 'SignalB': 45.6})

# Decode using frame ID
decoded_signals = db.decode_message(0x123, encoded_data)
```

Sources: [tests/test_database.py:347-351](), [tests/test_database.py:387-391]()

### Encoding Options

The encoding process supports several options:

| Option | Default | Description |
|--------|---------|-------------|
| `scaling` | `True` | Enable/disable signal scaling |
| `padding` | `False` | Enable/disable padding unused bits |
| `strict` | `True` | Enable/disable strict validation of signal values |

```python
# Encode without scaling
encoded_data = db.encode_message('MessageName', {'SignalA': 123}, scaling=False)

# Encode with padding
encoded_data = db.encode_message('MessageName', {'SignalA': 123}, padding=True)

# Encode without strict validation
encoded_data = db.encode_message('MessageName', {'SignalA': 123}, strict=False)
```

Sources: [src/cantools/database/can/message.py:717-723](), [tests/test_database.py:773-782]()

### Decoding Options

Similar options are available for decoding:

| Option | Default | Description |
|--------|---------|-------------|
| `scaling` | `True` | Enable/disable signal scaling |
| `decode_choices` | `True` | Enable/disable decoding of enumerated values |
| `allow_truncated` | `False` | Enable/disable decoding of truncated messages |

```python
# Decode without scaling
decoded_signals = db.decode_message('MessageName', encoded_data, scaling=False)

# Decode without decoding choices
decoded_signals = db.decode_message('MessageName', encoded_data, decode_choices=False)

# Decode truncated message
decoded_signals = db.decode_message('MessageName', encoded_data, allow_truncated=True)
```

Sources: [tests/test_database.py:728-731](), [tests/test_database.py:672-672](), [tests/test_database.py:698-700]()

## Encoding Process in Detail

The encoding process consists of several steps:

1. **Validation**: Ensure that all required signals are present and their values are within allowed ranges.
2. **Conversion**: Convert physical values to raw values using the signal's scaling factor and offset.
3. **Packing**: Pack the raw values into a byte array according to each signal's position and length.

### Signal Validation

Before encoding, CANtools validates that:

- All required signals are present
- Signal values are within their allowed ranges
- No unknown signals are provided (in strict mode)

```mermaid
flowchart TD
    START["Start Validation"] --> GATHER["Gather Required Signals"]
    GATHER --> CHECK["Check All Signals Present"]
    CHECK --> |"Missing Signals"| ERROR1["Raise EncodeError"]
    CHECK --> |"All Present"| RANGE["Check Signal Ranges"]
    RANGE --> |"Out of Range"| ERROR2["Raise EncodeError"]
    RANGE --> |"In Range"| STRICT["Check for Unknown Signals\n(If strict mode)"]
    STRICT --> |"Unknown Signals"| ERROR3["Raise EncodeError"]
    STRICT --> |"No Unknown Signals"| VALID["Signals Valid"]
```

Sources: [src/cantools/database/can/message.py:614-663](), [tests/test_database.py:790-855]()

### Signal Packing

CANtools packs signals into bytes according to their position, length, and byte order:

```mermaid
flowchart TD
    START["Start Packing"] --> INIT["Initialize Byte Array"]
    INIT --> LOOP["For Each Signal"]
    LOOP --> ORDER{"Byte Order?"}
    ORDER --> |"Big Endian"| BE["Pack MSB First"]
    ORDER --> |"Little Endian"| LE["Pack LSB First"]
    BE --> NEXT["Next Signal"]
    LE --> NEXT
    NEXT --> |"More Signals"| LOOP
    NEXT --> |"All Signals Processed"| DONE["Return Packed Data"]
```

Sources: [src/cantools/database/can/message.py:717-723](), [tests/test_database.py:474-513]()

## Decoding Process in Detail

The decoding process reverses the encoding steps:

1. **Unpacking**: Extract raw values from the byte array according to each signal's position and length.
2. **Conversion**: Convert raw values to physical values using the signal's scaling factor and offset.
3. **Choice Decoding**: Convert numeric values to their corresponding enumerated values (if applicable).

### Bit Unpacking

CANtools unpacks signals from bytes according to their position, length, and byte order:

```mermaid
flowchart TD
    START["Start Unpacking"] --> CHECK["Check Message Length"]
    CHECK --> |"Too Short"| ERROR["Raise DecodeError"]
    CHECK --> |"Sufficient Length"| LOOP["For Each Signal"]
    LOOP --> MUX{"Is Multiplexed?"}
    MUX --> |"Yes"| MUXVAL["Check Multiplexer Value"]
    MUX --> |"No"| UNPACK["Unpack Signal"]
    MUXVAL --> |"Signal Applicable"| UNPACK
    MUXVAL --> |"Signal Not Applicable"| SKIP["Skip Signal"]
    UNPACK --> NEXT["Next Signal"]
    SKIP --> NEXT
    NEXT --> |"More Signals"| LOOP
    NEXT --> |"All Signals Processed"| DONE["Return Unpacked Data"]
```

Sources: [src/cantools/database/can/message.py:768-775](), [tests/test_database.py:659-681]()

## Handling Special Cases

### Multiplexed Messages

For multiplexed messages, CANtools:

1. Identifies the multiplexer signal
2. Determines which other signals to encode/decode based on the multiplexer value
3. Handles nested multiplexer signals

```python
# Encoding a multiplexed message
encoded_data = db.encode_message('MultiplexedMessage', {
    'Multiplexor': 2,  # This is the multiplexer signal value
    'SignalA': 123,    # This signal appears when Multiplexor = 2
    'SignalB': 45.6    # This signal appears when Multiplexor = 2
})
```

Sources: [src/cantools/database/can/message.py:724-734](), [tests/test_database.py:674-687]()

### Container Messages

For container messages, CANtools:

1. Identifies the header information
2. Encodes/decodes the contained message based on the header ID

```python
# Encoding a container message
encoded_data = db.encode_message('ContainerMessage', [
    ('ContainedMessage1', {'SignalA': 123, 'SignalB': 45.6}),
    ('ContainedMessage2', {'SignalC': 789, 'SignalD': 12.3})
])
```

Sources: [src/cantools/database/can/message.py:664-687](), [src/cantools/database/can/message.py:570-613]()

## Error Handling

CANtools provides specific error types for encoding and decoding:

- **EncodeError**: Raised when there's an error during encoding (missing signals, invalid values)
- **DecodeError**: Raised when there's an error during decoding (invalid message length, invalid message data)

```python
try:
    encoded_data = db.encode_message('MessageName', {'SignalA': 123})
except cantools.database.EncodeError as e:
    print(f"Encoding error: {e}")

try:
    decoded_signals = db.decode_message('MessageName', encoded_data)
except cantools.database.DecodeError as e:
    print(f"Decoding error: {e}")
```

Sources: [tests/test_database.py:604-606](), [tests/test_database.py:667-668]()

## Using Encoding and Decoding in the Tester Module

The CANtools tester module uses message encoding and decoding to test CAN communication:

```mermaid
flowchart LR
    subgraph "Tester Module"
        SEND["send()"] --> ENCODE["encode_message()"]
        ENCODE --> BUS["CAN Bus"]
        BUS --> DECODE["decode_message()"]
        DECODE --> EXPECT["expect()"]
    end
```

The tester allows you to:

1. Send CAN messages with specific signal values
2. Expect and verify received CAN messages with specific signal values

```python
# Create a tester
tester = cantools.tester.Tester('DeviceName', database, can_bus)

# Send a message with specific signal values
tester.send('MessageName', {'SignalA': 123, 'SignalB': 45.6})

# Expect a message with specific signal values
received = tester.expect('ResponseMessage', {'StatusSignal': 1}, timeout=1.0)
```

Sources: [src/cantools/tester.py:446-454](), [src/cantools/tester.py:456-494]()

## Performance Considerations

When working with message encoding and decoding, keep these performance considerations in mind:

1. **Message Caching**: CANtools caches messages to improve performance for repeated encoding/decoding operations.

2. **Scaling Impact**: Disabling scaling (`scaling=False`) can improve performance if raw values are acceptable.

3. **Strict Mode**: Disabling strict mode (`strict=False`) can improve performance if you're confident in the validity of your signal values.

Sources: [tests/test_database.py:773-782](), [tests/test_database.py:861-866]()

## Conclusion

This document has covered the fundamentals of message encoding and decoding in CANtools. For specific use cases, refer to the relevant sections in this document or explore the other related pages in the wiki.

For more details on working with specific message types, see [Regular Messages](#3.1), [Multiplexed Messages](#3.2), and [Container Messages](#3.3).

---

# Page: Regular Messages

# Regular Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/database/can/c_source.py](src/cantools/database/can/c_source.py)
- [src/cantools/database/can/formats/dbc.py](src/cantools/database/can/formats/dbc.py)
- [src/cantools/database/can/message.py](src/cantools/database/can/message.py)
- [src/cantools/subparsers/plot.py](src/cantools/subparsers/plot.py)
- [src/cantools/tester.py](src/cantools/tester.py)
- [tests/files/dbc/issue_636_negative_scaling.dbc](tests/files/dbc/issue_636_negative_scaling.dbc)
- [tests/files/dbc/long_names.dbc](tests/files/dbc/long_names.dbc)
- [tests/test_database.py](tests/test_database.py)

</details>



This page describes how to encode and decode regular (non-multiplexed) CAN messages using the CANtools library. Regular messages are the simplest form of CAN messages, where each signal has a fixed position within the message data payload.

For information about multiplexed messages, see [Multiplexed Messages](#3.2). For information about container messages, see [Container Messages](#3.3).

## Message Structure

In CANtools, a regular CAN message is represented by the `Message` class, which contains the following key properties:

- Frame ID (identifier) - A unique identifier for the message
- Name - A human-readable name for the message
- Length - The length of the message data in bytes
- Signals - A list of signals contained in the message

Each signal in the message has properties such as:
- Name - A human-readable name for the signal
- Start bit - The starting bit position in the message data
- Length - The length of the signal in bits
- Byte order - Either 'big_endian' or 'little_endian'
- Is signed - Whether the signal can represent negative values
- Scale and offset - Used to convert between raw and physical values
- Minimum and maximum values - The allowed range for the signal
- Choices (optional) - Named values for specific signal values

```mermaid
classDiagram
    class Message {
        frame_id: int
        name: str
        length: int
        signals: list[Signal]
        is_extended_frame: bool
        is_multiplexed(): bool
        encode(data): bytes
        decode(data): dict
    }

    class Signal {
        name: str
        start: int
        length: int
        byte_order: str
        is_signed: bool
        scale: float
        offset: float
        minimum: float
        maximum: float
        choices: dict
    }

    Message "1" *-- "many" Signal
```

Sources: [src/cantools/database/can/message.py:48-541]()

## Signal Packing in Message Data

The following diagram shows how multiple signals are packed into a CAN message data payload:

```mermaid
graph LR
    subgraph "CAN Message (8 bytes data field)"
        B0["Byte 0"] --- B1["Byte 1"] --- B2["Byte 2"] --- B3["Byte 3"] --- B4["Byte 4"] --- B5["Byte 5"] --- B6["Byte 6"] --- B7["Byte 7"]
    end
    
    subgraph "Signal A"
        SA["Start: 3, Length: 12, Little Endian"]
    end
    
    subgraph "Signal B"
        SB["Start: 20, Length: 10, Little Endian"]
    end
    
    subgraph "Signal C"
        SC["Start: 40, Length: 16, Big Endian"]
    end
    
    SA -- "packed into" --> B0
    SA -- "spans into" --> B1
    SB -- "packed into" --> B2
    SB -- "spans into" --> B3
    SC -- "packed into" --> B5
    SC -- "spans into" --> B6
```

Sources: [src/cantools/database/can/message.py:142-201](), [tests/test_database.py:473-552]()

## Encoding and Decoding Process

### Encoding Process

The encoding process converts a dictionary of signal values into a byte array that can be transmitted on the CAN bus:

```mermaid
sequenceDiagram
    participant App as Application
    participant DB as Database
    participant Msg as Message
    participant Sig as Signal

    App->>DB: encode_message(message_name_or_id, signals_dict)
    DB->>DB: get_message_by_name_or_id()
    DB->>Msg: encode(signals_dict)
    activate Msg
    Msg->>Msg: assert_signals_encodable()
    Msg->>Msg: gather_signals()
    loop for each signal
        Msg->>Sig: Convert physical to raw value
        Sig->>Sig: (value - offset) / scale
        Sig->>Sig: Pack into correct bit positions
    end
    Msg-->>DB: Encoded bytes
    deactivate Msg
    DB-->>App: Encoded bytes
```

During encoding:
1. Signal values are validated against their defined ranges
2. Physical values are converted to raw values using scale and offset
3. Raw values are packed into a byte array according to their bit positions and byte order

Sources: [src/cantools/database/can/message.py:617-663](), [tests/test_database.py:313-351]()

### Decoding Process

The decoding process extracts signal values from a byte array:

```mermaid
sequenceDiagram
    participant App as Application
    participant DB as Database
    participant Msg as Message
    participant Sig as Signal

    App->>DB: decode_message(message_name_or_id, data)
    DB->>DB: get_message_by_name_or_id()
    DB->>Msg: decode(data)
    activate Msg
    Msg->>Msg: decode_data()
    loop for each signal
        Msg->>Sig: Extract raw value from byte array
        Sig->>Sig: Convert raw to physical value
        Sig->>Sig: (raw_value * scale) + offset
        alt if decode_choices and signal has choices
            Sig->>Sig: Convert to named value
        end
    end
    Msg-->>DB: Decoded signals dictionary
    deactivate Msg
    DB-->>App: Decoded signals dictionary
```

During decoding:
1. Raw values are extracted from the byte array according to signal bit positions and byte order
2. Raw values are converted to physical values using scale and offset
3. If enabled, raw values are converted to named values based on signal choices

Sources: [src/cantools/database/can/message.py:664-756](), [tests/test_database.py:313-351]()

## Signal Value Scaling

Signals can have scale and offset properties to convert between raw CAN values and user-friendly physical values:

```mermaid
graph TD
    PV["Physical Value"] -- "encoding" --> RV["Raw Value"]
    RV -- "packing" --> BA["Byte Array"]
    BA -- "unpacking" --> RV2["Raw Value"]
    RV2 -- "decoding" --> PV2["Physical Value"]
    
    subgraph "Encoding Formula"
        EF["Raw = (Physical - Offset) / Scale"]
    end
    
    subgraph "Decoding Formula"
        DF["Physical = (Raw * Scale) + Offset"]
    end
```

For example, a temperature sensor might output values in tenths of a degree, so a scale of 0.1 would convert between raw integer values and physical floating-point values.

Sources: [tests/test_database.py:111-153](), [tests/test_database.py:758-756]()

## API Usage

### Basic Encoding and Decoding

```python
# Load a database
db = cantools.database.load_file('mydatabase.dbc')

# Encode a message (can use either message name or frame ID)
signals = {'Temperature': 25.5, 'Humidity': 42}
encoded_data = db.encode_message('EnvironmentData', signals)
# Or: encoded_data = db.encode_message(0x123, signals)

# Decode a message (can use either message name or frame ID)
decoded_signals = db.decode_message('EnvironmentData', encoded_data)
# Or: decoded_signals = db.decode_message(0x123, encoded_data)
```

Sources: [tests/test_database.py:313-391]()

### Encoding Options

The `encode_message` and `Message.encode` methods accept several optional parameters:

* `scaling` (default: `True`) - Whether to apply scaling and offset to signal values
* `padding` (default: `False`) - Whether to pad unused bits with zeros
* `strict` (default: `True`) - Whether to strictly validate signal values (range checks, required signals, etc.)

Examples:

```python
# Encode without scaling (raw values)
encoded_raw = db.encode_message('EnvironmentData', signals, scaling=False)

# Encode without strict validation
encoded_lenient = db.encode_message('EnvironmentData', signals, strict=False)
```

Sources: [tests/test_database.py:758-782](), [tests/test_database.py:584-612]()

### Decoding Options

The `decode_message` and `Message.decode` methods accept several optional parameters:

* `decode_choices` (default: `True`) - Whether to convert raw values to their corresponding choice names
* `scaling` (default: `True`) - Whether to apply scaling and offset to signal values
* `allow_truncated` (default: `False`) - Whether to allow decoding a truncated message

Examples:

```python
# Decode without converting choices to names
decoded_raw_choices = db.decode_message('EnvironmentData', encoded_data, decode_choices=False)

# Decode without scaling
decoded_raw = db.decode_message('EnvironmentData', encoded_data, scaling=False)

# Decode a truncated message
decoded_truncated = db.decode_message('EnvironmentData', partial_data, allow_truncated=True)
```

Sources: [tests/test_database.py:712-733](), [tests/test_database.py:783-782](), [tests/test_database.py:658-711]()

## Examples

### Example 1: Basic Encoding and Decoding

```python
import cantools

# Load database
db = cantools.database.load_file('motohawk.dbc')

# Encode message
signals = {'Temperature': 250.55, 'AverageRadius': 3.2, 'Enable': 'Enabled'}
encoded = db.encode_message('ExampleMessage', signals)
# encoded will be a bytes object: b'\xc0\x06\xe0\x00\x00\x00\x00\x00'

# Decode message
decoded = db.decode_message('ExampleMessage', encoded)
# decoded will be {'Temperature': 250.55, 'AverageRadius': 3.2, 'Enable': 'Enabled'}
```

Sources: [tests/test_database.py:584-635]()

### Example 2: Working with Signal Choices

```python
# Signal with choices/enumeration
signals = {'Mode': 'Normal'}  # 'Normal' is a choice name
encoded = db.encode_message('ModeControl', signals)

# Decoded with choices (default)
decoded = db.decode_message('ModeControl', encoded)
# decoded will be {'Mode': 'Normal'}

# Decoded without choices
decoded_raw = db.decode_message('ModeControl', encoded, decode_choices=False)
# decoded_raw will be {'Mode': 1}  # The raw value for 'Normal'
```

Sources: [tests/test_database.py:615-635](), [tests/test_database.py:712-748]()

## Signal Types and Special Considerations

### Signed and Unsigned Signals

Signals can be signed (can represent negative values) or unsigned (only positive values):

```python
# Signed signal definition
Signal(name='Temperature', start=0, length=16, byte_order='big_endian', is_signed=True, ...)

# Unsigned signal definition
Signal(name='Speed', start=16, length=10, byte_order='big_endian', is_signed=False, ...)
```

Sources: [src/cantools/database/can/message.py:527-569]()

### Floating-Point Signals

CANtools supports both integer and floating-point signals. Floating-point signals are identified by their length (32 or 64 bits) and are handled specially during encoding and decoding:

```python
# 32-bit float signal (using IEEE 754 format)
Signal(name='FloatValue', start=0, length=32, byte_order='little_endian', is_float=True, ...)

# 64-bit double signal (using IEEE 754 format)
Signal(name='DoubleValue', start=0, length=64, byte_order='little_endian', is_float=True, ...)
```

Sources: [src/cantools/database/can/message.py:594-600](), [tests/test_database.py:297-304]()

### Byte Order Considerations

The byte order affects how signals are packed into and unpacked from the byte array:

* `big_endian`: Most significant bit first (MSB first)
* `little_endian`: Least significant bit first (LSB first)

This is particularly important for signals that span multiple bytes.

Sources: [tests/test_database.py:473-552]()

## Conclusion

Regular messages in CANtools provide a straightforward way to encode and decode CAN signals. By understanding the message structure, signal properties, and encoding/decoding process, you can effectively work with CAN data in your applications.

For more advanced message types, refer to the pages on [Multiplexed Messages](#3.2) and [Container Messages](#3.3).

---

# Page: Multiplexed Messages

# Multiplexed Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/c_source/choices.c](tests/files/c_source/choices.c)
- [tests/files/c_source/multiplex.c](tests/files/c_source/multiplex.c)
- [tests/files/c_source/multiplex.h](tests/files/c_source/multiplex.h)
- [tests/files/c_source/multiplex_2.c](tests/files/c_source/multiplex_2.c)
- [tests/files/c_source/multiplex_2.h](tests/files/c_source/multiplex_2.h)
- [tests/files/c_source/signed.h](tests/files/c_source/signed.h)
- [tests/test_database.py](tests/test_database.py)

</details>



This page explains how multiplexed messages work in the CANtools library and how to use them effectively. Multiplexed messages are a special type of CAN message where the interpretation of certain signals depends on the value of a designated multiplexer signal.

For information about regular (non-multiplexed) CAN messages, see [Regular Messages](#3.1). For container messages, which are another advanced message type, see [Container Messages](#3.3).

## What are Multiplexed Messages?

Multiplexed messages allow a single CAN message to carry different sets of signals depending on the value of a multiplexer signal (also called selector). This provides an efficient way to transmit different types of data using the same CAN ID, optimizing the limited number of available CAN IDs on a bus.

```mermaid
graph TD
    subgraph "CAN Message Frame"
        MUX["Multiplexer Signal<br>(Selector)"]
        MUX -->|"Value = 0"| Group1["Signal Group 1<br>- Signal A<br>- Signal B"]
        MUX -->|"Value = 1"| Group2["Signal Group 2<br>- Signal C<br>- Signal D"]
        MUX -->|"Value = 2"| Group3["Signal Group 3<br>- Signal E<br>- Signal F<br>- Signal G"]
    end
```

Sources: [tests/files/c_source/multiplex.c:53-99](), [tests/files/c_source/multiplex.c:102-148]()

In the diagram above:
- Each CAN frame includes a multiplexer signal
- The value of the multiplexer determines which set of signals are present in the frame
- Some signals may be present in multiple multiplexer values (common signals)
- Some signals are only present with specific multiplexer values

## Encoding and Decoding Multiplexed Messages

The CANtools library handles the complexity of multiplexed messages through its encoding and decoding functions.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CT as "CANtools"
    participant Bus as "CAN Bus"
    
    App->>CT: "Encode multiplexed message (specify mux value)"
    CT->>CT: "Determine which signals to include based on mux value"
    CT->>CT: "Pack signals into byte array"
    CT->>Bus: "Send encoded message"
    
    Bus->>CT: "Receive raw CAN frame"
    CT->>CT: "Read multiplexer value"
    CT->>CT: "Decode signals based on multiplexer value"
    CT->>App: "Return decoded signals as dictionary"
```

Sources: [tests/files/c_source/multiplex.c:53-99](), [tests/files/c_source/multiplex.c:102-148]()

### Encoding Example

When encoding a multiplexed message, you must provide:
1. The multiplexer value
2. All signals that correspond to that multiplexer value

```python
# Example of encoding a multiplexed message with multiplexer value 24
message = {
    'Multiplexor': 24,  # Multiplexer value
    'BIT_J': 1,         # Signals for multiplexer value 24
    'BIT_C': 1,
    'BIT_G': 1,
    'BIT_L': 1,
    'BIT_A': 1,
    'BIT_K': 1,
    'BIT_E': 1,
    'BIT_D': 0,
    'BIT_B': 0,
    'BIT_H': 1,
    'BIT_F': 1
}
encoded_data = db.encode_message('Message1', message)
```

Sources: [tests/files/c_source/multiplex.c:53-99]()

### Decoding Example

When decoding a multiplexed message, CANtools automatically:
1. Reads the multiplexer value
2. Decodes only the signals corresponding to that multiplexer value

```python
# Example of decoding a multiplexed message
raw_data = b'\x60\x00\x8c\x35\xc3\x00\x00\x00'  # Bytes received from CAN bus
decoded_message = db.decode_message('Message1', raw_data)
# Result will contain the multiplexer value and only the signals for that multiplexer value
```

Sources: [tests/files/c_source/multiplex.c:102-148]()

## Multiplexer Signal Structure

In CANtools, a multiplexer signal is defined as a special signal within a message. The following diagram shows how a multiplexed message is structured:

```mermaid
classDiagram
    class Message {
        frame_id: int
        name: string
        length: int
        signals: list
        is_multiplexed(): bool
    }
    
    class Signal {
        name: string
        start: int
        length: int
        byte_order: string
        is_signed: bool
        scale: float
        offset: float
        multiplexer_ids: list
        is_multiplexer: bool
    }
    
    Message "1" *-- "many" Signal
    
    class MultiplexerSignal {
        is_multiplexer = True
        multiplexer_ids = None
    }
    
    class MultiplexedSignal {
        is_multiplexer = False
        multiplexer_ids = [values]
    }
    
    Signal <|-- MultiplexerSignal
    Signal <|-- MultiplexedSignal
```

Sources: [tests/test_database.py:973-975]()

Key points:
- A multiplexed message contains one signal designated as the multiplexer (with `is_multiplexer=True`)
- Multiplexed signals have a list of `multiplexer_ids` values indicating when they should be included
- Some signals may be present for all multiplexer values (common signals)

## Implementation in Generated C Code

CANtools can generate C code for encoding and decoding multiplexed messages. The generated code uses switch statements to handle different multiplexer values.

### Encoding in C

```c
// Simplified representation of the generated encoding function
int message1_pack(uint8_t *dst_p, const struct message1_t *src_p, size_t size) {
    // Pack the multiplexer signal
    dst_p[0] |= pack_left_shift_u8(src_p->multiplexor, 2u, 0xfcu);
    
    // Switch based on multiplexer value
    switch (src_p->multiplexor) {
        case 8:
            // Pack signals for multiplexer value 8
            dst_p[2] |= pack_left_shift_u8(src_p->bit_j, 2u, 0x04u);
            dst_p[2] |= pack_left_shift_u8(src_p->bit_c, 3u, 0x08u);
            // ...more signals
            break;
            
        case 16:
            // Pack signals for multiplexer value 16
            // ...
            break;
            
        case 24:
            // Pack signals for multiplexer value 24
            // ...
            break;
            
        default:
            // Handle unknown multiplexer values
            break;
    }
    
    return (8); // Return message size
}
```

Sources: [tests/files/c_source/multiplex.c:53-99]()

### Decoding in C

```c
// Simplified representation of the generated decoding function
int message1_unpack(struct message1_t *dst_p, const uint8_t *src_p, size_t size) {
    // Unpack the multiplexer signal first
    dst_p->multiplexor = unpack_right_shift_u8(src_p[0], 2u, 0xfcu);
    
    // Switch based on the multiplexer value
    switch (dst_p->multiplexor) {
        case 8:
            // Unpack signals for multiplexer value 8
            dst_p->bit_j = unpack_right_shift_u8(src_p[2], 2u, 0x04u);
            dst_p->bit_c = unpack_right_shift_u8(src_p[2], 3u, 0x08u);
            // ...more signals
            break;
            
        case 16:
            // Unpack signals for multiplexer value 16
            // ...
            break;
            
        case 24:
            // Unpack signals for multiplexer value 24
            // ...
            break;
            
        default:
            // Handle unknown multiplexer values
            break;
    }
    
    return (0); // Return success
}
```

Sources: [tests/files/c_source/multiplex.c:102-148]()

## Advanced Multiplexing Features

### Nested Multiplexers

CANtools supports nested multiplexing, where a signal can depend on multiple multiplexer values.

```mermaid
graph TD
    MUX1["Primary Multiplexer<br>(s0)"]
    MUX1 -->|"Value = 0"| MUX2["Secondary Multiplexer<br>(s1)"]
    MUX1 -->|"Value = 1"| SIG5["Signal s5"]
    
    MUX2 -->|"Value = 0"| SIG23["Signals:<br>s2, s3"]
    MUX2 -->|"Value = 2"| SIG4["Signal s4"]
    
    style MUX1 stroke-width:2px
    style MUX2 stroke-width:2px
```

Sources: [tests/files/c_source/multiplex_2.c:437-496](), [tests/files/c_source/multiplex_2.c:547-600]()

In the example above from the `Extended` message:
- The primary multiplexer is `s0`
- When `s0 = 0`, the signal `s1` acts as a secondary multiplexer
- When `s1 = 0`, signals `s2` and `s3` are included
- When `s1 = 2`, signal `s4` is included
- When `s0 = 1`, signal `s5` is included

### Independent Multiplexers

CANtools also supports independent multiplexers, where different parts of the message can be multiplexed independently.

```mermaid
graph LR
    subgraph "CAN Message Frame"
        MUX1["Multiplexer s0"]
        MUX2["Multiplexer s6"]
        
        MUX1 -->|"Value = 0"| G1["s1, s2, s3, s4"]
        MUX1 -->|"Value = 1"| G2["s5"]
        
        MUX2 -->|"Value = 1"| G3["s7"]
        MUX2 -->|"Value = 2"| G4["s8"]
    end
```

Sources: [tests/files/c_source/multiplex_2.c:437-496](), [tests/files/c_source/multiplex_2.c:498-513]()

In the example above from the `Extended` message:
- There are two independent multiplexers: `s0` and `s6`
- Each multiplexer controls its own set of signals
- This allows for more flexible combinations of signals

## Decoding Truncated Multiplexed Messages

CANtools supports decoding truncated multiplexed messages, which can be useful in cases where:
- You only need to retrieve the multiplexer value
- You're only interested in signals at the beginning of the message
- The message was received with missing bytes

```python
# Regular decoding would fail with insufficient data
try:
    message.decode(partial_data)  # Will raise DecodeError
except cantools.database.DecodeError:
    pass

# Decoding with allow_truncated=True provides partial results
partial_result = message.decode(partial_data, allow_truncated=True)
# Will contain the multiplexer and any signals that could be decoded
```

Sources: [tests/test_database.py:683-710]()

## Best Practices for Multiplexed Messages

1. **Unique Multiplexer Values**: Ensure each multiplexer value is used for a unique set of signals.

2. **Common Signals**: Place signals that appear in multiple multiplexer values outside the multiplexing structure if possible.

3. **Error Handling**: Always handle unknown multiplexer values gracefully in your application code.

4. **Documentation**: Document the purpose of each multiplexer value clearly in your database files.

5. **Signal Ordering**: When possible, place the multiplexer signal at the beginning of the frame to enable efficient decoding.

6. **Testing**: Test all multiplexer combinations thoroughly to ensure correct encoding and decoding.

## Summary

Multiplexed messages provide a powerful way to optimize CAN bus bandwidth by allowing a single message ID to carry different types of data based on a multiplexer signal. CANtools provides comprehensive support for working with multiplexed messages, including:

- Encoding and decoding of multiplexed messages
- Support for nested and independent multiplexers
- Handling of truncated messages
- Generation of C code for embedded systems

Understanding how to effectively use multiplexed messages can significantly improve the efficiency of your CAN bus communication.

Sources: [tests/files/c_source/multiplex.c](), [tests/files/c_source/multiplex_2.c](), [tests/test_database.py:680-710]()

---

# Page: Container Messages

# Container Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/database/utils.py](src/cantools/database/utils.py)
- [src/cantools/subparsers/__utils__.py](src/cantools/subparsers/__utils__.py)
- [src/cantools/subparsers/monitor.py](src/cantools/subparsers/monitor.py)
- [src/cantools/typechecking.py](src/cantools/typechecking.py)
- [tests/test_database.py](tests/test_database.py)
- [tests/test_monitor.py](tests/test_monitor.py)

</details>



Container messages are a specialized type of CAN message that can encapsulate multiple other messages in a single frame. They are particularly useful for complex automotive systems where related data needs to be grouped together or when working with AUTOSAR-compatible systems.

This page explains how container messages work in cantools and how to use them effectively. For information about regular messages, see [Regular Messages](#3.1), and for multiplexed messages, see [Multiplexed Messages](#3.2).

## What is a Container Message?

Container messages act as carriers for other messages, allowing multiple messages to be packed into a single CAN frame. Each contained message has its own header ID and data section within the container.

```mermaid
graph TD
    subgraph "Container Message Structure"
        CM["Container Message"] -->|contains| TOC["Table of Contents/Headers"]
        CM -->|contains| CD1["Contained Data 1"]
        CM -->|contains| CD2["Contained Data 2"]
        CM -->|may contain| CDN["...more data..."]
        
        TOC -->|identifies| H1["Header ID 1"]
        TOC -->|identifies| H2["Header ID 2"]
        TOC -->|may contain| HN["...more headers..."]
        
        H1 -->|points to| CD1
        H2 -->|points to| CD2
        HN -->|points to| CDN
    end
```

Sources: [src/cantools/subparsers/monitor.py:384-444]()

## Container Messages in cantools

In cantools, a message is identified as a container message through the `is_container` property. When a message has this property set to `True`, it is treated differently during encoding and decoding operations.

```mermaid
classDiagram
    class Message {
        name: str
        frame_id: int
        is_container: bool
        signals: list[Signal]
        contained_messages: list[Message]
        decode(data, decode_containers=True): ContainerDecodeResultType
        encode(data): bytes
        get_contained_message_by_header_id(header_id): Message
        unpack_container(data): ContainerUnpackResultType
        decode_container(data): ContainerDecodeResultType
    }
    
    class Signal {
        name: str
        start: int
        length: int
        byte_order: str
        is_signed: bool
        initial: Any
        scale: float
        offset: float
        minimum: float
        maximum: float
        unit: str
        is_multiplexer: bool
    }
    
    Message "1" *-- "many" Signal : has
    Message "1" *-- "many" Message : contains
```

Sources: [src/cantools/subparsers/monitor.py:384-408](), [src/cantools/typechecking.py:51-62]()

## Encoding and Decoding Container Messages

Container messages use specialized encoding and decoding operations due to their more complex structure. The API provides methods to handle both the container message itself and the messages contained within it.

### Decoding

When decoding a container message, you need to use the `decode_containers=True` parameter to properly extract the contained messages.

```mermaid
flowchart TD
    A["Raw CAN Data"] --> B["message.decode(data, decode_containers=True)"]
    B --> C["ContainerDecodeResult"]
    C --> D["List of tuples: (contained_message, data)"]
    
    D --> E["Process each contained message"]
    E --> F1["Known message: message object + signals"]
    E --> F2["Unknown message: header_id + raw bytes"]
    
    F1 --> G1["Access decoded signal values"]
    F2 --> G2["Handle raw data as needed"]
```

Sources: [src/cantools/subparsers/monitor.py:408-409](), [src/cantools/subparsers/__utils__.py:153-179]()

### Encoding

For encoding, you need to provide both the contained messages and their corresponding data.

```mermaid
flowchart TD
    A["Prepare data: List of (message_or_id, data) tuples"] --> B["container_message.encode(data)"]
    B --> C["Encoded Container Message"]
```

Sources: [src/cantools/typechecking.py:60-62]()

## Container Message Processing in cantools

When cantools encounters a container message, it processes both the container and its contained messages. This is visible in how the monitor displays container messages and in the underlying implementation.

### Container Message Display Format

```
Container_Message_Name(
    Contained_Message_1,
    Contained_Message_2,
    ...
)

Container_Message_Name :: Contained_Message_1(
    Signal_1: Value_1,
    Signal_2: Value_2,
    ...
)

Container_Message_Name :: Contained_Message_2(
    Signal_1: Value_1,
    Signal_2: Value_2,
    ...
)
```

Sources: [src/cantools/subparsers/monitor.py:407-444](), [src/cantools/subparsers/__utils__.py:64-116]()

## Monitoring Container Messages

When using the cantools monitor, container messages are displayed with special formatting to show both the container message and its contained messages clearly.

For container messages, the monitor:

1. First displays the container message itself with a list of contained message names
2. Then displays each contained message prefixed with the container name
3. For each contained message, shows its decoded signals

```mermaid
sequenceDiagram
    participant CAN_Bus
    participant Monitor as "cantools Monitor"
    participant Decoder as "Container Message Decoder"
    participant Display as "Terminal Display"
    
    CAN_Bus->>Monitor: Raw CAN frame
    Monitor->>Decoder: Decode frame
    Decoder-->>Monitor: Container message detected
    Decoder->>Decoder: message.decode(data, decode_containers=true)
    Decoder-->>Monitor: Decoded container + contents
    Monitor->>Display: Show container message
    Note over Display: "ContainerMsg(...)"
    Monitor->>Display: Show each contained message
    Note over Display: "ContainerMsg :: Content1(...)"
    Note over Display: "ContainerMsg :: Content2(...)"
```

Sources: [src/cantools/subparsers/monitor.py:407-444]()

## Example Usage

When working with container messages in cantools, you'll typically interact with them through the database API. The key differences compared to regular messages are:

1. Check if a message is a container using `message.is_container`
2. Use `decode_containers=True` when decoding
3. Process the list of contained messages and their data

Here's how the processing flow works:

```mermaid
flowchart TD
    A["Get message from database"] --> B{"Is container?"}
    B -->|Yes| C["Decode with decode_containers=True"]
    B -->|No| D["Regular decode"]
    
    C --> E["Process container decode result"]
    E --> F["Iterate through (message, data) tuples"]
    F --> G1["Known message: Format and display"]
    F --> G2["Unknown message ID: Show as hex"]
```

Sources: [src/cantools/subparsers/monitor.py:384-444](), [src/cantools/subparsers/__utils__.py:153-179]()

## Technical Details

Container messages use specialized types for handling the more complex data structures:

| Type | Description |
|------|-------------|
| `ContainerHeaderSpecType` | A message object, string, or integer that specifies a header |
| `ContainerUnpackResultType` | The result of unpacking a container, a sequence of (message, bytes) or (id, bytes) tuples |
| `ContainerDecodeResultType` | The result of decoding a container, similar to unpack but with decoded signals |
| `ContainerEncodeInputType` | The input format for encoding container messages |

Sources: [src/cantools/typechecking.py:51-62]()

## Handling Errors in Container Messages

When a contained message cannot be decoded properly, cantools provides ways to handle these errors while still processing the rest of the container:

1. If a contained message's header ID is unknown, it will be shown as a hex value
2. If a contained message's data cannot be decoded, the raw bytes will be displayed
3. The rest of the valid contained messages will still be processed normally

Sources: [src/cantools/subparsers/monitor.py:429-443](), [src/cantools/subparsers/__utils__.py:72-85]()

## Summary

Container messages provide a powerful way to organize related data in CAN communication by allowing multiple messages to be packaged together. They require special handling for encoding and decoding, but the cantools library provides comprehensive support for working with these more complex message structures.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [tests/test_command_line.py](tests/test_command_line.py)

</details>



The CANtools Command Line Interface (CLI) provides a set of powerful utilities for working with CAN bus data directly from the terminal. This page covers the available commands, their options, and usage patterns. For information about the Python API, see [Basic Usage](#1.2).

## Overview

The CANtools CLI is accessible after installation through the `cantools` command or via `python -m cantools`. It offers several subcommands for common CAN bus operations:

```mermaid
flowchart TD
    User[fa:fa-user "User"] --> CLI["fa:fa-terminal cantools"]
    CLI --> Decode["decode\nDecode CAN frames"]
    CLI --> Monitor["monitor\nMonitor CAN bus in real-time"]
    CLI --> Plot["plot\nVisualize signal data"]
    CLI --> GenC["generate_c_source\nGenerate C code"]
    CLI --> Convert["convert\nConvert database formats"]
    CLI --> Dump["dump\nDump database in human-readable format"]
    CLI --> List["list\nList database information"]
    
    Decode --> Files["CAN database files\n(DBC, KCD, SYM, ARXML, CDD)"]
    Monitor --> Files
    Plot --> Files
    GenC --> Files
    Convert --> Files
    Dump --> Files
    List --> Files
```

Sources: [README.rst:84-379]()

## General Usage Pattern

All CLI commands follow this general syntax:

```
cantools <command> [options] <database-file> [additional-arguments]
```

Where:
- `<command>` is one of the available subcommands (decode, monitor, etc.)
- `[options]` are command-specific options
- `<database-file>` is the path to a CAN database file (DBC, KCD, SYM, ARXML, or CDD)
- `[additional-arguments]` are any additional command-specific arguments

Most commands read from standard input or write to standard output, enabling them to be used in Unix-style pipelines.

Sources: [README.rst:85-188]()

## Subcommands

### Decode Command

The `decode` command parses and decodes CAN frames from standard input, typically from the Linux `candump` utility.

```mermaid
graph TD
    subgraph "cantools decode"
        Input["fa:fa-arrow-right Input Stream\n(candump output)"] --> Parser["Input Parser"]
        Parser --> FrameID["Frame ID Identification"]
        FrameID --> Database["Database Lookup"]
        Database --> Decoder["Message Decoder"]
        Decoder --> Output["fa:fa-arrow-right Output\n(Decoded Messages)"]
    end
    
    subgraph "Options"
        SingleLine["--single-line\nCompact output format"]
        Prune["--prune\nPrune signal names"]
    end
    
    SingleLine --> Output
    Prune --> Output
```

#### Usage

```
cantools decode [options] <database-file>
```

#### Options

| Option | Description |
|--------|-------------|
| `--single-line` | Print each decoded message on a single line |
| `--prune` | Remove the message name from signal names |

#### Example

```
$ candump vcan0 | cantools decode motohawk.dbc
  vcan0  1F0   [8]  80 4A 0F 00 00 00 00 00 ::
ExampleMessage(
    Enable: 'Enabled' -,
    AverageRadius: 0.0 m,
    Temperature: 255.92 degK
)
```

With `--single-line`:

```
$ candump vcan0 | cantools decode --single-line motohawk.dbc
  vcan0  1F0   [8]  80 4A 0F 00 00 00 00 00 :: ExampleMessage(Enable: 'Enabled' -, AverageRadius: 0.0 m, Temperature: 255.92 degK)
```

The decode command handles multiple input formats, including various timestamp formats and CAN frame representations.

Sources: [README.rst:86-120](), [tests/test_command_line.py:75-286](), [tests/test_command_line.py:297-367]()

### Monitor Command

The `monitor` command provides a text-based user interface for real-time monitoring of CAN bus traffic.

```mermaid
graph TD
    subgraph "cantools monitor"
        Input["fa:fa-arrow-right CAN Bus Input"] --> Parser["Frame Parser"]
        Parser --> MessageDecoder["Message Decoder"]
        MessageDecoder --> UI["Text-based User Interface"]
        UI --> Display["Live Display"]
        
        subgraph "Controls"
            Filter["Filter Messages"]
            PlayPause["Play/Pause"]
            Reset["Reset View"]
            Quit["Quit"]
        end
        
        Filter --> UI
        PlayPause --> UI
        Reset --> UI
        Quit --> UI
    end
```

#### Usage

```
cantools monitor [options] <database-file>
```

#### Controls

- **Quit**: Exit the monitor (Ctrl-C can also be used)
- **Filter**: Only display messages or signals matching a regular expression
- **Play/Pause**: Toggle between running and frozen display
- **Reset**: Reset the monitor to its initial state

#### Example

```
$ cantools monitor motohawk.dbc
```

This opens an interactive interface displaying decoded CAN messages in real-time.

Sources: [README.rst:368-391]()

### Plot Command

The `plot` command visualizes CAN bus data using matplotlib, creating graphical plots of signal values over time.

```mermaid
graph TD
    subgraph "cantools plot"
        Input["fa:fa-arrow-right CAN Log Input"] --> Parser["Log Parser"]
        Parser --> Decoder["Message & Signal Decoder"]
        Decoder --> SignalSeparator["Signal Selection & Grouping"]
        SignalSeparator --> Plotter["Matplotlib Plotting"]
        Plotter --> Display["Graphical Display"]
    end
    
    subgraph "Options"
        SignalSelector["Signal Selection\n(supports wildcards)"]
        SubplotGrouping["Subplot Grouping\n(- separator)"]
        AxisGrouping["Axis Grouping\n(, separator)"]
        Style["Style Selection"]
    end
    
    SignalSelector --> SignalSeparator
    SubplotGrouping --> SignalSeparator
    AxisGrouping --> SignalSeparator
    Style --> Plotter
```

#### Usage

```
cantools plot [options] <database-file> [signal_patterns]
```

#### Options

| Option | Description |
|--------|-------------|
| `--style` | Use a specific matplotlib style |
| `--list-styles` | List available matplotlib styles |
| `--auto-color` | Automatically assign colors to signals |
| `--ylabel` | Set a label for the Y-axis |

#### Signal Patterns and Grouping

- Wildcards: Use `*` (any characters) and `?` (one character) in signal patterns
- Subplot separation: Use `-` between signal groups to create separate subplots
- Same-subplot different axis: Use `,` to group signals on different Y-axes
- Signal formatting: Use `:` after a signal name followed by a matplotlib format string (e.g., `:->`)

#### Example

```
$ cat candump-log.log | cantools plot abs.dbc '*33.*fl:-<' '*33.*fr:->' - '*33.*rl:-<' '*33.*rr:->'
```

This plots signals matching the patterns in two separate subplots with different line styles.

Note: Matplotlib is not installed by default with cantools. To use the plot command, install the optional dependency:

```
$ python -m pip install cantools[plot]
```

Sources: [README.rst:122-196]()

### Generate C Source Command

The `generate_c_source` command creates C source code from a CAN database for embedded applications.

```mermaid
graph TD
    subgraph "cantools generate_c_source"
        Input["fa:fa-arrow-right CAN Database Input"] --> Parser["Database Parser"]
        Parser --> Generator["C Code Generator"]
        Generator --> HeaderFile["Header File (.h)"]
        Generator --> SourceFile["Source File (.c)"]
        Generator --> OptionalFuzzer["Optional Fuzzer Files\n(with --generate-fuzzer)"]
    end
    
    subgraph "Generated Code Elements"
        Structs["Message Structs"]
        Functions["Pack/Unpack Functions"]
        SignalFunctions["Signal Encode/Decode Functions"]
        Constants["Frame IDs & Constants"]
    end
    
    subgraph "Options"
        BitFields["--bit-fields\nUse bit fields in structs"]
        NodeFilter["--node\nFilter by sender node"]
        DbName["--database-name\nCustom namespace"]
        FloatOptions["Float handling options"]
        FuzzerGen["--generate-fuzzer\nGenerate fuzzer code"]
    end
    
    Generator --> Structs
    Generator --> Functions
    Generator --> SignalFunctions
    Generator --> Constants
    
    BitFields --> Generator
    NodeFilter --> Generator
    DbName --> Generator
    FloatOptions --> Generator
    FuzzerGen --> Generator
```

#### Usage

```
cantools generate_c_source [options] <database-file>
```

#### Options

| Option | Description |
|--------|-------------|
| `--bit-fields` | Use C bit fields for signal access |
| `--node <node>` | Generate code only for messages from a specific node |
| `--database-name <name>` | Set a custom namespace for all types and functions |
| `--use-float` | Use float instead of double for floating point numbers |
| `--no-floating-point-numbers` | Generate code without floating point types |
| `--generate-fuzzer` | Generate fuzzer code for testing |
| `-o <dir>` | Output directory for generated files |

#### Example

```
$ cantools generate_c_source motohawk.dbc
Successfully generated motohawk.h and motohawk.c.
```

With custom options:

```
$ cantools generate_c_source --database-name my_database_name --bit-fields motohawk.dbc
Successfully generated my_database_name.h and my_database_name.c.
```

The generated code includes message structs, pack/unpack functions, signal encode/decode functions, and various constants like frame IDs and signal choices.

Sources: [README.rst:282-367](), [tests/test_command_line.py:1260-1539]()

### Convert Command

The `convert` command translates CAN databases between supported formats.

```mermaid
graph TD
    subgraph "cantools convert"
        Input["fa:fa-arrow-right Input Database"] --> Parser["Format Parser & Detector"]
        Parser --> Database["Internal Database Representation"]
        Database --> Formatter["Output Format Generator"]
        Formatter --> Output["fa:fa-arrow-right Output Database"]
    end
    
    subgraph "Supported Formats"
        DBC["DBC Format"]
        KCD["KCD Format"]
        SYM["SYM Format"]
        ARXML["ARXML Format"]
    end
    
    DBC <--> Parser
    KCD <--> Parser
    SYM <--> Parser
    ARXML <--> Parser
    
    DBC <--> Formatter
    KCD <--> Formatter
    SYM <--> Formatter
    ARXML <--> Formatter
```

#### Usage

```
cantools convert <input-file> <output-file>
```

The input and output formats are determined by file extensions.

#### Example

```
$ cantools convert motohawk.dbc motohawk.kcd
```

This converts a DBC file to KCD format.

Sources: [tests/test_command_line.py:1210-1258]()

### Dump Command

The `dump` command prints a human-readable representation of a CAN database.

```mermaid
graph TD
    subgraph "cantools dump"
        Input["fa:fa-arrow-right CAN Database Input"] --> Parser["Database Parser"]
        Parser --> Analyzer["Database Analyzer"]
        Analyzer --> Formatter["Human-Readable Formatter"]
        Formatter --> Output["fa:fa-arrow-right Formatted Output"]
    end
    
    subgraph "Displayed Elements"
        Messages["Messages"]
        Signals["Signals"]
        Layout["Bit Layout"]
        SignalTree["Signal Tree"]
        Choices["Signal Choices"]
    end
    
    Analyzer --> Messages
    Analyzer --> Signals
    Analyzer --> Layout
    Analyzer --> SignalTree
    Analyzer --> Choices
    
    subgraph "Options"
        WithComments["--with-comments\nShow signal comments"]
        NoStrict["--no-strict\nIgnore validation errors"]
    end
    
    WithComments --> Formatter
    NoStrict --> Parser
```

#### Usage

```
cantools dump [options] <database-file>
```

#### Options

| Option | Description |
|--------|-------------|
| `--with-comments` | Include signal comments in the output |
| `--no-strict` | Process the database even if it contains validation errors |
| `--prune` | Remove the message name from signal names |

#### Example

```
$ cantools dump motohawk.dbc
================================= Messages =================================

  ------------------------------------------------------------------------

  Name:           ExampleMessage
  Id:             0x1f0
  Length:         8 bytes
  Cycle time:     - ms
  Senders:        PCM1
  Layout:
  
                         Bit
  
            7   6   5   4   3   2   1   0
          +---+---+---+---+---+---+---+---+
        0 |<-x|<---------------------x|<--|
          +---+---+---+---+---+---+---+---+
            |                       +-- AverageRadius
            +-- Enable
  ...
```

Sources: [README.rst:196-239](), [tests/test_command_line.py:738-978]()

### List Command

The `list` command prints database information in a format that is easier to parse by shell scripts compared to the `dump` command.

```mermaid
graph TD
    subgraph "cantools list"
        Input["fa:fa-arrow-right CAN Database Input"] --> Parser["Database Parser"]
        Parser --> Analyzer["Database Analyzer"]
        Analyzer --> Formatter["Script-Friendly Formatter"]
        Formatter --> Output["fa:fa-arrow-right Formatted Output"]
    end
    
    subgraph "Options"
        All["--all (-a)\nShow all information"]
    end
    
    All --> Analyzer
```

#### Usage

```
cantools list [options] <database-file>
```

#### Options

| Option | Description |
|--------|-------------|
| `--all`, `-a` | Show all available information |

#### Example

```
$ cantools list -a motohawk.dbc
ExampleMessage:
  Comment[None]: Example message used as template in MotoHawk models.
  Frame ID: 0x1f0 (496)
  Size: 8 bytes
  Is extended frame: False
  Signals:
    Enable:
      Type: Integer
      Start bit: 7
      Length: 1 bits
      Unit: -
      Is signed: False
      Named values:
        0: Disabled
```

Sources: [README.rst:256-281]()

## Common Usage Patterns

### Pipeline Usage

CANtools commands are designed to work well in Unix-style pipelines:

```
candump vcan0 | cantools decode motohawk.dbc | grep Temperature
```

### Multiple Database Files

Most commands accept multiple database files:

```
cantools decode database1.dbc database2.dbc database3.kcd
```

### Options Ordering

Generally, options should precede the database file(s):

```
cantools dump --with-comments --no-strict motohawk.dbc
```

## CLI Architecture

The following diagram illustrates how the CLI integrates with the rest of the CANtools library:

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["cantools._main()"] --> CommandParser["Command Parser"]
        CommandParser --> SubCommandDispatcher["Subcommand Dispatcher"]
        
        SubCommandDispatcher --> DecodeCMD["decode()"]
        SubCommandDispatcher --> MonitorCMD["monitor()"]
        SubCommandDispatcher --> PlotCMD["plot()"]
        SubCommandDispatcher --> GenCCMD["generate_c_source()"]
        SubCommandDispatcher --> ConvertCMD["convert()"]
        SubCommandDispatcher --> DumpCMD["dump()"]
        SubCommandDispatcher --> ListCMD["list()"]
    end
    
    subgraph "CANtools Core Library"
        Database["Database Class"] --> Parser["Format Parsers"]
        Database --> Messages["Message Objects"]
        Messages --> Signals["Signal Objects"]
        Database --> Codecs["Encode/Decode Functions"]
        Database --> CodeGenerator["C Code Generator"]
    end
    
    DecodeCMD --> Database
    MonitorCMD --> Database
    PlotCMD --> Database
    GenCCMD --> CodeGenerator
    ConvertCMD --> Database
    DumpCMD --> Database
    ListCMD --> Database
```

Sources: [tests/test_command_line.py:1-20]()

## Conclusion

The CANtools CLI provides a comprehensive set of utilities for working with CAN databases and messages. Whether you need to decode CAN frames, monitor a CAN bus, generate C code, or convert between database formats, the command-line interface offers a straightforward and powerful approach.

For programmatic access to the same functionality, see the Python API documentation in [Basic Usage](#1.2).

---

# Page: Decode Command

# Decode Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_command_line.py](tests/test_command_line.py)

</details>



## Purpose and Scope

The `decode` command is a utility within the cantools Command Line Interface (CLI) that transforms raw CAN frames into human-readable message and signal values. This page documents the syntax, options, and usage patterns of the `decode` command. For information on monitoring live CAN bus traffic, see [Monitor Command](#4.2).

Sources: [tests/test_command_line.py:75-116]()

## Overview

The decode command takes a CAN database file and raw CAN frames as input, processes the frames according to the database definitions, and outputs the decoded signal values.

```mermaid
flowchart LR
    subgraph "Input"
        db["CAN Database\n(DBC, KCD, etc.)"]
        frames["Raw CAN Frames\n(stdin or file)"]
    end
    
    subgraph "cantools decode"
        parser["Frame Parser"]
        decoder["Message Decoder"]
        formatter["Output Formatter"]
    end
    
    subgraph "Output"
        decoded["Decoded Messages\nand Signals"]
    end
    
    db --> parser
    frames --> parser
    parser --> decoder
    decoder --> formatter
    formatter --> decoded
```

Sources: [tests/test_command_line.py:75-116]()

## Command Syntax

```
cantools decode [options] database_file
```

### Arguments

| Argument | Description |
|----------|-------------|
| `database_file` | Path to the CAN database file (DBC, KCD, etc.) |

### Options

| Option | Description |
|--------|-------------|
| `--prune` | Remove unused signals and choices from the output |
| `--single-line` | Output the decoded message on a single line instead of multiple lines |

Sources: [tests/test_command_line.py:75-116](), [tests/test_command_line.py:118-160](), [tests/test_command_line.py:298-331]()

## Input Format

The `decode` command reads raw CAN frames from standard input. It supports multiple input formats:

### Standard Format

```
interface_name frame_id [data_length] hexadecimal_data
```

Example:
```
vcan0 0C8 [8] F0 00 00 00 00 00 00 00
```

### Log Format (Hash-Separated)

```
(timestamp) interface_name frame_id#hexadecimal_data [flags]
```

Example:
```
(1594172461.968006) vcan0 0C8#F000000000000000
```

### Timestamp Formats

The command supports different timestamp formats:

1. Absolute timestamps: `(2020-12-19 12:04:45.485261)`
2. Relative timestamps: `(000.000000)`
3. No timestamps (only frame data)

### CAN-FD Format

The command also supports CAN-FD frames with more than 8 bytes of data:

```
vcan0 12333 [064] 02 00 00 00 00 00 00 00 01 00 00 00 ... 00 00
```

Sources: [tests/test_command_line.py:75-116](), [tests/test_command_line.py:118-160](), [tests/test_command_line.py:162-204](), [tests/test_command_line.py:206-227](), [tests/test_command_line.py:229-295]()

## Data Processing Flow

The following diagram shows how raw CAN frames are processed and decoded:

```mermaid
flowchart TD
    subgraph "Input Processing"
        raw["Raw CAN Frame"] --> parse["Parse Frame Format"]
        parse --> extract["Extract Frame ID and Data"]
    end
    
    subgraph "Database Lookup"
        extract --> lookup["Look Up Message\nby Frame ID"]
        lookup --> message["Message Definition"]
        message --> check["Check Data Size"]
    end
    
    subgraph "Message Decoding"
        check -->|"Size OK"| decode["Decode Message"]
        check -->|"Size Mismatch"| error1["Report Size Error"]
        lookup -->|"Unknown ID"| error2["Report Unknown ID"]
        decode --> signals["Extract Signal Values"]
    end
    
    subgraph "Output Formatting"
        signals --> format["Format Output"]
        error1 --> format
        error2 --> format
        format -->|"--single-line"| single["Single Line Output"]
        format -->|"Default"| multi["Multi-line Output"]
    end
```

Sources: [tests/test_command_line.py:75-116]()

## Output Formats

The `decode` command provides two output formats:

### Default Format (Multi-line)

```
vcan0 0C8 [8] F0 00 00 00 00 00 00 00 ::
SENSOR_SONARS(
    SENSOR_SONARS_mux: 0,
    SENSOR_SONARS_err_count: 15,
    SENSOR_SONARS_left: 0.0,
    SENSOR_SONARS_middle: 0.0,
    SENSOR_SONARS_right: 0.0,
    SENSOR_SONARS_rear: 0.0
)
```

### Single-line Format (with `--single-line` option)

```
vcan0 0C8 [8] F0 00 00 00 00 00 00 00 :: SENSOR_SONARS(SENSOR_SONARS_mux: 0, SENSOR_SONARS_err_count: 15, SENSOR_SONARS_left: 0.0, SENSOR_SONARS_middle: 0.0, SENSOR_SONARS_right: 0.0, SENSOR_SONARS_rear: 0.0)
```

Sources: [tests/test_command_line.py:75-116](), [tests/test_command_line.py:298-331]()

## Error Handling

The `decode` command identifies and reports several types of errors:

| Error | Output Example |
|-------|----------------|
| Wrong data size | `vcan0 064 [10] F0 01 FF FF FF FF FF FF FF FF :: Wrong data size: 10 instead of 1 bytes` |
| Unknown frame ID | `vcan0 1F3 [3] 01 02 03 :: Unknown frame id 499 (0x1f3)` |
| ERROR in input | The input line is passed through: `vcan0 ERROR` |

Sources: [tests/test_command_line.py:75-116]()

## Special Message Types

### Multiplexed Messages

The `decode` command handles multiplexed messages correctly. In a multiplexed message, the interpretation of some signals depends on the value of a multiplexer signal.

```mermaid
flowchart TD
    frame["CAN Frame"] --> extract["Extract Frame Data"]
    extract --> lookup["Look Up Message by ID"]
    lookup --> isMux{"Is Multiplexed?"}
    isMux -->|"Yes"| getMux["Extract Multiplexer Value"]
    getMux --> selectSigs["Select Applicable Signals\nBased on Multiplexer"]
    selectSigs --> decode["Decode Selected Signals"]
    isMux -->|"No"| decodeAll["Decode All Signals"]
    decode --> output["Output Decoded Values"]
    decodeAll --> output
```

For example, with multiplexed messages like `BATTERY_VT`, the command correctly interprets signals based on the multiplexer value (`BATTERY_VT_INDEX`):

```
vcan0 401 [6] 00 00 98 98 0B 00 :: BATTERY_VT(BATTERY_VT_INDEX: 0, MODULE_VOLTAGE_00: 39064, MODULE_TEMP_00: 11)
vcan0 401 [6] 01 00 9C 98 0A 00 :: BATTERY_VT(BATTERY_VT_INDEX: 1, MODULE_VOLTAGE_01: 39068, MODULE_TEMP_01: 10)
```

Sources: [tests/test_command_line.py:369-641]()

## Examples

### Basic Usage

```bash
$ cantools decode mydb.dbc < can_log.txt
```

### With Options

```bash
$ cantools decode --single-line --prune mydb.dbc < can_log.txt
```

### Processing Live CAN Traffic

```bash
$ candump vcan0 | cantools decode mydb.dbc
```

### Real-world Examples

Decoding regular messages:

```
$ echo "vcan0 1F4 [4] 01 02 03 04" | cantools decode mydb.dbc
vcan0 1F4 [4] 01 02 03 04 ::
IO_DEBUG(
    IO_DEBUG_test_unsigned: 1,
    IO_DEBUG_test_enum: two,
    IO_DEBUG_test_signed: 3,
    IO_DEBUG_test_float: 2.0
)
```

Decoding messages with timestamps:

```
$ echo "(2020-12-19 12:04:45.485261) vcan0 0C8 [8] F0 00 00 00 00 00 00 00" | cantools decode mydb.dbc
(2020-12-19 12:04:45.485261) vcan0 0C8 [8] F0 00 00 00 00 00 00 00 ::
SENSOR_SONARS(
    SENSOR_SONARS_mux: 0,
    SENSOR_SONARS_err_count: 15,
    SENSOR_SONARS_left: 0.0,
    SENSOR_SONARS_middle: 0.0,
    SENSOR_SONARS_right: 0.0,
    SENSOR_SONARS_rear: 0.0
)
```

Sources: [tests/test_command_line.py:75-116](), [tests/test_command_line.py:118-160]()

## Integration with Other Tools

The `decode` command is designed to work with standard CAN tools like `candump` from the SocketCAN utilities. The following diagram shows a typical workflow for monitoring and decoding CAN traffic:

```mermaid
flowchart LR
    can["CAN Bus"] --> candump["candump\n(SocketCAN)"]
    candump -->|"Raw Frames"| pipe["Unix Pipe"]
    pipe --> cantools["cantools decode"]
    cantools -->|"Decoded Messages"| display["Terminal/Log"]
```

For monitoring CAN traffic in real-time with decoded signals, you might prefer to use the [Monitor Command](#4.2) which provides more interactive features.

Sources: [tests/test_command_line.py:229-295]()

## Troubleshooting

### Common Issues

1. **Unknown Frame ID**: The database doesn't contain a message with the given ID.
   - Solution: Check if the frame ID is correct and ensure the database contains the corresponding message definition.

2. **Wrong Data Size**: The data length doesn't match the expected length for the message.
   - Solution: Check the CAN frame source or update the database definition.

3. **Input Format Error**: The input format doesn't match any of the supported formats.
   - Solution: Ensure the input follows one of the supported formats described earlier.

### Performance Considerations

When processing large logs with many messages, you may want to use the `--prune` option to reduce the output size and improve performance.

Sources: [tests/test_command_line.py:75-116]()

---

# Page: Monitor Command

# Monitor Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/database/utils.py](src/cantools/database/utils.py)
- [src/cantools/subparsers/__utils__.py](src/cantools/subparsers/__utils__.py)
- [src/cantools/subparsers/monitor.py](src/cantools/subparsers/monitor.py)
- [src/cantools/typechecking.py](src/cantools/typechecking.py)
- [tests/test_monitor.py](tests/test_monitor.py)

</details>



## Overview

The Monitor Command provides a real-time, text-based user interface for monitoring Controller Area Network (CAN) bus traffic. It allows users to observe, filter, and interact with CAN messages as they are transmitted across the bus.

For decoding captured CAN frames without a real-time interface, see the [Decode Command](#4.1). For visualizing CAN data over time, see the [Plot Command](#4.3).

Sources: [src/cantools/subparsers/monitor.py:575-626]()

## Architecture

The Monitor Command is built around a curses-based terminal user interface that connects to a CAN bus, listens for messages, decodes them using a provided database file, and presents them in a human-readable format.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["cantools monitor"]
        Args["Command Arguments"]
    end

    subgraph "Monitor System"
        Monitor["Monitor Class"]
        Listener["can.Listener Implementation"]
        Queue["Message Queue"]
        Formatter["Message Formatter"]
        UI["Curses UI"]
    end

    subgraph "CAN Communication"
        Bus["CAN Bus"]
        Notifier["can.Notifier"]
    end

    subgraph "Database System"
        DB["Database Object"]
        Messages["CAN Messages"]
        Signals["CAN Signals"]
    end

    CLI --> Args
    Args --> Monitor
    Monitor --> DB
    Monitor --> Bus
    Bus --> Notifier
    Notifier --> Listener
    Listener --> Queue
    Queue --> Formatter
    Formatter --> UI
    DB --> Messages
    Messages --> Signals
```

Sources: [src/cantools/subparsers/monitor.py:32-44](), [src/cantools/subparsers/monitor.py:71-73](), [src/cantools/subparsers/monitor.py:565-572]()

## Features

The Monitor Command provides the following key features:

1. **Real-time CAN bus monitoring**: Continuously receives and displays CAN messages
2. **Message decoding**: Decodes raw CAN frames into human-readable signal data
3. **Filtering**: Allows filtering messages using regular expressions
4. **Play/Pause**: Can pause the display while still receiving messages in the background
5. **Multiplexed message support**: Properly handles multiplexed CAN messages
6. **Container message support**: Handles container messages that contain other messages
7. **CAN FD support**: Works with both standard CAN and CAN FD

Sources: [src/cantools/subparsers/monitor.py:45-61](), [src/cantools/subparsers/monitor.py:605-607]()

## Command Usage

The Monitor Command can be invoked using the following syntax:

```
cantools monitor [options] database [extra_args]
```

Where:
- `database` is a required CAN database file (e.g., .dbc, .kcd, etc.)
- `[options]` are optional arguments controlling the command behavior
- `[extra_args]` are additional arguments passed to the CAN bus interface

### Command Options

| Option | Description | Default |
|--------|-------------|---------|
| `-s`, `--single-line` | Print decoded messages on a single line | Multi-line |
| `-e`, `--encoding` | File encoding for database | System default |
| `-m`, `--frame-id-mask` | Frame ID mask for filtering messages | None |
| `-b`, `--bus-type` | Python CAN bus type | socketcan |
| `-c`, `--channel` | Python CAN bus channel | vcan0 |
| `-B`, `--bit-rate` | CAN bus bit rate | None |
| `-f`, `--fd` | Use CAN FD bus | False |
| `--prune` | Don't shorten signal value names | False |
| `--no-strict` | Skip database consistency checks | False |

Sources: [src/cantools/subparsers/monitor.py:576-625]()

## User Interface

The monitor interface presents CAN bus data in a structured layout, with real-time updates as messages are received.

```mermaid
flowchart TD
    subgraph "Monitor Terminal UI"
        StatsRow["Statistics Row: Received, Discarded, Errors"]
        TitleRow["Title Row: TIMESTAMP and MESSAGE headers"]
        MessageArea["Message Display Area: Decoded CAN messages"]
        CommandRow["Command Row: Available commands"]
    end

    subgraph "User Interactions"
        Quit["q: Quit"]
        Filter["f: Filter"]
        PlayPause["p: Play/Pause"]
        Reset["r: Reset"]
        Nav["Arrow keys: Navigation"]
    end

    StatsRow --> TitleRow --> MessageArea --> CommandRow
    CommandRow --> Quit
    CommandRow --> Filter
    CommandRow --> PlayPause
    CommandRow --> Reset
    CommandRow --> Nav
```

### UI Components

The interface consists of the following components:

1. **Statistics Row**: Displays counts of received, discarded, and error messages
2. **Title Row**: Column headers for the message display
3. **Message Area**: Displays decoded CAN messages with their timestamps
4. **Command Row**: Shows available keyboard commands

Sources: [src/cantools/subparsers/monitor.py:114-151](), [src/cantools/subparsers/monitor.py:152-163](), [src/cantools/subparsers/monitor.py:165-209]()

### Message Display

Messages are displayed with:
- Timestamp (seconds from start)
- Message name
- Signal values with units (if applicable)

For multiplexed messages, a special notation shows the multiplex value: `MessageName :: MultiplexerName=Value`.

Example message display:
```
       0.000  ExampleMessage(
                  Enable: Enabled,
                  AverageRadius: 3.2 m,
                  Temperature: 250.55 degK
              )
```

When using the `--single-line` option:
```
       0.000  ExampleMessage(Enable: Enabled, AverageRadius: 3.2 m, Temperature: 250.55 degK)
```

Sources: [src/cantools/subparsers/monitor.py:445-465](), [tests/test_monitor.py:188-207](), [tests/test_monitor.py:232-254]()

## Interactions and Controls

The Monitor Command provides keyboard controls for interacting with the interface:

| Key | Function |
|-----|----------|
| `q` | Quit the monitor |
| `f` or `/` | Enter filter mode |
| `p` | Toggle play/pause |
| `r` | Reset the monitor |
| Up arrow | Move up one line |
| Down arrow | Move down one line |
| Page Up | Move up one page |
| Page Down | Move down one page |

Sources: [src/cantools/subparsers/monitor.py:226-271]()

### Filtering Messages

The filter feature allows users to show only messages or signals matching a regular expression:

1. Press `f` to enter filter mode
2. Type a regular expression pattern
3. Press Enter to apply the filter
4. Press Escape to cancel filtering

The filter is case-insensitive and matches against message names and signal names. 

When a filter is active, it is displayed in the statistics row: `Received: X, Discarded: Y, Errors: Z, Filter: pattern`.

Sources: [src/cantools/subparsers/monitor.py:307-368](), [tests/test_monitor.py:520-652](), [tests/test_monitor.py:661-763]()

## Internal Message Processing

The Monitor Command processes CAN messages through several stages from reception to display.

```mermaid
flowchart LR
    subgraph "Reception"
        Bus["CAN Bus"]
        Listener["on_message_received()"]
        Queue["Message Queue"]
    end

    subgraph "Processing"
        Update["update()"]
        Decode["try_update_message()"]
        Format["_format_message()"]
    end

    subgraph "Display"
        Filter["_message_matches_filter()"]
        Draw["redraw()"]
        AddStr["addstr()"]
    end

    Bus --> Listener
    Listener --> Queue
    Queue --> Update
    Update --> Decode
    Decode --> Format
    Format --> Filter
    Filter --> Draw
    Draw --> AddStr
```

### Message Flow

1. Messages are received by the `on_message_received` method and added to a queue
2. The `update` method processes queued messages 
3. Each message is decoded using the database with `try_update_message`
4. Messages are formatted for display with `_format_message`
5. The display is filtered based on the current filter pattern
6. The UI is redrawn with the updated message information

Sources: [src/cantools/subparsers/monitor.py:561-562](), [src/cantools/subparsers/monitor.py:502-517](), [src/cantools/subparsers/monitor.py:370-406]()

## Special Message Handling

### Multiplexed Messages

Multiplexed messages contain different signals depending on the value of a multiplexer signal. The Monitor Command handles these by:

1. Identifying multiplexer signals
2. Displaying a special header for multiplexed messages showing the multiplexer value
3. Only showing signals relevant to the current multiplex value

For example: `BATTERY_VT :: BATTERY_VT_INDEX=0(BATTERY_VT_INDEX: 0, MODULE_VOLTAGE_00: 39064, MODULE_TEMP_00: 11)`

Sources: [src/cantools/subparsers/monitor.py:445-453](), [src/cantools/subparsers/__utils__.py:192-212](), [tests/test_monitor.py:302-341]()

### Container Messages

Container messages hold multiple other messages. The Monitor Command:

1. Decodes the container message structure
2. Shows the container message with its contained message names
3. Decodes and displays each contained message separately

For each contained message, a prefix with the container name is added: `ContainerName :: ContainedMessageName`.

Sources: [src/cantools/subparsers/monitor.py:407-444]()

## Error Handling

The Monitor Command tracks and displays various error conditions:

1. **Unknown messages**: Messages with IDs not in the database (increments the discarded counter)
2. **Decode errors**: Messages that cannot be decoded properly (increments the error counter)
3. **Truncated messages**: Messages shorter than expected
4. **Invalid multiplexer values**: When a multiplexer value doesn't match known options

When errors occur, they are displayed in a human-readable format in the message area.

Sources: [src/cantools/subparsers/monitor.py:384-405](), [src/cantools/subparsers/monitor.py:493-500](), [tests/test_monitor.py:264-293]()

## Examples

### Basic Monitoring

To monitor CAN bus traffic on channel `can0` using database file `my_system.dbc`:

```
cantools monitor -c can0 my_system.dbc
```

### Single-Line Display Mode

For a more compact view with each message on a single line:

```
cantools monitor -c can0 -s my_system.dbc
```

### Using CAN FD

To monitor a CAN FD bus:

```
cantools monitor -c can0 -f my_system.dbc
```

### Connecting to a Custom Interface

For connecting to a custom or remote CAN interface:

```
cantools monitor -b socketcand -c can0 my_system.dbc --host=192.168.0.10 --port=29536
```

Sources: [src/cantools/subparsers/monitor.py:574-626](), [tests/test_monitor.py:140-159]()

---

# Page: Plot Command

# Plot Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_plot.py](tests/test_plot.py)
- [tests/test_plot_unittests.py](tests/test_plot_unittests.py)
- [tests/test_plot_without_mock.py](tests/test_plot_without_mock.py)

</details>



The Plot Command in CANtools provides a powerful way to visualize CAN bus data by plotting signal values over time. This command reads CAN frame data from standard input, decodes it using a specified database file, and creates time-series plots of selected signals using matplotlib.

## Basic Usage

The most basic usage of the plot command is:

```
cantools plot [options] database_file [signals]
```

Where:
- `database_file` is a CAN database file (DBC, KCD, etc.)
- `signals` are optional patterns to select which signals to plot

If no signals are specified, all signals from all messages in the database will be plotted.

Example:
```
candump vcan0 | cantools plot my_can_database.dbc "*speed*"
```

This command pipes CAN data from `candump` to `cantools plot`, which then displays all signals with names containing "speed".

Sources: [tests/test_plot.py:134-171](), [tests/test_plot_without_mock.py:18-39]()

## Input Format

The plot command reads CAN frames from stdin in various formats:

### Timestamp Formats

The command automatically detects different timestamp formats:

| Format | Example | Description |
|--------|---------|-------------|
| Absolute time | `(2020-12-27 11:59:14.820230) vcan0 00000343 [8] B0 04...` | Full date and time |
| Unix time | `(1608822980.872678) vcan0 00000343#B504CB04AE04BC04` | Seconds since epoch |
| Relative time | `(000.000000) vcan0 00000343 [8] C5 04...` | Seconds from start |
| No timestamp | `vcan0 00000343 [8] 7C 05...` | Lines are numbered sequentially |

### Frame Data Formats

The command supports different ways to represent CAN frame data:

| Format | Example |
|--------|---------|
| Space-separated bytes | `00000343 [8] B0 04 B0 04 B0 04 D4 04` |
| Hash-separated data | `00000343#B504CB04AE04BC04` |
| With R/T indicator | `00000343#B504CB04AE04BC04 R` |
| With decoded data | `00000343 [8] DA 04... :: BREMSE_33(whlspeed_FL: 19.40625 m/s,...)` |

Sources: [tests/test_plot.py:134-402](), [tests/test_plot.py:414-447]()

## Signal Selection and Formatting

### Pattern Matching

Signals can be selected using wildcard patterns:

```
cantools plot my_database.dbc "*speed*" "*rpm*"
```

By default, pattern matching is case-insensitive. Use the `--case-sensitive` option to enable case-sensitive matching.

### Signal Format Specifiers

Each signal pattern can include a format specifier after a colon:

```
cantools plot my_database.dbc "*speed*:b-<" "*rpm*:r-->"
```

The format specifier follows matplotlib's format string syntax:
- Color: `b` (blue), `r` (red), `g` (green), etc.
- Line style: `-` (solid), `--` (dashed), `-.` (dash-dot), etc.
- Marker: `o` (circle), `s` (square), `<` (triangle left), etc.

For enumeration signals, you can use the stem plot format with the `|` specifier:

```
cantools plot my_database.dbc "GearPosition:|"
```

Sources: [tests/test_plot.py:452-494](), [tests/test_plot.py:735-798](), [tests/test_plot.py:799-842]()

## Multiple Plots

### Subplots

Use `-` to separate signal groups into different subplots:

```
cantools plot my_database.dbc "*engine*" - "*wheel*"
```

This creates two subplots: one for engine signals and one for wheel signals.

### Multiple Y-Axes

Use `,` to create multiple Y-axes on the same plot:

```
cantools plot my_database.dbc "*speed*" , "*temperature*"
```

This plots speed signals on the left Y-axis and temperature signals on the right Y-axis.

Sources: [tests/test_plot.py:495-553](), [tests/test_plot.py:554-605]()

## Command Line Options

### General Options

| Option | Description |
|--------|-------------|
| `-h`, `--help` | Show help message |
| `-o FILE`, `--output FILE` | Save plot to a file instead of displaying |
| `-q`, `--quiet` | Don't print error messages |
| `--title TITLE` | Set plot title |
| `--style STYLE` | Use specified matplotlib style |
| `--list-styles` | List available matplotlib styles |
| `--line-numbers` | Use line numbers instead of timestamps on x-axis |

### Formatting Options

| Option | Description |
|--------|-------------|
| `--no-units` | Don't show units in signal labels |
| `--no-decode-choices` | Don't decode enumeration values to strings |
| `--case-sensitive` | Use case-sensitive matching for signal patterns |
| `--auto-color` | Automatically assign colors to signals |
| `--color COLOR` | Set color for subsequent signals |
| `--ylabel LABEL` | Set Y-axis label for subsequent signals |

### Error Handling Options

| Option | Description |
|--------|-------------|
| `--ignore-invalid-syntax` | Ignore lines with invalid syntax |
| `--ignore-unknown-frames` | Ignore frames with unknown IDs |
| `--ignore-invalid-data` | Ignore frames with invalid data |
| `-s`, `--show-errors` | Show all errors on the plot |
| `--show-invalid-syntax` | Show lines with invalid syntax on the plot |
| `--show-unknown-frames` | Show frames with unknown IDs on the plot |
| `--show-invalid-data` | Show frames with invalid data on the plot |

Sources: [tests/test_plot.py:1126-1162](), [tests/test_plot_without_mock.py:40-77]()

## System Architecture and Workflow

### Plot Command Workflow

```mermaid
flowchart TD
    subgraph "Input"
        A["CAN Data Input"] --> B["Timestamp Parser"]
        B --> C["Frame Parser"]
    end
    
    subgraph "Signal Processing"
        C --> D["Frame Decoder"]
        D --> E["Signal Extractor"]
        E --> F["Signal Filter"]
    end
    
    subgraph "Plotting"
        F --> G["Plot Configuration"]
        G --> H["Generate Plot"]
        H --> I["Display/Save Plot"]
    end
    
    subgraph "Error Handling"
        J["Error Detection"] --> K["Error Reporting"]
        J --> L["Error Visualization"]
    end
    
    C --> J
    D --> J
```

Sources: [tests/test_plot.py:924-1162]()

### Timestamp Processing

```mermaid
flowchart LR
    subgraph "Input Formats"
        A1["Absolute Time\n(2020-12-27 11:59:14.820230)"]
        A2["Unix Time\n(1608822980.872678)"]
        A3["Relative Time\n(000.000000)"]
        A4["No Timestamp"]
    end
    
    subgraph "Timestamp Parser"
        B["Format Detection"]
        C["Conversion to\nDatetime Objects"]
        D["Relative Time\nCalculation"]
    end
    
    subgraph "X-Axis Options"
        E1["Absolute Time\n(with start time)"]
        E2["Relative Time\n(seconds from start)"]
        E3["Line Numbers"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    
    B --> C
    C --> D
    
    D --> E1
    D --> E2
    D --> E3
```

Sources: [tests/test_plot.py:134-359](), [tests/test_plot_unittests.py:11-71]()

## Common Use Cases

### Plotting Wheel Speeds

To plot wheel speed signals from a CAN database:

```
cantools plot abs.dbc "*whlspeed*"
```

The command will create a plot with all wheel speed signals over time.

### Comparing Related Signals with Different Units

To compare engine speed (RPM) and vehicle speed (km/h) on the same plot with two Y-axes:

```
cantools plot engine.dbc "*engine*speed*:b" , "*vehicle*speed*:r"
```

This creates a plot with engine speed on the left Y-axis (blue) and vehicle speed on the right Y-axis (red).

### Plotting Enumeration Values

For signals with enumeration values (like gear position or mode selection):

```
cantools plot transmission.dbc "GearPosition:|"
```

This creates a stem plot showing the gear position changes over time.

### Filtering and Formatting Multiple Signal Groups

```
cantools plot vehicle.dbc --auto-color \
  --ylabel "Wheel Speeds" "*wheel*FL*:-<" "*wheel*FR*:>" "*wheel*RL*:3" "*wheel*RR*:4" , \
  --ylabel "Engine Data" --no-units "*engine*rpm*:-<" "*throttle*:>"
```

This creates a plot with wheel speeds on the left Y-axis and engine data on the right Y-axis, with custom markers for each signal and automatic coloring.

Sources: [tests/test_plot.py:659-734]()

## Error Handling

The plot command can detect and report various errors in the input data:

1. **Invalid Syntax**: Lines that don't match expected CAN frame format
2. **Unknown Frames**: Frames with IDs not defined in the database
3. **Invalid Data**: Frames with data that can't be decoded properly

By default, errors are reported to stderr but don't affect the plot. With the `--show-errors` option, errors are visualized on the plot:

- **Invalid Syntax**: Vertical lines at the corresponding line numbers
- **Unknown Frames**: Vertical lines at the corresponding timestamps
- **Invalid Data**: Vertical lines at the corresponding timestamps

To ignore specific types of errors, use the `--ignore-*` options.

Sources: [tests/test_plot.py:924-1162]()

## Advanced Features

### Timestamp Input Interpretation

The `TimestampParser` class intelligently interprets user input for timestamps:

- `12:43:`: Interpreted as time of day (hours:minutes)
- `12:43.`: Interpreted as minutes:seconds
- `:12:43`: Interpreted as minutes:seconds
- `17.1.`: Interpreted as day.month
- `2021-01-01 2:00`: Interpreted as full date and time

This makes it easier to navigate to specific points in time in the data.

Sources: [tests/test_plot_unittests.py:11-54]()

### Relative Time Input

For relative time input, the parser supports:
- Simple numbers (seconds)
- Time formats (hh:mm:ss)
- Human-readable durations ("1 day", "3 days, 4:56:01.12")

Sources: [tests/test_plot_unittests.py:57-71]()

---

# Page: Generate C Source Command

# Generate C Source Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_c_code/CMakeLists.txt](tests/test_c_code/CMakeLists.txt)
- [tests/test_c_code/test_basic.c](tests/test_c_code/test_basic.c)
- [tests/test_c_code/test_bit_fields.c](tests/test_c_code/test_bit_fields.c)
- [tests/test_c_code/test_framework/CMakeLists.txt](tests/test_c_code/test_framework/CMakeLists.txt)
- [tests/test_c_code/test_framework/LICENSE.txt](tests/test_c_code/test_framework/LICENSE.txt)
- [tests/test_c_code/test_framework/unity.c](tests/test_c_code/test_framework/unity.c)
- [tests/test_c_code/test_framework/unity.h](tests/test_c_code/test_framework/unity.h)
- [tests/test_c_code/test_framework/unity_internals.h](tests/test_c_code/test_framework/unity_internals.h)
- [tests/test_c_code/test_initial_values.c](tests/test_c_code/test_initial_values.c)
- [tests/test_command_line.py](tests/test_command_line.py)

</details>



The `generate_c_source` command is used to convert CAN database files into C source code that can be integrated into embedded systems. This feature allows developers to work with CAN messages in their C applications without manually implementing the low-level bit packing and unpacking operations, significantly reducing development time and potential errors. For more advanced details about the generated code structure and customization options, see [C Code Generation](#5) and its subsections.

## Command Overview

```mermaid
graph TD
    A["CAN Database File"] --> B["cantools generate_c_source command"]
    B --> C["Generated .h Header File"]
    B --> D["Generated .c Source File"]
    B --> E["Optional Fuzzer Files"]
    
    subgraph "Command Options"
        F["--database-name"] --> B
        G["--bit-fields"] --> B
        H["--node"] --> B
        I["--use-float"] --> B
        J["--no-floating-point-numbers"] --> B
        K["--generate-fuzzer"] --> B
    end
```

Sources: [tests/test_c_code/CMakeLists.txt:6-37]()

## Basic Usage

The basic syntax of the command is:

```
cantools generate_c_source [options] database_file
```

Where `database_file` is the path to a CAN database file in one of the supported formats (DBC, KCD, SYM, ARXML).

### Example

To generate C source code from a DBC file called `vehicle.dbc`:

```
cantools generate_c_source vehicle.dbc
```

This will generate two files in the current directory:
- `vehicle.h` - Header file with message definitions and function declarations
- `vehicle.c` - Source file with function implementations

Sources: [tests/test_c_code/CMakeLists.txt:6-17]()

## Command Options

The `generate_c_source` command supports several options to customize the generated code:

| Option | Description |
|--------|-------------|
| `--database-name NAME` | Set a custom base name for the generated files. Default is derived from the database filename. |
| `--bit-fields` | Generate code using bit fields for signal access. This can make the code more readable but may affect performance on some platforms. |
| `--node NODE` | Generate code for the specified node only. |
| `--use-float` | Always use float instead of double for floating point signals. |
| `--no-floating-point-numbers` | Do not use floating point for signal encoding and decoding. |
| `--generate-fuzzer` | Generate a fuzzer source file and Makefile. |

### Examples with Options

Generate code with a custom database name:

```
cantools generate_c_source --database-name my_vehicle vehicle.dbc
```

Generate code using bit fields:

```
cantools generate_c_source --bit-fields vehicle.dbc
```

Sources: [tests/test_c_code/CMakeLists.txt:30-37]()

## Generated Code Structure

```mermaid
graph TD
    subgraph "Header File (.h)"
        H1["Frame ID #defines"] --> H["Header File"]
        H2["Message Structs"] --> H
        H3["Function Declarations"] --> H
        H4["Enum Definitions"] --> H
    end
    
    subgraph "Source File (.c)"
        S1["Pack Functions"] --> S["Source File"]
        S2["Unpack Functions"] --> S
        S3["Encode/Decode Functions"] --> S
        S4["Range Check Functions"] --> S
        S5["Initial Value Functions"] --> S
    end
```

The generated code consists of two main files:

### Header File (.h)

The header file contains:

1. Frame ID definitions as macros
2. Message structures with signal fields
3. Function declarations for packing, unpacking, encoding, and decoding messages
4. Enum definitions for signals with choices

### Source File (.c)

The source file contains implementations of the functions declared in the header file:

1. `_pack()` functions - Convert message structures to CAN frames
2. `_unpack()` functions - Extract signal values from CAN frames into structures
3. `_encode()` functions - Convert physical values to raw signal values
4. `_decode()` functions - Convert raw signal values to physical values
5. `_is_in_range()` functions - Check if signal values are within their defined ranges
6. `_init()` functions - Initialize message structures with default values

Sources: [tests/test_c_code/test_basic.c:1-14](), [tests/test_c_code/test_basic.c:24-78](), [tests/test_c_code/test_initial_values.c:1-40]()

## Using the Generated Code

```mermaid
graph LR
    subgraph "Application Code"
        A1["Initialize Message Struct"] --> A2["Set Signal Values"]
        A2 --> A3["Pack Message"]
        A3 --> A4["Send CAN Frame"]
        
        B1["Receive CAN Frame"] --> B2["Unpack Message"]
        B2 --> B3["Access Signal Values"]
    end
    
    subgraph "Generated Code Functions"
        C1["_init()"] -.-> A1
        C2["_pack()"] -.-> A3
        C3["_unpack()"] -.-> B2
        C4["_is_in_range()"] -.-> A2
        C5["_encode()/_decode()"] -.-> A2
    end
```

### Example Usage Pattern

1. **Sending a Message**:
   ```c
   struct my_message_t message;
   uint8_t buffer[8] = {0};
   
   // Initialize with default values
   my_message_init(&message);
   
   // Set signal values
   message.signal1 = 42;
   message.signal2 = 3.14;
   
   // Pack the message into a CAN frame
   my_message_pack(buffer, &message, sizeof(buffer));
   
   // 'buffer' now contains the CAN frame data ready to be sent
   ```

2. **Receiving a Message**:
   ```c
   struct my_message_t message;
   uint8_t buffer[8];  // Received CAN frame data
   
   // Unpack the CAN frame into a message structure
   my_message_unpack(&message, buffer, sizeof(buffer));
   
   // Access signal values
   int signal1 = message.signal1;
   double signal2 = message.signal2;
   ```

3. **Using Range Checking**:
   ```c
   // Check if a signal value is in range
   if (my_message_signal1_is_in_range(value)) {
       message.signal1 = value;
   } else {
       // Handle out-of-range value
   }
   ```

4. **Using Encode/Decode Functions**:
   ```c
   // Convert from physical value to raw signal value
   uint16_t raw = my_message_signal_encode(3.14);
   
   // Convert from raw signal value to physical value
   double physical = my_message_signal_decode(raw);
   ```

Sources: [tests/test_c_code/test_basic.c:24-78](), [tests/test_c_code/test_basic.c:343-387](), [tests/test_c_code/test_basic.c:542-573]()

## Bit Fields Support

When the `--bit-fields` option is used, the generated code uses C bit fields for signal access, which can make the code more readable:

```c
struct message_bit_fields_t {
    uint16_t signal1 : 10;  // 10-bit signal
    uint8_t signal2 : 4;    // 4-bit signal
    uint8_t signal3 : 2;    // 2-bit signal
    /* ... */
};
```

This option affects the structure definitions but maintains the same function interfaces, making it easy to switch between implementations.

Sources: [tests/test_c_code/test_bit_fields.c:1-9](), [tests/test_c_code/test_bit_fields.c:17-72]()

## Integration in Build Systems

The `generate_c_source` command can be easily integrated into build systems like CMake:

```cmake
execute_process(COMMAND cantools generate_c_source vehicle.dbc 
                WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
```

This allows for automatic code generation as part of the build process.

Sources: [tests/test_c_code/CMakeLists.txt:6-37]()

## Limitations and Considerations

- The generated code assumes little-endian byte order by default.
- For signals that span multiple bytes, the packing/unpacking operations handle the necessary byte order conversions.
- Floating-point encoding/decoding is disabled when using the `--no-floating-point-numbers` option.
- Multiplexed messages are fully supported with appropriate conditional logic in the unpacking functions.

Sources: [tests/test_c_code/test_basic.c:197-267](), [tests/test_c_code/test_basic.c:343-387]()

---

# Page: Convert Command

# Convert Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/dbc/motohawk_fd.dbc](tests/files/dbc/motohawk_fd.dbc)
- [tests/test_command_line.py](tests/test_command_line.py)
- [tests/test_convert.py](tests/test_convert.py)

</details>



## Purpose and Scope

The Convert Command in CANtools provides functionality to convert CAN databases between different file formats. This allows users to transform database specifications from one format to another while preserving the message and signal definitions. For related commands that manipulate CAN databases, see the [Dump Command](#4.6) which displays a human-readable representation of a database.

## Overview

The convert command translates between various CAN database formats including DBC, KCD, SYM, and others. The conversion preserves critical information like messages, signals, multiplexing, comments, and value tables during the process.

```mermaid
graph LR
    CLI["Command Line Interface"]
    User["User"]
    InputDB["Input Database\n(DBC, KCD, SYM, etc)"]
    OutputDB["Output Database\n(Different format)"]
    
    User -- "cantools convert" --> CLI
    CLI -- "load_file()" --> InputDB
    InputDB -- "dump_file()" --> OutputDB
    OutputDB --> User
```

Sources: [tests/test_command_line.py:1210-1242]()

## Command Syntax

The convert command has a simple syntax:

```
cantools convert [options] input_file output_file
```

The file format is automatically determined by the file extension of both the input and output files.

| Parameter | Description |
|-----------|-------------|
| input_file | Source CAN database file path |
| output_file | Destination file path with extension determining output format |
| options | Additional conversion options (if any) |

Sources: [tests/test_command_line.py:1210-1242](), [tests/test_convert.py:207-220]()

## Supported Format Conversions

The following file format conversions are supported:

```mermaid
graph TD
    subgraph "CANtools Convert Command"
        DBC["DBC Format"]
        KCD["KCD Format"]
        SYM["SYM Format"]
        ARXML["ARXML Format"]
        
        DBC <--> KCD
        DBC <--> SYM
        DBC <--> ARXML
        KCD <--> SYM
        KCD <--> ARXML
        SYM <--> ARXML
    end
```

Sources: [tests/test_command_line.py:1210-1242](), [tests/test_convert.py:122-137]()

## Conversion Process

The internal conversion process follows these steps:

```mermaid
flowchart TB
    Start["Start"] --> LoadDB["Load source database\ninto memory"]
    LoadDB --> ParseFormat["Determine target format\nfrom output file extension"]
    ParseFormat --> ValidateFormat{"Is format\nsupported?"}
    ValidateFormat -- "Yes" --> DumpDB["Dump database\nto target format"]
    ValidateFormat -- "No" --> Error["Error: Unsupported\noutput format"]
    DumpDB --> End["End"]
    Error --> End
```

Sources: [tests/test_command_line.py:1243-1258]()

## Usage Examples

### Converting from DBC to KCD format

```
cantools convert input.dbc output.kcd
```

### Converting from SYM to DBC format

```
cantools convert input.sym output.dbc
```

### Error handling for unsupported formats

If an unsupported output format is specified (like `.foo`), the command will produce an error:

```
error: Unsupported output database format 'foo'.
```

Sources: [tests/test_command_line.py:1243-1258](), [tests/test_convert.py:207-220]()

## Special Conversion Features

### Preserving Signal Order

When converting between formats, the signal order can be either preserved or sorted in various ways. The default behavior depends on the specific output format.

For DBC files:
- By default, signals are sorted to maintain consistent output
- Signals can be sorted by name if requested

For KCD files:
- By default, the original signal order is preserved
- Signals can be explicitly sorted by name using additional parameters

Sources: [tests/test_convert.py:92-137](), [tests/test_convert.py:166-203]()

### CAN FD Support

The convert command supports the conversion of CAN FD specifications between formats. This includes preserving properties like:

- Extended frame format
- CAN FD specific attributes
- Bus type specifications

```mermaid
graph TD
    subgraph "CAN FD Conversion Process"
        LoadDB["Load database"]
        SetBusType["Set BusType attribute\nto 'CAN FD'"]
        SetFrameFormat["Set message frame format\nto extended and FD"]
        DumpDB["Dump to target format"]
        
        LoadDB --> SetBusType
        SetBusType --> SetFrameFormat
        SetFrameFormat --> DumpDB
    end
```

Sources: [tests/test_convert.py:139-162](), [tests/files/dbc/motohawk_fd.dbc:1-62]()

## Implementation Details

The convert command leverages the core database loading and dumping functionality of CANtools:

1. The input file is loaded using the appropriate parser based on its extension
2. The database is represented in an internal format that is independent of any specific CAN database format
3. The database is then written to the output file using a format-specific writer

This process ensures that data is accurately translated between formats while accommodating format-specific features and limitations.

```mermaid
graph TD
    subgraph "cantools._main()"
        CLI["CLI Args Parsing"]
        ConvertCommand["Convert Command Handler"]
    end
    
    subgraph "Database Loading"
        LoadFile["database.load_file()"]
        DBCParser["DBC Parser"]
        KCDParser["KCD Parser"]
        SYMParser["SYM Parser"]
        ARXMLParser["ARXML Parser"]
    end
    
    subgraph "Database Dumping"
        DumpFile["database.dump_file()"]
        DBCWriter["DBC Writer"]
        KCDWriter["KCD Writer"]
        SYMWriter["SYM Writer"]
        ARXMLWriter["ARXML Writer"]
    end
    
    CLI --> ConvertCommand
    ConvertCommand --> LoadFile
    LoadFile --> |".dbc"| DBCParser
    LoadFile --> |".kcd"| KCDParser
    LoadFile --> |".sym"| SYMParser
    LoadFile --> |".arxml"| ARXMLParser
    
    ConvertCommand --> DumpFile
    DumpFile --> |".dbc"| DBCWriter
    DumpFile --> |".kcd"| KCDWriter
    DumpFile --> |".sym"| SYMWriter
    DumpFile --> |".arxml"| ARXMLWriter
```

Sources: [tests/test_command_line.py:1210-1242](), [tests/test_convert.py:22-77]()

## Signal Value Handling

When converting between formats, signal choices (value tables/enumerations) are preserved:

- Text descriptions for numeric values (e.g., 0="Disabled", 1="Enabled")
- Minimum and maximum value constraints
- Scale, offset, and unit information

The command ensures these values are accurately translated between formats, although some format-specific limitations may apply.

Sources: [tests/test_convert.py:219-230]()

## Error Handling

The convert command validates both input and output formats. If an unsupported output format is specified, the command terminates with an error message. Similarly, errors in the input file will cause the conversion to fail with descriptive error messages.

Sources: [tests/test_command_line.py:1243-1258]()

## Summary

The convert command provides a straightforward way to translate CAN database definitions between different file formats. It preserves essential database features during conversion and supports format-specific attributes when possible. This capability is particularly useful when working with different CAN analysis tools that may require specific file formats.

---

# Page: Dump Command

# Dump Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_command_line.py](tests/test_command_line.py)

</details>



## Purpose and Scope

The `dump` command in CANtools provides a way to visualize a CAN database in a human-readable format. This functionality is particularly useful for inspecting, verifying, and documenting CAN database contents without needing to parse the raw database formats (like DBC, KCD, SYM, etc.). For information about converting between different database formats, see [Convert Command](#4.5).

```mermaid
graph TD
    A["User Input"] --> B["CANtools CLI"]
    B --> C["dump command"]
    C --> D["Database Loading"]
    D --> E["Human-readable Output"]
    
    D --> F["Parse Database File"]
    F --> G["Extract Messages"]
    G --> H["Extract Signals"]
    H --> I["Generate Text Representation"]
    I --> E
    
    E --> J["Messages Section"]
    E --> K["Signal Layout Visualization"]
    E --> L["Signal Tree"]
    E --> M["Signal Choices"]
```

Sources: [tests/test_command_line.py:738-806]()

## Command Syntax

The basic syntax for the dump command is:

```
cantools dump [options] database_file
```

Where `database_file` is a path to a supported CAN database file (DBC, KCD, SYM, ARXML, etc.).

### Available Options

| Option | Description |
|--------|-------------|
| `--with-comments` | Include signal and message comments in the output |
| `--no-strict` | Skip database consistency checks |
| `--prune` | Remove detailed information from the output for a more concise view |

Sources: [tests/test_command_line.py:807-878](), [tests/test_command_line.py:981-1025]()

## Output Format

The dump command generates a formatted text output containing the following sections:

### Messages Section

Each message in the database is displayed with its:
- Name
- ID (in hexadecimal)
- Length in bytes
- Cycle time (if specified)
- Sender nodes
- For J1939 protocol messages, additional details such as Priority, PGN, Source, Destination, and Format

```mermaid
graph LR
    A["Database Message"] --> B["Message Information"]
    B --> C["Name & ID"]
    B --> D["Length & Cycle Time"]
    B --> E["Sender Nodes"]
    B --> F["J1939 Details"]
    F --> G["Priority"]
    F --> H["PGN"]
    F --> I["Source"]
    F --> J["Destination"]
    F --> K["Format"]
    
    A --> L["Signal Layout"]
    L --> M["Bit Matrix Visualization"]
    
    A --> N["Signal Tree"]
    N --> O["Hierarchical Signal Structure"]
    
    A --> P["Signal Choices"]
    P --> Q["Value-to-Text Mappings"]
```

Sources: [tests/test_command_line.py:738-806](), [tests/test_command_line.py:1105-1209]()

### Signal Layout

The signal layout is displayed as a bit matrix that visualizes how signals are packed into the message bytes. The layout shows:

- Bit positions (0-7) for each byte
- Signal placement across bytes
- Signal directions (little-endian vs big-endian)
- Signal names

Example layout format:
```
                     Bit

        7   6   5   4   3   2   1   0
      +---+---+---+---+---+---+---+---+
    0 |<-x|<---------------------x|<--|
      +---+---+---+---+---+---+---+---+
        |                       +-- AverageRadius
        +-- Enable
```

Sources: [tests/test_command_line.py:746-781]()

### Signal Tree

The signal tree provides a hierarchical view of the signals in a message, showing:
- Root node
- Signals in the message
- For multiplexed messages, the multiplexor and its children signals grouped by multiplexor value

Example signal tree format:
```
Signal tree:

  -- {root}
     +-- Enable
     +-- AverageRadius
     +-- Temperature
```

Sources: [tests/test_command_line.py:783-788]()

### Signal Choices

Signal choices display value-to-text mappings for signals that have associated text definitions:

Example signal choices format:
```
Signal choices:

  Enable
      0 Disabled
      1 Enabled
```

Sources: [tests/test_command_line.py:790-795](), [tests/test_command_line.py:1026-1103]()

## Examples

### Basic Dump

To inspect a CAN database in a human-readable format:

```
cantools dump motohawk.dbc
```

This will output a complete description of all messages and signals in the database.

### Dump with Comments

To include comments in the output:

```
cantools dump --with-comments motohawk_with_comments.dbc
```

The signal tree section will then include comments for each signal, including units if specified:

```
Signal tree:

  -- {root}
     +-- Enable [Enable signal comment [-]]
     +-- AverageRadius [AverageRadius signal comment [m]]
     +-- Temperature [Temperature comment [degK]]
```

Sources: [tests/test_command_line.py:807-878]()

### Dump Multiplexed Messages

When dumping databases with multiplexed messages, the signal tree shows signals grouped by multiplexor values:

```
Signal tree:

  -- {root}
     +-- Multiplexor [Defines data content for response messages.]
         +-- 8
         |   +-- BIT_J
         |   +-- BIT_C
         +-- 16
             +-- BIT_J
             +-- BIT_C
```

Sources: [tests/test_command_line.py:880-979]()

### Dump J1939 Messages

For J1939 protocol messages, additional information is displayed in the message header:

```
Name:           Message1
Id:             0x15340201
    Priority:       5
    PGN:            0x13400
    Source:         0x01
    Destination:    0x02
    Format:         PDU 1
```

Sources: [tests/test_command_line.py:1105-1209]()

## Use Cases

The dump command is useful in several scenarios:

1. **Initial Database Inspection**: Quickly visualize the contents of a CAN database to understand its structure.

2. **Database Verification**: Verify that a database contains the expected messages and signals after modification.

3. **Documentation**: Generate human-readable documentation of a CAN network for inclusion in project documentation.

4. **Debugging**: When troubleshooting CAN communication issues, the dump command can help understand the expected data structure.

## Related Commands

- [Decode Command](#4.1): For decoding CAN frames using a database
- [Convert Command](#4.5): For converting between different database formats
- [Generate C Source Command](#4.4): For generating C code from a CAN database

---

# Page: C Code Generation

# C Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/c_source/choices.h](tests/files/c_source/choices.h)
- [tests/files/c_source/floating_point.c](tests/files/c_source/floating_point.c)
- [tests/files/c_source/floating_point.h](tests/files/c_source/floating_point.h)
- [tests/files/c_source/motohawk.c](tests/files/c_source/motohawk.c)
- [tests/files/c_source/motohawk.h](tests/files/c_source/motohawk.h)
- [tests/files/c_source/no_signals.c](tests/files/c_source/no_signals.c)
- [tests/files/c_source/no_signals.h](tests/files/c_source/no_signals.h)
- [tests/files/c_source/padding_bit_order.c](tests/files/c_source/padding_bit_order.c)
- [tests/files/c_source/padding_bit_order.h](tests/files/c_source/padding_bit_order.h)
- [tests/files/c_source/vehicle.c](tests/files/c_source/vehicle.c)
- [tests/files/c_source/vehicle.h](tests/files/c_source/vehicle.h)
- [tests/test_command_line.py](tests/test_command_line.py)

</details>



## Overview

The C Code Generation system in CANtools translates CAN database definitions into C source code for embedded applications. This enables developers to encode, decode, pack, and unpack CAN messages directly in C, without relying on external libraries or runtime database parsing. The generated code provides a type-safe and memory-efficient interface for working with CAN bus communications.

This page covers the main aspects of the C code generation feature. For general information about working with CAN databases, see [Database Handling](#2).

Sources: [tests/files/c_source/motohawk.h:1-225](), [tests/files/c_source/vehicle.h:1-265]()

## Architecture

The following diagram shows how the C code generation system fits into the overall CANtools architecture:

```mermaid
graph TD
    subgraph "C Code Generation Process"
        DB["Database Object"] --> CodeGen["generate_c_source()"]
        Options["Generator Options"] --> CodeGen
        CodeGen --> HeaderFile[".h Header File"]
        CodeGen --> SourceFile[".c Source File"]
        CodeGen -->|Optional| FuzzerCode["Fuzzer Code"]
    end

    subgraph "Generated Code Structure"
        HeaderFile --> Constants["Constants<br>(Frame IDs, lengths)"]
        HeaderFile --> Types["Message Structs"]
        HeaderFile --> FunctionDecl["Function Declarations"]
        
        SourceFile --> HelperFunctions["Bit Manipulation Helpers"]
        SourceFile --> PackFunctions["Pack Functions"]
        SourceFile --> UnpackFunctions["Unpack Functions"]
        SourceFile --> InitFunctions["Initialization Functions"]
        SourceFile --> EncodeFunctions["Encode/Decode Functions"]
        SourceFile --> CheckFunctions["Range Checking Functions"]
    end

    subgraph "Usage in Application"
        AppCode["Application Code"] --> PackMsg["Pack Message"]
        AppCode --> UnpackMsg["Unpack Message"]
        PackMsg --> CANDriver["CAN Driver/Hardware"]
        CANDriver --> UnpackMsg
    end
```

Sources: [tests/files/c_source/motohawk.h:1-225](), [tests/files/c_source/motohawk.c:1-186]()

## Generated Code Structure

The C code generator creates two files for each database:

1. Header file (`.h`) - Contains declarations and constants
2. Source file (`.c`) - Contains implementation code

### Header File Structure

The header file includes:

1. **Frame constants** - IDs, lengths, and extended/standard format flags
2. **Signal choice enumerations** - Named constants for enumerated values
3. **Message structures** - C structs for each message with signal fields
4. **Function declarations** - For packing, unpacking, encoding, decoding, etc.

For example, a generated header will contain:

```mermaid
classDiagram
    class MessageStructure {
        +signal1 uint8_t
        +signal2 uint16_t
        +signal3 float
    }
    
    class FrameConstants {
        +MESSAGE_FRAME_ID uint32_t
        +MESSAGE_LENGTH uint8_t
        +MESSAGE_IS_EXTENDED uint8_t
    }
    
    class SignalChoices {
        +MESSAGE_SIGNAL_CHOICE1 uint8_t
        +MESSAGE_SIGNAL_CHOICE2 uint8_t
    }
    
    class Functions {
        +message_pack() int
        +message_unpack() int
        +message_init() int
        +message_signal1_encode() uint8_t
        +message_signal1_decode() double
        +message_signal1_is_in_range() bool
    }
```

Sources: [tests/files/c_source/motohawk.h:32-224](), [tests/files/c_source/vehicle.h:32-484]()

### Source File Structure

The source file provides implementations for all functions declared in the header:

1. **Helper functions** - For bit manipulation operations
2. **Pack functions** - Convert message structs to CAN frame data
3. **Unpack functions** - Convert CAN frame data to message structs
4. **Init functions** - Initialize message structs with default values
5. **Encode/decode functions** - Handle scaling and offset for signals
6. **Range checking functions** - Validate signal values are within specified ranges

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Pack as "Pack Function"
    participant Unpack as "Unpack Function"
    participant Encode as "Encode Function"
    participant Decode as "Decode Function"
    
    App->>Encode: Convert physical value to raw
    Encode-->>App: Return encoded value
    App->>Pack: Pack message struct to bytes
    Pack-->>App: Return packed CAN data
    
    App->>Unpack: Unpack raw CAN data
    Unpack-->>App: Return message struct
    App->>Decode: Convert raw value to physical
    Decode-->>App: Return decoded value
```

Sources: [tests/files/c_source/motohawk.c:32-186](), [tests/files/c_source/vehicle.c:32-299]()

## Function Types

The generated code includes several types of functions:

### Pack/Unpack Functions

These functions convert between C structs and raw CAN frame data:

- **Pack**: Takes a message struct and converts it to a byte array
- **Unpack**: Takes a byte array and populates a message struct

Pack/unpack functions handle:
- Bit-level operations
- Proper byte ordering
- Signed/unsigned conversions
- Handling of special values

### Encode/Decode Functions

These functions convert between physical values and raw signal values:

- **Encode**: Converts a physical value (typically `double`) to a raw integer
- **Decode**: Converts a raw integer to a physical value (typically `double`)

These functions handle:
- Scaling factors
- Offsets
- Type conversions

### Range Checking Functions

These functions validate that signal values are within their specified ranges:

- Checks min/max boundaries
- Returns boolean indicating validity

### Initialization Functions

These initialize message structs with default values:

- Sets all fields to zero or their specified default values

Sources: [tests/files/c_source/motohawk.h:98-217](), [tests/files/c_source/motohawk.c:84-185]()

## Data Types

The generated code supports various data types for signals:

| Data Type | C Type | Description |
|-----------|--------|-------------|
| Integer | `int8_t`, `uint8_t`, `int16_t`, etc. | Fixed-width integers of various sizes |
| Floating Point | `float`, `double` | Single or double precision floating point |
| Boolean | `uint8_t` (0/1) | Boolean values represented as 0 or 1 |
| Enumerated | Integer types | Named constants for specific values |

For floating point signals, the generator can use either:
- Floating point types directly (`float`, `double`)
- Fixed-point representation with integer types and scaling/offset

Sources: [tests/files/c_source/floating_point.h:79-107](), [tests/files/c_source/motohawk.h:78-99]()

## Customization Options

The C code generator supports several customization options:

| Option | Description |
|--------|-------------|
| `--bit-fields` | Generate bit fields for signals |
| `--node` | Generate code for signals received/sent by the specified node |
| `--database-name` | Set the database name |
| `--generate-fuzzer` | Generate fuzzer source code |
| `--use-float` | Use floating point types for signals with scaling/offset |
| `--no-floating-point-numbers` | Use integer types for all signals |

### Bit Fields Support

When the `--bit-fields` option is used, the generator will use C bit fields in structs for signals. This can make the code more compact and readable but may have performance implications on some platforms.

Without bit fields:
```c
struct message_t {
    uint8_t signal1;
    uint16_t signal2;
};
```

With bit fields:
```c
struct message_t {
    uint8_t signal1 : 1;
    uint16_t signal2 : 10;
};
```

Sources: [tests/files/c_source/padding_bit_order.h:101-129]()

## Memory Management

The generated code is designed to be efficient for embedded systems:

1. No dynamic memory allocation
2. Fixed buffer sizes based on CAN frame sizes
3. Stack-only memory usage
4. No external dependencies

This ensures the code can run on resource-constrained systems without memory management issues.

Sources: [tests/files/c_source/motohawk.c:84-131]()

## Error Handling

The generated functions return error codes to indicate success or failure:

- Success: Return value ≥ 0 (typically the number of bytes packed)
- Failure: Return value < 0 (typically -EINVAL for invalid arguments)

These error codes can be checked to ensure operations completed successfully.

Sources: [tests/files/c_source/motohawk.c:84-131](), [tests/files/c_source/motohawk.h:110-127]()

## Usage Example

The following example shows how to use the generated code in an application:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Gen as "Generated Code"
    participant CAN as "CAN Hardware"
    
    Note over App,Gen: Sending a message
    App->>App: Create message struct
    App->>Gen: Call encode functions for signals
    App->>Gen: Call pack function
    App->>CAN: Send packed data on CAN bus
    
    Note over App,Gen: Receiving a message
    CAN->>App: Receive CAN frame
    App->>Gen: Call unpack function
    App->>Gen: Call decode functions for signals
    App->>App: Process decoded data
```

### Sending a Message

1. Initialize a message struct
2. Set signal values (either raw or using encode functions)
3. Pack the message into a byte array
4. Send the byte array on the CAN bus

### Receiving a Message

1. Receive a CAN frame from the bus
2. Unpack the message into a struct
3. Process signal values (either directly or using decode functions)

Sources: [tests/files/c_source/motohawk.h:98-127](), [tests/files/c_source/motohawk.c:84-131]()

## Command-Line Interface

C code generation can be performed using the CANtools command-line interface:

```
cantools generate_c_source [options] database.dbc output_directory
```

For more information on the command-line usage, see [Generate C Source Command](#4.4).

Sources: [tests/test_command_line.py:1-50]()

## Performance Considerations

The generated code is optimized for:

1. **Speed**: Direct bit manipulation without runtime parsing
2. **Memory usage**: Minimal overhead, suitable for embedded systems
3. **Determinism**: No dynamic memory allocation or unpredictable behavior

These characteristics make the generated code suitable for real-time systems and safety-critical applications.

Sources: [tests/files/c_source/vehicle.c:36-146]()

## Limitations

The C code generator has some limitations to be aware of:

1. **Static nature**: Changes to the CAN database require regeneration of code
2. **No runtime database loading**: Unlike the Python API, the C code cannot load databases at runtime
3. **Limited error recovery**: Error handling is minimal compared to the Python API
4. **Platform dependencies**: Some features may depend on platform-specific implementations (e.g., endianness handling)

## Summary

The C code generation feature of CANtools provides a powerful way to work with CAN messages in C code. It generates type-safe, efficient code that can be used in embedded systems without additional dependencies.

The generated code includes comprehensive functionality for packing/unpacking CAN frames, encoding/decoding signal values, and validating data ranges.

For more details on specific aspects, refer to the subsections:
- [Generated Code Structure](#5.1)
- [Using Generated C Code](#5.2)
- [Bit Fields Support](#5.3)
- [Customization Options](#5.4)

---

# Page: Generated Code Structure

# Generated Code Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/c_source/choices.h](tests/files/c_source/choices.h)
- [tests/files/c_source/floating_point.c](tests/files/c_source/floating_point.c)
- [tests/files/c_source/floating_point.h](tests/files/c_source/floating_point.h)
- [tests/files/c_source/motohawk.c](tests/files/c_source/motohawk.c)
- [tests/files/c_source/motohawk.h](tests/files/c_source/motohawk.h)
- [tests/files/c_source/no_signals.c](tests/files/c_source/no_signals.c)
- [tests/files/c_source/no_signals.h](tests/files/c_source/no_signals.h)
- [tests/files/c_source/padding_bit_order.c](tests/files/c_source/padding_bit_order.c)
- [tests/files/c_source/padding_bit_order.h](tests/files/c_source/padding_bit_order.h)
- [tests/files/c_source/vehicle.c](tests/files/c_source/vehicle.c)
- [tests/files/c_source/vehicle.h](tests/files/c_source/vehicle.h)

</details>



This document details the structure and organization of C code generated by the CANtools code generator. The code generator takes a CAN database file and produces C source and header files that implement functions for encoding, decoding, and manipulating CAN messages. For information about how to generate and use this code in your applications, see [Using Generated C Code](#5.2).

## Overview

The CANtools code generator creates C code that enables embedded systems to efficiently encode and decode CAN messages according to a CAN database definition. This generated code consists of:

1. A header (.h) file containing definitions and declarations
2. A source (.c) file containing implementations

The generated code provides functions for:
- Message packing (encoding) and unpacking (decoding)
- Signal encoding and decoding with scaling and offset
- Range checking for signals
- Message initialization

```mermaid
graph TD
    CANdb["CAN Database (.dbc, .kcd, etc.)"] --> Generator["cantools generate_c_source"]
    Generator --> HeaderFile[".h Header File"]
    Generator --> SourceFile[".c Source File"]
    Generator -->|Optional| FuzzerFile["_fuzzer.c & Makefile"]
    
    subgraph "Header File"
        H1["Frame IDs, lengths"] 
        H2["Message Structures"]
        H3["Function Declarations"]
    end
    
    subgraph "Source File"
        S1["Helper Functions"]
        S2["Pack/Unpack Functions"]
        S3["Encode/Decode Functions"]
    end
```

Sources: [tests/files/c_source/vehicle.h:1-264](), [tests/files/c_source/vehicle.c:1-149](), [tests/files/c_source/motohawk.h:1-73]()

## Header File Structure

The generated header file contains all necessary definitions to use the CAN messages in C applications.

### Include Guards and Standard Includes

Each header file begins with include guards and includes standard C libraries:

```mermaid
graph LR
    H["Header File"] --> Guards["Include Guards"]
    H --> Includes["Standard Includes"]
    Includes --> stdint["<stdint.h>"]
    Includes --> stdbool["<stdbool.h>"]
    Includes --> stddef["<stddef.h>"]
```

Sources: [tests/files/c_source/vehicle.h:32-45](), [tests/files/c_source/motohawk.h:32-45]()

### Frame Definitions

Frame-related information is defined using macros:

1. **Frame IDs** - unique identifiers for each message
2. **Frame Lengths** - size of each message in bytes  
3. **Extended Frame Flags** - indicates if the frame uses extended (29-bit) or standard (11-bit) identifiers
4. **Signal Choices** - named constants for enumerated signal values

This creates a clean, readable interface for users of the generated code.

```mermaid
graph TD
    Definitions["Frame Definitions"] --> IDs["Frame IDs"]
    Definitions --> Lengths["Frame Lengths"]
    Definitions --> ExtFlags["Extended Frame Flags"]
    Definitions --> Choices["Signal Choices"]
    
    IDs --> ID1["#define DATABASE_MESSAGE_FRAME_ID (0x123u)"]
    Lengths --> Length1["#define DATABASE_MESSAGE_LENGTH (8u)"]
    ExtFlags --> Flag1["#define DATABASE_MESSAGE_IS_EXTENDED (0)"]
    Choices --> Choice1["#define DATABASE_MESSAGE_SIGNAL_VALUE_CHOICE (1u)"]
```

Sources: [tests/files/c_source/vehicle.h:47-702](), [tests/files/c_source/motohawk.h:48-68]()

### Message Structures

For each message, a C structure is defined to hold signal values. Each structure contains:

1. Signal fields with appropriate types (uint8_t, int16_t, etc.)
2. Detailed documentation comments for each signal including range, scale, and offset

```mermaid
graph TD
    MessageStruct["Message Structure"] --> Fields["Signal Fields"]
    MessageStruct --> Comments["Documentation Comments"]
    
    Fields --> Field1["uint8_t signal1"]
    Fields --> Field2["int16_t signal2"]
    Fields --> Field3["float signal3"]
    
    Comments --> Range["Range information"]
    Comments --> Scale["Scale factor"]
    Comments --> Offset["Offset value"]
```

Sources: [tests/files/c_source/motohawk.h:78-99](), [tests/files/c_source/floating_point.h:79-107]()

### Function Declarations

For each message, the following functions are declared:

1. **Pack function** - Converts a message structure to a CAN frame byte array
2. **Unpack function** - Converts a CAN frame byte array to a message structure
3. **Init function** - Initializes a message structure with default values
4. **Signal encode functions** - Converts physical values to raw signal values
5. **Signal decode functions** - Converts raw signal values to physical values
6. **Signal range check functions** - Verifies if a signal value is within its valid range

```mermaid
graph TB
    Functions["Function Declarations"] --> Pack["Pack Function"]
    Functions --> Unpack["Unpack Function"]
    Functions --> Init["Init Function"]
    Functions --> Signal["Signal Functions"]
    
    Signal --> Encode["Encode Functions"]
    Signal --> Decode["Decode Functions"]
    Signal --> Range["Range Check Functions"]
    
    Pack --> PackSig["int database_message_pack(...)"]
    Unpack --> UnpackSig["int database_message_unpack(...)"]
    Init --> InitSig["int database_message_init(...)"]
    Encode --> EncodeSig["signal_type database_message_signal_encode(...)"]
    Decode --> DecodeSig["double database_message_signal_decode(...)"]
    Range --> RangeSig["bool database_message_signal_is_in_range(...)"]
```

Sources: [tests/files/c_source/vehicle.h:110-154](), [tests/files/c_source/motohawk.h:102-217]()

## Source File Structure

The generated source file implements all functions declared in the header file.

### Helper Functions

The source file begins with static helper functions for bit manipulation, which are used by the pack and unpack functions:

```mermaid
graph TD
    Helpers["Helper Functions"] --> Pack["Bit Packing Helpers"]
    Helpers --> Unpack["Bit Unpacking Helpers"]
    
    Pack --> LeftShiftPack["pack_left_shift_*"]
    Pack --> RightShiftPack["pack_right_shift_*"]
    
    Unpack --> LeftShiftUnpack["unpack_left_shift_*"]
    Unpack --> RightShiftUnpack["unpack_right_shift_*"]
    
    LeftShiftPack --> U8Pack["pack_left_shift_u8"]
    LeftShiftPack --> U16Pack["pack_left_shift_u16"]
    LeftShiftPack --> U32Pack["pack_left_shift_u32"]
    LeftShiftPack --> U64Pack["pack_left_shift_u64"]
```

Sources: [tests/files/c_source/vehicle.c:36-146](), [tests/files/c_source/motohawk.c:36-82]()

### Message Functions

The source file implements three core functions for each message:

1. **Pack function** - Converts signal values from a message structure to a byte array
2. **Unpack function** - Converts a byte array to signal values in a message structure
3. **Init function** - Initializes a message structure with default values

```mermaid
graph TD
    MessageFuncs["Message Functions"] --> PackFunc["pack()"]
    MessageFuncs --> UnpackFunc["unpack()"]
    MessageFuncs --> InitFunc["init()"]
    
    PackFunc --> ValidateSize["Validate buffer size"]
    PackFunc --> ClearBuffer["Initialize buffer"]
    PackFunc --> PackSignals["Pack each signal"]
    
    UnpackFunc --> ValidateSize2["Validate buffer size"]
    UnpackFunc --> UnpackSignals["Unpack each signal"]
    
    InitFunc --> ValidatePtr["Validate pointer"]
    InitFunc --> ClearStruct["Initialize structure"]
```

Sources: [tests/files/c_source/vehicle.c:148-221](), [tests/files/c_source/motohawk.c:84-140]()

### Signal Functions

For each signal in each message, the source file implements:

1. **Encode function** - Applies scaling and offset to convert physical values to raw values
2. **Decode function** - Applies inverse scaling and offset to convert raw values to physical values
3. **Range check function** - Verifies if a signal value is within its valid range

```mermaid
graph TD
    SignalFuncs["Signal Functions"] --> EncodeFunc["encode()"]
    SignalFuncs --> DecodeFunc["decode()"]
    SignalFuncs --> RangeFunc["is_in_range()"]
    
    EncodeFunc --> ApplyScale["Apply scale factor"]
    EncodeFunc --> ApplyOffset["Apply offset"]
    
    DecodeFunc --> ApplyInvScale["Apply inverse scale"]
    DecodeFunc --> ApplyInvOffset["Apply inverse offset"]
    
    RangeFunc --> CheckMin["Check minimum value"]
    RangeFunc --> CheckMax["Check maximum value"]
```

Sources: [tests/files/c_source/vehicle.c:223-298](), [tests/files/c_source/motohawk.c:142-185]()

## Bit-Level Operations

CAN signals are often packed efficiently at the bit level. The generated code handles bit-level operations for various data types.

### Bit Packing Flow

The packing process involves several steps to encode signals into a byte array:

```mermaid
graph TD
    Input["Message Structure"] --> PreProcess["Preprocess signal values"]
    PreProcess --> PackBits["Pack bits into bytes"]
    PackBits --> Output["CAN Frame Byte Array"]
    
    PreProcess --> Validation["Apply validations"]
    PreProcess --> Scaling["Apply scaling"]
    PreProcess --> TypeConversion["Type conversion"]
    
    PackBits --> LeftShift["Left shift operations"]
    PackBits --> RightShift["Right shift operations"]
    PackBits --> Masking["Apply bit masks"]
```

Sources: [tests/files/c_source/vehicle.c:148-175](), [tests/files/c_source/motohawk.c:84-104]()

### Bit Unpacking Flow

The unpacking process reverses the packing operations to convert a byte array into signal values:

```mermaid
graph TD
    Input["CAN Frame Byte Array"] --> ExtractBits["Extract bits from bytes"]
    ExtractBits --> PostProcess["Postprocess raw values"]
    PostProcess --> Output["Message Structure"]
    
    ExtractBits --> Masking["Apply bit masks"]
    ExtractBits --> LeftShift["Left shift operations"]
    ExtractBits --> RightShift["Right shift operations"]
    
    PostProcess --> SignExtension["Sign extension (if needed)"]
    PostProcess --> Scaling["Apply inverse scaling"]
    PostProcess --> TypeConversion["Type conversion"]
```

Sources: [tests/files/c_source/vehicle.c:177-212](), [tests/files/c_source/motohawk.c:107-131]()

## Handling Different Data Types

The generated code handles various signal data types, including:

1. **Integer types** (uint8_t, int16_t, etc.)
2. **Floating-point types** (float, double)
3. **Bit fields** (when using the --bit-fields option)

For floating-point signals, special handling is implemented:

```mermaid
graph TD
    FloatPoint["Floating-Point Handling"] --> Encoding["Encoding"]
    FloatPoint --> Decoding["Decoding"]
    
    Encoding --> MemoryCopy1["Copy to integer with memcpy()"]
    Encoding --> BitPacking["Pack bits as with integers"]
    
    Decoding --> BitUnpacking["Unpack bits as with integers"]
    Decoding --> MemoryCopy2["Copy to float with memcpy()"]
```

Sources: [tests/files/c_source/floating_point.c:100-146](), [tests/files/c_source/floating_point.c:176-226]()

## Usage Examples

### Encoding a CAN Message

To encode a CAN message:

1. Create a message structure
2. Set signal values
3. Call the pack function to convert to a byte array
4. Send the byte array on the CAN bus

### Decoding a CAN Message

To decode a CAN message:

1. Receive a CAN frame byte array
2. Create a message structure
3. Call the unpack function to extract signal values
4. Use the decoded signal values

## Customization Options

The code generator supports several customization options that affect the structure of the generated code:

| Option | Description | Effect on Generated Code |
|--------|-------------|--------------------------|
| --bit-fields | Use bit fields in structs | Changes signal representation in structs |
| --node | Generate code for specific node | Filters messages by receiving node |
| --database-name | Custom prefix for database | Changes prefix for all functions and defines |
| --generate-fuzzer | Generate fuzzer | Creates additional fuzzer files |
| --use-float | Use float instead of double | Changes physical value representation |
| --no-floating-point-numbers | Don't use floating point | Uses integer approximations |

Sources: [tests/files/c_source/floating_point.h:79-107](), [tests/files/c_source/motohawk.h:78-99]()

## Common Patterns

The following patterns are consistently used throughout the generated code:

1. **Naming convention**: `{database}_{message}_{signal}_{function}`
2. **Error handling**: Functions return 0 for success, negative values for errors
3. **Memory safety**: Buffer size validation in pack/unpack functions
4. **Documentation**: Comments describing signal ranges, scales, and offsets

---

# Page: Using Generated C Code

# Using Generated C Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/c_source/floating_point.c](tests/files/c_source/floating_point.c)
- [tests/files/c_source/motohawk.c](tests/files/c_source/motohawk.c)
- [tests/files/c_source/no_signals.c](tests/files/c_source/no_signals.c)
- [tests/files/c_source/padding_bit_order.c](tests/files/c_source/padding_bit_order.c)
- [tests/files/c_source/vehicle.c](tests/files/c_source/vehicle.c)
- [tests/test_c_code/CMakeLists.txt](tests/test_c_code/CMakeLists.txt)
- [tests/test_c_code/test_basic.c](tests/test_c_code/test_basic.c)
- [tests/test_c_code/test_bit_fields.c](tests/test_c_code/test_bit_fields.c)
- [tests/test_c_code/test_framework/CMakeLists.txt](tests/test_c_code/test_framework/CMakeLists.txt)
- [tests/test_c_code/test_framework/LICENSE.txt](tests/test_c_code/test_framework/LICENSE.txt)
- [tests/test_c_code/test_framework/unity.c](tests/test_c_code/test_framework/unity.c)
- [tests/test_c_code/test_framework/unity.h](tests/test_c_code/test_framework/unity.h)
- [tests/test_c_code/test_framework/unity_internals.h](tests/test_c_code/test_framework/unity_internals.h)
- [tests/test_c_code/test_initial_values.c](tests/test_c_code/test_initial_values.c)

</details>



This page explains how to effectively utilize the C code generated by CANtools in your embedded applications. For information about the structure of the generated code, see [Generated Code Structure](#5.1), and for customization options, see [Customization Options](#5.4).

## Overview

CANtools can generate C code from CAN database files, producing efficient, platform-independent code that can be integrated into embedded systems. The generated code provides an API for:

- Initializing message structures
- Encoding CAN signals into message frames
- Decoding message frames into signal values
- Converting between raw binary values and physical units
- Validating that signal values are within allowed ranges

```mermaid
graph LR
    subgraph "CANtools Code Generation"
        DB["CAN Database File"]
        GEN["cantools generate_c_source"]
        H[".h Header File"]
        C[".c Source File"]
        
        DB -->|Input| GEN
        GEN -->|Output| H
        GEN -->|Output| C
    end
    
    subgraph "Application Integration"
        APP["User Application"]
        CAN["CAN Driver"]
        
        APP -->|Includes| H
        APP -->|Uses| C
        APP <-->|Send/Receive Messages| CAN
    end
```

Sources: [tests/test_c_code/CMakeLists.txt:6-37]()

## Generated Files and Functions

The generated C code consists of two files:

- A header file (`.h`) containing structure declarations and function prototypes
- A source file (`.c`) containing the implementation of the functions

For each message defined in the CAN database, the following elements are generated:

| Element | Description |
|---------|-------------|
| Message struct | C structure containing all signals for the message |
| Pack function | Converts a message struct to a byte array for CAN transmission |
| Unpack function | Converts a received CAN byte array into a message struct |
| Init function | Initializes a message struct with default values |
| Signal encode functions | Convert signal physical values to raw binary values |
| Signal decode functions | Convert raw binary values to physical values |
| Signal range-check functions | Verify that signal values are within specified limits |

Sources: [tests/files/c_source/vehicle.c:148-174](), [tests/files/c_source/vehicle.c:177-212]()

## Integrating the Generated Code

To use the generated code in your application:

1. Include the generated header file in your source code
2. Compile and link the generated source file with your application

Example (using CMake):

```mermaid
graph LR
    subgraph "Build System Setup"
        GEN["Generated .c Files"]
        APP["Application Code"]
        BUILD["Build System"]
        EXE["Executable"]
        
        GEN -->|Link| BUILD
        APP -->|Compile| BUILD
        BUILD -->|Create| EXE
    end
```

Sources: [tests/test_c_code/CMakeLists.txt:44-59](), [tests/test_c_code/CMakeLists.txt:60-67]()

## Initializing Message Structures

Before packing a message, you need to create and initialize a message structure:

```mermaid
graph TD
    subgraph "Message Initialization"
        DECL["Declare message struct"]
        INIT["Call init function"]
        SET["Set signal values"]
        PACK["Pack into CAN frame"]
        
        DECL --> INIT
        INIT --> SET
        SET --> PACK
    end
```

Example usage:

1. Declare a structure for your message
2. Initialize it with the init function
3. Set the values for each signal

The init function will:
- Set all fields to zero by default
- Set any initial values defined in the database
- Return 0 on success, -1 on failure (if the pointer is NULL)

Sources: [tests/files/c_source/vehicle.c:214-221](), [tests/test_c_code/test_initial_values.c:11-23]()

## Encoding Messages

To encode a message:

1. Set the appropriate signal values in the message structure
2. Call the pack function to convert the structure to a CAN frame
3. Send the resulting byte array via your CAN driver

```mermaid
flowchart TD
    subgraph "Message Encoding Process"
        A["Create & initialize message struct"]
        B["Set signal values"]
        C["Call pack function"]
        D["Transmit byte array via CAN driver"]
        
        A --> B
        B --> C
        C -->|"Returns byte count or error"| D
    end
```

Example code flow:

1. Set signal values directly in the struct
2. Alternatively, use the encode functions for conversion from physical units
3. Call the pack function with a destination buffer, the message struct, and the buffer size
4. The pack function returns the number of bytes written or a negative error code

Sources: [tests/files/c_source/motohawk.c:84-105](), [tests/test_c_code/test_basic.c:59-63]()

## Decoding Messages

To decode a received CAN message:

1. Initialize a message structure
2. Call the unpack function with the received bytes
3. Access the decoded signals from the structure

```mermaid
flowchart TD
    subgraph "Message Decoding Process"
        A["Receive byte array from CAN driver"]
        B["Initialize message struct"]
        C["Call unpack function"]
        D["Access decoded signal values"]
        E["Optionally use decode functions for physical values"]
        
        A --> B
        B --> C
        C -->|"Returns 0 on success or error code"| D
        D --> E
    end
```

Sources: [tests/files/c_source/motohawk.c:107-131](), [tests/test_c_code/test_basic.c:64-70]()

## Working with Signal Values

The generated code provides functions to convert between raw and physical values for each signal:

### Encoding and Decoding Functions

For each signal, the following functions are generated:

- `*_encode`: Converts from physical value (double) to raw value (integer)
- `*_decode`: Converts from raw value (integer) to physical value (double)
- `*_is_in_range`: Checks if a raw value is within the allowed range

```mermaid
graph LR
    subgraph "Signal Value Processing"
        A["Physical Value (e.g., 25.5°C)"]
        B["Raw Value (e.g., 255)"]
        
        A -->|"encode function"| B
        B -->|"decode function"| A
        B -->|"is_in_range function"| C["Boolean (valid/invalid)"]
    end
```

Sources: [tests/files/c_source/motohawk.c:142-185](), [tests/test_c_code/test_basic.c:561-573]()

### Range Checking

Use the `*_is_in_range` functions to verify that a signal value is valid:

- For signals with specified minimum/maximum limits in the database
- For signals with inherent limits due to their bit size
- Before setting values to avoid invalid data

Sources: [tests/files/c_source/motohawk.c:152-155](), [tests/test_c_code/test_basic.c:543-559]()

## Special Data Types

### Floating Point Values

CANtools supports generating code for floating-point values:

- Single precision (float) and double precision (double) are supported
- Memory copying is used for binary-exact preservation
- IEEE 754 representation is used

```mermaid
graph TD
    subgraph "Floating Point Handling"
        A["Physical Value (double)"]
        B["Float/Double Signal in Struct"]
        C["Packed Bytes in CAN Frame"]
        
        A -->|"Set value"| B
        B -->|"memcpy in pack function"| C
        C -->|"memcpy in unpack function"| B
        B -->|"Get value"| A
    end
```

Sources: [tests/files/c_source/floating_point.c:100-146](), [tests/test_c_code/test_basic.c:343-362]()

### Signed Values

Signed values are handled correctly with proper sign extension:

- Negative values are properly encoded and decoded
- Sign extension is performed for values that don't use the full byte width
- Big and little endian formats are supported

Sources: [tests/files/c_source/vehicle.c:195-198](), [tests/test_c_code/test_basic.c:389-541]()

## Error Handling

The generated functions use consistent error handling:

- Pack functions return the number of bytes written on success, or a negative error code (e.g., -EINVAL)
- Unpack functions return 0 on success, or a negative error code
- Init functions return 0 on success, or -1 if the input pointer is NULL

Always check return values from the functions to ensure proper operation.

Sources: [tests/files/c_source/motohawk.c:91-93](), [tests/files/c_source/motohawk.c:114-116](), [tests/files/c_source/motohawk.c:135-137]()

## Complete Usage Example

Here's a complete example workflow for using the generated code:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Gen as "Generated Code"
    participant CAN as "CAN Driver"
    
    Note over App,Gen: Sending a message
    App->>App: Create message struct
    App->>Gen: Call init function
    App->>App: Set signal values
    App->>Gen: Call pack function
    App->>CAN: Send CAN frame
    
    Note over App,Gen: Receiving a message
    CAN->>App: Receive CAN frame
    App->>App: Create message struct
    App->>Gen: Call unpack function
    App->>App: Process decoded signals
```

Sources: [tests/test_c_code/test_basic.c:24-78]()

## Best Practices

1. **Always initialize structures** before using them
2. **Check return values** from pack/unpack functions for errors
3. **Use range checking** functions to validate signal values
4. **Use encode/decode functions** when converting between physical and raw values
5. **Zero the destination buffer** before packing (though the pack function does this)
6. **Ensure buffer size** is sufficient when calling pack functions

Sources: [tests/test_c_code/test_basic.c:59-70](), [tests/test_c_code/test_initial_values.c:11-40]()

## Memory Considerations

- Message structures contain all signals defined for the message
- Memory usage is determined by the signal types and counts
- For embedded systems with limited RAM, consider:
  - Using bit-fields option to reduce structure size (see [Bit Fields Support](#5.3))
  - Only including needed signals or messages with the node filter option

Sources: [tests/test_c_code/CMakeLists.txt:32-37]()

---

# Page: Bit Fields Support

# Bit Fields Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/files/c_source/floating_point_bit_fields.h](tests/files/c_source/floating_point_bit_fields.h)
- [tests/files/c_source/motohawk_bit_fields.h](tests/files/c_source/motohawk_bit_fields.h)
- [tests/files/c_source/motohawk_no_floating_point_numbers.h](tests/files/c_source/motohawk_no_floating_point_numbers.h)
- [tests/files/c_source/my_database_name.h](tests/files/c_source/my_database_name.h)
- [tests/files/c_source/signed_bit_fields.h](tests/files/c_source/signed_bit_fields.h)
- [tests/test_c_code/CMakeLists.txt](tests/test_c_code/CMakeLists.txt)
- [tests/test_c_code/test_basic.c](tests/test_c_code/test_basic.c)
- [tests/test_c_code/test_bit_fields.c](tests/test_c_code/test_bit_fields.c)
- [tests/test_c_code/test_framework/CMakeLists.txt](tests/test_c_code/test_framework/CMakeLists.txt)
- [tests/test_c_code/test_framework/LICENSE.txt](tests/test_c_code/test_framework/LICENSE.txt)
- [tests/test_c_code/test_framework/unity.c](tests/test_c_code/test_framework/unity.c)
- [tests/test_c_code/test_framework/unity.h](tests/test_c_code/test_framework/unity.h)
- [tests/test_c_code/test_framework/unity_internals.h](tests/test_c_code/test_framework/unity_internals.h)
- [tests/test_c_code/test_initial_values.c](tests/test_c_code/test_initial_values.c)

</details>



This page documents how the cantools C code generator supports C bit fields in the generated structures for CAN messages and signals. For information about general C code generation, see [Generated Code Structure](#5.1) and [Using Generated C Code](#5.2).

## Overview

Bit fields in C allow structure members to be defined with specific bit widths, making them particularly suitable for CAN signal representation where signals often don't align with byte boundaries and can be as small as a single bit. When enabled, the cantools C code generator produces structures with bit field members that more closely match the original CAN message signal definitions.

Sources: [tests/files/c_source/motohawk_bit_fields.h](78-99), [tests/files/c_source/signed_bit_fields.h](130-186)

## Enabling Bit Fields

To generate C code with bit fields, use the `--bit-fields` command-line option with the `generate_c_source` command:

```bash
cantools generate_c_source --bit-fields your_database.dbc
```

This option can be combined with other code generation options like `--database-name`.

Sources: [tests/test_c_code/CMakeLists.txt](32-37)

## Standard vs. Bit Fields Comparison

### Structure Definitions

The following diagram shows how the same message is represented with and without bit fields:

```mermaid
classDiagram
    class "Without Bit Fields" {
        uint8_t enable
        uint8_t average_radius
        int16_t temperature
    }
    
    class "With Bit Fields" {
        uint8_t enable : 1
        uint8_t average_radius : 6
        int16_t temperature : 12
    }
```

Without bit fields, signals are represented as whole-byte types (uint8_t, uint16_t, etc.), regardless of their actual bit width. With bit fields, the signal size in bits is explicitly specified in the type declaration.

Sources: [tests/files/c_source/my_database_name.h](78-99), [tests/files/c_source/motohawk_bit_fields.h](78-99)

### Code Example Comparison

Standard approach (without bit fields):

```c
struct my_database_name_example_message_t {
    uint8_t enable;          // 1-bit signal uses full byte
    uint8_t average_radius;  // 6-bit signal uses full byte
    int16_t temperature;     // 12-bit signal uses two bytes
};
```

With bit fields:

```c
struct motohawk_bit_fields_example_message_t {
    uint8_t enable : 1;         // Only uses 1 bit
    uint8_t average_radius : 6; // Only uses 6 bits
    int16_t temperature : 12;   // Only uses 12 bits
};
```

Sources: [tests/files/c_source/my_database_name.h](78-99), [tests/files/c_source/motohawk_bit_fields.h](78-99)

## Memory Layout and Code Generation

```mermaid
flowchart TD
    subgraph "CAN Database Format"
        A["Signal definitions with bit sizes"]
    end
    
    subgraph "Code Generator"
        B["cantools generate_c_source"]
        C["--bit-fields option"]
    end
    
    subgraph "Generated C Code"
        D["Standard structs (without bit fields)"]
        E["Bit field structs"]
        F["Pack/Unpack functions"]
    end
    
    A --> B
    B --> D
    B --> C
    C --> E
    D --> F
    E --> F
```

The pack and unpack functions handle the bit manipulation regardless of whether bit fields are used. These functions ensure the correct placement of signals in the CAN message bytes.

Sources: [tests/test_c_code/CMakeLists.txt](32-37), [tests/test_c_code/test_bit_fields.c](17-72)

## Supported Types

Cantools supports bit fields for various integer types:

| Type Category | Supported Types | Example in Code |
|---------------|-----------------|-----------------|
| Unsigned | uint8_t, uint16_t, uint32_t, uint64_t | `uint8_t enable : 1;` |
| Signed | int8_t, int16_t, int32_t, int64_t | `int16_t temperature : 12;` |
| Non-standard sizes | Sizes that cross type boundaries | `int64_t s33 : 33;` |

Floating point types (float, double) don't use bit fields since they can't be partially stored.

Sources: [tests/files/c_source/signed_bit_fields.h](130-186), [tests/files/c_source/floating_point_bit_fields.h](93-107)

### Signed Bit Fields Example

```c
struct signed_bit_fields_message32_t {
    int32_t s32 : 32;  // 32-bit signed bit field
};

struct signed_bit_fields_message33_t {
    int64_t s33 : 33;  // 33-bit signed bit field (requires 64-bit base type)
};
```

Sources: [tests/files/c_source/signed_bit_fields.h](318-326), [tests/files/c_source/signed_bit_fields.h](305-312)

## Encoding and Decoding with Bit Fields

The encoding and decoding process works identically whether bit fields are used or not. The same pack/unpack functions handle the conversion between signal values and CAN message bytes.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Struct as "Message Structure"
    participant Pack as "Pack Function"
    participant CAN as "CAN Bus"
    
    App->>Struct: Set signal values
    Struct->>Pack: Pass structure
    Pack->>CAN: Pack bit fields into CAN message bytes
    
    CAN->>Pack: Receive CAN message bytes
    Pack->>Struct: Unpack into bit fields
    Struct->>App: Access signal values
```

Sources: [tests/test_c_code/test_bit_fields.c](17-72), [tests/test_c_code/test_bit_fields.c](120-178)

## Testing and Validation

The cantools testing framework includes comprehensive tests for bit fields functionality, verifying:

1. Proper encoding and decoding of messages with bit fields
2. Correct handling of signed bit fields of various sizes
3. Bit fields that span uncommon sizes (e.g., 33, 63, 64 bits)
4. Range checking for bit field values

Sources: [tests/test_c_code/test_bit_fields.c](17-272), [tests/test_c_code/CMakeLists.txt](56-59)

## Advantages and Considerations

### Advantages

1. More accurate representation of the signal bit width as defined in the CAN database
2. Self-documenting code that makes signal bit widths explicit
3. Automatic range checking for signals (e.g., a 3-bit field can only hold values 0-7)
4. More compact memory representation in some cases

### Considerations

1. Compiler-specific memory layout can vary for bit fields
2. The C standard doesn't fully specify bit field behavior across byte boundaries
3. Debugging bit fields can be more complex
4. Memory alignment and padding rules may differ between compilers

## Recommended Usage

Use bit fields when:
- You want the code to precisely match the signal definitions from the CAN database
- Memory efficiency is important
- You're targeting a specific platform with known bit field behavior

Consider standard mode when:
- Maximum portability across diverse compilers is required
- Debugging memory layout issues is a priority
- You're working with custom packing/unpacking logic

Sources: [tests/test_c_code/test_bit_fields.c](17-272), [tests/test_c_code/test_basic.c](24-78)

---

# Page: Customization Options

# Customization Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_c_code/CMakeLists.txt](tests/test_c_code/CMakeLists.txt)
- [tests/test_c_code/test_basic.c](tests/test_c_code/test_basic.c)
- [tests/test_c_code/test_bit_fields.c](tests/test_c_code/test_bit_fields.c)
- [tests/test_c_code/test_framework/CMakeLists.txt](tests/test_c_code/test_framework/CMakeLists.txt)
- [tests/test_c_code/test_framework/LICENSE.txt](tests/test_c_code/test_framework/LICENSE.txt)
- [tests/test_c_code/test_framework/unity.c](tests/test_c_code/test_framework/unity.c)
- [tests/test_c_code/test_framework/unity.h](tests/test_c_code/test_framework/unity.h)
- [tests/test_c_code/test_framework/unity_internals.h](tests/test_c_code/test_framework/unity_internals.h)
- [tests/test_c_code/test_initial_values.c](tests/test_c_code/test_initial_values.c)
- [tests/test_command_line.py](tests/test_command_line.py)

</details>



This page documents the available options for customizing the C code generated by CANtools. The C code generator (`generate_c_source`) allows you to tailor the output to meet specific requirements for embedded systems, architecture constraints, or compatibility needs. For information about the generated code structure, see [Generated Code Structure](#5.1).

## Overview of Customization Options

The C code generator in CANtools supports several command-line options that modify how the code is generated. These options affect various aspects including naming conventions, memory usage optimization, node filtering, and floating-point number handling.

```mermaid
graph TD
    subgraph "C Code Generation Customization Flow"
        DB["Database Object"] --> CodeGen["generate_c_source"]
        Options --> CodeGen
        CodeGen --> HFile[".h Header File"]
        CodeGen --> CFile[".c Source File"]
        CodeGen -->|"Optional"| Fuzzer["_fuzzer.c & Makefile"]
    end
    
    subgraph "Available Options"
        Options["Command-Line Options"] --> DBName["--database-name"]
        Options --> BitFields["--bit-fields"]
        Options --> Node["--node"]
        Options --> GenFuzz["--generate-fuzzer"]
        Options --> UseFloat["--use-float"]
        Options --> NoFloat["--no-floating-point-numbers"]
    end
```

Sources: [tests/test_c_code/CMakeLists.txt:30-37]()

## Command-Line Options

### Database Name (`--database-name`)

By default, the C code generator uses the filename (without extension) of the input database file as the prefix for all generated functions and types. The `--database-name` option allows you to specify a custom prefix.

#### Syntax
```
cantools generate_c_source --database-name <name> <input-file>
```

#### Example
```
cantools generate_c_source --database-name my_custom_name motohawk.dbc
```

This will generate files named `my_custom_name.h` and `my_custom_name.c` where all functions and types will be prefixed with `my_custom_name_` instead of `motohawk_`.

Sources: [tests/test_c_code/CMakeLists.txt:30-31]()

### Bit Fields (`--bit-fields`)

The `--bit-fields` option generates C structures using bit fields for signal storage, which can result in more compact memory representation but may impact performance on some architectures.

#### Syntax
```
cantools generate_c_source --bit-fields <input-file>
```

#### Example
```
cantools generate_c_source --bit-fields motohawk.dbc
```

#### Without Bit Fields (Default)
Without this option, signals are stored in their native types (uint8_t, uint16_t, etc.) and are packed/unpacked by bit manipulation operations.

#### With Bit Fields
With this option, signals are stored in C bit fields, allowing the compiler to handle the bit packing/unpacking.

```mermaid
graph LR
    subgraph "Signal Representation Comparison"
        subgraph "Without Bit Fields"
            A1["struct message_t {<br>  uint16_t signal1;<br>  uint8_t signal2;<br>}"]
        end
        
        subgraph "With Bit Fields"
            B1["struct message_t {<br>  uint16_t signal1 : 12;<br>  uint16_t signal2 : 4;<br>}"]
        end
    end
```

The bit fields option offers more compact code but may be less portable across different compilers and architectures.

Sources: [tests/test_c_code/CMakeLists.txt:32-37](), [tests/test_c_code/test_bit_fields.c:17-72]()

### Node Filtering (`--node`)

The `--node` option allows you to generate code only for messages that are received by a specific node, reducing code size by excluding irrelevant messages.

#### Syntax
```
cantools generate_c_source --node <node-name> <input-file>
```

#### Example
```
cantools generate_c_source --node ECU1 vehicle.dbc
```

This will only generate pack/unpack code for messages that node "ECU1" receives according to the CAN database.

Sources: [tests/test_command_line.py:18-19]()

### Fuzzer Generation (`--generate-fuzzer`)

The `--generate-fuzzer` option generates additional files to assist with fuzz testing of the generated code.

#### Syntax
```
cantools generate_c_source --generate-fuzzer <input-file>
```

#### Generated Files
- `<database-name>_fuzzer.c`: Contains a fuzzing harness
- `Makefile`: For building the fuzzer

This option is particularly useful for testing the robustness of applications using the generated code.

### Floating-Point Number Options

CANtools provides two options for handling floating-point numbers:

#### `--use-float`
Uses `float` instead of `double` for floating-point values, which can reduce memory usage on embedded systems with limited resources.

#### Syntax
```
cantools generate_c_source --use-float <input-file>
```

#### `--no-floating-point-numbers`
Disables the use of floating-point numbers completely, converting all floating-point operations to integer operations. This is useful for systems without floating-point hardware.

#### Syntax
```
cantools generate_c_source --no-floating-point-numbers <input-file>
```

Sources: [tests/test_c_code/test_basic.c:343-386]()

## Combining Options

Multiple customization options can be combined to tailor the generated code to specific requirements.

### Example with Multiple Options
```
cantools generate_c_source --database-name vehicle_can --bit-fields --node ECU1 vehicle.dbc
```

This command will:
1. Name all generated files, functions, and types with the prefix `vehicle_can_`
2. Use bit fields for signal storage
3. Only generate code for messages received by the "ECU1" node

## Effect on Generated Code

The following table summarizes how different options affect the generated code:

| Option | Effect on Generated Code |
|--------|--------------------------|
| `--database-name` | Changes the prefix for all generated functions, types, and filenames |
| `--bit-fields` | Uses C bit fields in structure definitions for more compact memory representation |
| `--node` | Filters messages to include only those relevant to the specified node |
| `--generate-fuzzer` | Generates additional files for fuzz testing |
| `--use-float` | Uses `float` instead of `double` for floating-point values |
| `--no-floating-point-numbers` | Eliminates floating-point operations, using integer arithmetic instead |

```mermaid
graph TD
    subgraph "Generated Code Structure"
        Header["Header File (.h)"] --> Defines["Frame IDs & Constants"]
        Header --> Structs["Message Structures"]
        Header --> FnDecl["Function Declarations"]
        
        Source["Source File (.c)"] --> Pack["Pack Functions"]
        Source --> Unpack["Unpack Functions"]
        Source --> Init["Init Functions"]
        Source --> EncDec["Encode/Decode Functions"]
        Source --> RangeCheck["Range Checking Functions"]
    end
    
    subgraph "Option Effects"
        BitFields["--bit-fields"] -.-> |"Modifies"| Structs
        DBName["--database-name"] -.-> |"Renames"| Header
        DBName -.-> |"Renames"| Source
        DBName -.-> |"Renames"| FnDecl
        Node["--node"] -.-> |"Filters"| Pack
        Node -.-> |"Filters"| Unpack
        FloatOpt["Floating-Point Options"] -.-> |"Affects"| EncDec
    end
```

Sources: [tests/test_c_code/CMakeLists.txt:44-59](), [tests/test_c_code/test_basic.c:24-79]()

## Testing Generated Code

The CANtools repository includes comprehensive tests for the generated C code, demonstrating the usage of various customization options. These tests provide valuable examples of how the options affect the generated code and how to use the generated functions.

### Example Test for Basic Code
```c
void test_motohawk_example_message(void) {
    struct motohawk_example_message_t unpacked;
    uint8_t buf[8];
    
    unpacked.temperature = 55;
    unpacked.average_radius = 32;
    unpacked.enable = 1;
    
    motohawk_example_message_pack(&buf[0], &unpacked, sizeof(buf));
    // ... test code continues ...
}
```

### Example Test for Bit Fields Code
```c
void test_motohawk_bit_fields_example_message(void) {
    struct motohawk_bit_fields_example_message_t unpacked;
    uint8_t buf[8];
    
    unpacked.temperature = 55;
    unpacked.average_radius = 32;
    unpacked.enable = 1;
    
    motohawk_bit_fields_example_message_pack(&buf[0], &unpacked, sizeof(buf));
    // ... test code continues ...
}
```

Sources: [tests/test_c_code/test_basic.c:24-79](), [tests/test_c_code/test_bit_fields.c:17-72]()

## Best Practices

When customizing the C code generation, consider the following best practices:

1. **Database Naming**: Use `--database-name` to create more meaningful function prefixes that reflect your application's domain
2. **Memory Constraints**: For systems with limited memory, consider using `--bit-fields` to reduce memory usage
3. **Node Filtering**: Use `--node` to reduce code size by including only relevant messages
4. **Floating-Point Handling**: Choose the appropriate floating-point option based on your hardware capabilities:
   - Use `--use-float` for embedded systems with single-precision floating-point support
   - Use `--no-floating-point-numbers` for systems without floating-point hardware
5. **Testing**: Always thoroughly test the generated code, especially when using multiple customization options together

By carefully selecting the appropriate customization options, you can optimize the generated C code for your specific needs while maintaining portability and reliability.

---

# Page: CAN Bus Testing

# CAN Bus Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/motor_tester/system.kcd](examples/motor_tester/system.kcd)
- [tests/test_tester.py](tests/test_tester.py)

</details>



## Purpose and Scope

This document describes how to use cantools for testing Controller Area Network (CAN) bus systems. The testing functionality allows developers to simulate nodes in a CAN network, send and receive messages, and verify expected behavior. This page focuses on the `Tester` class in cantools, which provides a comprehensive API for CAN bus testing.

For related functionality like monitoring CAN bus traffic, see [Monitor Command](#4.2), or for visualizing CAN data, see [Plot Command](#4.3).

## Overview of CAN Bus Testing

The cantools package includes a testing framework that enables automated testing of CAN bus systems. The framework allows you to:

- Simulate a node in a CAN network
- Send predefined or custom CAN messages
- Verify received messages against expected values
- Manage periodic messages
- Process incoming messages with custom callbacks

This functionality is particularly useful for testing ECUs (Electronic Control Units) and other CAN-enabled devices in a controlled environment.

```mermaid
graph TD
    subgraph "Testing Framework"
        T["Tester"]
        DB["Database"]
        CB["CAN Bus Interface"]
    end
    
    subgraph "DUT (Device Under Test)"
        DUT["CAN Node"]
    end
    
    T -->|"1. sends messages"| CB
    CB -->|"2. transmits to"| DUT
    DUT -->|"3. responds with messages"| CB
    CB -->|"4. returns to"| T
    T -->|"5. verifies against"| DB
```

Sources: [tests/test_tester.py:54-61]()

## The Tester Class

The core of CAN bus testing in cantools is the `Tester` class. This class provides methods for interacting with a CAN bus and a device under test (DUT).

```mermaid
classDiagram
    class Tester {
        +__init__(dut_name, database, can_bus, bus_name, on_message, decode_choices, scaling, strict)
        +start()
        +stop()
        +send(message_name, signals)
        +expect(message_name, signals, timeout, discard_other_messages)
        +flush_input()
        +enable(message_name)
        +disable(message_name)
        -messages
    }
    
    Tester --> "1" Database: references
    Tester --> "1" CanBus: communicates through
    Database --> "*" Message: contains
    Message --> "*" Signal: contains
```

Sources: [tests/test_tester.py:55-61](), [tests/test_tester.py:223-243](), [tests/test_tester.py:139-196]()

### Initialization Parameters

When creating a `Tester` instance, you need to provide several parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dut_name` | string | Name of the device under test (must exist in the database) |
| `database` | Database | CAN database containing message and signal definitions |
| `can_bus` | BusABC | CAN bus interface (from python-can) |
| `bus_name` | string | Name of the bus in the database to use |
| `on_message` | function | Optional callback function for received messages |
| `decode_choices` | bool | Whether to decode choices as strings |
| `scaling` | bool | Whether to apply signal scaling |
| `strict` | bool | Whether to enforce strict signal range validation |

Sources: [tests/test_tester.py:49-61](), [tests/test_tester.py:276-346]()

## Setting Up a Tester

To use the `Tester` class, you first need to:

1. Load a CAN database containing message and signal definitions
2. Create a CAN bus interface
3. Initialize the `Tester` with appropriate parameters
4. Start the tester

```python
# Load database
database = cantools.db.load_file('system.kcd')

# Create CAN bus interface
can_bus = can.interface.Bus('vcan0', bustype='socketcan')

# Initialize tester
tester = cantools.tester.Tester('Controller',  # DUT name
                               database,
                               can_bus,
                               'MainBus',      # Bus name
                               on_message=None,
                               decode_choices=False,
                               scaling=False)

# Start the tester
tester.start()
```

Sources: [tests/test_tester.py:49-61](), [tests/test_tester.py:74](), [tests/test_tester.py:223]()

## CAN Testing Workflow

The typical workflow for CAN bus testing involves:

```mermaid
flowchart TD
    A["1. Initialize Tester"] --> B["2. Start Tester"]
    B --> C["3. Configure Messages"]
    C --> D["4. Send Messages"]
    D --> E["5. Expect Responses"]
    E --> F{More Tests?}
    F -->|Yes| D
    F -->|No| G["6. Stop Tester"]
    
    subgraph "Message Handling" 
        D1["send()"] --> D
        E1["expect()"] --> E
        C1["enable()/disable()"] --> C
    end
```

Sources: [tests/test_tester.py:72-91](), [tests/test_tester.py:139-196](), [tests/test_tester.py:217-243]()

## Key Features

### Accessing and Modifying Messages

The `Tester` class provides access to message signals through a dictionary-like interface:

```python
# Get all signals in a message
message_signals = tester.messages['MessageName']

# Get a specific signal value
signal_value = tester.messages['MessageName']['SignalName']

# Set a signal value
tester.messages['MessageName']['SignalName'] = new_value

# Update multiple signals at once
tester.messages['MessageName'].update({'Signal1': value1, 'Signal2': value2})
```

The `messages` attribute contains all messages that the tester can send, with their current signal values.

Sources: [tests/test_tester.py:92-111]()

### Sending Messages

To send a CAN message, use the `send()` method:

```python
# Send a message with current signal values
tester.send('MessageName')

# Send a message with specific signal values
tester.send('MessageName', {'SignalName': value})
```

The `send()` method sends a single message on the CAN bus. If signal values are provided, they are used for the message. Otherwise, the current signal values are used.

Sources: [tests/test_tester.py:217-243]()

### Expecting Messages

To wait for and validate received messages, use the `expect()` method:

```python
# Wait for any instance of a message
message = tester.expect('MessageName')

# Wait for a message with specific signal values
message = tester.expect('MessageName', {'SignalName': expected_value})

# Wait for a message with timeout
message = tester.expect('MessageName', timeout=1.0)

# Wait for a message without discarding other messages
message = tester.expect('MessageName', discard_other_messages=False)
```

The `expect()` method waits for a message on the CAN bus and returns its decoded signals. It can optionally filter for specific signal values and timeout after a specified period.

Sources: [tests/test_tester.py:139-196]()

### Managing Periodic Messages

The `Tester` class can send messages periodically, which is useful for simulating real CAN bus traffic:

```python
# Enable periodic message
tester.enable('PeriodicMessageName')

# Disable periodic message
tester.disable('PeriodicMessageName')
```

Periodic messages are defined in the CAN database with an interval property. They are automatically sent at the specified interval when enabled.

Sources: [tests/test_tester.py:113-138](), [examples/motor_tester/system.kcd:12-26]()

### Processing Received Messages

You can process all received messages using a callback function:

```python
def on_message(decoded_message):
    print(f"Received {decoded_message.name} with signals {decoded_message.signals}")

tester = cantools.tester.Tester('NodeName', database, can_bus, 'BusName', 
                               on_message=on_message)
```

The callback function is called for each received message that belongs to a node other than the DUT.

Sources: [tests/test_tester.py:349-378]()

### Flushing Input

To clear the input queue of any pending messages:

```python
tester.flush_input()
```

This is useful when you want to ensure that you're only processing new messages.

Sources: [tests/test_tester.py:200-215]()

## Example Test Scenario

Here's an example of a complete test scenario for a motor controller:

```python
# Load database
database = cantools.db.load_file('system.kcd')
can_bus = can.interface.Bus('vcan0', bustype='socketcan')

# Initialize tester to simulate the Controller node
tester = cantools.tester.Tester('Controller', database, can_bus, 'MainBus')
tester.start()

# Set motor speed
tester.send('MotorControl', {'Speed': 1500})  # RPM

# Wait for status response
motor_status = tester.expect('MotorStatus', timeout=1.0)
if motor_status:
    print(f"Motor speed: {motor_status['Speed']} RPM")
    print(f"Motor load: {motor_status['Load']}%")

# Clean up
tester.stop()
```

This example shows a basic test case where a controller sends a speed command to a motor and then waits for a status response.

Sources: [examples/motor_tester/system.kcd:7-41]()

## Best Practices

1. **Clean termination**: Always call `stop()` at the end of your tests to properly clean up resources.
2. **Timeout handling**: Use appropriate timeouts with `expect()` to prevent your tests from hanging indefinitely.
3. **Error handling**: Check for `None` return values from `expect()` to detect timeout conditions.
4. **Message filtering**: Use signal filtering with `expect()` to ensure you're receiving the exact message you're looking for.
5. **Bus configuration**: Use a suitable CAN bus interface (like SocketCAN for Linux) that matches your testing environment.

Sources: [tests/test_tester.py:82-90](), [tests/test_tester.py:164-173]()

## Limitations

- The `Tester` class requires that the DUT and bus names exist in the provided database.
- Signal values are checked against their defined ranges when `strict` is set to `True` (default).
- The CAN bus interface must implement the `BusABC` interface from the python-can library.

Sources: [tests/test_tester.py:276-290](), [tests/test_tester.py:318-347]()

---

# Page: Using the Tester

# Using the Tester

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/motor_tester/system.kcd](examples/motor_tester/system.kcd)
- [tests/test_tester.py](tests/test_tester.py)

</details>



The `Tester` class in cantools provides a convenient way to interact with and test CAN bus systems. It allows you to simulate node behavior, send and receive CAN messages, work with periodic messages, and verify expected communications on the bus.

This page explains how to use the `Tester` class for CAN bus testing. For information about message encoding and decoding in general, see [Message Encoding & Decoding](#3).

## Overview of the Tester Class

The `Tester` class enables simulation of CAN network nodes by allowing you to:
- Send and receive CAN messages
- Set up periodic messages
- Verify received messages against expected values
- Dynamically enable/disable periodic messages
- Process incoming CAN frames

```mermaid
graph TD
    subgraph "Tester Components"
        User["User Code"] --> Tester["Tester Class"]
        Tester --> Messages["Message Dictionary"]
        Tester --> CANBus["CAN Bus Interface"]
        
        Messages --> Encoding["Message Encoding"]
        Messages --> EnableDisable["Enable/Disable Control"]
        
        CANBus --> Send["Send Messages"]
        CANBus --> Receive["Receive Messages"]
        CANBus --> Periodic["Periodic Messages"]
    end
    
    subgraph "External Components"
        CANBus <--> RealHardware["Real or Virtual CAN Hardware"]
        Database["CAN Database"] --> Tester
    end
```

Sources: [tests/test_tester.py:49-63]()

## Initializing the Tester

To create a tester instance, you need to specify:
1. The Device Under Test (DUT) name
2. A CAN database (containing messages, signals, and nodes)
3. A CAN bus interface
4. The bus name

### Basic Initialization

```python
tester = cantools.tester.Tester(
    dut_name,          # Name of the node being tested
    database,          # Database object loaded from a CAN database file
    can_bus,           # CAN bus interface (python-can compatible)
    bus_name,          # Name of the bus in the database
    on_message=None,   # Optional callback for received messages
    decode_choices=False,  # Whether to decode choices as strings
    scaling=False      # Whether to apply signal scaling
)
```

### Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dut_name` | Name of the device under test (must exist in database) | Required |
| `database` | CAN database object | Required |
| `can_bus` | CAN bus interface | Required |
| `bus_name` | Name of the bus in the database | Required |
| `on_message` | Callback function for received messages | `None` |
| `decode_choices` | Decode choices as strings | `False` |
| `scaling` | Apply signal scaling | `False` |
| `strict` | Strict signal range checking | `True` |

Sources: [tests/test_tester.py:54-61](), [tests/test_tester.py:325-345]()

## Working with Messages

The tester provides a dictionary-like interface to access and modify signals in messages.

### Accessing and Setting Signals

```python
# Get current values for all signals in a message
signal_values = tester.messages['MessageName']

# Get specific signal value
value = tester.messages['MessageName']['SignalName']

# Set a specific signal value
tester.messages['MessageName']['SignalName'] = new_value

# Update multiple signals at once
tester.messages['MessageName'].update({
    'Signal1': value1,
    'Signal2': value2
})
```

### Sending Messages

The `send()` method sends a message with the current signal values or with provided overrides:

```python
# Send with current signal values
tester.send('MessageName')

# Send with specific signal values (doesn't change stored values)
tester.send('MessageName', {'SignalName': value})
```

Sources: [tests/test_tester.py:92-111](), [tests/test_tester.py:217-243]()

## Message Flow and Bus Interaction

The following diagram illustrates how the Tester interacts with the CAN bus:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Tester as "Tester"
    participant CANBus as "CAN Bus"
    participant DUT as "Device Under Test"
    
    User->>Tester: Create Tester
    User->>Tester: Configure Messages
    User->>Tester: tester.start()
    activate Tester
    
    User->>Tester: tester.send("MessageName")
    Tester->>CANBus: Send CAN frame
    CANBus->>DUT: CAN frame received
    
    DUT->>CANBus: Send response frame
    CANBus->>Tester: CAN frame received
    
    User->>Tester: message = tester.expect("ResponseMessage")
    
    alt Periodic Messages
        Tester->>CANBus: Send periodic frame
        CANBus->>DUT: CAN frame received
    end
    
    User->>Tester: tester.stop()
    deactivate Tester
```

Sources: [tests/test_tester.py:82-90](), [tests/test_tester.py:217-243]()

## Handling Received Messages

### Expecting Messages

The `expect()` method waits for a specific message, optionally filtering by signal values:

```python
# Wait for any Message1
message = tester.expect('Message1')

# Wait for Message1 with Signal1=0
message = tester.expect('Message1', {'Signal1': 0})

# Wait with timeout (returns None if no matching message)
message = tester.expect('Message1', timeout=0.5)

# Set discard behavior for other messages
message = tester.expect('Message1', discard_other_messages=False)
```

### Flushing Input

Clear all pending messages from the input queue:

```python
tester.flush_input()
```

Sources: [tests/test_tester.py:139-196](), [tests/test_tester.py:200-215]()

## Working with Periodic Messages

Periodic messages are automatically sent at regular intervals. The tester allows you to enable, disable, and modify these messages.

### Enabling and Disabling

```python
# Enable a periodic message
tester.enable('PeriodicMessage')

# Disable a periodic message
tester.disable('PeriodicMessage')
```

### Modifying Periodic Messages

You can modify the signals of a periodic message using the standard interface. Changes will be reflected in subsequent transmissions.

```python
# Modify a signal in a periodic message
tester.messages['PeriodicMessage']['Signal1'] = new_value

# Start sending the updated periodic message
tester.start()
```

Sources: [tests/test_tester.py:113-138](), [tests/test_tester.py:68-91]()

## Callback for Message Processing

You can provide a callback function that will be called whenever a message is received:

```python
def on_message(decoded_message):
    # Process the decoded message
    print(f"Received {decoded_message.name} with values {decoded_message.signals}")

tester = cantools.tester.Tester(dut_name, database, can_bus, bus_name, on_message=on_message)
```

The callback receives a decoded message object with:
- `name`: The message name
- `signals`: Dictionary of signal names and values

Sources: [tests/test_tester.py:349-378]()

## Complete Usage Example

Below is a comprehensive example illustrating how to use the Tester class:

```mermaid
graph TD
    subgraph "Tester Workflow"
        Init["1. Initialize Tester"]
        Configure["2. Configure Signals"]
        Start["3. Start Tester"]
        
        SendMsg["4a. Send Messages"]
        ExpectMsg["4b. Expect Messages"]
        PeriodicMsg["4c. Handle Periodic"]
        
        Stop["5. Stop Tester"]
        
        Init --> Configure
        Configure --> Start
        Start --> SendMsg
        Start --> ExpectMsg
        Start --> PeriodicMsg
        SendMsg --> Stop
        ExpectMsg --> Stop
        PeriodicMsg --> Stop
    end
```

### Example Code Structure

```python
# 1. Load database and setup bus
database = cantools.db.load_file('system.kcd')
can_bus = can.interface.Bus('socketcan', channel='vcan0')

# 2. Create tester
tester = cantools.tester.Tester('Controller', database, can_bus, 'MainBus')

# 3. Configure message signals
tester.messages['MotorControl']['Speed'] = 1000

# 4. Start the tester
tester.start()

# 5. Send a message
tester.send('MotorControl')

# 6. Wait for a response
motor_status = tester.expect('MotorStatus')
print(f"Motor speed: {motor_status['Speed']}, load: {motor_status['Load']}")

# 7. Enable/disable periodic messages
tester.enable('MotorControl')
time.sleep(2)  # Let some periodic messages be sent
tester.disable('MotorControl')

# 8. Stop the tester
tester.stop()
```

Sources: [tests/test_tester.py:49-63](), [examples/motor_tester/system.kcd:1-41]()

## Error Handling

The Tester class throws `cantools.tester.Error` exceptions in various error conditions:

| Error Condition | Description |
|-----------------|-------------|
| Invalid message name | When trying to send a message not in the database |
| Invalid DUT name | When the DUT doesn't exist in the database |
| Invalid bus name | When the specified bus doesn't exist in the database |
| Signal range error | When a signal value is outside its valid range |

To disable strict signal range checking, initialize the tester with `strict=False`.

Sources: [tests/test_tester.py:260-347]()

## Best Practices

1. **Always call `start()` and `stop()`**: These methods properly manage resources and periodic messages.
2. **Use `flush_input()` before expecting messages**: This helps avoid processing stale messages.
3. **Set appropriate timeouts**: When expecting messages, set realistic timeouts to avoid hanging indefinitely.
4. **Handle errors gracefully**: Catch `cantools.tester.Error` exceptions to handle error conditions.
5. **Use the callback for monitoring**: For debugging or logging, the `on_message` callback is valuable.

Sources: [tests/test_tester.py:82-90](), [tests/test_tester.py:200-215]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonpackage.yml](.github/workflows/pythonpackage.yml)
- [src/cantools/database/__init__.py](src/cantools/database/__init__.py)
- [tests/test_autosar.py](tests/test_autosar.py)
- [tests/test_logreader.py](tests/test_logreader.py)
- [tox.ini](tox.ini)

</details>



This page documents advanced features in the CANtools library that extend the core functionality for working with CAN databases and messages. The features described here are designed for users who need specialized capabilities beyond basic CAN message encoding and decoding.

For basic database handling, see [Database Handling](#2) and for message encoding and decoding basics, refer to [Message Encoding & Decoding](#3).

## Security Features

CANtools provides support for automotive security mechanisms defined by AUTOSAR standards, including End-to-End (E2E) protection and Secure OnBoard Communication (SecOC).

### End-to-End (E2E) Protection

E2E protection ensures data integrity between sender and receiver applications. CANtools supports two E2E profiles:

- **Profile 2**: A simple protection scheme using a CRC-8 that is suitable for small messages
- **Profile 5**: An enhanced protection scheme using CRC-16 that provides stronger integrity protection

```mermaid
sequenceDiagram
    participant "Sender" as S
    participant "E2E Protection" as E2E
    participant "CAN Bus" as C
    participant "E2E Verification" as E2EV
    participant "Receiver" as R
    
    S->>E2E: "Signal values"
    E2E->>E2E: "compute_profile2_crc()"
    E2E->>E2E: "apply_profile2_crc()"
    E2E->>C: "Protected message"
    C->>E2EV: "Protected message"
    E2EV->>E2EV: "check_profile2_crc()"
    E2EV->>R: "Verified signal values"
```

Example usage for E2E Profile 2:

```python
import cantools.autosar

# Load a database with E2E-protected messages
db = cantools.database.load_file('my_autosar_db.arxml')
message = db.get_message_by_name('ProtectedMessage')

# Check if message uses E2E protection (Profile 2)
if (message.autosar and message.autosar.e2e and 
    message.autosar.e2e.category in ['p2', 'Profile2']):
    
    # Apply protection to message data
    data = b'\x00\x51\x22'
    protected_data = cantools.autosar.apply_profile2_crc(data, message)
    
    # Verify protected message
    is_valid = cantools.autosar.check_profile2_crc(protected_data, message)
```

Similarly, for Profile 5:

```python
# Apply Profile 5 protection
if (message.autosar and message.autosar.e2e and 
    message.autosar.e2e.category == 'Profile5'):
    
    # Apply protection to message data
    data = b'\xff\xee\x22\x33'
    protected_data = cantools.autosar.apply_profile5_crc(data, message)
    
    # Verify protected message
    is_valid = cantools.autosar.check_profile5_crc(protected_data, message)
```

### Secure OnBoard Communication (SecOC)

SecOC is an AUTOSAR standard for secure communication that provides authentication and freshness protection. It adds authentication information to messages to ensure they come from a trusted source and haven't been tampered with.

```mermaid
graph TD
    subgraph "SecOC Structure"
        PDU["PDU (Protocol Data Unit)"]
        PDU --> Payload["Secured Payload"]
        PDU --> FV["Freshness Value<br/>(Truncated)"]
        PDU --> Auth["Authenticator<br/>(Truncated)"]
        
        subgraph "Authentication Process"
            FVGFull["Full Freshness Value"]
            Payload --> MAC["Authentication Algorithm"]
            FVGFull --> MAC
            MAC --> FullAuth["Full Authenticator"]
            FullAuth --> Auth
        end
        
        subgraph "Freshness"
            FVG["Freshness Algorithm"] --> FVGFull
            FVGFull --> FV
        end
    end
```

Example usage for SecOC:

```python
import cantools.autosar
from cantools.autosar.snakeauth import SnakeOilAuthenticator

# Load a database with SecOC-protected messages
db = cantools.database.load_file('my_autosar_db.arxml')
message = db.get_message_by_name('SecuredMessage')

# Check if message uses SecOC
if message.autosar and message.autosar.is_secured:
    # Create an authenticator
    auth = SnakeOilAuthenticator(secret="my_secret_key")
    
    # Get a freshness value (counter, timestamp, etc.)
    freshness_value = 0xCCCC
    
    # Raw message data
    raw_data = bytes([0x00] * message.length)
    
    # Apply authentication
    secured_data = cantools.autosar.apply_authenticator(
        raw_data, message, auth, freshness_value)
    
    # Verify the secured message
    is_authentic = cantools.autosar.verify_authenticator(
        secured_data, message, auth, freshness_value)
```

Sources: [tests/test_autosar.py:10-177]()

## Log Reading

CANtools provides a flexible log parsing system that supports various CAN log formats, enabling the analysis of CAN bus logs from different tools.

### Supported Log Formats

The logreader module can parse the following formats:

1. **candump Format**:
   - Standard candump output
   - Timestamped candump output
   - candump log file format

2. **PCAN Trace Format**:
   - Version 1.0, 1.1, 1.2, 1.3
   - Version 2.0, 2.1

```mermaid
graph TD
    subgraph "CANtools Log Reader"
        Parser["Parser"]
        Parser --> CandumpParser["Candump Format Parser"]
        Parser --> PCANParser["PCAN Format Parser"]
        
        CandumpParser --> Standard["Standard Candump"]
        CandumpParser --> Timestamped["Timestamped Candump"]
        CandumpParser --> LogFile["candump Log File"]
        
        PCANParser --> V10["PCAN Trace V1.0"]
        PCANParser --> V11["PCAN Trace V1.1"]
        PCANParser --> V12["PCAN Trace V1.2"]
        PCANParser --> V13["PCAN Trace V1.3"] 
        PCANParser --> V20["PCAN Trace V2.0"]
        PCANParser --> V21["PCAN Trace V2.1"]
    end
    
    Parser --> |"Returns"| CANFrame["CAN Frame Object"]
    
    CANFrame --> Channel["Channel"]
    CANFrame --> FrameID["Frame ID"]
    CANFrame --> Data["Data Bytes"]
    CANFrame --> Timestamp["Timestamp"]
```

### Timestamp Handling

The logreader supports three timestamp formats:

| Format | Description | Example |
|--------|-------------|---------|
| `MISSING` | No timestamp in the log | `vcan0 0C8 [8] F0 00 00 00 00 00 00 00` |
| `RELATIVE` | Seconds since start | `(012.831664) vcan0 1F4 [4] 01 02 03 04` |
| `ABSOLUTE` | Complete date and time | `(2020-12-19 12:04:45.485261) vcan0 0C8 [8] F0 00 00 00 00 00 00 00` |

### Using the Log Reader

```python
import cantools
import io

# From a file object
with open('can_log.txt', 'r') as logfile:
    parser = cantools.logreader.Parser(logfile)
    for frame in parser:
        print(f"ID: {frame.frame_id:X}, Data: {frame.data.hex()}")

# From a string
log_line = "(000.000000) vcan0 0C8 [8] F0 00 00 00 00 00 00 00"
parser = cantools.logreader.Parser()
frame = parser.parse(log_line)
if frame:
    print(f"Channel: {frame.channel}")
    print(f"Frame ID: 0x{frame.frame_id:X}")
    print(f"Data: {frame.data.hex()}")
    if frame.timestamp:
        print(f"Timestamp: {frame.timestamp}")
```

### Integration with Database Decoding

You can combine log reading with database decoding to interpret the CAN messages:

```python
import cantools

# Load the database
db = cantools.database.load_file('my_can_db.dbc')

# Parse a log file
with open('can_log.txt', 'r') as logfile:
    parser = cantools.logreader.Parser(logfile)
    
    for frame in parser:
        try:
            # Try to decode the message
            message = db.get_message_by_frame_id(frame.frame_id)
            decoded = message.decode(frame.data)
            print(f"Message: {message.name}, Data: {decoded}")
        except KeyError:
            # Unknown message ID
            print(f"Unknown message ID: 0x{frame.frame_id:X}")
        except Exception as e:
            # Other decoding errors
            print(f"Decoding error: {e}")
```

Sources: [tests/test_logreader.py:1-559]()

## Database Caching

CANtools supports database caching to improve performance when repeatedly loading the same database files. This is particularly useful for large databases or in applications that frequently reload databases.

```mermaid
flowchart TD
    Start["load_file() called"] --> CacheEnabled{"Is cache<br/>enabled?"}
    
    CacheEnabled -->|"Yes"| ComputeKey["Compute cache key"]
    ComputeKey --> CheckCache{"Is database<br/>in cache?"}
    
    CheckCache -->|"Yes"| ReturnCached["Return cached database"]
    CheckCache -->|"No"| LoadFile["Load database from file"]
    
    CacheEnabled -->|"No"| LoadFile
    
    LoadFile --> Parse["Parse database"]
    Parse --> StoreCache{"Is cache<br/>enabled?"}
    
    StoreCache -->|"Yes"| CacheDB["Store database in cache"]
    CacheDB --> ReturnNew["Return new database"]
    
    StoreCache -->|"No"| ReturnNew
```

### Enabling Caching

Database caching is disabled by default but can be enabled in two ways:

1. **Through the `cache_dir` parameter**:
   ```python
   import cantools
   
   # Enable caching to a specific directory
   db = cantools.database.load_file('my_large_database.dbc', 
                                    cache_dir='/path/to/cache')
   ```

2. **Through the `CANTOOLS_CACHE_DIR` environment variable**:
   ```bash
   # On Linux/macOS
   export CANTOOLS_CACHE_DIR=/path/to/cache
   
   # On Windows
   set CANTOOLS_CACHE_DIR=C:\path\to\cache
   ```

### Cache Key Generation

The cache key is generated based on:
- Database format (dbc, kcd, etc.)
- Encoding
- Frame ID mask
- Prune choices flag
- Strict flag
- Sort signals function/setting
- Filename
- File modification time

This ensures that if any of these parameters change, the cache will not be used and the database will be reloaded from the file.

### Cache Storage and Management

The cache is implemented using the `diskcache` library and stored in the specified directory. To clear the cache, simply delete the cache directory.

```python
import os
import shutil

# Clear the cache
cache_dir = os.environ.get('CANTOOLS_CACHE_DIR')
if cache_dir and os.path.exists(cache_dir):
    shutil.rmtree(cache_dir)
```

### Performance Considerations

Database caching provides significant performance improvements when:
- Loading large databases (with many messages and signals)
- Loading databases repeatedly in the same application
- Working with applications that need to reload databases frequently

Sources: [src/cantools/database/__init__.py:152-194]()

## Integration Between Advanced Features

These advanced features can be used in combination to create powerful CAN bus analysis and processing tools.

```mermaid
graph TD
    subgraph "CAN Database Workflow"
        LoadDB["Load Database<br/>(with Caching)"]
        LoadDB --> |"Get messages"| Msg["CAN Messages"]
        
        Msg --> SecMsg["Secured Messages"]
        Msg --> RegMsg["Regular Messages"]
        
        SecMsg --> E2E["Apply/Check E2E Protection"]
        SecMsg --> SecOC["Apply/Verify SecOC"]
        
        LogReader["Log Reader"]
        LogReader --> |"Parse"| Frames["CAN Frames"]
        
        Frames --> |"Decode using"| DB["Database"]
        
        RegMsg --> |"Used for decoding"| DB
        E2E --> |"Used for decoding"| DB
        SecOC --> |"Used for decoding"| DB
    end
```

### Example Workflow: Secured Message Analysis

```python
import cantools
import os

# Enable caching
os.environ['CANTOOLS_CACHE_DIR'] = '/tmp/cantools_cache'

# Load database with secured messages
db = cantools.database.load_file('secured_database.arxml')

# Set up authenticator
from cantools.autosar.snakeauth import SnakeOilAuthenticator
auth = SnakeOilAuthenticator(secret="my_secret_key")

# Parse log file
with open('can_log.txt', 'r') as logfile:
    parser = cantools.logreader.Parser(logfile)
    
    for frame in parser:
        try:
            # Get the message definition
            message = db.get_message_by_frame_id(frame.frame_id)
            
            # Check if it's a secured message
            if message.autosar and message.autosar.is_secured:
                # Verify authenticity (using current counter for simplicity)
                freshness_value = 0x1234  # In real use, this would be synchronized
                if cantools.autosar.verify_authenticator(frame.data, message, auth, freshness_value):
                    print(f"Authentic message: {message.name}")
                    # Decode the message
                    decoded = message.decode(frame.data)
                    print(f"Data: {decoded}")
                else:
                    print(f"WARNING: Failed authentication for {message.name}")
            else:
                # Regular message
                decoded = message.decode(frame.data)
                print(f"Message: {message.name}, Data: {decoded}")
                
                # Check E2E if applicable
                if message.autosar and message.autosar.e2e:
                    if message.autosar.e2e.category in ['p2', 'Profile2']:
                        if cantools.autosar.check_profile2_crc(frame.data, message):
                            print("E2E check passed")
                        else:
                            print("WARNING: E2E check failed")
                    
        except KeyError:
            print(f"Unknown message ID: 0x{frame.frame_id:X}")
        except Exception as e:
            print(f"Error processing frame: {e}")
```

Sources: 
- [src/cantools/database/__init__.py:152-194]()
- [tests/test_autosar.py:10-177]()
- [tests/test_logreader.py:1-559]()

---

# Page: Security Features

# Security Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cantools/autosar/secoc.py](src/cantools/autosar/secoc.py)
- [src/cantools/database/can/database.py](src/cantools/database/can/database.py)
- [src/cantools/database/can/formats/arxml/system_loader.py](src/cantools/database/can/formats/arxml/system_loader.py)
- [tests/test_autosar.py](tests/test_autosar.py)
- [tests/test_logreader.py](tests/test_logreader.py)

</details>



This page documents the security features supported by cantools for Controller Area Network (CAN) bus communications, focusing on AUTOSAR security mechanisms that ensure message integrity and authenticity. For information about message encoding and decoding in general, see [Message Encoding & Decoding](#3).

## Overview

The cantools library provides support for two essential security mechanisms specified in the AUTOSAR standard:

1. **End-to-End Protection (E2E)** - Ensures data integrity through CRC checks
2. **Secure OnBoard Communication (SecOC)** - Ensures message authenticity through cryptographic authentication

These security features are loaded automatically when parsing AUTOSAR XML (ARXML) files and are stored in the AUTOSAR-specific properties of message objects.

### Security Feature Architecture

```mermaid
graph TD
    Message["CAN Message"] --> RegularMsg["Regular Message"]
    Message --> SecuredMsg["Secured Message"]
    
    RegularMsg --> E2E1["E2E Protection"]
    SecuredMsg --> E2E2["E2E Protection"]
    SecuredMsg --> SecOC["SecOC Protection"]
    
    E2E1 --> CRC1["CRC Value"]
    E2E2 --> CRC2["CRC Value"]
    
    SecOC --> Payload["Secured Payload"]
    SecOC --> Freshness["Freshness Value"]
    SecOC --> Auth["Authenticator"]
    
    subgraph "Message Structure"
        Payload
        Freshness
        Auth
    end
```

Sources: [src/cantools/database/can/formats/arxml/system_loader.py:824-918](), [src/cantools/autosar/secoc.py:47-88]()

## End-to-End Protection (E2E)

End-to-End Protection provides data integrity by adding a Cyclic Redundancy Check (CRC) to messages. It allows receivers to verify that data hasn't been corrupted during transmission.

### E2E Profiles

CANtools supports multiple E2E profiles as defined in the AUTOSAR standard:

| Profile | AUTOSAR Version | Algorithm | Description |
|---------|-----------------|-----------|-------------|
| Profile 2 | AUTOSAR 3 | CRC-8 | Simple CRC protection |
| Profile 5 | AUTOSAR 4 | CRC-16 | Enhanced protection with additional features |

### E2E Data Model

```mermaid
classDiagram
    class Message {
        +name: string
        +frame_id: int
        +signals: list
        +autosar: AutosarMessageSpecifics
    }
    
    class AutosarMessageSpecifics {
        +e2e: AutosarEnd2EndProperties
        +is_secured: bool
    }
    
    class AutosarEnd2EndProperties {
        +category: string
        +data_ids: list
        +payload_length: int
    }
    
    Message --> AutosarMessageSpecifics: has
    AutosarMessageSpecifics --> AutosarEnd2EndProperties: contains
```

Sources: [src/cantools/database/can/formats/arxml/system_loader.py:558-636](), [tests/test_autosar.py:11-53]()

### E2E Protection Flow

```mermaid
sequenceDiagram
    participant "Sender" as S
    participant "Receiver" as R
    
    Note over S: "Prepare message data"
    S->>S: "Calculate CRC with profile-specific function"
    S->>S: "Apply CRC to message"
    S->>R: "Send protected message"
    
    Note over R: "Receive message"
    R->>R: "Extract message data and CRC"
    R->>R: "Recalculate CRC using same function"
    R->>R: "Compare CRCs"
    
    alt "CRCs match"
        Note over R: "Message integrity verified"
    else "CRCs don't match"
        Note over R: "Message integrity compromised, reject"
    end
```

Sources: [tests/test_autosar.py:32-44]()

### Using E2E Protection

To work with E2E protection, use the following functions:

For Profile 2:
- `compute_profile2_crc` - Calculates CRC-8 for a message
- `apply_profile2_crc` - Applies CRC protection to a message
- `check_profile2_crc` - Verifies the CRC of a message

For Profile 5:
- `compute_profile5_crc` - Calculates CRC-16 for a message
- `apply_profile5_crc` - Applies CRC protection to a message
- `check_profile5_crc` - Verifies the CRC of a message

Example:
```python
# Load database with E2E-protected messages
db = cantools.db.load_file('system.arxml')
msg = db.get_message_by_name('Status')

# Check if message has E2E protection
if msg.autosar and msg.autosar.e2e:
    # For Profile 2
    if msg.autosar.e2e.category == 'p2' or msg.autosar.e2e.category == 'Profile2':
        is_valid = cantools.autosar.check_profile2_crc(data, msg)
    # For Profile 5
    elif msg.autosar.e2e.category == 'Profile5':
        is_valid = cantools.autosar.check_profile5_crc(data, msg)
```

Sources: [tests/test_autosar.py:11-99]()

## Secure OnBoard Communication (SecOC)

Secure OnBoard Communication ensures message authenticity by adding an authenticator value to messages. This allows receivers to verify that messages come from trusted sources and haven't been tampered with.

### SecOC Components

SecOC in cantools consists of three main components:

1. **Authenticator** - A cryptographic value calculated from the payload, data ID, and freshness value
2. **Freshness Value** - A value that changes over time to prevent replay attacks
3. **Data ID** - An identifier used during authentication

### SecOC Data Model

```mermaid
classDiagram
    class Message {
        +name: string
        +frame_id: int
        +signals: list
        +autosar: AutosarMessageSpecifics
    }
    
    class AutosarMessageSpecifics {
        +secoc: AutosarSecOCProperties
        +is_secured: bool
    }
    
    class AutosarSecOCProperties {
        +auth_algorithm_name: string
        +freshness_algorithm_name: string
        +payload_length: int
        +data_id: int
        +freshness_bit_length: int
        +freshness_tx_bit_length: int
        +auth_tx_bit_length: int
    }
    
    Message --> AutosarMessageSpecifics: has
    AutosarMessageSpecifics --> AutosarSecOCProperties: contains when secured
```

Sources: [src/cantools/database/can/formats/arxml/system_loader.py:824-918](), [tests/test_autosar.py:138-176]()

### SecOC Message Structure

When a message is secured with SecOC, its structure includes:

1. **Original Payload** - The data to be transmitted
2. **Truncated Freshness Value** - Part of the freshness value used for authentication
3. **Truncated Authenticator** - Part of the authenticator value for message verification

The SecOC module automatically adds two special signals to secured messages:
- `[MessageName]_Freshness` - Contains the truncated freshness value
- `[MessageName]_Authenticator` - Contains the truncated authenticator value

Sources: [src/cantools/database/can/formats/arxml/system_loader.py:884-901]()

### SecOC Authentication Flow

```mermaid
sequenceDiagram
    participant "Sender" as S
    participant "Receiver" as R
    
    Note over S: "Prepare message payload"
    S->>S: "Build authentication data (Data ID + Payload + Freshness Value)"
    S->>S: "Calculate full authenticator"
    S->>S: "Truncate freshness value and authenticator"
    S->>S: "Append truncated values to payload"
    S->>R: "Send secured message"
    
    Note over R: "Receive message"
    R->>R: "Extract payload, freshness, and authenticator"
    R->>R: "Reconstruct authentication data"
    R->>R: "Recalculate authenticator"
    R->>R: "Compare authenticators"
    
    alt "Authenticators match"
        Note over R: "Message authenticity verified"
    else "Authenticators don't match"
        Note over R: "Authentication failed, reject"
    end
```

Sources: [src/cantools/autosar/secoc.py:20-102]()

### Using SecOC Protection

Cantools provides the following functions for working with SecOC protection:

- `compute_authenticator` - Calculates the authenticator value
- `apply_authenticator` - Applies authentication to a message
- `verify_authenticator` - Verifies the authenticator of a message

Example:
```python
# Load database with secured message
db = cantools.db.load_file('system.arxml')
msg = db.get_message_by_name('SecuredMessage')

# Check if message is secured
if msg.autosar and msg.autosar.is_secured:
    # Create an authenticator function
    from cantools.autosar.snakeauth import SnakeOilAuthenticator
    authenticator = SnakeOilAuthenticator(secret="MySecretKey")
    
    # Generate secured message with current freshness value
    secured_data = cantools.autosar.apply_authenticator(
        raw_payload,
        msg,
        authenticator,
        freshness_value=0xCCCC
    )
    
    # Verify received message
    is_authentic = cantools.autosar.verify_authenticator(
        received_data,
        msg,
        authenticator,
        freshness_value=0xCCCC
    )
```

Sources: [src/cantools/autosar/secoc.py:20-102](), [tests/test_autosar.py:138-176]()

## Security Features in ARXML Files

When loading a database from an ARXML file, security features are detected and loaded automatically. The security information is parsed from:

- For E2E Protection: `END-TO-END-PROTECTION-SET` elements in the ARXML
- For SecOC: `SECURED-I-PDU` elements and their properties

During loading, cantools populates the appropriate AUTOSAR-specific properties of the message objects and adds any necessary signals for the security features.

Sources: [src/cantools/database/can/formats/arxml/system_loader.py:558-636](), [src/cantools/database/can/formats/arxml/system_loader.py:824-918]()

## Security Considerations

When implementing security features with cantools, consider the following:

1. **Authenticator Algorithm**: The security of SecOC depends on the strength of the authenticator algorithm. SnakeOilAuthenticator is provided as a simple example but may not be suitable for production use.

2. **Freshness Management**: A proper freshness value management strategy is crucial for preventing replay attacks. Freshness values should be synchronized between senders and receivers.

3. **Protection Combination**: For maximum security, use both E2E protection (for integrity) and SecOC (for authenticity).

4. **Resource Constraints**: Security features add overhead in terms of message size and processing requirements. Consider these constraints in resource-limited embedded systems.

Sources: [src/cantools/autosar/secoc.py:90-102](), [tests/test_autosar.py:158-176]()

---

# Page: Log Reading

# Log Reading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_autosar.py](tests/test_autosar.py)
- [tests/test_logreader.py](tests/test_logreader.py)

</details>



This page documents the log reading capabilities of cantools, which allow you to parse and process CAN bus log files from various formats. The log reading system provides a unified interface for extracting frame data, timestamps, and channel information from different log file formats.

## Overview of Log Reading System

The log reading functionality in cantools is focused on parsing CAN log files that contain records of CAN frames transmitted on a bus. This is particularly useful for analyzing recorded CAN traffic, replaying messages, and debugging issues in CAN networks.

```mermaid
graph TD
    subgraph "Log Reading System"
        LogFile["Log File"] --> Parser["cantools.logreader.Parser"]
        Parser --> Frame["Parsed Frame"]
        Frame --> |"Used with"| Database["CAN Database"]
        Frame --> |"Extract"| Timestamp["Timestamp"]
        Frame --> |"Extract"| FrameID["Frame ID"]
        Frame --> |"Extract"| Data["Frame Data"]
        Frame --> |"Extract"| Channel["Channel/Bus Name"]
        Database --> |"decode()"| DecodedSignals["Decoded Signal Values"]
    end
```

Sources: [tests/test_logreader.py:7-36]()

## Supported Log Formats

The Parser can automatically detect and process several common CAN log formats:

### candump Format

The candump utility from the can-utils package produces logs in several variants that are all supported:

1. Basic format: `vcan0 0C8 [8] F0 00 00 00 00 00 00 00`
2. With relative timestamp: `(000.000000) vcan0 0C8 [8] F0 00 00 00 00 00 00 00`
3. With absolute timestamp: `(2020-12-19 12:04:45.485261) vcan0 0C8 [8] F0 00 00 00 00 00 00 00`
4. candump log format: `(1579857014.345944) can2 486#82967A6B006B07F8`
5. With ASCII representation: `can1 123 [8] 31 30 30 2E 35 20 46 4D '100.5 FM'`

### PCAN Trace Format

PCAN trace files from PEAK-System's PCAN tools are supported in multiple versions:

1. Version 1.0: `1) 1841 0001 8 F0 00 00 00 00 00 00 00`
2. Version 1.1: `1) 6357.2 Rx 0401 8 F0 00 00 00 00 00 00 00`
3. Version 1.2: `1) 6357.213 1 Rx 0401 8 F0 00 00 00 00 00 00 00`
4. Version 1.3: `1) 6357.213 1 Rx 0401 - 8 F0 00 00 00 00 00 00 00`
5. Version 2.0: `1 1059.900 DT 0300 Rx 7 00 00 00 00 04 00 00`
6. Version 2.1: `1 1059.900 DT 1 0300 Rx - 7 00 00 00 00 04 00 00`

Sources: [tests/test_logreader.py:13-235]()

## Timestamp Formats

The log reader can handle different timestamp formats:

```mermaid
classDiagram
    class TimestampFormat {
        <<enum>>
        MISSING
        RELATIVE
        ABSOLUTE
    }
    
    class Timestamp {
        seconds
        microseconds
        year
        month
        day
        hour
        minute
        second
        microsecond
    }
    
    class Frame {
        channel
        frame_id
        data
        timestamp
        timestamp_format
    }
    
    TimestampFormat -- Frame
    Timestamp -- Frame
```

- **MISSING**: No timestamp in the log entry
- **RELATIVE**: Time offset from the start of logging (seconds.microseconds)
- **ABSOLUTE**: Full timestamp with date and time

Sources: [tests/test_logreader.py:20-135]()

## Parsing Individual Log Lines

To parse a single line from a log file:

```python
from cantools.logreader import Parser

parser = Parser()
frame = parser.parse("vcan0  0C8   [8]  F0 00 00 00 00 00 00 00")

print(f"Channel: {frame.channel}")
print(f"Frame ID: {frame.frame_id:X}")
print(f"Data: {frame.data.hex()}")
```

This approach is useful when you want to process log lines one at a time or have your own logic for reading the log file.

Sources: [tests/test_logreader.py:8-36]()

## Parsing Log Files (Streams)

For parsing an entire log file, you can pass a file-like object to the Parser constructor:

```python
import io
from cantools.logreader import Parser

with open('can_log.txt', 'r') as logfile:
    parser = Parser(logfile)
    for frame in parser:
        # Process each frame
        print(f"Frame ID: {frame.frame_id:X}")
```

The Parser class implements the iterator protocol, allowing you to iterate through frames in the log file easily.

Sources: [tests/test_logreader.py:237-292]()

## Frame Data Structure

Each parsed frame contains the following information:

| Attribute | Description |
|-----------|-------------|
| channel | The CAN channel/bus name (e.g., 'vcan0', 'can1') |
| frame_id | The CAN message ID (integer) |
| data | The message data as bytes |
| timestamp | A timestamp object (if available) |
| timestamp_format | The format of the timestamp (MISSING, RELATIVE, or ABSOLUTE) |

For frames with RELATIVE or ABSOLUTE timestamps, the timestamp object will have additional attributes like seconds, microseconds, or full date/time information.

Sources: [tests/test_logreader.py:16-89]()

## Combining Log Reading with Database Decoding

The log reading functionality becomes especially powerful when combined with a CAN database for decoding messages:

```mermaid
graph LR
    subgraph "Log Reading and Decoding Process"
        LogFile["Log File"] --> Parser["Parser"]
        Parser --> Frame["Parsed Frame"]
        Database["CAN Database"] --> |"load_file()"| LoadedDB["Loaded Database"]
        Frame --> |"frame_id"| GetMessage["get_message_by_frame_id()"]
        LoadedDB --> GetMessage
        GetMessage --> Message["CAN Message"]
        Frame --> |"data"| Decode["decode()"]
        Message --> Decode
        Decode --> DecodedSignals["Decoded Signal Values"]
    end
```

Example usage:

```python
import cantools
from cantools.logreader import Parser

# Load CAN database
db = cantools.database.load_file('example.dbc')

# Parse log file
with open('can_log.txt', 'r') as logfile:
    parser = Parser(logfile)
    
    for frame in parser:
        try:
            # Try to find the message definition in the database
            message = db.get_message_by_frame_id(frame.frame_id)
            
            # Decode the message data
            decoded = message.decode(frame.data)
            
            print(f"Message: {message.name}")
            for name, value in decoded.items():
                print(f"  {name}: {value}")
                
        except KeyError:
            # Message not found in database
            print(f"Unknown message ID: 0x{frame.frame_id:X}")
```

Sources: [tests/test_logreader.py:237-321]()

## Handling Different Frame Types

The log reader can distinguish between different frame types found in log files:

1. **Data Frames**: Regular CAN frames with data
2. **Remote Frames (RTR)**: Frames requesting data (without data bytes)
3. **Error Frames**: Indication of CAN bus errors
4. **CAN FD Frames**: Flexible data-rate frames with longer data fields

Not all log formats provide this information, but when available, it can be extracted from the parsed frame.

Sources: [tests/test_logreader.py:150-169](), [tests/test_logreader.py:343-395]()

## Error Handling

The log reader has built-in error handling capabilities:

1. Empty or malformed lines are gracefully handled (returning None)
2. Unsupported log formats are skipped during iteration
3. Error frames in the log are detected but not processed as normal frames

This ensures that the log reading process is robust against common issues in log files.

Sources: [tests/test_logreader.py:8-12](), [tests/test_logreader.py:28-29]()

## Practical Applications

Common use cases for the log reading functionality include:

1. **Log Analysis**: Analyzing recorded CAN traffic for debugging
2. **Message Extraction**: Extracting specific messages of interest
3. **Data Visualization**: Processing log data for visualization (see [Plot Command](#4.3))
4. **Replay**: Replaying CAN messages in simulations or tests
5. **Protocol Analysis**: Analyzing communication sequences and timing
6. **End-to-End Testing**: Verifying correct system behavior using logged data

---

# Page: Database Caching

# Database Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonpackage.yml](.github/workflows/pythonpackage.yml)
- [src/cantools/database/__init__.py](src/cantools/database/__init__.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This document explains the database caching functionality in the cantools library, which allows for significant performance improvements when loading CAN database files. For information about general database handling, see [Database Handling](#2).

## Overview

Loading and parsing CAN database files can be time-consuming, particularly for large database files. The database caching feature in cantools improves performance by storing parsed database objects on disk, allowing subsequent loads of the same file to be much faster.

## How Database Caching Works

```mermaid
flowchart TD
    A["Database File (.dbc, .kcd, etc.)"] --> B["First Load"]
    B --> C["Parse Database"]
    C --> D["Database Object"]
    D --> E["Store in diskcache.Cache"]
    
    A --> F["Subsequent Load"]
    F --> G["Check Cache"]
    G --> H{"Cache Hit?"}
    H -->|"Yes"| I["Retrieve from Cache"]
    H -->|"No"| C
    I --> D
```

The caching system uses the `diskcache` library to implement a persistent disk-based cache. When a database file is loaded with caching enabled, the following process occurs:

1. A cache key is generated based on:
   - Database format (e.g., 'dbc', 'kcd')
   - File encoding
   - Frame ID mask
   - Prune choices flag
   - Strict parsing flag
   - Sort signals function
   - Filename
   - File modification time
   
2. If a valid entry is found in the cache for this key, it is returned directly
3. Otherwise, the file is parsed normally and the resulting database object is stored in the cache before being returned

Sources: [src/cantools/database/__init__.py:152-194]()

## Implementation Details

```mermaid
sequenceDiagram
    participant "User Code" as UC
    participant "load_file()" as LF
    participant "diskcache.Cache" as DC
    participant "Database Parser" as DP
    
    UC->>LF: "load_file('foo.dbc', cache_dir='/path/to/cache')"
    LF->>LF: "Resolve database format and encoding"
    LF->>LF: "Determine cache_dir (param or env var)"
    LF->>LF: "Create cache_key tuple"
    
    alt Cache enabled
        LF->>DC: "Initialize cache with cache_dir"
        LF->>DC: "cache.get(cache_key)"
        
        alt Cache hit
            DC->>LF: "Return cached Database object"
            LF->>UC: "Return Database object"
        else Cache miss
            DC->>LF: "Return None"
            LF->>DP: "Parse database file"
            DP->>LF: "Return new Database object"
            LF->>DC: "cache[cache_key] = db"
            LF->>UC: "Return Database object"
        end
    else Cache disabled
        LF->>DP: "Parse database file"
        DP->>LF: "Return new Database object"
        LF->>UC: "Return Database object"
    end
```

The caching functionality is specifically implemented in the `load_file()` function:

- It uses Python's `diskcache.Cache` for persistent storage
- For user-defined sort signals functions, caching is disabled unless they are from `cantools.database.utils`
- Cache keys include file modification time to ensure cached data is invalidated when the file changes
- The `nullcontext()` context manager is used when caching is disabled for cleaner code

Sources: [src/cantools/database/__init__.py:152-194]()

## Enabling Caching

There are two ways to enable caching:

1. **Pass a `cache_dir` parameter to the `load_file` function:**
   ```python
   import cantools
   db = cantools.database.load_file('foo.dbc', cache_dir='/path/to/cache')
   ```

2. **Set the `CANTOOLS_CACHE_DIR` environment variable:**
   ```bash
   export CANTOOLS_CACHE_DIR=/path/to/cache
   ```
   Then load without specifying cache_dir:
   ```python
   db = cantools.database.load_file('foo.dbc')  # Will use CANTOOLS_CACHE_DIR
   ```

Sources: [src/cantools/database/__init__.py:158]()

## Cache Key Components

The cache key ensures that cached data is only used when all parameters that affect database loading are identical:

| Parameter | Description |
|-----------|-------------|
| `database_format` | Format string ('dbc', 'kcd', 'arxml', etc.) |
| `encoding` | Character encoding of the database file |
| `frame_id_mask` | Mask applied to frame IDs |
| `prune_choices` | Flag to enable/disable abbreviating signal choices |
| `strict` | Flag for strict parsing mode |
| `sort_signals` | Function used to sort signals |
| `filename` | Full path to the database file |
| `file_mtime` | Last modification time of the file |

Sources: [src/cantools/database/__init__.py:168-177]()

## Limitations

The cache will not be used in the following situations:

1. When using a user-defined `sort_signals` function that's not from `cantools.database.utils`
2. When using a local or lambda function as `sort_signals` that cannot be properly serialized
3. When the database file has been modified since it was last cached

Sources: [src/cantools/database/__init__.py:166-167]()

## Managing the Cache

The cache directory is automatically created if it doesn't exist. To clear the cache, simply delete the cache directory:

```bash
rm -rf /path/to/cache
```

Since the cache is keyed by database parameters and file modification time, you generally don't need to manually clear the cache when updating database files.

## Performance Considerations

Database caching provides significant performance benefits when the same database files are loaded repeatedly:

- First load: Normal parsing time (depends on file size and complexity)
- Subsequent loads: Much faster (typically 10-20x improvement)

This is particularly beneficial for:
- Applications that restart frequently
- Test suites that load the same database multiple times
- Development workflows where the same database is used across multiple scripts

Sources: [src/cantools/database/__init__.py:135-137]()