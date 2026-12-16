<!-- source: DeepWiki mcp.deepwiki.com · repo geohot/qira · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [extra/website/css/bootstrap.min.css](extra/website/css/bootstrap.min.css)
- [extra/website/img/ida.png](extra/website/img/ida.png)
- [extra/website/index.html](extra/website/index.html)
- [extra/website/js/bootstrap.min.js](extra/website/js/bootstrap.min.js)
- [extra/website/js/jquery.min.js](extra/website/js/jquery.min.js)
- [middleware/qira.py](middleware/qira.py)
- [middleware/qira_analysis.py](middleware/qira_analysis.py)
- [middleware/qira_config.py](middleware/qira_config.py)
- [middleware/qira_program.py](middleware/qira_program.py)
- [middleware/qira_webserver.py](middleware/qira_webserver.py)

</details>



QIRA (QEMU Interactive Runtime Analyser) is a dynamic binary analysis tool designed to provide detailed insights into program execution. It functions as an alternative to traditional debuggers like GDB and system call tracers like strace, offering a unique "timeless" debugging approach where all program state is recorded during execution and can be explored retroactively through a web interface.

For installation instructions, see [Installation and Setup](#1.1). For a deeper technical understanding of the system architecture, see [Architecture Overview](#1.2).

## System Architecture

QIRA consists of several interconnected components that work together to trace, analyze, and visualize program execution.

```mermaid
flowchart TD
    subgraph "Core System"
        Program["Program Class"]
        Trace["Trace Class"]
    end
    
    subgraph "Tracing Backends"
        QEMUTracer["QEMU Tracer"]
        PINTracer["PIN Tracer"]
    end
    
    subgraph "Web Interface"
        WebServer["Web Server"]
        WebSocket["WebSocket"]
        UI["Web UI Components"]
    end
    
    subgraph "Storage"
        TraceDB["Trace Database"]
    end
    
    subgraph "Analysis"
        Static["Static Analysis"]
    end
    
    Program --> QEMUTracer
    Program --> PINTracer
    Program --> Trace
    Trace --> TraceDB
    WebServer --> WebSocket
    WebSocket --> UI
    TraceDB --> WebServer
    Program --> Static
    Static --> WebServer
```

Sources: [middleware/qira_program.py:42-286](), [middleware/qira_webserver.py:56-106]()

The core system manages the program being analyzed, determines its architecture, and selects the appropriate tracer. The tracer records program execution, generating trace data that's stored in the database. The web server provides a user interface that allows users to explore and analyze the trace data.

## Execution Flow

When a user runs QIRA on a target binary, the following sequence of events occurs:

```mermaid
sequenceDiagram
    participant User
    participant QIRA as "QIRA Command"
    participant Program as "Program Class"
    participant Tracer as "Tracer (QEMU/PIN)"
    participant DB as "Trace Database"
    participant WebServer
    participant Browser
    
    User->>QIRA: qira ./binary [args]
    QIRA->>Program: Create Program object
    Program->>Program: Identify binary architecture
    Program->>Program: Select appropriate tracer
    QIRA->>WebServer: Start web server
    Program->>Tracer: Execute binary with tracer
    Tracer->>DB: Generate & store trace data
    WebServer->>Browser: Serve web UI
    User->>Browser: Interact with UI
    Browser->>WebServer: Request data via WebSocket
    WebServer->>DB: Query trace data
    DB->>WebServer: Return data
    WebServer->>Browser: Send data via WebSocket
    Browser->>User: Update visualization
```

Sources: [middleware/qira.py:17-106](), [middleware/qira_webserver.py:108-176]()

## Core Components

### Program Class

The `Program` class is the central component of QIRA, responsible for managing the target binary and coordinating between different parts of the system.

Key responsibilities:
- Identifying the binary type and architecture
- Selecting the appropriate tracer
- Managing trace data
- Coordinating static analysis

```mermaid
classDiagram
    class Program {
        +String program
        +String proghash
        +Dict traces
        +Static static
        +identify_program()
        +clear()
        +add_trace()
        +execqira()
    }
    
    class Trace {
        +Int forknum
        +PyTrace db
        +fetch_memory()
        +fetch_raw_memory()
        +analysis_thread()
        +load_base_memory()
    }
    
    Program "1" --> "*" Trace : contains
```

Sources: [middleware/qira_program.py:42-96](), [middleware/qira_program.py:402-532]()

The `Program` class creates a unique hash of the target binary, identifies its architecture and type, and selects the appropriate QEMU or PIN tracer. It maintains a collection of `Trace` objects, each representing a trace of the program's execution.

### Trace Class

The `Trace` class represents a single execution trace of the target program. It manages the trace data and provides functions for accessing and analyzing it.

Key responsibilities:
- Storing and retrieving memory and register values
- Running analysis on the trace data
- Providing access to the trace data for the web UI

Sources: [middleware/qira_program.py:402-532]()

### Web Server

The web server component provides the interface between the trace data and the user interface. It handles WebSocket connections from the browser and serves trace data in response to user actions.

Key components:
- Flask web server
- SocketIO for WebSocket communication
- Event handlers for various UI actions

Sources: [middleware/qira_webserver.py:42-106](), [middleware/qira_webserver.py:108-176]()

### WebSocket Communication

QIRA uses WebSocket for real-time communication between the server and the browser UI. The server emits events with trace data, and the browser emits events in response to user actions.

Key events:
- `clnum` - Retrieve changes at a specific change number
- `getmemory` - Retrieve memory values
- `getregisters` - Retrieve register values
- `getinstructions` - Retrieve instructions

Sources: [middleware/qira_webserver.py:178-393]()

## Tracing Architecture

QIRA supports multiple tracing backends to accommodate different platforms and binary types.

```mermaid
flowchart TD
    subgraph "Binary Identification"
        Binary["Target Binary"]
        Identify["identify_program()"]
        ArchType["Architecture & Binary Type"]
    end
    
    subgraph "Tracer Selection"
        QEMU["QEMU Tracer"]
        PIN["PIN Tracer"]
    end
    
    subgraph "Trace Generation"
        Execute["execqira()"]
        TraceData["Trace Data"]
    end
    
    Binary --> Identify
    Identify --> ArchType
    ArchType --> QEMU
    ArchType --> PIN
    QEMU --> Execute
    PIN --> Execute
    Execute --> TraceData
```

Sources: [middleware/qira_program.py:85-186](), [middleware/qira_program.py:383-400]()

### QEMU Tracer

The QEMU tracer is the primary tracing backend for Linux binaries. It supports multiple architectures:
- x86 (32-bit and 64-bit)
- ARM (32-bit and 64-bit)
- MIPS (big and little endian)
- PowerPC

QEMU runs the target binary in an emulated environment, recording all instructions, memory accesses, and register changes.

Sources: [middleware/qira_program.py:85-186]()

### PIN Tracer

The PIN tracer provides support for Windows and macOS binaries. It uses Intel's PIN dynamic binary instrumentation framework to trace program execution.

Sources: [middleware/qira_program.py:89-187]()

## Data Model

QIRA uses a change-based model to represent program execution, where each change represents a modification to program state (memory or registers).

### Change Log

The trace data is stored as a sequence of changes, each with the following attributes:
- Change number (clnum) - sequential identifier for each change
- Address - memory address or register identifier
- Data - new value
- Type - type of change (memory read/write, register read/write)

Sources: [middleware/qira_analysis.py:525-561]()

### Trace Database

The trace database stores all changes recorded during program execution. It provides interfaces for:
- Retrieving changes by change number
- Retrieving changes by address
- Retrieving register values at a specific change number

Sources: [middleware/qira_program.py:402-532]()

## User Interface

QIRA provides a web-based user interface for visualizing and exploring trace data. The UI consists of several main components:

1. **Timeline View**: Shows the entire execution trace with color coding to indicate function depth.
2. **Instruction View**: Shows instructions around the current change number.
3. **Register View**: Shows register values at the current change number.
4. **Memory View**: Shows memory values at selected addresses.
5. **Strace View**: Shows system calls made by the program.

The UI allows users to navigate through the trace by clicking on the timeline, following data and instruction addresses, and using keyboard shortcuts.

Sources: [middleware/qira_webserver.py:179-393](), [README.md:59-76]()

## Analysis Capabilities

QIRA includes several analysis capabilities to help users understand program behavior:

### Static Analysis

Optional static analysis functionality identifies functions, basic blocks, and provides more context for the binary.

Sources: [middleware/qira_analysis.py:171-202](), [middleware/qira_analysis.py:309-388]()

### Data Slicing

Data slicing identifies all changes that contributed to a specific value, helping users understand data flow.

Sources: [middleware/qira_analysis.py:525-561]()

### Function Analysis

Function analysis identifies function boundaries and calling conventions.

Sources: [middleware/qira_analysis.py:171-202](), [middleware/qira_analysis.py:338-388]()

## Integration with IDA Pro

QIRA provides integration with IDA Pro, a popular disassembler and static analysis tool, allowing users to synchronize analysis results between the two tools.

Sources: [README.md:107-108]()

## Summary

QIRA is a powerful dynamic binary analysis tool that combines tracing capabilities with a user-friendly web interface. Its unique "timeless" debugging approach allows users to explore program execution in both forward and backward directions, making it valuable for reverse engineering, vulnerability research, and general program understanding.

Sources: [README.md:1-9](), [extra/website/index.html:77-112]()

---

