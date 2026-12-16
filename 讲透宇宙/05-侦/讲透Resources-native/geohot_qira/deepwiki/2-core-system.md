<!-- source: DeepWiki mcp.deepwiki.com · repo geohot/qira · page 2 Core System · fetched 2026-11-16 -->

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira.py](middleware/qira.py)
- [middleware/qira_analysis.py](middleware/qira_analysis.py)
- [middleware/qira_config.py](middleware/qira_config.py)
- [middleware/qira_program.py](middleware/qira_program.py)
- [middleware/qira_webserver.py](middleware/qira_webserver.py)

</details>



The Core System is the central foundation of QIRA (QEMU Interactive Runtime Analyser), responsible for coordinating all major components and providing the essential infrastructure for dynamic binary analysis. It manages program loading, architecture detection, trace collection, execution control, and facilitates communication between the tracing backends, database, analysis modules, and web interface. For information about specific trace implementations, see [Tracer Implementations](#5).

## Overview

The Core System consists of several key components that work together to provide QIRA's functionality:

```mermaid
flowchart TD
    subgraph "Core System"
        Program["Program Class"]
        Trace["Trace Class"]
        Config["Configuration"]
        WebServer["Web Server"]
        Analysis["Analysis Engine"]
    end

    Program --> |"creates"| Trace
    Program --> |"uses"| Config
    Program --> |"identifies"| Arch["Architecture Detection"]
    WebServer --> |"provides data to"| WebUI["Web UI"]
    WebServer --> |"polls"| Trace
    Trace --> |"feeds"| Analysis
    
    Binary["Target Binary"] --> Program
    Program --> |"executes via"| Tracer["QEMU/PIN Tracer"]
    Tracer --> |"generates"| TraceData["Trace Data"]
    TraceData --> Trace
    Trace --> |"stores in"| Database["Trace Database"]
```

Sources: [middleware/qira_program.py:42-184](), [middleware/qira_webserver.py:56-102]()

## Program Class

The `Program` class is the central component of QIRA, responsible for loading and managing the target binary. It identifies the binary's architecture, selects the appropriate tracer, and creates trace objects to collect execution data.

### Key Functions

| Function | Purpose |
|----------|---------|
| `__init__` | Initializes the program with the target binary and arguments |
| `identify_program` | Detects the binary type and architecture |
| `clear` | Prepares for a new run by removing old data |
| `add_trace` | Creates a new trace object for a fork |
| `execqira` | Executes the target binary using the appropriate tracer |
| `get_pmaps` | Returns memory mappings |

Sources: [middleware/qira_program.py:42-400]()

### Architecture Detection

The `Program` class automatically identifies the architecture of the target binary by examining its header information. It supports:

- Linux binaries (ELF format)
- Windows binaries (PE format)
- macOS binaries (Mach-O format)

For each architecture, QIRA selects the appropriate QEMU or PIN tracer and register layout:

```mermaid
flowchart TD
    IdentifyProgram["identify_program()"]
    IdentifyProgram --> CheckFormat["Check Binary Format"]
    
    CheckFormat --> ELF{"Is ELF?"}
    CheckFormat --> PE{"Is PE?"}
    CheckFormat --> MachO{"Is Mach-O?"}
    
    ELF --> |"Yes"| GetELFMachine["Get e_machine"]
    PE --> |"Yes"| GetPEMachine["Get Machine Value"]
    MachO --> |"Yes"| GetMachCPU["Get CPU Type"]
    
    GetELFMachine --> SelectQEMU["Select QEMU Tracer"]
    GetPEMachine --> SelectPIN["Select PIN Tracer"]
    GetMachCPU --> SelectTracer["Select PIN/QEMU"]
    
    SelectQEMU --> SetRegisters["Configure Register Layout"]
    SelectPIN --> SetRegisters
    SelectTracer --> SetRegisters
```

Sources: [middleware/qira_program.py:85-286]()

## Trace Class

The `Trace` class manages a single execution trace, including memory state, register values, and analysis results. Each `Trace` object is associated with a specific fork of the target program.

### Key Functions

| Function | Purpose |
|----------|---------|
| `__init__` | Initializes the trace with a fork number and database |
| `fetch_memory` | Retrieves memory contents at a specific change number and address |
| `fetch_raw_memory` | Returns memory as a raw string |
| `read_strace_file` | Reads system call trace information |
| `analysis_thread` | Background thread that performs continuous analysis |
| `load_base_memory` | Loads the initial memory state from base files |

Sources: [middleware/qira_program.py:402-602]()

### Memory Management

The `Trace` class uses a sophisticated approach to memory management:

```mermaid
flowchart TD
    FetchMemory["fetch_memory()"]
    FetchMemory --> QueryDB["Query Database for Address"]
    QueryDB --> MemoryFound{"Memory Found?"}
    
    MemoryFound --> |"Yes"| ReturnMem["Return Memory Values"]
    MemoryFound --> |"No"| CheckStatic["Check Static Memory"]
    
    CheckStatic --> StaticFound{"Static Memory Found?"}
    StaticFound --> |"Yes"| ReturnStatic["Return Static Value"]
    StaticFound --> |"No"| ReturnEmpty["Return Empty"]
    
    LoadBaseMemory["load_base_memory()"]
    LoadBaseMemory --> ReadBaseFile["Read Base Memory File"]
    ReadBaseFile --> ParseMemoryMaps["Parse Memory Mappings"]
    ParseMemoryMaps --> LoadMappedFiles["Load Mapped Files"]
    LoadMappedFiles --> AddToStatic["Add to Static Memory"]
```

Sources: [middleware/qira_program.py:424-445](), [middleware/qira_program.py:534-602]()

## Web Server Integration

The Core System communicates with the web interface through a WebSocket-based server that provides real-time updates and data retrieval capabilities.

### Core Communication Flow

```mermaid
sequenceDiagram
    participant Program as Program Object
    participant Trace as Trace Object
    participant WebServer as Web Server
    participant Client as Web UI
    
    Program->>WebServer: Initialize
    WebServer->>Program: Request Program Info
    Program->>WebServer: Return Architecture Info
    
    Client->>WebServer: Connect
    WebServer->>Client: Send Initial Data
    
    loop Every 200ms
        WebServer->>+Trace: Poll for Updates
        Trace-->>-WebServer: Return Changes
        WebServer->>Client: Push Updates
    end
    
    Client->>WebServer: Request Memory at Address
    WebServer->>Trace: fetch_memory()
    Trace->>WebServer: Return Memory Data
    WebServer->>Client: Send Memory Data
    
    Client->>WebServer: Request Registers at clnum
    WebServer->>Trace: fetch_registers()
    Trace->>WebServer: Return Register Values
    WebServer->>Client: Send Register Data
```

Sources: [middleware/qira_webserver.py:56-102](), [middleware/qira_webserver.py:171-392]()

## Analysis Engine

The analysis engine processes trace data to extract useful information such as:

- Control flow
- Function boundaries
- Loop detection
- Call stack depth

The analysis is performed continuously in the background and feeds the visualization components.

### Depth Map Generation

The depth map is one of the key visualizations in QIRA, showing the call stack depth at each change number:

```mermaid
flowchart LR
    GetHackedDepthMap["get_hacked_depth_map()"]
    GetHackedDepthMap --> InitReturnStack["Initialize Return Stack"]
    InitReturnStack --> ProcessFlow["Process Instruction Flow"]
    
    ProcessFlow --> IsCall{"Is Call?"}
    IsCall --> |"Yes"| PushReturnAddress["Push Return Address"]
    IsCall --> |"No"| CheckReturn{"Is at Return Address?"}
    
    CheckReturn --> |"Yes"| PopReturnStack["Pop Return Stack"]
    CheckReturn --> |"No"| ContinueProcessing["Continue Processing"]
    
    PushReturnAddress --> UpdateDepth["Update Depth Value"]
    PopReturnStack --> UpdateDepth
    ContinueProcessing --> UpdateDepth
```

Sources: [middleware/qira_analysis.py:431-468]()

## Program Execution Flow

When QIRA runs a program, the following sequence of events occurs:

```mermaid
sequenceDiagram
    participant User
    participant QIRA as QIRA Main
    participant Program as Program Object
    participant Tracer as QEMU/PIN Tracer
    participant Trace as Trace Object
    participant WebServer as Web Server
    
    User->>QIRA: Run QIRA with Binary
    QIRA->>Program: Create Program Object
    Program->>Program: Identify Architecture
    QIRA->>Program: Clear Old Traces
    
    alt Run Binary
        QIRA->>Program: Execute Binary
        Program->>Tracer: Run with Tracer
        Tracer->>Trace: Generate Trace Data
    else Server Mode
        QIRA->>WebServer: Start Bindserver
    end
    
    QIRA->>WebServer: Start Web Server
    WebServer->>WebServer: Start Polling Thread
    
    loop Polling Thread
        WebServer->>Program: Check for New Traces
        Program->>Trace: Create New Trace Objects
        WebServer->>Trace: Poll for Updates
        Trace->>WebServer: Push Updates to UI
    end
```

Sources: [middleware/qira.py:17-107](), [middleware/qira_webserver.py:102-106]()

## Configuration System

The QIRA Core System uses a central configuration module to manage global settings:

| Setting | Description | Default |
|---------|-------------|---------|
| `TRACE_LIBRARIES` | Whether to trace into library code | `False` |
| `HOST` | Host interface to bind web server | `'0.0.0.0'` |
| `WEB_PORT` | Web interface port | `3002` |
| `SOCAT_PORT` | Port for socat binding | `4000` |
| `USE_PIN` | Whether to use PIN tracer instead of QEMU | Platform-dependent |
| `TRACE_FILE_BASE` | Base directory for trace files | `/tmp/qira_logs/` |
| `WITH_STATIC` | Enable static analysis | `False` |

Sources: [middleware/qira_config.py:1-22]()

## Integration Points

The Core System provides several integration points for other components:

### Static Analysis Integration

- The `Program` class initializes static analysis upon creation
- Static data is used to enhance trace information
- Function information can be exchanged with IDA Pro

### Tracer Integration

- Different tracers (QEMU, PIN) are supported for various architectures
- Trace data is abstracted through the `Trace` class
- Common interface allows for new tracer implementations

### Web UI Integration

- WebSocket interface for real-time updates
- HTTP endpoints for serving the web interface
- Bidirectional communication for interactive analysis

Sources: [middleware/qira_program.py:56-61](), [middleware/qira_webserver.py:395-416]()

## Architecture Constraints

The Core System has several architectural constraints that developers should be aware of:

1. Memory Usage: Traces can become very large, especially for long-running programs
2. Process Isolation: Each trace runs in its own process to prevent interference
3. Platform Compatibility: Different tracers have different platform requirements
4. Threading Model: Analysis happens in background threads to keep the UI responsive

Understanding these constraints is essential when extending or modifying the Core System.

---

