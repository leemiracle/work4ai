<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · page 1 Overview · fetched 2026-11-16 -->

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

