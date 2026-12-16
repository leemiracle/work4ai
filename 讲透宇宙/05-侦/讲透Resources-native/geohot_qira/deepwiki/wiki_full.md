# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [docker/test.sh](docker/test.sh)
- [extra/website/css/bootstrap.min.css](extra/website/css/bootstrap.min.css)
- [extra/website/img/ida.png](extra/website/img/ida.png)
- [extra/website/index.html](extra/website/index.html)
- [extra/website/js/bootstrap.min.js](extra/website/js/bootstrap.min.js)
- [extra/website/js/jquery.min.js](extra/website/js/jquery.min.js)
- [install.sh](install.sh)
- [middleware/qiradb/qiradb.pyx](middleware/qiradb/qiradb.pyx)
- [qira](qira)

</details>



This page guides you through the process of installing and setting up QIRA (QEMU Interactive Runtime Analyser) on your system. It covers standard installation methods, prerequisites, platform-specific considerations, and verification steps. For information about the architecture and components of QIRA, see [Architecture Overview](#1.2).

## System Requirements

QIRA requires the following components to function properly:

- **Operating System**: Linux (Ubuntu 14.04/16.04 recommended)
- **Dependencies**: Python, Git, build tools, QEMU-related libraries
- **Disk Space**: ~500MB for a full installation

Note that while the core QIRA components can run on non-Linux systems, the QEMU tracer requires Linux to function due to syscall forwarding.

Sources: [README.md:10-20](), [install.sh:4-11]()

## Installation Methods

### Standard Installation

The recommended way to install QIRA is through the provided installation script:

```bash
cd ~/
git clone https://github.com/geohot/qira.git
cd qira/
./install.sh
```

This method will:
1. Install system dependencies
2. Build QEMU tracer (if on Linux)
3. Set up a Python virtual environment
4. Run tests to verify installation
5. Create a systemwide symlink to make QIRA accessible

Sources: [README.md:28-33](), [install.sh]()

### Docker Installation

For users who prefer containerized environments or are experiencing platform compatibility issues, QIRA provides Docker support:

```bash
# Pull and run the pre-built Docker image
docker run -p 3002:3002 --rm qira qira qira_tests/bin/loop

# Or build your own image from source
cd qira/docker
./build.sh
```

Sources: [docker/test.sh](), [docker/build.sh](), [docker/Dockerfile]()

## Installation Process Diagram

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckOS["Check Operating System"]
    CheckOS -->|"Linux (Ubuntu)"| InstallDeps["Install Dependencies"]
    CheckOS -->|"macOS/Windows"| LimitedSupport["Limited Functionality\n(No QEMU tracer)"]
    
    InstallDeps --> BuildQEMU["Build QEMU tracer"]
    BuildQEMU --> SetupPython["Setup Python venv"]
    LimitedSupport --> SetupPython
    
    SetupPython --> InstallPkgs["Install Python packages"]
    InstallPkgs --> RunTests["Run tests"]
    RunTests --> CreateSymlink["Create systemwide symlink"]
    CreateSymlink --> Done["Installation Complete"]
    
    subgraph "Optional Steps"
        Done --> FetchLibs["Fetch additional libraries\n(./fetchlibs.sh)"]
        Done --> BuildPIN["Build PIN plugin\n(./tracers/pin_build.sh)"]
    end
```

Sources: [install.sh](), [README.md:36-38]()

## Detailed Installation Steps

### 1. System Dependencies

QIRA requires several system dependencies that are installed automatically by the installation script on Ubuntu systems:

```bash
sudo apt-get -y install git curl python python-dev python3-pip build-essential pkg-config zlib1g-dev libglib2.0-dev libpixman-1-dev
sudo pip3 install virtualenv 
```

For non-Ubuntu systems, you'll need to install equivalent packages manually.

Sources: [install.sh:4-11]()

### 2. QEMU Tracer

The QEMU tracer is a critical component for dynamic analysis in QIRA. It's built automatically on Linux systems:

```mermaid
flowchart LR
    CheckQEMU["Check QEMU"] -->|"Already works"| Skip["Skip building"]
    CheckQEMU -->|"Doesn't work"| Build["Build QEMU"]
    
    Build --> RunBuildScript["Run qemu_build.sh"]
    RunBuildScript --> Complete["QEMU tracer ready"]
    Skip --> Complete
```

The installation script checks if the QEMU tracer is already functional and only builds it if necessary:

```bash
if [ $(tracers/qemu/qira-i386 > /dev/null; echo $?) == 1 ]; then
  echo "QIRA QEMU appears to run okay"
else
  echo "building QEMU"
  cd tracers
  ./qemu_build.sh
  cd ../
fi
```

Note that the QEMU tracer only works on Linux due to its reliance on system call forwarding.

Sources: [install.sh:14-28](), [README.md:14-17]()

### 3. Python Environment

QIRA uses a Python virtual environment to manage its dependencies:

```bash
virtualenv venv
source venv/bin/activate
pip install --upgrade pip
pip install --upgrade -r requirements.txt
```

This isolates QIRA's dependencies from your system Python installation.

Sources: [install.sh:30-34](), [docker/Dockerfile:11-17]()

### 4. Testing and System-wide Access

The installation script runs tests to verify that QIRA is working correctly:

```bash
./run_tests.sh
```

It then creates a system-wide symlink so that QIRA can be run from anywhere:

```bash
sudo ln -sf $(pwd)/qira /usr/local/bin/qira
```

Sources: [install.sh:36-40]()

## QIRA Runtime Environment

After installation, QIRA establishes the following runtime environment:

```mermaid
flowchart TD
    User(["User"]) --> |"Executes"| QIRACmd["qira command\n(/usr/local/bin/qira)"]
    
    QIRACmd --> |"Activates"| PythonEnv["Python Virtual Environment\n(~/qira/venv)"]
    QIRACmd --> |"Launches"| Middleware["QIRA Middleware\n(middleware/qira.py)"]
    
    Middleware --> |"Starts"| WebServer["Web Server\n(port 3002)"]
    Middleware --> |"Selects & Runs"| Tracer["Appropriate Tracer\n(QEMU/PIN)"]
    
    WebServer --> |"Serves"| WebUI["Web UI\n(accessible via browser)"]
    Tracer --> |"Generates"| TraceData["Trace Data"]
    TraceData --> |"Stored in"| TraceDB[(Trace Database)]
    
    WebUI <--> |"Requests/Receives Data"| TraceDB
```

Sources: [qira](), [README.md:60-65]()

## Platform-Specific Considerations

### Ubuntu

Ubuntu 14.04 and 16.04 are fully supported. Ubuntu 18.04 may have issues with building QEMU. If you encounter problems, use the forked QEMU source at https://github.com/geohot/qemu/tree/qira.

### macOS & Windows

Non-Linux hosts can run parts of QIRA but cannot use the QEMU tracer, which significantly limits functionality. For these platforms, consider using:

1. The Docker image
2. A Linux virtual machine
3. The PIN tracer (limited functionality)

Sources: [README.md:10-20](), [install.sh:23-27]()

## Optional Components

### Additional Libraries

To add support for various architectures, run:

```bash
./fetchlibs.sh
```

This fetches libraries for i386, armhf, armel, aarch64, mips, mipsel, and ppc architectures.

### PIN Tracer

To enable the PIN tracer (useful for platforms where QEMU doesn't work):

```bash
./tracers/pin_build.sh
```

After installation, you can use the `--pin` flag when running QIRA.

Sources: [README.md:36-38]()

## Verifying Installation

To verify that QIRA is installed correctly, run a simple test:

```bash
qira /bin/ls
```

This should start QIRA and open a web browser pointing to `localhost:3002`, showing the execution trace of `/bin/ls`.

Sources: [README.md:45-46](), [install.sh:42-48]()

## Installation Components and File Structure

The following table shows key components installed by the QIRA setup process:

| Component | Location | Purpose |
|-----------|----------|---------|
| QIRA Command | `/usr/local/bin/qira` | System-wide executable link |
| Core Scripts | `~/qira/middleware/` | QIRA middleware and processing |
| Python Environment | `~/qira/venv/` | Isolated dependencies |
| QEMU Tracer | `~/qira/tracers/qemu/` | Dynamic execution tracing |
| Web UI | `~/qira/web/` | Browser-based interface |
| Tests | `~/qira/tests/` | Verification components |

Sources: [.gitignore](), [install.sh:39-40]()

## Troubleshooting

### QEMU Build Issues

If QEMU fails to build on Ubuntu 18.04 or newer:

1. Clone the forked QEMU repo: `git clone https://github.com/geohot/qemu.git -b qira`
2. Follow the build instructions in that repository
3. Copy the resulting binaries to your QIRA installation

### Python Environment Problems

If you encounter Python dependency issues:

1. Ensure you've activated the virtual environment: `source ~/qira/venv/bin/activate`
2. Try reinstalling packages: `pip install --upgrade -r requirements.txt`

### Web Interface Not Loading

If the web interface doesn't load:

1. Check that the server is running (look for messages about the web server starting)
2. Verify that port 3002 is not blocked by a firewall
3. Try accessing it directly at http://localhost:3002

Sources: [README.md:14-17](), [extra/website/index.html:81-85]()

---

# Page: Architecture Overview

# Architecture Overview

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



This page provides a technical overview of QIRA's system architecture, explaining the core components, their interactions, and data flows. For installation instructions, see [Installation and Setup](#1.1). For details on specific tracers, see [Tracer Implementations](#5).

## System Overview

QIRA (QEMU Interactive Runtime Analyser) is a dynamic binary analysis tool that combines execution tracing with interactive visualization. It provides a web-based interface for exploring program execution history, allowing users to move forward and backward through the execution timeline and observe changes to memory and registers.

```mermaid
graph TD
    subgraph "QIRA Core"
        Program["Program Class"]
        Trace["Trace Class"]
        Static["Static Analysis"]
        WebServer["Web Server"]
    end
    
    subgraph "Tracing Backend"
        QEMUTracer["QEMU Tracer"]
        PINTracer["PIN Tracer"]
    end
    
    subgraph "Frontend"
        WebUI["Web UI"]
        Timeline["Timeline View"]
        RegView["Register View"]
        MemView["Memory View"]
        IView["Instruction View"]
        STrace["Syscall Trace"]
    end
    
    subgraph "Storage"
        DB["Trace Database"]
    end
    
    Program --> Trace
    Program --> Static
    Program --> WebServer
    Program --> QEMUTracer
    Program --> PINTracer
    
    Trace --> DB
    
    WebServer --> WebUI
    WebUI --> Timeline
    WebUI --> RegView
    WebUI --> MemView
    WebUI --> IView
    WebUI --> STrace
    
    WebServer --> DB
```

Sources: [middleware/qira_program.py:42-84](), [middleware/qira_webserver.py:56-74]()

## Core Components

QIRA's architecture is built around several core components that manage the execution, analysis, and presentation of trace data.

### Program Class

The `Program` class serves as the central controller for QIRA. It:

1. Loads and identifies target binaries
2. Selects the appropriate tracer based on architecture
3. Manages traces
4. Handles static analysis
5. Coordinates between tracers and the web interface

```mermaid
classDiagram
    class Program {
        +program: string
        +proghash: string
        +static: Static
        +traces: dict
        -tregs: array
        +qirabinary: string
        +fb: int
        +identify_program()
        +add_trace()
        +execqira()
        +clear()
        +get_maxclnum()
        +get_pmaps()
    }
    
    class Trace {
        +forknum: int
        +db: PyTrace
        +maxclnum: int
        +minclnum: int
        +flow: array
        +dmap: array
        +fetch_memory()
        +fetch_raw_memory()
        +read_strace_file()
        +load_base_memory()
        -analysis_thread()
    }
    
    Program "1" --> "*" Trace : manages
```

Sources: [middleware/qira_program.py:42-286](), [middleware/qira_program.py:402-550]()

### Trace System

The `Trace` class represents a single execution trace of a program. Each trace:

1. Manages its own database (`db`) for storing changes
2. Provides methods for fetching memory and registers
3. Tracks execution flow and depth mapping
4. Runs an analysis thread that continuously processes data

The trace system captures several types of data:

| Change Type | Description | Code |
|-------------|-------------|------|
| Instruction Execution | Records executed instructions | R/W to program counter |
| Memory Access | Records reads and writes to memory | 'L'/'S' change types |
| Register Changes | Records register values | 'R'/'W' change types |
| System Calls | Records syscall entries and exits | Parsed from trace file |

Sources: [middleware/qira_program.py:402-550](), [middleware/qira_analysis.py:95-169]()

### Web Server

The web server component:

1. Provides a REST and WebSocket API for the frontend
2. Queries the trace database based on user requests
3. Processes and formats data for the UI
4. Handles user interactions (selecting changes, navigating traces)

```mermaid
sequenceDiagram
    participant Client as "Web Browser"
    participant Server as "qira_webserver"
    participant Program as "Program Object"
    participant DB as "Trace Database"
    
    Client->>Server: Connect (WebSocket)
    Server->>Client: Initial state data
    
    Client->>Server: Request registers (clnum)
    Server->>DB: Query registers at clnum
    DB->>Server: Return register values
    Server->>Client: Send register data
    
    Client->>Server: Request memory (address, clnum)
    Server->>DB: Query memory at address/clnum
    DB->>Server: Return memory data
    Server->>Client: Send memory data
    
    Client->>Server: Request instructions
    Server->>DB: Query changes by clnum
    DB->>Server: Return changes
    Server->>Program: Get static info
    Program->>Server: Return instructions
    Server->>Client: Send instructions
```

Sources: [middleware/qira_webserver.py:171-392]()

## Tracing Backends

QIRA supports multiple tracing backends to accommodate different architectures and platforms.

### Architecture Detection and Tracer Selection

QIRA automatically identifies the binary type and selects the appropriate tracer:

```mermaid
flowchart TD
    Start["identify_program()"]
    Binary["Load Binary"]
    CheckELF{"Is ELF?"}
    CheckMachO{"Is Mach-O?"}
    CheckWindows{"Is Windows PE?"}
    
    GetArch["Determine Architecture"]
    SetQEMU["Set QEMU Tracer"]
    SetPIN["Set PIN Tracer"]
    
    Start --> Binary
    Binary --> CheckELF
    
    CheckELF -- Yes --> GetArch
    CheckELF -- No --> CheckMachO
    
    CheckMachO -- Yes --> GetArch
    CheckMachO -- No --> CheckWindows
    
    GetArch --> SetQEMU
    GetArch -- "macOS/Windows" --> SetPIN
```

Sources: [middleware/qira_program.py:85-286]()

### Tracer Operation

The tracing process works as follows:

1. QIRA executes the target program with the selected tracer (QEMU or PIN)
2. The tracer instruments code execution and records:
   - Instructions executed
   - Memory reads/writes
   - Register changes
   - System calls
3. Changes are written to trace files in the `/tmp/qira_logs/` directory
4. The QIRA middleware reads these files and processes them into the database
5. Analysis is performed on the trace data to identify functions, loops, etc.

Sources: [middleware/qira_program.py:383-400](), [middleware/qira_analysis.py:171-203]()

## Data Model

QIRA's data model is centered around the concept of changes, representing modifications to program state over time.

### Change Log Structure

Each entry in the change log represents a single modification to program state:

| Field | Description |
|-------|-------------|
| clnum | Change number (sequential counter) |
| address | Memory or register address |
| data | Value written/read |
| type | Change type (R=read, W=write, L=load, S=store) |

Changes are indexed by:
- Change number (clnum) - for temporal navigation
- Address - for spatial exploration
- Type - for filtering different operations

Sources: [middleware/qira_webserver.py:178-192](), [middleware/qira_webserver.py:194-229]()

### Memory and Register State

QIRA maintains the state of memory and registers at each point in execution:

```mermaid
graph TD
    subgraph "Memory State"
        MemChanges["Memory Changes"]
        MemState["Memory State at clnum"]
    end
    
    subgraph "Register State"
        RegChanges["Register Changes"]
        RegState["Register State at clnum"]
    end
    
    subgraph "Program Counter"
        PCChanges["PC Changes"]
        InstructionFlow["Instruction Flow"]
    end
    
    MemChanges --> MemState
    RegChanges --> RegState
    PCChanges --> InstructionFlow
```

Sources: [middleware/qira_program.py:424-444](), [middleware/qira_webserver.py:356-392]()

## Web UI Integration

The web UI provides interactive visualization of trace data through several components:

### UI Components

| Component | Purpose | Data Source |
|-----------|---------|-------------|
| Timeline | Visual representation of program execution | Depth map from trace analysis |
| Register View | Display register values at each clnum | Register changes from trace |
| Memory View | Display memory values at each clnum | Memory changes from trace |
| Instruction View | Display executed instructions | Instruction changes + static info |
| Syscall Trace | Display system calls | Parsed strace output |

Sources: [middleware/qira_webserver.py:251-325](), [middleware/qira_webserver.py:356-392]()

### WebSocket Communication

The UI communicates with the server through WebSocket events:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: connect()
    Server->>Client: emit('pmaps', pmaps)
    Server->>Client: emit('maxclnum', maxclnum)
    Server->>Client: emit('arch', tregs)
    Server->>Client: emit('setpicture', trace_data)
    
    Client->>Server: emit('getclnum', params)
    Server->>Client: emit('clnum', changes)
    
    Client->>Server: emit('getregisters', params)
    Server->>Client: emit('registers', register_data)
    
    Client->>Server: emit('getmemory', params)
    Server->>Client: emit('memory', memory_data)
    
    Client->>Server: emit('getinstructions', params)
    Server->>Client: emit('instructions', instruction_data)
```

Sources: [middleware/qira_webserver.py:171-177](), [middleware/qira_webserver.py:109-153]()

## Execution Flow

The typical execution flow of QIRA can be summarized as follows:

```mermaid
flowchart TD
    Start[Start QIRA]
    LoadBinary[Load Binary]
    IdentifyArch[Identify Architecture]
    SelectTracer[Select Tracer]
    ExecuteBinary[Execute Binary]
    Trace[Generate Trace]
    Process[Process Trace Data]
    StartServer[Start Web Server]
    ServeUI[Serve UI]
    Poll[Poll for Updates]
    
    Start --> LoadBinary
    LoadBinary --> IdentifyArch
    IdentifyArch --> SelectTracer
    SelectTracer --> ExecuteBinary
    ExecuteBinary --> Trace
    Trace --> Process
    Process --> StartServer
    StartServer --> ServeUI
    ServeUI --> Poll
    Poll --> Process
```

Sources: [middleware/qira.py:84-106](), [middleware/qira_webserver.py:102-106]()

## Static Analysis Integration

QIRA includes static analysis capabilities that complement dynamic tracing:

1. Function detection - identifies function boundaries
2. Basic block analysis - breaks code into basic blocks
3. Call analysis - analyzes function calls and arguments
4. Depth mapping - tracks function call hierarchy

The static analysis results are integrated with the UI to provide context for trace data.

Sources: [middleware/qira_analysis.py:171-203](), [middleware/qira_analysis.py:426-463]()

## System Startup Process

When QIRA is launched, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant QIRA
    participant Program
    participant Tracer
    participant WebServer
    
    User->>QIRA: qira ./binary [args]
    QIRA->>Program: Create Program(binary, args)
    Program->>Program: identify_program()
    Program->>Program: Select appropriate tracer
    QIRA->>Program: clear() - Delete old traces
    QIRA->>Program: execqira() - Run program with tracer
    Tracer->>Program: Generate trace data
    QIRA->>WebServer: run_server(program)
    WebServer->>User: Serve Web UI on port 3002
```

Sources: [middleware/qira.py:84-106](), [middleware/qira_webserver.py:419-437]()

## Configuration

QIRA's behavior can be configured through several options defined in `qira_config.py`:

| Option | Description | Default |
|--------|-------------|---------|
| TRACE_LIBRARIES | Trace into libraries | False |
| HOST | Web server host | 0.0.0.0 |
| WEB_PORT | Web server port | 3002 |
| SOCAT_PORT | SOCAT server port | 4000 |
| USE_PIN | Use PIN tracer | False |
| TRACE_FILE_BASE | Base directory for trace files | /tmp/qira_logs/ |
| WITH_STATIC | Enable static analysis | False |

Sources: [middleware/qira_config.py:3-21]()

## Extensibility

QIRA is designed to be extensible in several ways:

1. Adding new tracers for different architectures
2. Enhancing static analysis capabilities
3. Extending the UI with new visualizations
4. Adding analysis plugins for specific types of binaries

The modular design with clear separation between tracing, analysis, and visualization makes it possible to extend any part of the system independently.

Sources: [middleware/qira_program.py:85-126](), [README.md:38-55]()

---

# Page: Core System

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

# Page: Program Tracing

# Program Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira.py](middleware/qira.py)
- [middleware/qira_analysis.py](middleware/qira_analysis.py)
- [middleware/qira_config.py](middleware/qira_config.py)
- [middleware/qira_log.py](middleware/qira_log.py)
- [middleware/qira_program.py](middleware/qira_program.py)
- [middleware/qira_socat.py](middleware/qira_socat.py)
- [middleware/qira_webserver.py](middleware/qira_webserver.py)

</details>



Program tracing in QIRA (QEMU Interactive Runtime Analyser) refers to the process of recording and analyzing a program's execution at the instruction level. This page documents how QIRA captures program execution traces, what information is recorded, and how the tracing system interacts with other components.

For information about how trace data is stored and accessed, see [Trace Database](#2.2). For details on the user interface for visualizing traces, see [Timeline and Visualization](#3.2).

## Overview of Program Tracing

Program tracing in QIRA is implemented through a two-stage process: first, the appropriate tracer backend is selected based on the binary type, and then the binary is executed under this tracer to capture detailed execution information. This information includes each instruction executed, memory accesses, register changes, and system calls.

### Tracing Architecture

```mermaid
flowchart TD
    subgraph "Program Tracing System"
        Program["Program Class"]
        BinaryID["Binary Identification"]
        TracerSelect["Tracer Selection"]
        Execution["Binary Execution"]
        
        Program --> BinaryID
        BinaryID --> TracerSelect
        TracerSelect --> Execution
    end
    
    subgraph "Tracers"
        QEMU["QEMU Tracer"]
        PIN["PIN Tracer"]
    end
    
    subgraph "Trace Data"
        LogFiles["Log Files"]
        BaseMemory["Base Memory"]
        STraceFile["Strace File"]
    end
    
    TracerSelect --> QEMU
    TracerSelect --> PIN
    
    QEMU --> LogFiles
    PIN --> LogFiles
    
    Execution --> BaseMemory
    Execution --> STraceFile
```

Sources: [middleware/qira_program.py:42-89](), [middleware/qira_program.py:135-286]()

The diagram above shows the core components of QIRA's program tracing system. The `Program` class is responsible for binary identification, tracer selection, and binary execution. Based on the binary type, either the QEMU or PIN tracer is selected. The execution produces various log files that store trace data.

## Binary Identification and Tracer Selection

QIRA supports tracing binaries for different architectures and platforms by dynamically selecting the appropriate tracer based on binary analysis.

```mermaid
flowchart TD
    Binary["Target Binary"] --> Identify["identify_program()"]
    
    Identify --> ELF{"Is ELF?"}
    Identify --> MZ{"Is Windows PE?"}
    Identify --> MACHO{"Is Mach-O?"}
    
    ELF --> |Yes| Architecture{"Determine Architecture"}
    Architecture --> ARM["ARM (0x28)"]
    Architecture --> AARCH64["AArch64 (0xb7)"]
    Architecture --> X64["x86-64 (0x3e)"]
    Architecture --> X86["x86 (0x03)"]
    Architecture --> MIPS["MIPS (0x800)"]
    Architecture --> MIPSEL["MIPSEL (0x08)"]
    Architecture --> PPC["PowerPC (0x1400)"]
    
    ARM --> QEMUArm["qira-arm"]
    AARCH64 --> QEMUAarch64["qira-aarch64"]
    X64 --> QEMUx64["qira-x86_64"]
    X86 --> QEMUx86["qira-i386"]
    MIPS --> QEMUMips["qira-mips"]
    MIPSEL --> QEMUMipsel["qira-mipsel"]
    PPC --> QEMUPPC["qira-ppc"]
    
    MZ --> |Yes| WinArch{"Determine Architecture"}
    WinArch --> WinX86["x86 (0x14c)"]
    WinArch --> WinX64["x86-64 (0x8664)"]
    
    MACHO --> |Yes| MachoType{"Determine Type"}
    MachoType --> MachoFAT["FAT Binary"]
    MachoType --> MachoStd["Standard Binary"]
    
    MachoFAT --> MachArch1{"Determine Architecture"}
    MachoStd --> MachArch2{"Determine Architecture"}
    
    MachArch1 --> MachoARM["ARM"]
    MachArch1 --> MachoAARCH64["AArch64"]
    MachArch1 --> MachoX86_64["x86/x64"]
    
    MachArch2 --> MachoARM2["ARM"]
    MachArch2 --> MachoAARCH642["AArch64"]
    MachArch2 --> MachoX86_642["x86/x64"]
    
    MachoX86_64 --> PINDylib["PIN Tracer (dylib)"]
    MachoX86_642 --> PINDylib
```

Sources: [middleware/qira_program.py:85-286]()

The binary identification process, implemented in the `identify_program` method of the `Program` class, analyzes the binary file header to determine:

1. File format (ELF, PE, Mach-O)
2. Architecture (x86, x86-64, ARM, etc.)
3. Endianness (little-endian or big-endian)

Based on this analysis, QIRA selects the appropriate tracer (QEMU or PIN) and configures it with architecture-specific parameters. For Linux ELF binaries, QIRA primarily uses QEMU-based tracers, while for Windows PE and macOS Mach-O binaries, it uses PIN-based tracers.

## Trace Execution Process

Once the appropriate tracer is selected, QIRA executes the binary under the tracer to capture execution details.

```mermaid
sequenceDiagram
    participant User
    participant QIRA as "QIRA Main"
    participant Program as "Program Class"
    participant Tracer as "QEMU/PIN Tracer"
    participant LogSystem as "Log System"
    
    User->>QIRA: Run binary with args
    QIRA->>Program: Create Program object
    Program->>Program: identify_program()
    Program->>QIRA: Return configured Program
    QIRA->>Program: execqira()
    
    Program->>Tracer: Execute binary with tracer
    
    Tracer->>LogSystem: Record instruction execution
    Tracer->>LogSystem: Record memory accesses
    Tracer->>LogSystem: Record register changes
    Tracer->>LogSystem: Record system calls
    
    LogSystem->>Program: Write trace log files
    
    Program->>Program: load_base_memory()
    Program->>Program: read_strace_file()
    
    Program->>QIRA: Trace completed
    QIRA->>User: Display trace in web UI
```

Sources: [middleware/qira_program.py:383-399](), [middleware/qira.py:96-102](), [middleware/qira_program.py:402-532]()

The execution process begins when the user runs QIRA with a target binary. QIRA creates a `Program` object, which identifies the binary and selects the appropriate tracer. The `execqira` method of the `Program` class then executes the binary under the selected tracer.

For QEMU-based tracing, the default arguments include:
- `-strace`: Capture system calls
- `-D /dev/null`: Disable debug output
- `-d in_asm`: Generate assembly output
- `-singlestep`: Trace every instruction

Additional options can be configured, such as:
- `-tracelibraries`: Trace into library calls
- `-gatetrace`: Start tracing only after reaching a specific address

## Trace Data Collection

QIRA collects several types of data during program execution:

1. **Instruction Execution**: Each instruction's address, bytes, and execution order
2. **Memory Access**: Read and write operations to memory addresses
3. **Register Changes**: Modifications to CPU registers
4. **System Calls**: System call invocations and their parameters

### Trace Data Model

```mermaid
classDiagram
    class Program {
        +program: string
        +args: list
        +proghash: string
        +static: Static
        +traces: dict
        +tregs: tuple
        +identify_program()
        +execqira()
        +add_trace()
        +clear()
    }
    
    class Trace {
        +forknum: int
        +program: Program
        +db: PyTrace
        +flow: list
        +dmap: list
        +maxd: int
        +strace: list
        +load_base_memory()
        +fetch_memory()
        +read_strace_file()
        +analysis_thread()
    }
    
    class TraceDB {
        +fetch_changes_by_clnum()
        +fetch_clnums_by_address_and_type()
        +fetch_registers()
        +fetch_memory()
        +get_pmaps()
        +get_maxclnum()
        +get_minclnum()
    }
    
    class TraceEntry {
        +address: int
        +data: int
        +clnum: int
        +flags: int
        +type: char
    }
    
    Program "1" -- "many" Trace : contains
    Trace "1" -- "1" TraceDB : has
    TraceDB "1" -- "many" TraceEntry : contains
```

Sources: [middleware/qira_program.py:42-83](), [middleware/qira_program.py:402-532](), [middleware/qira_log.py:1-65]()

The `Program` class manages multiple `Trace` objects, each representing a separate trace execution (or "fork"). Each `Trace` has a `PyTrace` object (`db`) that handles the low-level access to trace data. Trace data is stored as a series of changes, each with an address, data value, change number (`clnum`), and flags indicating the type of change.

### Change Log Format

Each change in the trace log has the following format:

| Field | Type | Description |
|-------|------|-------------|
| address | uint64 | Memory address or register ID |
| data | uint64 | Data value |
| clnum | uint32 | Change number (sequence ID) |
| flags | uint32 | Flags indicating change type |

Flag bits in the `flags` field have the following meanings:

| Flag | Value | Description |
|------|-------|-------------|
| IS_VALID | 0x80000000 | Valid change entry |
| IS_WRITE | 0x40000000 | Write operation (vs. read) |
| IS_MEM | 0x20000000 | Memory operation (vs. register) |
| IS_START | 0x10000000 | Start of execution/basic block |
| SIZE_MASK | 0xFF | Size of operation in bits |

Sources: [middleware/qira_log.py:4-9](), [middleware/qira_log.py:14-25]()

These flags are used to determine the type of each change:
- `I`: Instruction fetch (IS_START)
- `S`: Store to memory (IS_WRITE + IS_MEM)
- `L`: Load from memory (!IS_WRITE + IS_MEM)
- `W`: Write to register (IS_WRITE + !IS_MEM)
- `R`: Read from register (!IS_WRITE + !IS_MEM)

## Trace Analysis

QIRA performs various analyses on the collected trace data to provide insights into program execution.

```mermaid
flowchart TD
    Trace["Trace Data"] --> Flow["Instruction Flow Analysis"]
    Flow --> Blocks["Basic Block Analysis"]
    Flow --> Functions["Function Analysis"]
    Flow --> Depth["Depth Map Generation"]
    
    Blocks --> CFG["Control Flow Graph"]
    Functions --> CallStack["Call Stack Visualization"]
    Depth --> Timeline["Timeline Visualization"]
    
    Flow --> Slice["Program Slicing"]
    Slice --> Dependencies["Data Dependencies"]
```

Sources: [middleware/qira_analysis.py:96-169](), [middleware/qira_analysis.py:171-202](), [middleware/qira_analysis.py:431-468](), [middleware/qira_analysis.py:470-498]()

### Instruction Flow Analysis

Instruction flow analysis identifies the sequence of instructions executed and their relationships. This includes:

1. **Basic Block Analysis**: Identifying sequences of instructions with a single entry and exit point
2. **Function Analysis**: Detecting function calls and returns to build a call graph
3. **Loop Analysis**: Identifying repeated code patterns that represent loops

Sources: [middleware/qira_analysis.py:96-169](), [middleware/qira_analysis.py:171-202](), [middleware/qira_analysis.py:204-259]()

### Depth Map Generation

The depth map tracks the call stack depth at each change number, which is used for timeline visualization:

```python
def get_hacked_depth_map(flow, program):
  return_stack = []
  ret = [0]
  last_clnum = None
  
  for (address, length, clnum, ins) in flow:
    # Handle missing changes
    if last_clnum != None and clnum != last_clnum+1:
      for i in range(clnum-last_clnum-1):
        ret.append(-1)
    last_clnum = clnum
    
    if address in return_stack:
      return_stack = return_stack[:return_stack.index(address)]
    
    ret.append(len(return_stack))
    
    instr = program.static[address]['instruction']
    if instr.is_call():
      return_stack.append(address+length)
```

Sources: [middleware/qira_analysis.py:431-468]()

The depth map is used to generate a visual timeline of program execution, which helps users understand the program's control flow structure.

### Program Slicing

Program slicing identifies the subset of instructions that affect a particular value at a specific point in execution. This is useful for isolating relevant code for debugging:

```python
def slice(trace, inclnum):
  def is_store(r): return r['type'] == "W" or r['type'] == "S"
  def is_load(r): return r['type'] == "R" or r['type'] == "L"
  def get_stores(clnum): return set(map(lambda x: x['address'], filter(is_store, trace.db.fetch_changes_by_clnum(clnum, 100))))
  def get_loads(clnum): return set(map(lambda x: x['address'], filter(is_load, trace.db.fetch_changes_by_clnum(clnum, 100))))

  clnum = inclnum
  st = get_loads(clnum)
  cls = [clnum]

  while clnum > max(0, inclnum-100):
    st.discard(0x10)  # never follow the stack
    overwrite = st.intersection(get_stores(clnum))
    if len(overwrite) > 0:
      st = st.difference(overwrite)
      st = st.union(get_loads(clnum))
      cls.append(clnum)
    clnum -= 1

  cls = set(cls)
  cls.discard(inclnum)
  return list(cls)
```

Sources: [middleware/qira_analysis.py:525-561]()

## Integration with Other Components

Program tracing integrates with other QIRA components through a middleware layer.

```mermaid
flowchart TD
    subgraph "Program Tracing"
        Program["Program Class"]
        Trace["Trace Class"]
    end
    
    subgraph "Web Interface"
        WebServer["Web Server"]
        WebSocket["WebSocket"]
        UI["Timeline, Register, Memory Views"]
    end
    
    subgraph "Analysis"
        Static["Static Analysis"]
        Analysis["Trace Analysis"]
    end
    
    Program --> |"Creates"| Trace
    Trace --> |"Provides Data"| WebServer
    WebServer --> |"Serves"| WebSocket
    WebSocket --> |"Updates"| UI
    
    Trace --> |"Input for"| Analysis
    Static --> |"Enhances"| Analysis
    Analysis --> |"Results to"| WebServer
```

Sources: [middleware/qira_webserver.py:56-106](), [middleware/qira_webserver.py:171-177](), [middleware/qira_webserver.py:251-324]()

The web server regularly polls for new trace data (`mwpoll`), updates the state accordingly, and notifies the UI via WebSocket. The UI can request specific trace data segments through WebSocket events like `getclnum`, `getchanges`, `getinstructions`, and `getmemory`.

## Handling Multi-Process Execution

QIRA can trace multi-process programs by assigning a unique "fork number" to each process.

```mermaid
flowchart TD
    Program["Program Class"] --> |"fork_port"| SocatServer["Socat Server"]
    SocatServer --> |"fork()"| Child1["Child Process 1"]
    SocatServer --> |"fork()"| Child2["Child Process 2"]
    
    Child1 --> |"execqira()"| Trace1["Trace 1"]
    Child2 --> |"execqira()"| Trace2["Trace 2"]
    
    Trace1 --> |"add_trace()"| Program
    Trace2 --> |"add_trace()"| Program
```

Sources: [middleware/qira_socat.py:17-60](), [middleware/qira_webserver.py:109-141]()

When a fork occurs, QIRA creates a new trace with a unique fork number. The web UI displays these traces separately, allowing users to navigate between different execution paths.

---

# Page: Trace Database

# Trace Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [qira_tests/test_qiradb.py](qira_tests/test_qiradb.py)

</details>



## Purpose and Scope

The Trace Database is a core component of QIRA responsible for storing, indexing, and enabling efficient access to execution trace data. It captures the state of registers, memory, and instruction execution to allow for reverse debugging and analysis. This document covers the architecture of the trace database, its data model, API, and usage patterns.

For information about how program execution is traced, see [Program Tracing](#2.1). For details on how the web server accesses this database to serve to the UI, see [Web Server](#2.3).

## Database Architecture

The Trace Database serves as a critical layer between the tracing backends (QEMU or PIN) and the user interface. It maintains a chronological record of all program state changes during execution, allowing users to navigate through the program execution timeline forwards and backwards.

```mermaid
flowchart TD
    subgraph "Trace Data Generation"
        QEMUTracer["QEMU Tracer"]
        PINTracer["PIN Tracer"]
    end

    subgraph "PyTrace Database"
        ChangeLog["Change Log"]
        MemoryState["Memory State Manager"]
        RegisterState["Register State Manager"]
        IndexEngine["Index Engine"]
    end

    subgraph "Data Access Layer"
        FetchAPI["Fetch API"]
        QueryAPI["Query API"]
    end

    QEMUTracer --> ChangeLog
    PINTracer --> ChangeLog
    
    ChangeLog --> IndexEngine
    MemoryState --> IndexEngine
    RegisterState --> IndexEngine
    
    IndexEngine --> FetchAPI
    IndexEngine --> QueryAPI
    
    FetchAPI --> WebServer["Web Server"]
    QueryAPI --> WebServer
```

Sources: [qira_tests/test_qiradb.py:12-13]()

## Data Model

The Trace Database organizes execution data around a fundamental unit called a "change". Each change represents a modification to the program state and is assigned a sequential identifier called a "change number" (CLNUM).

### Change Types

```mermaid
classDiagram
    class Change {
        +int clnum
        +address addr
        +string type
        +int size
        +data value
        +timestamp time
    }
    
    Change <|-- MemoryWrite
    Change <|-- MemoryRead
    Change <|-- RegisterChange
    Change <|-- InstructionExecution
    
    class MemoryWrite {
        +type = "W"
    }
    
    class MemoryRead {
        +type = "L"
    }
    
    class RegisterChange {
        +type = "R"
    }
    
    class InstructionExecution {
        +type = "I"
    }
```

Sources: [qira_tests/test_qiradb.py:31-33]()

The database primarily tracks four types of changes:
- Memory writes (W): When a program writes to memory
- Memory reads (L): When a program reads from memory
- Register changes (R): When a register value changes
- Instruction executions (I): When an instruction is executed

Each change record contains:
- CLNUM: Unique sequential identifier for the change
- Address: Memory address or register identifier
- Type: Type of change (W, L, R, I)
- Size: Size of data in bytes
- Value: The actual data written or read
- Timestamp: When the change occurred

## Storage and Indexing

The Trace Database employs multiple indexing strategies to enable efficient data access patterns:

```mermaid
flowchart LR
    subgraph "Database Indexing"
        CLNUM["CLNUM Index"]
        AddrIndex["Address Index"]
        TypeIndex["Type Index"]
        TimeIndex["Timestamp Index"]
    end

    subgraph "Query Patterns"
        ByTime["Query by Time"]
        ByAddr["Query by Address"]
        ByCLNUM["Query by CLNUM"]
        ByType["Query by Change Type"]
        Combined["Combined Queries"]
    end

    CLNUM --> ByCLNUM
    AddrIndex --> ByAddr
    TypeIndex --> ByType
    TimeIndex --> ByTime
    
    CLNUM --> Combined
    AddrIndex --> Combined
    TypeIndex --> Combined
    TimeIndex --> Combined
```

Sources: [qira_tests/test_qiradb.py:20-28](), [qira_tests/test_qiradb.py:31-33]()

### Optimized Access Patterns

The database provides optimized access for common query patterns:

1. **Timeline navigation**: Fast access to changes by CLNUM 
2. **Memory analysis**: Efficient lookup of all changes affecting a specific memory address
3. **Register tracking**: Quick retrieval of register values at any point in execution
4. **Type-based filtering**: Ability to filter changes by type (read, write, etc.)

## PyTrace API Reference

The `PyTrace` class provides the primary interface to the Trace Database. It is instantiated with details about the target program and architecture.

### Initialization

```python
PyTrace(trace_filename, fork_number, register_size, register_count, is_big_endian)
```

Parameters:
- `trace_filename`: Path to the binary or trace file
- `fork_number`: ID for the execution fork (for multi-process tracing)
- `register_size`: Size of registers in bytes
- `register_count`: Number of registers to track
- `is_big_endian`: Boolean indicating endianness

Sources: [qira_tests/test_qiradb.py:12-14]()

### Core Methods

| Method | Description | Example |
|--------|-------------|---------|
| `get_maxclnum()` | Returns the highest change number | `maxclnum = trace.get_maxclnum()` |
| `get_minclnum()` | Returns the lowest change number | `minclnum = trace.get_minclnum()` |
| `fetch_clnums_by_address_and_type(address, type, start_clnum, end_clnum, limit)` | Finds changes matching an address and type within a CLNUM range | `loads = trace.fetch_clnums_by_address_and_type(addr, 'L', 0, 1000, 1000)` |
| `fetch_registers(clnum)` | Gets register values at a specific change number | `regs = trace.fetch_registers(113)` |
| `fetch_memory(clnum, address, size)` | Gets memory values at a specific change number and address | `mem = trace.fetch_memory(116, 0xf6fff080, 0x10)` |
| `fetch_changes_by_clnum(clnum, limit)` | Gets all changes at a specific change number | `changes = trace.fetch_changes_by_clnum(2, 1000)` |
| `get_pmaps()` | Gets process memory maps | `pmaps = trace.get_pmaps()` |
| `did_update()` | Checks if the trace has been updated | `if trace.did_update(): ...` |

Sources: [qira_tests/test_qiradb.py:20-54]()

## Database Implementation

The Trace Database uses a combination of in-memory and on-disk data structures to balance performance and scalability. The current change data is kept in memory for fast access, while historical data may be stored on disk for larger traces.

```mermaid
flowchart TD
    subgraph "PyTrace Class"
        constructor["__init__(trace_file, fork_num, reg_size, reg_count, is_big_endian)"]
        maxClnum["get_maxclnum()"]
        minClnum["get_minclnum()"]
        fetchByAddr["fetch_clnums_by_address_and_type()"]
        fetchRegs["fetch_registers()"]
        fetchMem["fetch_memory()"]
        fetchChanges["fetch_changes_by_clnum()"]
        getPmaps["get_pmaps()"]
        didUpdate["did_update()"]
    end

    subgraph "Internal Data Structures"
        changeLog["Change Log (List of Changes)"]
        addrIndex["Address → CLNUMs Index (HashMap)"]
        typeIndex["Type → CLNUMs Index (HashMap)"]
        memoryCache["Memory State Cache (HashMap)"]
        registerCache["Register State Cache (HashMap)"]
    end

    constructor --> changeLog
    constructor --> addrIndex
    constructor --> typeIndex
    constructor --> memoryCache
    constructor --> registerCache
    
    maxClnum --> changeLog
    minClnum --> changeLog
    fetchByAddr --> addrIndex
    fetchByAddr --> typeIndex
    fetchRegs --> registerCache
    fetchMem --> memoryCache
    fetchChanges --> changeLog
    getPmaps --> memoryCache
    didUpdate --> changeLog
```

Sources: [qira_tests/test_qiradb.py:12-18]()

## Memory and Register State Reconstruction

One of the key features of the Trace Database is the ability to reconstruct the complete memory and register state at any point in the program execution. This is done by replaying all changes up to the requested change number.

```mermaid
sequenceDiagram
    participant UI as "Web UI"
    participant Server as "Web Server"
    participant DB as "Trace Database"
    participant MemState as "Memory State"
    participant RegState as "Register State"
    
    UI->>Server: Request memory at CLNUM 100
    Server->>DB: fetch_memory(100, addr, size)
    
    DB->>DB: Find last change to addr before CLNUM 100
    
    alt Memory not changed before CLNUM 100
        DB->>MemState: Get initial state
    else Memory changed before CLNUM 100
        DB->>DB: Find most recent change
        DB->>MemState: Apply change to get state at CLNUM 100
    end
    
    MemState->>DB: Return memory value
    DB->>Server: Return memory data
    Server->>UI: Display memory state
    
    UI->>Server: Request registers at CLNUM 100
    Server->>DB: fetch_registers(100)
    
    DB->>RegState: Replay register changes up to CLNUM 100
    RegState->>DB: Return register values
    DB->>Server: Return register data
    Server->>UI: Display register state
```

Sources: [qira_tests/test_qiradb.py:35-48]()

## Usage Example

Below is a simple example of how to use the PyTrace API to analyze a program execution:

```python
# Initialize trace with register size of 4 bytes and 9 registers
trace = qiradb.PyTrace("path/to/trace", 0, 4, 9, False)

# Wait for trace to be processed
while not trace.did_update():
    time.sleep(0.1)

# Get the range of change numbers
min_clnum = trace.get_minclnum()
max_clnum = trace.get_maxclnum()
print(f"Program execution spans from CLNUM {min_clnum} to {max_clnum}")

# Find all loads from a specific address
loads = trace.fetch_clnums_by_address_and_type(0xf6fff090, 'L', 0, max_clnum, 1000)
print(f"Address 0xf6fff090 was loaded at CLNUMs: {loads}")

# Get register values at a specific point
regs = trace.fetch_registers(113)
print(f"Registers at CLNUM 113: {[hex(r) for r in regs]}")

# Examine memory at a specific point
mem = trace.fetch_memory(116, 0xf6fff080, 0x10)
print(f"Memory at CLNUM 116, address 0xf6fff080: {mem}")
```

Sources: [qira_tests/test_qiradb.py:12-48]()

## Integration with Other Components

The Trace Database is used by several other components in QIRA:

1. **Web Server**: Queries the database to provide data for UI visualization
2. **Static Analysis**: Enriches trace data with function and basic block information
3. **Timeline View**: Uses the change log to build the execution timeline
4. **Memory and Register Views**: Display the state reconstructed from the database

For more information on how these components interact with the Trace Database, see [Web Server](#2.3) and [UI Components](#3.1).

---

# Page: Web Server

# Web Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira.py](middleware/qira.py)
- [middleware/qira_analysis.py](middleware/qira_analysis.py)
- [middleware/qira_config.py](middleware/qira_config.py)
- [middleware/qira_program.py](middleware/qira_program.py)
- [middleware/qira_webserver.py](middleware/qira_webserver.py)
- [web/client/compatibility/base.js](web/client/compatibility/base.js)
- [web/client/controls.js](web/client/controls.js)
- [web/client/idump.js](web/client/idump.js)
- [web/client/regmem.js](web/client/regmem.js)
- [web/client/strace.js](web/client/strace.js)
- [web/client/vtimeline.js](web/client/vtimeline.js)

</details>



The QIRA Web Server provides the interface between the QIRA middleware and the web-based user interface. It's responsible for serving the UI files, handling real-time communication with the browser, and providing trace data to the client. This page explains how the web server operates, its architecture, and how it integrates with the rest of the QIRA system.

For information about the actual UI components displayed to users, see [User Interface](#3).

## Architecture Overview

The QIRA Web Server is implemented using Flask (a Python web framework) and Flask-SocketIO for WebSocket communication. The server has two primary responsibilities:
1. Serving static web files (HTML, CSS, and JavaScript)
2. Facilitating real-time communication between the browser and QIRA middleware

```mermaid
flowchart TD
    subgraph "QIRA Web Server"
        WebServer["Flask Server"]
        SocketIO["SocketIO Handler"]
        Middleware["Middleware Functions"]
        PollThread["Polling Thread"]
    end
    
    subgraph "Core QIRA System"
        Program["Program Object"]
        TraceDB["Trace Database"]
        Static["Static Analysis"]
    end
    
    subgraph "Client Browser"
        WebUI["Web UI"]
        Timeline["Timeline"]
        RegView["Register View"]
        MemView["Memory View"]
        IDump["Instruction Dump"]
        Strace["Syscall Trace"]
    end
    
    WebServer --> |"Serves Static Files"| WebUI
    SocketIO <--> |"WebSocket Events"| WebUI
    Middleware --> Program
    Middleware --> TraceDB
    PollThread --> |"Polls for Updates"| TraceDB
    PollThread --> |"Push Updates"| SocketIO
    Program --> Static
    Program --> TraceDB
```

Sources: [middleware/qira_webserver.py:1-430](), [middleware/qira.py:1-107]()

## Server Initialization

When QIRA starts, the web server is initialized in the `run_server` function. This function sets up the Flask application, configures SocketIO, and starts a polling thread that checks for new traces and updates.

```mermaid
sequenceDiagram
    participant QIRACommand as "QIRA Command Line"
    participant Program as "Program Object"
    participant WebServer as "Web Server"
    participant WebStatic as "Web Static Initialization"
    participant Thread as "Polling Thread"
    
    QIRACommand->>Program: Create program object
    QIRACommand->>WebServer: Call run_server(args, program)
    WebServer->>WebStatic: init(program)
    WebServer->>Thread: Start mwpoller thread
    WebServer->>WebServer: Run socketio.run(app)
    Thread->>Thread: Call mwpoll() every 0.2s
    Thread->>Program: Check for new traces
    Thread->>WebServer: Push updates to clients
```

Sources: [middleware/qira_webserver.py:420-437](), [middleware/qira.py:103-106]()

## Communication Protocol

The web server communicates with the client browser through WebSocket events using Socket.IO. The server both responds to client requests and proactively pushes updates when changes occur in the trace data.

### Key Socket Events

| Event Type | Direction | Purpose |
|------------|-----------|---------|
| connect | Client → Server | Establish connection and get initial state |
| getregisters | Client → Server | Request register values for a change number |
| getmemory | Client → Server | Request memory state at a specific clnum and address |
| getchanges | Client → Server | Get list of change numbers affecting specific address |
| getinstructions | Client → Server | Get instructions around a specific change number |
| registers | Server → Client | Send register data |
| memory | Server → Client | Send memory data |
| changes | Server → Client | Send change list |
| instructions | Server → Client | Send instruction list |
| pmaps | Server → Client | Send process memory map data |
| maxclnum | Server → Client | Send maximum change number data |
| setpicture | Server → Client | Update visual timeline data |

Sources: [middleware/qira_webserver.py:109-193](), [middleware/qira_webserver.py:326-392]()

## Data Flow

The following diagram illustrates how data flows through the web server system:

```mermaid
flowchart TD
    User["User Browser"] <--> |"WebSocket"| Server["QIRA Web Server"]
    
    subgraph "Server Components"
        Handler["Socket Event Handler"]
        PollThread["Polling Thread"]
        Middleware["Middleware Functions"]
    end
    
    Server --> Handler
    Server --> PollThread
    
    Handler --> |"Process Request"| Middleware
    PollThread --> |"Check Updates"| Middleware
    
    Middleware --> |"fetch_memory"| Trace["Trace Object"]
    Middleware --> |"fetch_registers"| Trace
    Middleware --> |"fetch_changes_by_clnum"| Trace
    
    Trace --> |"Query"| Database["Trace Database"]
    
    Middleware --> |"Format Data"| Handler
    Handler --> |"Emit Response"| Server
```

Sources: [middleware/qira_webserver.py:57-101](), [middleware/qira_program.py:402-445]()

## Middleware Functions

The web server includes middleware functions that bridge between the socket handlers and the core QIRA system. These functions handle data transformation, polling for updates, and pushing changes to clients.

### Polling Mechanism

The server runs a continuous polling thread (`mwpoller`) that checks for new traces and updates:

```mermaid
flowchart TD
    Poller["mwpoller Thread"]
    Poll["mwpoll Function"]
    Traces["Check for New Traces"]
    Updates["Check for Updates"]
    Push["push_updates Function"]
    
    Poller --> |"Every 0.2 sec"| Poll
    Poll --> Traces
    Poll --> Updates
    Updates --> |"If changed"| Push
    Push --> |"Emit to Client"| Client["WebSocket Clients"]
    
    subgraph "Update Types"
        PmapsUpdate["pmaps Update"]
        MaxclnumUpdate["maxclnum Update"]
        ArchUpdate["arch Update"]
        PictureUpdate["picture Update"]
        StraceUpdate["strace Update"]
    end
    
    Push --> PmapsUpdate
    Push --> MaxclnumUpdate
    Push --> ArchUpdate
    Push --> PictureUpdate
    Push --> StraceUpdate
```

Sources: [middleware/qira_webserver.py:75-105](), [middleware/qira_webserver.py:57-74]()

## Static File Serving

The web server serves static files from the `web/` directory of the QIRA installation. These files include HTML, JavaScript, and CSS that make up the user interface.

```python
@app.route('/', defaults={'path': 'index.html'})
@app.route('/<path:path>')
def serve(path):
  # security check
  if ".." in path:
    return
  ext = path.split(".")[-1]

  try:
    dat = open(qira_config.BASEDIR + "/web/"+path).read()
  except:
    return ""
```

Sources: [middleware/qira_webserver.py:396-416]()

## Socket Event Handling

Socket events are processed using decorated functions. Each function is wrapped with a `socket_method` decorator that adds error handling and debugging information.

```mermaid
flowchart LR
    Event["Socket Event"] --> Decorator["socket_method Decorator"]
    Decorator --> Handler["Event Handler Function"]
    Handler --> Database["Query Trace Database"]
    Database --> Process["Process Data"]
    Process --> Format["Format for UI"]
    Format --> Emit["Emit Response"]
```

The socket method decorator provides:
- Argument validation
- Error handling with stack traces
- Performance monitoring (timing slow calls)
- Debug logging

Sources: [middleware/qira_webserver.py:14-33]()

## Key Event Handler Examples

### Fetching Memory

The `getmemory` handler retrieves memory contents at a specific address and change number:

```python
@socketio.on('getmemory', namespace='/qira')
@socket_method
def getmemory(forknum, clnum, address, ln):
  trace = program.traces[forknum]
  address = fhex(address)
  dat = trace.fetch_memory(clnum, address, ln)
  ret = {'address': ghex(address), 'len': ln, 'dat': dat, 'is_big_endian': program.tregs[2], 'ptrsize': program.tregs[1]}
  emit('memory', ret)
```

Sources: [middleware/qira_webserver.py:326-333]()

### Fetching Registers

The `getregisters` handler retrieves register values and tracks register accesses:

```python
@socketio.on('getregisters', namespace='/qira')
@socket_method
def getregisters(forknum, clnum):
  trace = program.traces[forknum]
  # Register names are retrieved from program.tregs[0]
  # Register values are fetched from the database
  # Also determines if registers were read or written after this change
```

Sources: [middleware/qira_webserver.py:356-392]()

## User Connection Flow

When a user connects to the QIRA web interface, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant Server as "QIRA Web Server"
    participant Middleware as "QIRA Middleware"
    participant Database as "Trace Database"
    
    Browser->>Server: HTTP Connect
    Server->>Browser: Serve static HTML/JS/CSS
    Browser->>Server: Establish WebSocket connection
    Server->>Browser: Initial data (maxclnum, pmaps, arch)
    
    Browser->>Server: emit("getregisters", forknum, clnum)
    Server->>Middleware: Query registers for clnum
    Middleware->>Database: Fetch register values
    Database->>Middleware: Return register data
    Middleware->>Server: Format register data
    Server->>Browser: emit("registers", data)
    
    Browser->>Server: emit("getmemory", forknum, clnum, addr, size)
    Server->>Middleware: Query memory at clnum/addr
    Middleware->>Database: Fetch memory contents
    Database->>Middleware: Return memory data
    Middleware->>Server: Format memory data
    Server->>Browser: emit("memory", data)
    
    Browser->>Server: emit("getinstructions", forknum, clnum, start, end)
    Server->>Middleware: Query instructions
    Middleware->>Database: Fetch changes by clnum
    Database->>Middleware: Return changes
    Middleware->>Server: Add disassembly info
    Server->>Browser: emit("instructions", data)
```

Sources: [middleware/qira_webserver.py:171-177](), [middleware/qira_webserver.py:326-333](), [middleware/qira_webserver.py:356-392](), [middleware/qira_webserver.py:251-324]()

## Configuration

The web server's behavior is configured through settings in `qira_config.py`:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| HOST | IP address to bind to | '0.0.0.0' |
| WEB_PORT | Port for the web interface | 3002 |
| WEBSOCKET_DEBUG | Enable verbose WebSocket logging | False |
| BASEDIR | Base directory of QIRA installation | (determined at runtime) |

Sources: [middleware/qira_config.py:1-22]()

## Client-Side Integration

The client-side JavaScript establishes a connection to the web server using Socket.IO:

```javascript
stream = io.connect(STREAM_URL);
```

Client components then register event handlers for the various socket events sent by the server:

```javascript
function on_instructions(msg) { DS("instructions");
  // Process and display instruction data
} stream.on('instructions', on_instructions);

function on_registers(msg) { DS("registers");
  // Process and display register data
} stream.on('registers', on_registers);
```

Sources: [web/client/controls.js:1-5](), [web/client/regmem.js:1-2](), [web/client/idump.js:1-48]()

## Integration with Analysis Features

The web server integrates with QIRA's analysis capabilities, allowing for dynamic analysis of program execution:

```mermaid
flowchart TD
    WebServer["Web Server"] --> Analysis["Analysis Functions"]
    
    subgraph "Analysis Functions"
        Slice["slice()"]
        Flow["get_instruction_flow()"]
        DepthMap["get_hacked_depth_map()"]
        Timeline["get_vtimeline_picture()"]
        CallAnalysis["analyse_calls()"]
    end
    
    Analysis --> Results["Analysis Results"]
    Results --> Socket["Socket.IO"]
    Socket --> Client["Client Browser"]
```

Sources: [middleware/qira_analysis.py:470-498](), [middleware/qira_webserver.py:154-170]()

## Conclusion

The QIRA Web Server acts as the bridge between the core QIRA system and the user interface. Through a combination of HTTP serving for static files and WebSocket communication for dynamic data, it provides a responsive and interactive environment for program analysis.

The server's modular design, with separate handlers for different types of data and a polling mechanism for updates, allows it to efficiently manage the complex data flow between the trace database and the browser interface. Its integration with QIRA's analysis capabilities enables powerful visual and interactive exploration of program execution.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/client/compatibility/base.js](web/client/compatibility/base.js)
- [web/client/compatibility/bignum.js](web/client/compatibility/bignum.js)
- [web/client/compatibility/early.js](web/client/compatibility/early.js)
- [web/client/controls.js](web/client/controls.js)
- [web/client/haddrline.js](web/client/haddrline.js)
- [web/client/idump.js](web/client/idump.js)
- [web/client/regmem.js](web/client/regmem.js)
- [web/client/strace.js](web/client/strace.js)
- [web/client/ui.js](web/client/ui.js)
- [web/client/vtimeline.js](web/client/vtimeline.js)
- [web/index.html](web/index.html)
- [web/qira_layout.css](web/qira_layout.css)
- [web/qira_types.css](web/qira_types.css)

</details>



This document provides a comprehensive overview of QIRA's web-based user interface, explaining its components, layout, and interaction patterns. This page focuses on the frontend implementation and how users interact with the system. For information about the web server that powers this interface, see [Web Server](#2.3).

## UI Architecture Overview

QIRA's interface is a web application built using a panel-based layout system. The interface connects to the backend via WebSockets, enabling real-time updates as users navigate through program traces.

```mermaid
flowchart TB
    subgraph "QIRA UI Components"
        Timeline["Timeline Panel"]
        Controls["Control Panel"]
        IDump["Instruction Dump"]
        RegView["Register View"]
        MemView["Memory View"]
        STrace["Syscall Trace"]
        StaticViews["Static Analysis Views"]
    end
    
    WebSocket["WebSocket Connection"]
    Backend["QIRA Backend"]
    
    Timeline -- "Navigation" --> Controls
    Controls -- "Update views" --> IDump
    Controls -- "Update views" --> RegView
    Controls -- "Update views" --> MemView
    Controls -- "Update views" --> STrace
    
    Timeline --> WebSocket
    Controls --> WebSocket
    WebSocket <--> Backend
    Backend --> WebSocket
    WebSocket --> IDump
    WebSocket --> RegView
    WebSocket --> MemView
    WebSocket --> STrace
    WebSocket --> StaticViews
```

Sources: [web/client/ui.js:1-127](), [web/index.html:1-69]()

## Panel Layout System

QIRA's UI is organized using a panel-based layout system (wcDocker) that divides the interface into distinct functional areas. Panels are arranged in a specific layout and can be resized, though most panels are configured to be non-movable and non-closeable to maintain a consistent interface.

```mermaid
flowchart TD
    subgraph "Panel Layout"
        direction LR
        Timeline["Timeline<br>Panel"]
        
        subgraph "Main Area"
            direction TB
            Control["Control Panel"]
            IDump["Instruction Dump Panel"]
            Dynamic["Dynamic Panel<br>(Registers & Changes)"]
            
            subgraph "Lower Panels"
                direction LR
                Memory["Memory Panel<br>(Hex Dump)"]
                Strace["System Call<br>Trace Panel"]
            end
            
            Control --> IDump
            IDump --> Dynamic
            Dynamic --> Lower Panels
        end
        
        subgraph "Static Analysis" 
            direction TB
            CFG["Control Flow Graph"]
            Tags["Tags Panel"]
            
            CFG --> Tags
        end
        
        Timeline --- Main Area
        Main Area --- Static Analysis
    end
```

The UI initialization process is as follows:
1. Register panel types with the layout manager
2. Create panel instances
3. Arrange panels in the predefined layout
4. Configure panel properties (non-closeable, non-moveable)
5. Load additional scripts when UI is ready

Sources: [web/client/ui.js:7-126](), [web/index.html:34-67]()

## Core UI Components

### Timeline Panel

The vertical timeline is a key navigation element displaying the program's execution history. It represents each change in the program's state and allows users to navigate through the trace by clicking on specific points.

Key features:
- Visual representation of program execution
- Flags marking important events (instruction execution, memory reads/writes)
- Support for multiple execution forks
- Zoom functionality to focus on specific ranges
- Background analysis visualization

The timeline's implementation includes:
- Flag rendering for different event types (bounds, changes, instructions, memory access)
- Mouse-based navigation including click, drag to zoom, and scrolling
- Support for fork visualization and management

Sources: [web/client/vtimeline.js:1-381](), [web/qira_types.css:79-97]()

### Control Panel

The control panel provides input fields for direct navigation and displays the current state:

| Control | Purpose | Color | Associated Address Type |
|---------|---------|-------|-------------------------|
| CLNUM | Change list number | Blue | - |
| FORKNUM | Fork number | Gray | - |
| IADDR | Instruction address | Red | Code address |
| DADDR | Data address | Yellow | Memory address |

These controls update in response to navigation actions, and can be directly edited to jump to specific states or addresses.

Sources: [web/client/controls.js:34-62](), [web/qira_types.css:53-77]()

### Instruction Dump Panel

The instruction dump panel displays the executed instructions around the current change list number (clnum). It highlights the current instruction and provides context by showing preceding and following instructions.

Features:
- Displays instruction addresses, opcodes, and operands
- Highlights the current instruction
- Shows comments and names for instructions
- Provides depth indication for control flow
- Supports navigation via clicking and scrolling

Sources: [web/client/idump.js:1-68](), [web/qira_types.css:135-158]()

### Register and Memory Views

#### Register View
Displays the current state of registers with color-coding for each register. Clicking on register values navigates to the corresponding memory or instruction address.

#### Memory View (Hex Dump)
Shows memory contents in a traditional hex editor format with:
- Address column
- Hex representation of bytes
- ASCII representation
- Color-coding for different memory types (instructions, data)
- Flags indicating register references to memory locations

The memory view automatically updates when:
- The current clnum changes
- The memory view address (dview) changes
- The user navigates to a new data address (daddr)

Sources: [web/client/regmem.js:1-178](), [web/qira_types.css:98-124](), [web/qira_types.css:184-208]()

### System Call Trace Panel

Displays system calls executed by the program, providing context for how the program interacts with the operating system. Features include:
- List of system calls with their change list numbers
- Automatic scrolling to show system calls relevant to the current clnum
- Clickable addresses within system call arguments

Sources: [web/client/strace.js:1-78](), [web/qira_types.css:239-247]()

### Horizontal Address Line

A compact visualization of the program's memory layout that shows:
- Segments of memory used by the program
- Color-coding for different memory types (instructions, data, stack, etc.)
- Flags indicating current instruction and data addresses
- Interactive navigation via clicking on memory regions

Sources: [web/client/haddrline.js:1-123](), [web/qira_types.css:1-51]()

## Interaction Model

### WebSocket Communication

The UI maintains a WebSocket connection to the QIRA backend, using an event-based communication pattern:

```mermaid
sequenceDiagram
    participant User
    participant UI as "QIRA UI"
    participant WebSocket
    participant Backend as "QIRA Backend"
    
    User->>UI: Select change number (clnum)
    UI->>WebSocket: emit('getregisters', forknum, clnum)
    WebSocket->>Backend: Request register state
    Backend->>WebSocket: Return register data
    WebSocket->>UI: on('registers', registerData)
    UI->>User: Update register display
    
    User->>UI: Select instruction address
    UI->>WebSocket: emit('navigateiaddr', iaddr)
    UI->>WebSocket: emit('getchanges', params)
    WebSocket->>Backend: Request instruction data
    Backend->>WebSocket: Return instruction changes
    WebSocket->>UI: on('changes', changesData)
    UI->>UI: Update timeline flags
    UI->>User: Update display
    
    User->>UI: Select memory address
    UI->>WebSocket: emit('getmemory', params)
    WebSocket->>Backend: Request memory data
    Backend->>WebSocket: Return memory contents
    WebSocket->>UI: on('memory', memoryData)
    UI->>User: Update memory display
```

Key WebSocket events include:
- `getregisters` - Request register state for a specific clnum
- `getmemory` - Request memory contents at a specific address
- `getinstructions` - Request instructions around a specific clnum
- `getchanges` - Request timeline flags for instruction or data addresses
- `navigateiaddr` - Navigate to a specific instruction address

Sources: [web/client/regmem.js:108-125](), [web/client/idump.js:50-68](), [web/client/vtimeline.js:324-341]()

### Navigation and State Management

QIRA uses client-side session variables to maintain state across UI components. Key state variables include:

| Session Variable | Purpose |
|------------------|---------|
| clnum | Current change list number |
| forknum | Current execution fork |
| iaddr | Current instruction address |
| daddr | Current data address |
| dview | Current memory view address |
| cview | Current timeline view range |
| max_clnum | Maximum change list number for each fork |
| pmaps | Memory page mapping information |

The UI employs reactive dependencies (Deps.autorun) to ensure components update when these state variables change.

Sources: [web/client/compatibility/base.js:1-153](), [web/client/controls.js:14-37]()

### Keyboard Shortcuts

QIRA provides extensive keyboard shortcuts for efficient navigation:

| Key | Function |
|-----|----------|
| Space | Toggle flat view mode |
| ↑/↓ | Navigate changes (previous/next clnum) |
| ←/→ | Navigate between forks |
| j/k | Jump to next/previous flag |
| z | Zoom out to show full trace |
| g | Go to specific address or change number |
| n | Rename address or instruction |
| p | Mark current address as function |
| c | Mark current address as code |
| a | Mark current address as string |
| d | Mark current address as data |
| u | Mark current address as undefined |
| m | Jump to end of current function |
| , | Jump to start of current function |
| Esc | Go back in navigation history |
| Shift+C | Clear all forks |

Sources: [web/client/controls.js:127-245]()

### Mouse Interactions

Mouse interactions enhance navigation through the trace:

| Component | Interaction | Action |
|-----------|-------------|--------|
| Timeline | Click | Navigate to clnum |
| Timeline | Drag | Zoom to selected range |
| Timeline | Mouse wheel | Scroll timeline |
| Timeline | Right-click | Delete fork |
| Instruction dump | Click on clnum | Navigate to that change |
| Instruction dump | Mouse wheel | Navigate changes |
| Data/Instructions | Click | Select address |
| Data/Instructions | Double-click | Navigate to address |
| Memory view | Mouse wheel | Scroll memory view |
| Strace | Mouse wheel | Scroll through system calls |
| Address line | Click | View memory at address |
| Address line | Right-click | View instruction at address |

Sources: [web/client/controls.js:248-325](), [web/client/vtimeline.js:65-119](), [web/client/regmem.js:31-39]()

## Visual Indicators and Color Coding

QIRA uses consistent color coding and visual cues to help users understand the program state:

| Element | Color | Meaning |
|---------|-------|---------|
| CLNUM | Blue | Change list number |
| IADDR | Red | Instruction address |
| DADDR | Yellow | Data address |
| Register values | Unique color per register | Register identification |
| Timeline flags - Green | Green | Bounds of execution |
| Timeline flags - Blue | Blue | Current change |
| Timeline flags - Red | Red | Instruction address execution |
| Timeline flags - Yellow | Yellow | Memory write access |
| Timeline flags - Gold | Gold | Memory read access |
| Memory - Red background | Red | Code/instruction memory |
| Memory - Yellow background | Yellow | Writable memory |
| Memory - Dark yellow | Dark yellow | Read-only memory |

The interface also uses flags and highlights across components to show relationships:
- Register flags in memory view indicate which registers point to memory locations
- Highlighting connects related elements across panels
- Timeline flags mark significant events related to the current view

Sources: [web/qira_types.css:24-30](), [web/qira_types.css:98-124](), [web/qira_types.css:170-208](), [web/client/vtimeline.js:199-206]()

## Implementation Details

### Panel Registration and Layout

The UI is initialized in `ui.js` using the wcDocker library. Each panel type is registered with a creation callback that configures its content and behavior. The panels are then added to the layout in a specific arrangement.

Panels registration flow:
1. Timeline panel (left side)
2. Control panel (right of timeline)
3. Control Flow panel (if static analysis is available)
4. Tags panel (below Control Flow)
5. Instruction dump panel (below Control panel)
6. Dynamic panel (below Instruction dump)
7. Memory panel (below Dynamic panel)
8. Strace panel (below Dynamic panel)

After creation, all panels are configured to be non-movable and non-closeable to maintain a consistent layout.

Sources: [web/client/ui.js:7-126]()

### State Synchronization

QIRA's UI maintains synchronization between components through:
1. Session variables (reactive data source)
2. Reactive computations (Deps.autorun)
3. WebSocket events for backend data

This ensures that when state changes (like selecting a new clnum), all affected components update appropriately.

Sources: [web/client/compatibility/base.js:37-44](), [web/client/controls.js:14-37](), [web/client/regmem.js:108-125]()

### History Management

QIRA implements browser history integration to support navigation:
1. State changes are pushed to browser history
2. Back/forward navigation restores previous states
3. History entries include views, addresses, and change numbers

This allows users to use browser back/forward buttons to navigate through their analysis session.

Sources: [web/client/compatibility/base.js:4-36]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qiradb/.gitignore](middleware/qiradb/.gitignore)
- [middleware/qiradb/Trace/Trace.cpp](middleware/qiradb/Trace/Trace.cpp)
- [middleware/qiradb/Trace/Trace.h](middleware/qiradb/Trace/Trace.h)
- [middleware/qiradb/Trace/Trace.pxd](middleware/qiradb/Trace/Trace.pxd)
- [middleware/qiradb/Trace/__init__.py](middleware/qiradb/Trace/__init__.py)
- [middleware/qiradb/__init__.py](middleware/qiradb/__init__.py)
- [middleware/qiradb/qiradb.pyxbld](middleware/qiradb/qiradb.pyxbld)
- [web/client/compatibility/base.js](web/client/compatibility/base.js)
- [web/client/controls.js](web/client/controls.js)
- [web/client/idump.js](web/client/idump.js)
- [web/client/regmem.js](web/client/regmem.js)
- [web/client/static/graph.js](web/client/static/graph.js)
- [web/client/strace.js](web/client/strace.js)
- [web/client/vtimeline.js](web/client/vtimeline.js)

</details>



## Purpose and Scope

This page documents the various user interface components in QIRA (QEMU Interactive Runtime Analyser) and how they interact with each other. The UI is web-based and provides interactive views for analyzing program execution, memory states, register values, and system calls. For details on how the web server communicates with these components, see [Web Server](#2.3).

## UI Component Overview

The QIRA interface consists of several specialized views that display different aspects of program execution data. These components work together to provide a comprehensive analysis environment.

```mermaid
flowchart TD
    subgraph "QIRA Web UI"
        Controls["Controls Panel"]
        subgraph "Main Views"
            TL["Timeline View"]
            ID["Instruction Dump"]
            RV["Register View"]
            MV["Memory View/Hexdump"]
            ST["System Call Trace"]
            CFG["Control Flow Graph"]
        end
    end
    
    Controls --> TL
    Controls --> ID
    Controls --> RV
    Controls --> MV
    Controls --> ST
    Controls --> CFG
    
    TL --> ID
    ID --> RV
    ID --> MV
    RV --> MV
    MV --> ID
```

Sources: [web/client/controls.js](), [web/client/vtimeline.js](), [web/client/idump.js](), [web/client/regmem.js](), [web/client/strace.js]()

## UI State Management

The QIRA UI uses Meteor's reactive Session objects to maintain state across components. Changes to these session variables automatically trigger updates to the relevant UI components.

### Key Session Variables

| Variable | Purpose | Used By |
|----------|---------|---------|
| `clnum` | Current change list number | All components |
| `forknum` | Current execution fork number | All components |
| `iaddr` | Current instruction address | Instruction dump, Register view |
| `daddr` | Current data address | Memory view |
| `iview` | Instruction view state | Instruction dump |
| `dview` | Data view state | Memory view |
| `cview` | Timeline view range | Timeline |
| `sview` | System call view range | Strace view |
| `flat` | Flat view mode | Multiple views |

Sources: [web/client/compatibility/base.js:3-46](), [web/client/controls.js:34-39]()

```mermaid
flowchart LR
    subgraph "Session State Variables"
        clnum["clnum\n(Change Number)"]
        forknum["forknum\n(Fork Number)"]
        iaddr["iaddr\n(Instruction Address)"]
        daddr["daddr\n(Data Address)"]
        cview["cview\n(Timeline View Range)"]
    end
    
    subgraph "UI Components"
        Timeline["Timeline View"]
        IDump["Instruction Dump"]
        RegView["Register View"]
        MemView["Memory View"]
        STrace["System Call Trace"]
    end
    
    clnum --> Timeline
    clnum --> IDump
    clnum --> RegView
    clnum --> MemView
    clnum --> STrace
    
    forknum --> Timeline
    forknum --> IDump
    forknum --> RegView
    forknum --> MemView
    
    iaddr --> IDump
    daddr --> MemView
    cview --> Timeline
```

Sources: [web/client/controls.js](), [web/client/compatibility/base.js]()

## Main UI Components

### Timeline View

The Timeline View visualizes program execution over time, allowing users to navigate through the execution history.

#### Features
- Visualizes the execution timeline
- Shows flags for important events (instructions, memory reads/writes)
- Supports zooming and dragging for navigation
- Displays multiple execution forks
- Highlights the current execution point

#### Implementation
The Timeline View is implemented in `vtimeline.js` and utilizes HTML/CSS for rendering. It communicates with the backend through WebSocket events to fetch change data.

Key functions:
- `redraw_flags()`: Redraws all flags in the timeline
- `redraw_vtimelines()`: Redraws the timeline background
- `register_drag_zoom()`: Handles mouse interaction for zooming and navigation
- `go_to_flag()`: Navigation between flags

Sources: [web/client/vtimeline.js:121-247](), [web/client/vtimeline.js:268-302]()

### Instruction Dump

The Instruction Dump displays disassembled instructions around the current execution point, providing context for program analysis.

#### Features
- Shows disassembled instructions with addresses
- Highlights the current instruction
- Displays instruction metadata (comments, function names)
- Provides context around the current execution point

#### Implementation
The Instruction Dump is implemented in `idump.js` and updates based on the current `clnum` (change number) and `iaddr` (instruction address).

Key interactions:
- WebSocket receives `instructions` events with disassembly data
- Autorun function fetches instructions when `clnum` or `forknum` changes
- Clicking on an instruction updates the current `clnum`

Sources: [web/client/idump.js:13-48](), [web/client/idump.js:50-68]()

### Register View

The Register View displays the values of CPU registers at the current execution point, with color coding for easier tracking.

#### Features
- Shows all register values for the current instruction
- Color codes registers for easy identification
- Provides links to memory addresses when registers contain pointers
- Updates automatically when the execution point changes

#### Implementation
The Register View is implemented in `regmem.js` and communicates with the backend through WebSocket events.

Key interactions:
- Receives `registers` events with register data
- Updates when `clnum` or `forknum` changes
- Clicking on register values can navigate to memory addresses

Sources: [web/client/regmem.js:107-153](), [web/client/regmem.js:121-125]()

### Memory View

The Memory View (Hexdump) displays the contents of memory at a specific address, with interpretation of data types.

#### Features
- Shows memory contents in hexadecimal format
- Displays ASCII representation of memory contents
- Identifies and links to code/data addresses in memory
- Highlights memory locations referenced by registers

#### Implementation
The Memory View is implemented in `regmem.js` and updates based on the `daddr` (data address) and `dview` (data view position).

Key interactions:
- Receives `memory` events with memory data
- Updates when `daddr`, `dview`, `clnum`, or `forknum` changes
- Allows navigation to addresses contained in memory

Sources: [web/client/regmem.js:41-104](), [web/client/regmem.js:108-119]()

### System Call Trace

The System Call Trace shows system calls made by the program during execution, providing insights into program-OS interaction.

#### Features
- Lists system calls in chronological order
- Shows arguments and return values
- Links system calls to the execution timeline
- Automatically scrolls to show system calls around the current execution point

#### Implementation
The System Call Trace is implemented in `strace.js` and communicates with the backend through WebSocket events.

Key interactions:
- Receives `strace` events with system call data
- Updates display based on `sview` (system call view range)
- Adjusts view range when `clnum` or `forknum` changes

Sources: [web/client/strace.js:6-9](), [web/client/strace.js:29-58]()

### Control Flow Graph

The Control Flow Graph visualizes the program's control flow structure, showing basic blocks and their relationships.

#### Features
- Displays basic blocks and control flow edges
- Supports panning and zooming
- Highlights the current execution path
- Shows relationships between code blocks

#### Implementation
The Control Flow Graph is implemented in `static/graph.js` and uses a graph layout algorithm to position blocks.

Key functions:
- `addVertex()`: Adds a basic block to the graph
- `addEdge()`: Adds a control flow edge between blocks
- `render()`: Renders the graph using a layout algorithm
- Various graph manipulation functions

Sources: [web/client/static/graph.js:6-243]()

## UI Controls and Interaction

QIRA provides various controls for interacting with the UI, including form inputs, keyboard shortcuts, and mouse interactions.

### Control Panel

The control panel allows direct input of addresses and change numbers for navigation.

```mermaid
sequenceDiagram
    participant User
    participant Controls as "Control Panel"
    participant Session as "Session State"
    participant Components as "UI Components"
    
    User->>Controls: Enter clnum in control_clnum
    Controls->>Session: Set clnum
    Session->>Components: Update views based on clnum
    
    User->>Controls: Enter address in control_iaddr
    Controls->>Session: Set iaddr
    Session->>Components: Update views based on iaddr
    
    User->>Controls: Enter address in control_daddr
    Controls->>Session: Set daddr and dview
    Session->>Components: Update views based on daddr
```

Sources: [web/client/controls.js:34-63]()

### Keyboard Shortcuts

QIRA provides numerous keyboard shortcuts for efficient navigation and interaction.

| Key | Action |
|-----|--------|
| Space | Toggle flat view mode |
| Arrow Up/Down | Navigate change list (clnum) |
| Arrow Left/Right | Switch between forks |
| P | Mark current address as function |
| C | Mark current address as code |
| A | Mark current address as string |
| D | Mark current address as data |
| U | Mark current address as undefined |
| Z | Zoom out to maximum view |
| J/K | Navigate between flags |
| N | Rename instruction address |
| Shift+N | Rename data address |
| G | Go to address or change number |
| M | Go to end of function |
| , (comma) | Go to start of function |
| Esc | Go back in history |

Sources: [web/client/controls.js:127-245]()

### Mouse Interactions

Mouse interactions provide intuitive ways to navigate and interact with QIRA's UI components.

| Action | Component | Effect |
|--------|-----------|--------|
| Click on change number | Any | Navigate to that change |
| Click on address | Any | Navigate to that address |
| Click on memory data | Memory View | Set as current data address |
| Click on instruction address | Any | Navigate to that instruction |
| Double-click on instruction | Any | Set as current instruction and navigate |
| Mousewheel on Timeline | Timeline | Scroll through timeline |
| Mousewheel on Instruction Dump | Instruction Dump | Navigate changes |
| Mousewheel on Memory View | Memory View | Scroll through memory |
| Drag on Timeline | Timeline | Select range to zoom |
| Right-click on Timeline | Timeline | Delete fork |
| Right-click on address | Any | Context menu with options |

Sources: [web/client/controls.js:65-105](), [web/client/controls.js:249-325](), [web/client/regmem.js:31-39](), [web/client/vtimeline.js:37-53]()

## UI Data Flow

The QIRA UI components communicate with the server using WebSockets to fetch and update data.

```mermaid
sequenceDiagram
    participant UI as "UI Components"
    participant Session as "Session State"
    participant Stream as "WebSocket Stream"
    participant Server as "QIRA Server"
    participant DB as "Trace Database"
    
    Note over UI,Session: User interacts with UI
    UI->>Session: Update session variables
    
    Note over Session,Stream: Session changes trigger data requests
    Session->>Stream: Emit data request events
    Stream->>Server: Send WebSocket request
    Server->>DB: Query trace database
    DB->>Server: Return requested data
    Server->>Stream: Send data via WebSocket
    Stream->>UI: Update UI with new data
    
    Note over UI: UI redraws with new data
```

### WebSocket Events

The UI sends and receives events through a WebSocket connection to exchange data with the server.

#### Outgoing Events (Client to Server)
- `navigateiaddr`: Request to navigate to an instruction address
- `getregisters`: Request register values for a specific change
- `getmemory`: Request memory contents at an address
- `getinstructions`: Request disassembled instructions
- `getchanges`: Request timeline changes for an address
- `settags`: Set tags for addresses (names, comments)
- `make`: Set data type for an address

#### Incoming Events (Server to Client)
- `setiaddr`: Set the current instruction address
- `setclnum`: Set the current change number
- `maxclnum`: Update the maximum change number
- `registers`: Register data
- `memory`: Memory data
- `instructions`: Disassembled instructions
- `changes`: Timeline change data
- `strace`: System call trace data
- `setpicture`: Timeline visualization data
- `arch`: Architecture information

Sources: [web/client/controls.js:1-13](), [web/client/regmem.js:1-8](), [web/client/vtimeline.js:1-5](), [web/client/idump.js:1-11](), [web/client/strace.js:1-9]()

## History Management

QIRA maintains a browser history to support back/forward navigation during analysis.

### History State
- All critical session variables are stored in the browser history state
- Navigation actions push new states to the history
- Browser back/forward buttons restore previous states

Key functions:
- `push_history()`: Saves current state to browser history
- `window.onpopstate`: Restores state when navigating history

Sources: [web/client/compatibility/base.js:3-46]()

## UI Component Coordination

The UI components are coordinated through reactive dependencies that automatically update views when related data changes.

```mermaid
flowchart TD
    subgraph "User Interactions"
        Click["Click Events"]
        Keyboard["Keyboard Events"]
        MouseWheel["Mouse Wheel Events"]
        Drag["Drag Events"]
    end
    
    subgraph "Session State"
        Clnum["clnum"]
        Forknum["forknum"]
        Iaddr["iaddr"]
        Daddr["daddr"]
    end
    
    subgraph "Data Requests"
        GetInst["getinstructions"]
        GetReg["getregisters"]
        GetMem["getmemory"]
        GetChanges["getchanges"]
    end
    
    subgraph "UI Updates"
        UpdateTimeline["Update Timeline"]
        UpdateIdump["Update Instruction Dump"]
        UpdateRegview["Update Register View"]
        UpdateMemview["Update Memory View"]
    end
    
    Click --> Session State
    Keyboard --> Session State
    MouseWheel --> Session State
    Drag --> Session State
    
    Clnum --> GetInst
    Clnum --> GetReg
    Clnum --> GetMem
    Clnum --> GetChanges
    
    Forknum --> GetInst
    Forknum --> GetReg
    Forknum --> GetMem
    
    Iaddr --> GetChanges
    Daddr --> GetChanges
    Daddr --> GetMem
    
    GetInst --> UpdateIdump
    GetReg --> UpdateRegview
    GetMem --> UpdateMemview
    GetChanges --> UpdateTimeline
```

Sources: [web/client/controls.js:15-40](), [web/client/idump.js:50-68](), [web/client/regmem.js:108-125](), [web/client/vtimeline.js:324-341]()

## UI Styling and Highlighting

QIRA uses dynamic highlighting to emphasize relevant data across different views.

### Key Highlight Features
- Color-coded registers with consistent colors across views
- Highlighting of current instruction and change number
- Visual indicators for memory reads and writes
- Flagging of important events in the timeline
- Visualization of address relationships

Sources: [web/client/compatibility/base.js:1](), [web/client/regmem.js:14-29]()

---

# Page: Timeline and Visualization

# Timeline and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/client/compatibility/base.js](web/client/compatibility/base.js)
- [web/client/compatibility/bignum.js](web/client/compatibility/bignum.js)
- [web/client/compatibility/early.js](web/client/compatibility/early.js)
- [web/client/controls.js](web/client/controls.js)
- [web/client/haddrline.js](web/client/haddrline.js)
- [web/client/idump.js](web/client/idump.js)
- [web/client/regmem.js](web/client/regmem.js)
- [web/client/strace.js](web/client/strace.js)
- [web/client/ui.js](web/client/ui.js)
- [web/client/vtimeline.js](web/client/vtimeline.js)
- [web/index.html](web/index.html)
- [web/qira_layout.css](web/qira_layout.css)
- [web/qira_types.css](web/qira_types.css)

</details>



This page documents how program execution is visualized and navigated in QIRA's user interface. It explains the timeline view, how visual flags and markers are used to track execution points, and the various interactions users can perform to explore program state. For information about the specific UI components like memory and register views, see [Memory and Register Views](#3.3).

## 1. Timeline Overview

The timeline is the central navigation mechanism in QIRA, allowing users to visualize and navigate through program execution history. The timeline consists of a vertical view that represents the program's execution as a chronological sequence of changes, with each change identified by a change number (clnum).

```mermaid
flowchart TD
    subgraph "Timeline Visualization System"
        VTimeline["Vertical Timeline\n(vtimeline)"]
        Flags["Flag System\n(change markers)"]
        Zoom["Zoom Controls"]
        Navigation["Navigation System"]

        VTimeline --> Flags
        VTimeline --> Zoom
        VTimeline --> Navigation
    end

    User(["User"]) -- "Click/Drag" --> VTimeline
    User -- "Wheel scroll" --> Zoom
    User -- "Select" --> Flags

    VTimeline --> Session["Session State\n(clnum, forknum, cview)"]
    Session --> WebSocket["WebSocket\nConnection"]
    Session --> UIUpdate["UI Updates"]

    WebSocket <--> Server["QIRA Server"]
    Server <--> Database["Trace Database"]
```

The timeline visualizes program execution at different levels of detail based on the current zoom level. It displays flags (colored markers) that highlight specific events like memory accesses, instruction execution, and the current position.

Sources: [web/client/vtimeline.js:1-381](), [web/client/compatibility/base.js:1-155]()

## 2. Timeline Components

### 2.1 Vertical Timeline

The vertical timeline (`vtimeline`) is the main component for visualizing program execution history. It shows a chronological view of program execution where the vertical position represents the change number (clnum).

```mermaid
flowchart TD
    subgraph "Vertical Timeline Structure"
        Timeline["#vtimelinebox"]
        VTimelines["Multiple .vtimeline\n(one per fork)"]
        Flags["Flag Elements\n(.flag)"]
        
        Timeline --> VTimelines
        VTimelines --> Flags
    end

    subgraph "Flag Types"
        ChangeFlag["Current change\n(blue)"]
        BoundsFlag["Timeline bounds\n(green)"]
        IAddrFlag["Instruction address\n(red)"]
        DAddrRFlag["Data read\n(yellow)"]
        DAddrWFlag["Data write\n(yellow)"]
        ZoomFlag["Zoom region\n(gray)"]
    end
```

The vertical timeline supports:
- Multiple execution forks displayed as parallel timelines
- Zooming in/out to focus on specific execution ranges
- Dragging to select timeline regions
- Flags marking significant execution points

Each vertical position corresponds to a specific change number (clnum), and clicking on the timeline navigates to that execution point. The system updates all other views to reflect the program state at that point.

Sources: [web/client/vtimeline.js:120-181](), [web/qira_types.css:80-97]()

### 2.2 Flag System

Flags are visual markers placed on the timeline to indicate significant execution points. The system uses different colors to represent different types of events:

| Flag Type | Color | Purpose |
|-----------|-------|---------|
| bounds | green | Marks the start/end of the trace |
| change | blue | Current position in execution |
| ciaddr | red | Instruction address access |
| daddrr | yellow | Memory read access |
| daddrw | yellow | Memory write access |
| zoom | gray | Current zoom region markers |

Flags are rendered as horizontal lines on the timeline at specific positions corresponding to change numbers. The flag system allows users to quickly identify and navigate to important execution points.

```javascript
// Flag rendering system (simplified)
function redraw_flags() {
  // Get current view range, scale, and other parameters
  // Clear existing flags
  // Calculate positions for all flags
  // Group flags by type and render on the timeline
}
```

Sources: [web/client/vtimeline.js:190-247](), [web/client/vtimeline.js:249-266]()

## 3. Navigation Controls

QIRA provides multiple ways to navigate through program execution:

### 3.1 Control Panel

The control panel provides input fields for direct navigation to specific execution points:

```mermaid
flowchart LR
    subgraph "Navigation Controls"
        ClnumInput["#control_clnum\n(Change Number)"]
        ForknumInput["#control_forknum\n(Fork Number)"]
        IaddrInput["#control_iaddr\n(Instruction Address)"]
        DaddrInput["#control_daddr\n(Data Address)"]
    end

    ClnumInput --> |"updates"| SessionClnum["Session.clnum"]
    ForknumInput --> |"updates"| SessionForknum["Session.forknum"]
    IaddrInput --> |"updates"| SessionIaddr["Session.iaddr"]
    DaddrInput --> |"updates"| SessionDview["Session.dview"]

    SessionClnum --> |"triggers"| UIUpdates["UI Updates"]
    SessionForknum --> |"triggers"| UIUpdates
    SessionIaddr --> |"triggers"| DataRequest["Server Data Request"]
    SessionDview --> |"triggers"| DataRequest
```

The control panel allows direct navigation by:
- Change number (clnum) - navigate to a specific execution point
- Fork number (forknum) - switch between different execution paths
- Instruction address (iaddr) - jump to where an instruction is executed
- Data address (daddr) - jump to where memory is accessed

Sources: [web/client/controls.js:34-63](), [web/index.html:34-46]()

### 3.2 Keyboard Navigation

QIRA provides extensive keyboard shortcuts for efficient navigation:

| Key | Function |
|-----|----------|
| ↑/↓ | Move to previous/next change |
| ←/→ | Switch between forks |
| j/k | Navigate to previous/next flag |
| z | Zoom out to maximum view |
| g | Go to specific change/address |
| Space | Toggle flat view mode |

These shortcuts allow rapid navigation through the program execution history without requiring mouse interaction.

Sources: [web/client/controls.js:127-245]()

### 3.3 Mouse Interactions

The timeline supports rich mouse interactions:
- Click on timeline to navigate to a specific change
- Drag to select a range for zooming
- Mousewheel on timeline to scroll through the execution
- Right-click on timeline to delete forks

Mouse interactions with the timeline are handled by event listeners that update the session state, which then triggers updates to all visualization components.

Sources: [web/client/vtimeline.js:75-119](), [web/client/controls.js:252-325]()

## 4. Visualization Synchronization

When a user navigates to a specific execution point (clnum), all visualization components update to show the program state at that point:

```mermaid
sequenceDiagram
    participant User
    participant Timeline as Timeline View
    participant Session as Session State
    participant WebSocket as WebSocket Connection
    participant Server as QIRA Server
    participant IDump as Instruction Dump
    participant RegView as Register View
    participant MemView as Memory View

    User->>Timeline: Click on change number (clnum)
    Timeline->>Session: Update Session.clnum
    Session->>WebSocket: emit('getregisters', forknum, clnum)
    Session->>WebSocket: emit('getinstructions', forknum, clnum, start, end)
    Session->>WebSocket: emit('getmemory', forknum, clnum, dview, size)
    
    WebSocket->>Server: Request register data
    Server->>WebSocket: Send register data
    WebSocket->>RegView: Update register display
    
    WebSocket->>Server: Request instruction data
    Server->>WebSocket: Send instruction data
    WebSocket->>IDump: Update instruction display
    
    WebSocket->>Server: Request memory data
    Server->>WebSocket: Send memory data
    WebSocket->>MemView: Update memory display
    
    Timeline->>Timeline: Update current position flag
```

This synchronization ensures that all views display consistent program state for the selected execution point. The session state acts as the central coordination mechanism, with changes to the session triggering appropriate data requests and UI updates.

Sources: [web/client/regmem.js:108-125](), [web/client/idump.js:50-68](), [web/client/vtimeline.js:316-322]()

## 5. Zoom System

The timeline includes a sophisticated zoom system that allows users to focus on specific execution ranges:

```mermaid
flowchart TD
    subgraph "Zoom System"
        CView["Session.cview\n[start_clnum, end_clnum]"]
        Scale["cscale\n(pixels per change)"]
        ZoomControls["Zoom Controls"]
    end

    User -->|"Drag select"| TimelineSelection["Timeline Selection"]
    User -->|"Wheel scroll"| ZoomControls
    User -->|"z key"| ZoomOutMax["Zoom Out Max"]
    
    TimelineSelection --> CView
    ZoomControls --> CView
    ZoomOutMax --> CView
    
    CView --> Scale
    CView --> VTimelineRender["Vertical Timeline Rendering"]
    Scale --> FlagPositions["Flag Positions Calculation"]
```

The zoom system operates by:
1. Maintaining a current view range (cview) in the session state
2. Calculating a scale factor based on the view range and display size
3. Rendering only the execution points within the current view
4. Positioning flags according to the scale factor

This allows users to zoom in on specific execution regions of interest while maintaining context of the overall execution.

Sources: [web/client/vtimeline.js:125-141](), [web/client/controls.js:37-40](), [web/client/compatibility/base.js:123-129]()

## 6. Horizontal Address Line

The horizontal address line (haddrline) provides a visualization of the memory address space:

```mermaid
flowchart LR
    subgraph "Horizontal Address Line"
        HAddrLine["#haddrline Container"]
        PChunks["Memory Page Chunks\n(.pchunks)"]
        PChunk["Individual Pages\n(.pchunk)"]
        HFlag["Address Flags\n(.hflag)"]
    end

    PChunks --> PChunk
    PChunk --> HFlag
    
    subgraph "Memory Types"
        InstructionMem["Instruction Memory\n(.pchunkinstruction)"]
        DataMem["Data Memory\n(.pchunkmemory)"]
    end
    
    User -->|"Click"| PChunk
    PChunk -->|"updates"| SessionDView["Session.dview"]
    User -->|"Right-click"| PChunk
    PChunk -->|"updates"| SessionIAddr["Session.iaddr"]
```

The horizontal address line displays:
- Memory pages as colored chunks based on memory type
- Current instruction address (iaddr) as a flag
- Current data address (daddr) as a flag

This visualization helps users understand the memory layout and navigate to specific memory regions of interest.

Sources: [web/client/haddrline.js:1-121](), [web/qira_types.css:1-42]()

## 7. Timeline-Visualization Integration

The timeline and visualization components are tightly integrated through the session state management system:

```mermaid
flowchart TD
    subgraph "Session State"
        Clnum["clnum\n(Current Change)"]
        Forknum["forknum\n(Current Fork)"]
        IAddr["iaddr\n(Instruction Address)"]
        DAddr["daddr\n(Data Address)"]
        CView["cview\n(Timeline View Range)"]
        DView["dview\n(Memory View Range)"]
    end
    
    Timeline["Timeline View"] -->|"updates"| Clnum
    Timeline -->|"updates"| Forknum
    Timeline -->|"updates"| CView
    
    IDump["Instruction Dump"] -->|"updates"| IAddr
    
    HexDump["Hex Dump"] -->|"updates"| DAddr
    HexDump -->|"updates"| DView
    
    subgraph "Reactive Updates"
        ClnumDeps["Clnum Dependencies"]
        IAddrDeps["IAddr Dependencies"]
        DAddrDeps["DAddr Dependencies"]
    end
    
    Clnum --> ClnumDeps
    IAddr --> IAddrDeps
    DAddr --> DAddrDeps
    
    ClnumDeps -->|"trigger"| RegMemUpdate["Register/Memory Updates"]
    ClnumDeps -->|"trigger"| IDumpUpdate["Instruction Dump Updates"]
    ClnumDeps -->|"trigger"| TimelineUpdate["Timeline Flag Updates"]
    
    IAddrDeps -->|"trigger"| TimelineIFlags["Timeline Instruction Flags"]
    DAddrDeps -->|"trigger"| TimelineDFlags["Timeline Data Flags"]
```

The reactive data flow ensures that all visualization components remain synchronized as the user navigates through the program execution. This integration provides a cohesive experience where changes in one component trigger appropriate updates in other components.

Sources: [web/client/controls.js:34-39](), [web/client/compatibility/base.js:39-44](), [web/client/ui.js:72-126]()

## 8. Implementation Notes

### 8.1 Scale Calculation

The timeline's scaling system determines how change numbers map to pixel positions:

```javascript
function get_cscale() {
  var cview = Session.get("cview");
  if (cview === undefined) return;
  var range = cview[1] - cview[0];
  var box = $("#vtimelinebox");
  if (box.length == 0) return undefined;
  var working_height = box[0].offsetHeight - 100;
  var scale = range/working_height;
  return scale;
}
```

This function calculates pixels per change, allowing the system to position flags and handle mouse interactions accurately.

Sources: [web/client/vtimeline.js:125-141]()

### 8.2 Flag Management

The flag system uses a structured approach to track and visualize markers on the timeline:

```javascript
// Add a flag to the timeline
function add_flag(type, forknum, clnum) {
  var t = [forknum, clnum];
  if (flags[t] !== undefined) flags[t].push(type);
  else flags[t] = [type];
}

// Remove flags of a specific type
function remove_flags(type, forknum) {
  for (arr in flags) {
    var tforknum = fdec(arr.split(",")[0]);
    if (forknum !== undefined && forknum != tforknum) continue;
    var index = flags[arr].indexOf(type);
    while (index != -1) {
      flags[arr].splice(index, 1);
      index = flags[arr].indexOf(type);
    }
    if (flags[arr].length == 0) delete flags[arr];
  }
}
```

This approach allows multiple flag types to be displayed at the same position, with visual differentiation based on color.

Sources: [web/client/vtimeline.js:249-266]()

### 8.3 Navigation History

The system maintains navigation history to support browser back/forward functionality:

```javascript
function push_history(reason, replace) {
  var json = {};
  // Store view states
  json['cview'] = Session.get('cview');
  json['dview'] = Session.get('dview');
  json['sview'] = Session.get('sview');
  json['iview'] = Session.get('iview');

  // Store navigation points
  json['clnum'] = Session.get('clnum');
  json['daddr'] = Session.get('daddr');
  json['iaddr'] = Session.get('iaddr');
  
  if (JSON.stringify(history.state) != JSON.stringify(json)) {
    if (replace == true) {
      history.replaceState(json, "qira", "");
    } else {
      history.pushState(json, "qira", "");
    }
  }
}
```

This allows users to use the browser's back/forward buttons to navigate through their exploration history.

Sources: [web/client/compatibility/base.js:4-26]()

## 9. User Interaction Patterns

The most common user interaction patterns with the timeline and visualization system include:

1. **Temporal navigation**:
   - Clicking on the timeline to jump to a specific change
   - Using keyboard shortcuts (up/down arrows) to move through changes sequentially
   - Using the clnum input field to jump directly to a known change

2. **Code navigation**:
   - Clicking on instruction addresses to jump to their execution
   - Using the j/k keys to navigate between flag points
   - Using the iaddr input to jump to a specific instruction's execution

3. **Memory exploration**:
   - Clicking on memory addresses to view their contents
   - Using the daddr input to jump to a specific memory address
   - Using the horizontal address line to navigate memory space

4. **Contextual exploration**:
   - Zooming in/out to see more/less execution context
   - Switching between forks to compare different execution paths
   - Using keyboard shortcuts for quick navigation between related points

These interaction patterns are supported by the tight integration between timeline and visualization components, providing a seamless exploration experience.

Sources: [web/client/controls.js:252-325](), [web/client/vtimeline.js:75-119]()

---

# Page: Memory and Register Views

# Memory and Register Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira.py](middleware/qira.py)
- [middleware/qira_analysis.py](middleware/qira_analysis.py)
- [middleware/qira_config.py](middleware/qira_config.py)
- [middleware/qira_program.py](middleware/qira_program.py)
- [middleware/qira_webserver.py](middleware/qira_webserver.py)
- [web/client/compatibility/base.js](web/client/compatibility/base.js)
- [web/client/controls.js](web/client/controls.js)
- [web/client/idump.js](web/client/idump.js)
- [web/client/regmem.js](web/client/regmem.js)
- [web/client/strace.js](web/client/strace.js)
- [web/client/vtimeline.js](web/client/vtimeline.js)

</details>



The Memory and Register Views are core components of QIRA's web-based user interface that provide real-time inspection of program memory and CPU registers at specific points in the execution trace. These views enable reverse engineers to analyze the program state, track changes to memory and registers, and understand data flow throughout execution. 

For information about navigating the execution timeline, see [Timeline and Visualization](#3.2).

## Data Flow Architecture

The Memory and Register Views rely on a client-server architecture that fetches data from QIRA's trace database and renders it in the browser.

```mermaid
sequenceDiagram
    participant User
    participant Browser as "Web Browser"
    participant WebServer as "QIRA Web Server"
    participant Trace as "Trace Database"

    User->>Browser: Select change number (clnum)
    Browser->>WebServer: emit('getregisters', forknum, clnum)
    WebServer->>Trace: fetch_registers(clnum)
    Trace->>WebServer: Return register values
    WebServer->>Browser: emit('registers', register_data)
    Browser->>User: Display register values

    User->>Browser: Select memory address (daddr)
    Browser->>WebServer: emit('getmemory', forknum, clnum, daddr, size)
    WebServer->>Trace: fetch_memory(clnum, daddr, size)
    Trace->>WebServer: Return memory contents
    WebServer->>Browser: emit('memory', memory_data)
    Browser->>User: Display memory contents
```

Sources: [middleware/qira_webserver.py:326-333](), [middleware/qira_webserver.py:356-392](), [web/client/regmem.js:108-125]()

## Memory View

The Memory View displays the contents of program memory at a specific address and change number in a hexdump format, showing both hexadecimal and ASCII representations.

### Layout and Features

```mermaid
flowchart TD
    subgraph "Memory View"
        direction TB
        AddressColumn["Address Column"] --> HexColumns["Hexadecimal Columns"]
        HexColumns --> AsciiColumn["ASCII Column"]
        
        subgraph "Hex Data"
            RegularBytes["Regular Bytes"]
            AddressPointers["Address Pointers\n(clickable)"]
        end
        
        subgraph "Indicators"
            RegisterFlags["Register Flags\n(showing which registers\npoint to this memory)"]
            MemoryType["Memory Type\n(code, data, stack, etc.)"]
        end
    end
```

Sources: [web/client/regmem.js:41-104]()

The Memory View features:

1. **Address Column**: Shows the starting address of each row
2. **Hexadecimal Display**: Shows memory contents in hex format
3. **ASCII Display**: Shows printable ASCII characters for the same data
4. **Pointer Recognition**: Automatically identifies and highlights memory values that appear to be addresses
5. **Register Flags**: Small colored flags indicating which registers point to specific memory locations
6. **Endianness Handling**: Supports both little-endian and big-endian representations based on the target architecture

### Implementation

The memory view is implemented through the following process:

1. When a user selects a memory address or the change number changes, the client emits a `getmemory` event to the server
2. The server retrieves the memory state from the trace database via `fetch_memory()`
3. Memory data is formatted and returned to the client with metadata about pointer size and endianness
4. The client renders the memory view as an HTML table, highlighting special values
5. The view is updated with colored flags showing register references to memory

Sources: [middleware/qira_webserver.py:326-333](), [web/client/regmem.js:41-104](), [web/client/regmem.js:108-119]()

## Register View

The Register View displays the state of CPU registers at a specific change number, with visual indicators showing which registers are read or written in subsequent instructions.

### Layout and Features

```mermaid
flowchart TD
    subgraph "Register View"
        direction TB
        RegisterList["Register List"] --> RegisterValues["Register Values"]
        RegisterValues --> RegisterActions["Register Actions\n(read/write indicators)"]
        
        subgraph "Visual Elements"
            ColorCoding["Color Coding\n(each register has\nunique color)"]
            ValueHighlighting["Value Highlighting\n(clickable address values)"]
        end
    end
```

Sources: [web/client/regmem.js:127-153]()

The Register View features:

1. **Register List**: Shows all CPU registers with their names
2. **Current Values**: Displays the current value of each register at the selected change number
3. **Color Coding**: Each register is assigned a unique color for easy tracking
4. **Action Indicators**: Visual indicators showing if a register is read, written, or both in subsequent instructions
5. **Address Highlighting**: Register values that appear to be memory addresses are highlighted and made clickable

### Implementation

The register view implementation follows these steps:

1. When a change number is selected, the client emits a `getregisters` event to the server
2. The server queries the trace database for register values at that change number
3. The server also fetches subsequent changes to determine which registers are read or written next
4. Register data is formatted and sent back to the client
5. The client renders the register view with appropriate colors and indicators

Sources: [middleware/qira_webserver.py:356-392](), [web/client/regmem.js:127-153](), [web/client/regmem.js:121-125]()

## Data Change Display

In addition to the Memory and Register Views, QIRA displays recent memory and register changes in a separate panel, helping users understand what operations just occurred.

```mermaid
flowchart TD
    subgraph "Data Changes Panel"
        direction LR
        ChangeType["Change Type\n(read/write)"] --> Address["Memory/Register Address"]
        Address --> Data["Changed Data"]
        
        subgraph "Change Types"
            MemRead["Memory Read (L)"]
            MemWrite["Memory Write (S)"]
            RegRead["Register Read (R)"]
            RegWrite["Register Write (W)"]
        end
    end
```

Sources: [web/client/regmem.js:155-178]()

## User Interaction Model

The Memory and Register Views provide rich interactive capabilities that allow users to navigate through the program's memory space and execution flow.

```mermaid
flowchart TD
    subgraph "User Interactions"
        direction TB
        
        Memory["Memory View"] <--> Register["Register View"]
        Memory <--> Instruction["Instruction View"]
        Register <--> Instruction
        
        subgraph "Memory Actions"
            ClickMemAddr["Click Memory Address\n→ Navigate to that address"]
            WheelScroll["Mouse Wheel\n→ Scroll memory view"]
            ContextMenu["Right-click Address\n→ Alternative actions"]
        end
        
        subgraph "Register Actions"
            ClickRegValue["Click Register Value\n→ View memory at that address"]
            TrackRegUse["Colored flags show\nwhere registers point to"]
        end
    end
```

Sources: [web/client/controls.js:260-325]()

Key user interactions include:

1. **Clicking on Memory Addresses**: Navigates to that address in memory or instruction view
2. **Clicking on Register Values**: Jumps to the memory address contained in that register
3. **Register Tracking**: Colored flags show where registers point to in memory
4. **Mouse Wheel Navigation**: Scrolls through memory or changes the viewed address
5. **Context Menu Options**: Alternative actions when right-clicking on addresses
6. **Keyboard Navigation**: Various keyboard shortcuts for efficient navigation

Sources: [web/client/controls.js:127-245](), [web/client/regmem.js:30-39]()

## Technical Implementation

### Memory View Implementation

The memory view retrieves data through these key functions:

1. In the client, the `getmemory` event is emitted periodically:

```javascript
Deps.autorun(function() {
  var forknum = Session.get("forknum");
  var daddr = Session.get('daddr');
  var dview = Session.get('dview');
  var clnum = Session.get('clnum');
  if (dview == undefined) {
    $('#hexdump').empty();
  } else {
    var size = get_size("#hexdump");
    stream.emit('getmemory', forknum, clnum-1, dview, size*0x10);
  }
});
```

2. The server handles this event through the `getmemory` function, which fetches memory from the trace:

```python
@socketio.on('getmemory', namespace='/qira')
@socket_method
def getmemory(forknum, clnum, address, ln):
  trace = program.traces[forknum]
  address = fhex(address)
  dat = trace.fetch_memory(clnum, address, ln)
  ret = {'address': ghex(address), 'len': ln, 'dat': dat, 
         'is_big_endian': program.tregs[2], 'ptrsize': program.tregs[1]}
  emit('memory', ret)
```

3. The client renders the memory view when it receives the data:

```javascript
function on_memory(msg) {
  // Render hexdump table with address, hex data, and ASCII views
  var html = "<table class='fill'>..."; // Generated HTML
  $("#hexdump")[0].innerHTML = html;
  redraw_reg_flags();
  rehighlight();
  replace_names();
}
```

Sources: [web/client/regmem.js:41-104](), [web/client/regmem.js:108-119](), [middleware/qira_webserver.py:326-333]()

### Register View Implementation

The register view follows a similar pattern:

1. The client requests register data:

```javascript
Deps.autorun(function() {
  var forknum = Session.get("forknum");
  var clnum = Session.get('clnum');
  stream.emit('getregisters', forknum, clnum-1);
});
```

2. The server fetches and processes register data:

```python
@socketio.on('getregisters', namespace='/qira')
@socket_method
def getregisters(forknum, clnum):
  trace = program.traces[forknum]
  ret = []
  REGS = program.tregs[0]
  REGSIZE = program.tregs[1]
  
  # Fetch registers and determine read/write actions
  cls = trace.db.fetch_changes_by_clnum(clnum+1, 50)
  regs = trace.db.fetch_registers(clnum)
  
  # Process each register
  for i in range(0, len(REGS)):
    if REGS[i] == None:
      continue
    # Build register entry with read/write indicators
    rret = {"name": REGS[i], "address": i*REGSIZE, 
            "value": ghex(regs[i]), "size": REGSIZE, "regactions": ""}
    # Determine register actions (read/write)
    # ...
    ret.append(rret)
  
  emit('registers', ret)
```

3. The client renders the register view:

```javascript
function on_registers(msg) {
  current_regs = msg;
  redraw_reg_flags();
  
  var regviewer = "";
  for (i in msg) {
    var r = msg[i];
    // Generate HTML for each register
    regviewer += '<div class="reg '+r.regactions+'">'+
        '<div class="register data data_'+hex(r.address)+'" id="data_'+hex(r.address)+
        '" style="color:'+regcolors[r.num]+'">'+r.display_name+': </div>'+
        '<span class="'+exclass+'">'+r.value+'</span>'+
      '</div>';
  }
  $('#regviewer').html(regviewer);
  rehighlight();
  replace_names();
}
```

Sources: [web/client/regmem.js:127-153](), [web/client/regmem.js:121-125](), [middleware/qira_webserver.py:356-392]()

## Integration with Other Views

The Memory and Register Views integrate closely with other QIRA components:

| View | Integration with Memory/Register Views |
|------|----------------------------------------|
| Timeline View | Changing the current change number (clnum) updates both Memory and Register Views |
| Instruction View | Clicking an address in Memory/Register Views updates the instruction view |
| Change History | Memory writes and register changes are highlighted in both views |
| Static Analysis | Function names and comments are displayed alongside raw memory data |

Sources: [web/client/controls.js:34-40](), [web/client/controls.js:260-325]()

## Architecture Support

QIRA supports memory and register viewing across multiple architectures:

| Architecture | Register Set | Endianness | Pointer Size |
|--------------|--------------|------------|--------------|
| x86 (32-bit) | X86REGS | Little | 4 bytes |
| x86-64 (64-bit) | X64REGS | Little | 8 bytes |
| ARM | ARMREGS | Configurable | 4 bytes |
| AARCH64 | AARCH64REGS | Configurable | 8 bytes |
| MIPS | MIPSREGS | Configurable | 4 bytes |
| PowerPC | PPCREGS | Big | 4 bytes |

Architecture-specific details like register names, endianness, and pointer size are handled automatically by the QIRA system.

Sources: [middleware/qira_program.py:138-183]()

## Summary

The Memory and Register Views are essential components of QIRA that provide detailed insight into program state at any point in execution. They offer:

1. Real-time inspection of memory and register contents
2. Visual tracking of data changes
3. Navigation through memory and execution flow
4. Integration with other analysis views
5. Support for multiple computer architectures

These views form the foundation of QIRA's interactive debugging capabilities, allowing analysts to understand program behavior by directly observing the machine state throughout execution.

---

# Page: Static Analysis

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira_webstatic.py](middleware/qira_webstatic.py)
- [static2/loader.py](static2/loader.py)
- [static2/model.py](static2/model.py)
- [static2/static2.py](static2/static2.py)
- [static2/testing.py](static2/testing.py)
- [tests_auto/autogen.py](tests_auto/autogen.py)
- [web/client/compatibility/highlight.js](web/client/compatibility/highlight.js)
- [web/client/static/static.js](web/client/static/static.js)
- [web/qira_new.css](web/qira_new.css)

</details>



The static analysis system in QIRA provides binary code analysis capabilities that complement its dynamic analysis features. This page documents the architecture, data model, and key components of QIRA's static analysis subsystem, which enables code understanding without execution through function identification, basic block analysis, and address tagging.

For information about using static analysis results in the QIRA UI, see [User Interface](#3) and [Memory and Register Views](#3.3). For information about IDA Pro integration, see [IDA Integration](#6).

## Static Analysis Architecture

The static analysis system consists of several key components that work together to analyze binary files:

```mermaid
flowchart TD
    subgraph "Static Analysis System"
    Binary["Binary File"] --> Static["Static Class"]
    Static --> Tags["Tags System"]
    Static --> Functions["Function Analysis"]
    Static --> Blocks["Basic Block Analysis"]
    Static --> Memory["Memory Model"]
    
    Loader["Loader Module"] --> Static
    Analyzer["Analyzer Module"] --> Static
    
    Tags --> WebInterface["Web Interface"]
    Functions --> WebInterface
    Blocks --> WebInterface
    end
    
    WebInterface --> CFG["Control Flow Graph"]
    WebInterface --> FunctionList["Function List"]
    WebInterface --> TagDisplay["Address Tags Display"]
    
    IDAPlugin["IDA Plugin"] <--> Static
```

The static analysis system processes binary files to identify functions, analyze basic blocks, and tag addresses with metadata. This information is stored in a tag database and made available to QIRA's web UI, which displays it as control flow graphs, function lists, and address-specific information.

Sources: [static2/static2.py:48-107](), [middleware/qira_webstatic.py:24-43]()

## Static Class

The core of the static analysis system is the `Static` class, which serves as the main interface for all static analysis operations. It manages tags, functions, blocks, and memory, and coordinates the loading and analysis of binary files.

```mermaid
classDiagram
    class Static {
        +tags
        +global_tags
        +base_memory
        +path
        +rnames
        +__init__(path, debug)
        +process()
        +set_name(address, name)
        +get_address_by_name(name)
        +get_tags(filt, addresses)
        +memory(address, ln)
        +add_memory_chunk(address, dat)
    }
    
    Static --> Tags : manages
    Static --> Function : contains
    Static --> Block : contains
    Static --> "Memory Chunks" : contains
    
    class Tags {
        +backing
        +static
        +address
        +__getitem__(tag)
        +__setitem__(tag, val)
        +todict()
    }
    
    class Function {
        +start
        +blocks
        +abi
        +nargs
        +add_block(block)
    }
    
    class Block {
        +addresses
        +start()
        +end()
        +add(address)
    }
```

The `Static` class creates and manages a comprehensive metadata repository for a binary, allowing various components to query and manipulate static analysis results.

Sources: [static2/static2.py:48-97](), [static2/model.py:469-502]()

## Tags System

The tags system is a flexible key-value store that associates metadata with memory addresses. It's the foundation of QIRA's static analysis, storing information like instruction bytes, names, comments, and cross-references.

### Common Tag Types

| Tag Name | Description | Example |
|----------|-------------|---------|
| `name` | Function or variable name | `"main"` |
| `comment` | User or generated comment | `"allocates memory"` |
| `instruction` | Disassembled instruction | `"mov eax, 0x1"` |
| `len` | Number of bytes in this item | `4` |
| `type` | Type of data at address | `"instruction"`, `"data"`, `"string"` |
| `arch` | Architecture of instruction | `"x86-64"` |
| `crefs` | Code cross-references | Set of addresses |
| `function` | Function object if address is a function start | Function object |

Tags can be queried by type and address, allowing efficient lookup of specific metadata.

```mermaid
flowchart LR
    subgraph "Tags System"
    Address["Memory Address"] --> Tags["Tags Object"]
    Tags --> Name["name: 'main'"]
    Tags --> Comment["comment: 'entry point'"]
    Tags --> Type["type: 'instruction'"]
    Tags --> Instruction["instruction: 'push rbp'"]
    Tags --> Length["len: 1"]
    Tags --> Refs["crefs: [0x401020, 0x401030]"]
    end
```

Sources: [static2/static2.py:16-29](), [static2/model.py:503-552](), [middleware/qira_webstatic.py:40-67]()

## Function and Block Analysis

QIRA's static analysis identifies functions and breaks them down into basic blocks to understand program structure and control flow.

### Function Analysis

Functions are identified through various heuristics, including:
- Symbol information from the binary
- Entry point analysis
- Control flow patterns
- Call instruction targets

Each identified function is stored as a `Function` object with:
- Start address
- Set of basic blocks
- Calling convention (ABI)
- Number of arguments

### Basic Block Analysis

A basic block is a sequence of instructions with:
- One entry point (the first instruction)
- One exit point (the last instruction)
- No branching except at the end

Basic blocks are connected by control flow edges, which can be:
- Unconditional jumps
- Conditional jumps
- Function calls
- Implicit fall-through to the next instruction

```mermaid
flowchart TD
    subgraph "Function Analysis"
    direction LR
    Binary["Binary File"] --> Analyzer["Analyzer"]
    Analyzer --> FunctionDetection["Function Detection"]
    FunctionDetection --> FunctionObjects["Function Objects"]
    FunctionObjects --> BlockAnalysis["Basic Block Analysis"]
    BlockAnalysis --> CFG["Control Flow Graph"]
    end
    
    subgraph "Basic Block Structure"
    direction TB
    Block1["Block: 0x400500"] --> |"unconditional"| Block2["Block: 0x400510"]
    Block1 --> |"conditional"| Block3["Block: 0x400530"]
    Block2 --> |"call"| Block4["Block: 0x400600"]
    Block2 --> |"implicit"| Block5["Block: 0x400520"]
    end
```

The resulting control flow information is used to visualize the program structure in the web UI and helps with understanding program logic.

Sources: [static2/model.py:469-502](), [static2/static2.py:236-266]()

## Instruction Analysis

QIRA's static analysis disassembles binary code into instructions, which are analyzed to determine:
- Instruction type (arithmetic, jump, call, etc.)
- Affected registers (read/write)
- Memory accesses
- Control flow destinations

QIRA uses Capstone as its disassembly engine, supporting multiple architectures:
- x86 and x86-64
- ARM and Thumb
- AArch64
- MIPS and MIPSEL
- PowerPC

Each instruction is stored with its address, bytes, disassembled text, and analysis results. This information is used for code navigation, cross-referencing, and visualization.

```mermaid
flowchart LR
    subgraph "Instruction Analysis"
    Memory["Binary Memory"] --> Disasm["Disassembler (Capstone)"]
    Disasm --> Instruction["Instruction Object"]
    Instruction --> Type["Instruction Type"]
    Instruction --> Registers["Register Access"]
    Instruction --> MemAccess["Memory Access"]
    Instruction --> Destinations["Control Flow Destinations"]
    end
```

Sources: [static2/model.py:16-457]()

## Memory Model

The static analysis system maintains a memory model that represents the binary's memory space. This model:
- Stores memory contents loaded from the binary
- Maps virtual addresses to byte values
- Supports reading arbitrary memory regions
- Associates metadata with memory addresses via tags

Memory chunks are loaded from the binary's segments and sections, preserving the original memory layout. This allows for accurate analysis of memory references and data structures.

```mermaid
flowchart LR
    subgraph "Memory Model"
    Binary["Binary File"] --> Segments["ELF Segments"]
    Segments --> MemoryChunks["Memory Chunks"]
    MemoryChunks --> AddressSpace["Address Space"]
    AddressSpace --> Reads["Memory Reads"]
    end
```

Sources: [static2/static2.py:202-234](), [static2/loader.py:1-97]()

## Web UI Integration

Static analysis results are visualized in QIRA's web UI, providing several views:

### Flat View
A linear view of instructions and data, suitable for browsing code sequentially.

### Function View
A graph view showing the function's basic blocks and control flow, suitable for understanding program logic.

### Tag Display
Shows tags associated with addresses, such as names, comments, and cross-references.

The web UI can also modify static analysis data, allowing users to:
- Add or edit names and comments
- Mark memory regions as code, data, or strings
- Create or modify functions

```mermaid
flowchart TD
    subgraph "Static Analysis UI Integration"
    Static["Static Analysis"] --> WebServer["Web Server"]
    WebServer --> WebSocket["WebSocket API"]
    WebSocket --> Views["UI Views"]
    Views --> FlatView["Flat View"]
    Views --> FunctionView["Function View"]
    Views --> TagView["Tag Display"]
    end
```

Sources: [middleware/qira_webstatic.py:100-214](), [web/client/static/static.js:1-142]()

## Static Analysis Testing

QIRA includes a testing framework for evaluating static analysis quality, particularly function detection accuracy:

1. The testing module compares statically detected functions against debug information (DWARF)
2. It supports testing across multiple architectures and binary types
3. It provides metrics on how many functions were correctly identified
4. It helps identify areas where static analysis can be improved

This testing framework ensures that QIRA's static analysis works reliably across different binaries and architectures.

Sources: [static2/testing.py:42-147]()

## Interaction with Other QIRA Components

The static analysis system interacts with other QIRA components:

### Interaction with Trace Database
- Static analysis provides context for dynamic trace data
- Function boundaries help organize trace events
- Basic blocks help visualize program flow during execution

### Interaction with Web UI
- Static analysis results are visualized in the web UI
- Users can navigate code using static analysis information
- Static and dynamic views are synchronized

### Interaction with IDA Plugin
- Static analysis data can be exported to IDA Pro
- IDA Pro analysis can be imported into QIRA
- Comments and names can be synchronized between the two tools

Sources: [middleware/qira_webstatic.py:24-95]()

## Limitations and Future Work

While QIRA's static analysis provides valuable insights, it has some limitations:

1. More advanced static analysis techniques (symbolic execution, taint analysis) are not currently implemented
2. Function signature recovery is limited
3. Type information recovery is minimal

Future work could include:
- More sophisticated function detection algorithms
- Better type recovery
- Enhanced integration with dynamic analysis
- Support for more binary formats

Sources: [static2/static2.py:1-16]()

---

# Page: Static Analysis Model

# Static Analysis Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira_webstatic.py](middleware/qira_webstatic.py)
- [static2/model.py](static2/model.py)
- [web/client/compatibility/highlight.js](web/client/compatibility/highlight.js)
- [web/client/static/static.js](web/client/static/static.js)
- [web/qira_new.css](web/qira_new.css)

</details>



## Purpose and Scope

This document describes the data model used for static analysis in QIRA. The static analysis model provides a structured representation of binary code, including functions, basic blocks, instructions, and associated metadata. This model powers the static view in the web UI and supports functionality like control flow graph visualization, function detection, and memory analysis.

For detailed information about how functions and blocks are identified and analyzed, see [Function and Block Analysis](#4.2).

## Core Data Structures

The static analysis system is built around four primary data structures: Tags, Functions, Blocks, and Instructions. These structures work together to represent the program's structure and provide context for dynamic analysis.

```mermaid
classDiagram
    class Tags {
        +backing: dict
        +static: StaticAnalyzer
        +address: int
        +todict()
        +__contains__(tag)
        +__getitem__(tag)
        +__setitem__(tag, val)
    }
    
    class Function {
        +start: int
        +blocks: set
        +abi: str
        +nargs: int
        +add_block(block)
        +update_abi(abi)
    }
    
    class Block {
        +addresses: set
        +start()
        +end()
        +add(address)
    }
    
    class Instruction {
        +size()
        +dests()
        +is_jump()
        +is_call()
        +is_ret()
        +is_ending()
    }
    
    class DESTTYPE {
        +none: 0
        +cjump: 1
        +jump: 2
        +call: 3
        +implicit: 4
    }
    
    class ABITYPE {
        +UNKNOWN
        +X86_CDECL
        +X86_FASTCALL
        +X86_BFASTCALL
        +X64_WIN
        +X64_SYSV
        +ARM_STD
    }
    
    Instruction <-- CsInsn
    Instruction <-- BapInsn
    Function o-- Block
    Tags --> Instruction
    Instruction --> DESTTYPE
    Function --> ABITYPE
```

Sources: [static2/model.py:7-21](), [static2/model.py:469-483](), [static2/model.py:485-501](), [static2/model.py:503-552](), [static2/model.py:9-14](), [static2/model.py:460-467]()

### Tags

The Tags class serves as a flexible metadata container for memory addresses. It stores attributes of addresses, such as instruction data, names, comments, or data types.

```mermaid
flowchart TD
    Address["Address"] --> Tags["Tags Object"]
    Tags --> Backing["Backing Dictionary"]
    
    Backing --> Name["name: string"]
    Backing --> Comment["comment: string"]
    Backing --> Instruction["instruction: Instruction"]
    Backing --> Type["type: string"]
    Backing --> Length["len: int"]
    Backing --> Crefs["crefs: set"]
    Backing --> Xrefs["xrefs: set"]
    
    Tags --> StaticAnalyzer["StaticAnalyzer Object"]
    StaticAnalyzer --> GlobalTags["global_tags dictionary"]
```

Key features of the Tags class:
- Dictionary-like interface for accessing and setting metadata
- Lazy initialization of instruction data when accessed
- Automatic handling of references (crefs, xrefs)
- Special handling for name tags to ensure uniqueness

Sources: [static2/model.py:503-552]()

### Function

The Function class represents a function detected within the binary. It contains:
- The start address of the function
- A set of basic blocks that make up the function
- ABI information (calling convention)
- The number of arguments

Sources: [static2/model.py:469-483]()

### Block

The Block class represents a basic block - a sequence of instructions with a single entry point and a single exit point (except for the final instruction). Key attributes:
- A set of instruction addresses contained in the block
- Methods to determine the start and end addresses of the block

Sources: [static2/model.py:485-501]()

### Instruction

The Instruction base class defines the interface for disassembled instructions. QIRA implements two concrete instruction classes:

1. **CsInsn**: Uses the Capstone disassembly engine
2. **BapInsn**: Uses the Binary Analysis Platform (BAP)

Both implementations share a common interface for analyzing instruction properties and determining control flow.

Sources: [static2/model.py:16-18](), [static2/model.py:20-134](), [static2/model.py:152-457]()

## Destination Types

The `DESTTYPE` enumeration classifies the different ways control can transfer from one instruction to another:

| Type | Value | Description |
|------|-------|-------------|
| none | 0 | No destination |
| cjump | 1 | Conditional jump |
| jump | 2 | Unconditional jump |
| call | 3 | Function call |
| implicit | 4 | Implicit fall-through to next instruction |

This classification is used to build control flow graphs and analyze function boundaries.

Sources: [static2/model.py:9-14]()

## Instruction Model

The Instruction model is the core of the static analysis system. It provides information about:

1. Instruction size and bytes
2. Control flow destinations
3. Register reads and writes
4. Instruction type classification (call, jump, return)

```mermaid
flowchart LR
    Raw["Raw Bytes"] --> Disassembler["Disassembler\n(Capstone/BAP)"]
    Disassembler --> Instruction["Instruction Object"]
    
    Instruction --> Size["size()"]
    Instruction --> Dests["dests()\nControl Flow Targets"]
    Instruction --> Props["Properties\nis_jump()\nis_call()\nis_ret()"]
    Instruction --> Regs["Register Access\nregs_read\nregs_write"]
    
    Dests --> DestAddr["Destination Address"]
    Dests --> DestType["Destination Type\n(DESTTYPE)"]
```

The `dests()` method returns a list of tuples containing target addresses and their destination types, which is essential for building control flow graphs.

Sources: [static2/model.py:152-457](), [static2/model.py:20-134]()

### Architecture Support

The instruction model supports multiple architectures through architecture-specific instruction decoding:

| Architecture | Mode | Implementation |
|--------------|------|---------------|
| x86 | 32-bit | Capstone |
| x86-64 | 64-bit | Capstone |
| ARM | ARM mode | Capstone |
| ARM | Thumb mode | Capstone |
| AArch64 | - | Capstone |
| PPC | 32-bit, big-endian | Capstone |
| MIPS | 32-bit, big-endian | Capstone |
| MIPS | 32-bit, little-endian | Capstone |

Architecture-specific logic is used to determine instruction properties like whether an instruction is a jump, call, or return.

Sources: [static2/model.py:154-175](), [static2/model.py:183-214](), [static2/model.py:235-251]()

## Static Analysis Integration Flow

The static analysis model integrates with the rest of QIRA through several interface points:

```mermaid
sequenceDiagram
    participant WebUI as "Web UI"
    participant WebServer as "QIRA Web Server"
    participant Static as "Static Analyzer"
    participant Program as "Program Object"
    
    WebUI->>WebServer: getstaticview(address, flat, range)
    WebServer->>Static: Query[address]['function']
    
    alt Address is a function and flat=false
        Static->>Static: Analyze function blocks
        Static->>Program: Get instruction bytes
        Program->>Static: Return memory data
        Static->>WebServer: Return blocks with instructions
        WebServer->>WebUI: emit('function', {blocks})
        WebUI->>WebUI: Render control flow graph
    else
        Static->>Program: Get memory around address
        Program->>Static: Return memory data
        Static->>WebServer: Return flat memory view
        WebServer->>WebUI: emit('flat', memory_data)
        WebUI->>WebUI: Render linear view
    end
    
    WebUI->>WebServer: make(type, address)
    WebServer->>Static: analyzer.make_function_at(address)
    Static->>Static: Create function at address
```

This flow shows how user interactions in the web UI trigger static analysis operations and how the results are returned to update the display.

Sources: [middleware/qira_webstatic.py:100-214]()

## Tags Access in Web UI

The web UI accesses tag information from the static analysis model for display:

```mermaid
sequenceDiagram
    participant WebUI as "Web UI"
    participant WebServer as "QIRA Web Server"
    participant Static as "Static Model"
    
    WebUI->>WebServer: gettagss([address])
    WebServer->>Static: program.static[address].todict()
    Static->>WebServer: Tags as dictionary
    WebServer->>WebUI: JSON response
    
    WebUI->>WebServer: getnames([addresses])
    WebServer->>Static: get_tags(['name'], addresses)
    Static->>WebServer: Names dictionary
    WebServer->>WebUI: emit('names', names)
    
    WebUI->>WebServer: settags({addr: {tag: value}})
    WebServer->>Static: program.static[addr][tag] = value
```

The web interface displays this tag information in various views, including the instruction dump, memory view, and static analysis view.

Sources: [middleware/qira_webstatic.py:26-83](), [web/client/static/static.js:36-48](), [web/client/compatibility/highlight.js:116-141]()

## Static View Rendering

The static analysis model drives two primary views in the web UI:

1. **Flat View**: A linear display of instructions and data
2. **Function View**: A control flow graph showing basic blocks and their connections

When rendering the function view, the system:
1. Creates a graph representation of the basic blocks
2. Adds edges based on the destination types from the last instruction in each block
3. Uses color coding to represent different control flow types

The flat view is simpler, showing a linear sequence of instructions and data around a specified address.

Sources: [web/client/static/static.js:84-140](), [middleware/qira_webstatic.py:100-174]()

## Relationships with Other Components

The static analysis model interacts with several other components of QIRA:

1. **Core Program Object**: Provides memory access for instruction disassembly
2. **Web UI**: Consumes the static analysis data for visualization
3. **Dynamic Analysis**: Uses tags and function information to provide context for execution traces
4. **IDA Plugin**: Exchanges static analysis information with IDA Pro

The model enables QIRA to bridge static and dynamic analysis, providing context for the trace data and helping users understand program structure.

---

# Page: Function and Block Analysis

# Function and Block Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira_webstatic.py](middleware/qira_webstatic.py)
- [static2/loader.py](static2/loader.py)
- [static2/model.py](static2/model.py)
- [static2/static2.py](static2/static2.py)
- [static2/testing.py](static2/testing.py)
- [tests_auto/autogen.py](tests_auto/autogen.py)
- [web/client/compatibility/highlight.js](web/client/compatibility/highlight.js)
- [web/client/static/static.js](web/client/static/static.js)
- [web/qira_new.css](web/qira_new.css)

</details>



## Purpose and Scope

This documentation covers QIRA's static analysis capabilities for function and basic block identification and analysis. This crucial subsystem enables QIRA to understand program structure without executing code, providing context for dynamic analysis results. For information about the overall static analysis model used in QIRA, see [Static Analysis Model](#4.1).

## Overview

Function and Block Analysis is responsible for:

1. Identifying functions within binaries across multiple architectures
2. Detecting basic blocks (sequences of instructions with single entry/exit points)
3. Analyzing control flow between blocks
4. Providing data structures for representing these program elements

This system forms a foundation for both static and dynamic analysis, enabling QIRA to display meaningful structural information in the web UI.

Sources: [static2/static2.py:46-47](), [static2/static2.py:237-238]()

## Data Model

The Function and Block Analysis module uses three primary data structures to represent program structure:

### Function Model

A `Function` is represented as a collection of basic blocks with a defined entry point:

```mermaid
classDiagram
    class Function {
        +start: address
        +blocks: set[Block]
        +abi: string
        +nargs: integer
        +add_block(block)
        +update_abi(abi)
    }
    
    class Block {
        -__start__: address
        +addresses: set[address]
        +start(): address
        +end(): address
        +add(address)
    }
    
    Function "1" --> "*" Block: contains
```

Functions store:
- Starting address
- Set of constituent blocks
- ABI (Application Binary Interface) information
- Number of arguments (when determinable)

Sources: [static2/model.py:469-483]()

### Basic Block Model

A `Block` represents a sequence of instructions with a single entry and exit point:

```mermaid
classDiagram
    class Block {
        -__start__: address
        +addresses: set[address]
        +start(): address
        +end(): address
        +add(address)
    }
```

The `Block` class:
- Tracks all instruction addresses within the block
- Provides methods to find the start and end address
- Is self-contained (no internal jumps)

Sources: [static2/model.py:485-501]()

### Instruction Model

`Instruction` is implemented by `CsInsn` (Capstone Instruction) and provides analysis capabilities:

```mermaid
classDiagram
    class CsInsn {
        +raw: bytes
        +address: address
        +arch: string
        +decoded: boolean
        +regs_read: list
        +regs_write: list
        +dtype: DESTTYPE
        +is_jump(): boolean
        +is_ret(): boolean
        +is_call(): boolean  
        +is_ending(): boolean
        +is_conditional(): boolean
        +code_follows(): boolean
        +size(): integer
        +dests(): list[tuple]
    }
    
    class DESTTYPE {
        +none: 0
        +cjump: 1
        +jump: 2
        +call: 3
        +implicit: 4
    }
    
    CsInsn -- DESTTYPE: uses
```

The instruction model provides crucial functionality for block analysis:
- Determining if an instruction ends a block (`is_ending()`)
- Identifying possible destination addresses (`dests()`)
- Classifying instruction types (jumps, calls, returns)

Sources: [static2/model.py:150-457](), [static2/model.py:9-15]()

## Function Detection Process

Function detection in QIRA analyzes both static program information and dynamic execution traces.

```mermaid
flowchart TD
    subgraph "Function Detection Process"
        Start["Binary Program"] --> LoadSymbols["Load Symbol Names\nfrom Binary"]
        LoadSymbols --> IdentifyEntryPoints["Identify Entry Points\n(main, symbols, exports)"]
        IdentifyEntryPoints --> AnalyzeFunctions["analyze_functions()\nStatic Function Analysis"]
        AnalyzeFunctions --> CreateBlocks["Create Basic Blocks"]
        CreateBlocks --> BuildCFG["Build Control Flow Graphs"]
        BuildCFG --> StoreData["Store in Function/Block\nCollections"]
    end
    
    StoreData --> GlobalTags["static.global_tags['functions']\nstatic.global_tags['blocks']"]
    
    subgraph "Function Structure Analysis"
        IdentifyABI["Identify Function ABI"]
        IdentifyArgs["Identify Argument Count"]
    end
    
    StoreData --> IdentifyABI
    IdentifyABI --> IdentifyArgs
```

When QIRA processes a binary, it:
1. Uses library symbols as function entry points
2. Analyzes code for function patterns
3. Constructs basic blocks by following code flow
4. Organizes blocks into function structures
5. Stores functions in `static.global_tags['functions']`

Sources: [static2/static2.py:63-64](), [static2/static2.py:237-238]()

## Basic Block Analysis

Basic block detection analyzes instruction sequences to identify code chunks with single entry and exit points.

```mermaid
flowchart TD
    subgraph "Basic Block Detection"
        Instruction["Instruction Analysis"] --> CheckJump["Check if Instruction\nEnds Block"]
        CheckJump -- "Yes (is_ending() == True)" --> EndBlock["End Current Block"]
        CheckJump -- "No" --> AddToBlock["Add to Current Block"]
        EndBlock --> Destinations["Get Destination Addresses\nvia dests()"]
        Destinations --> NewBlocks["Create New Blocks\nat Destinations"]
    end
    
    subgraph "Block Classification"
        Branch["Branch Blocks\n(Conditional)"]
        Jump["Jump Blocks\n(Unconditional)"]
        Call["Call Blocks"]
        Return["Return Blocks"]
        Fall["Fall-through Blocks"]
    end
    
    EndBlock --> Branch
    EndBlock --> Jump
    EndBlock --> Call
    EndBlock --> Return
    EndBlock --> Fall
```

The block analysis:
1. Processes instructions sequentially from entry points
2. Creates a new block when encountering a control flow instruction
3. Records block start, end, and contained instructions
4. Analyzes relationships between blocks

Sources: [static2/model.py:261-262](), [static2/model.py:449-456]()

## Integration with Web UI

The Function and Block Analysis data is visualized in the web UI as control flow graphs.

```mermaid
sequenceDiagram
    participant WebUI as "Web UI"
    participant WebServer as "Web Server"
    participant Static as "Static Analysis"
    participant Graph as "Control Flow Graph"
    
    WebUI->>WebServer: getstaticview(address)
    WebServer->>Static: Is address a function?
    
    alt Is a function
        Static->>WebServer: Return function blocks
        WebServer->>WebUI: emit('function', blocks)
        WebUI->>Graph: Create control flow graph
        Graph->>WebUI: Display function structure
    else Not a function
        Static->>WebServer: Return flat view
        WebServer->>WebUI: emit('flat', instructions)
        WebUI->>WebUI: Display linear disassembly
    end
```

The web UI:
1. Requests function data for an address via `getstaticview`
2. Renders a control flow graph for functions
3. Shows a flat disassembly for non-function code
4. Color-codes block relationships based on destination type

Sources: [middleware/qira_webstatic.py:101-174](), [web/client/static/static.js:100-140]()

## Multi-Architecture Support

Function and Block Analysis supports multiple architectures through architecture-specific instruction parsing.

| Architecture | Supported Features | Jump Detection | Call Detection |
|--------------|-------------------|----------------|---------------|
| x86          | Full              | `jmp`, conditional jumps | `call` |
| x86-64       | Full              | `jmp`, conditional jumps | `call` |
| ARM          | Full              | `b`, `bx`, conditional branches | `bl*` instructions |
| Thumb        | Full              | `b`, conditional branches | `bl*` instructions |
| AArch64      | Full              | `b`, `cbz`, etc. | `bl` instructions |
| PPC          | Basic             | `b*` instructions | `bl*` instructions |
| MIPS         | Basic             | `j`, `jr`, `b*` | `jal*` instructions |

The architecture-specific parsing:
1. Uses appropriate disassemblers (Capstone)
2. Identifies architecture-specific control flow instructions
3. Handles different calling conventions

Sources: [static2/model.py:158-215](), [static2/model.py:234-256]()

## Manual Function Creation

Users can manually define functions through the web UI when automatic detection fails.

```mermaid
sequenceDiagram
    participant User as "User"
    participant WebUI as "Web UI"
    participant Server as "Web Server"
    participant Analyzer as "Static Analyzer"
    
    User->>WebUI: Right-click address
    User->>WebUI: Select "Make Function"
    WebUI->>Server: emit('make', 'function', address)
    Server->>Analyzer: make_function_at(address)
    Analyzer->>Analyzer: Create function structure
    Analyzer-->>WebUI: Update UI
```

The feature allows:
1. Creating functions at arbitrary addresses
2. Overriding automatic detection
3. Improving analysis of obfuscated code

Sources: [middleware/qira_webstatic.py:176-184]()

## Storage and Representation

Function and block data is stored in the Static class's tags system:

```mermaid
flowchart TD
    Static["Static Object"] --> GlobalTags["global_tags"]
    GlobalTags --> Functions["'functions': set()"]
    GlobalTags --> Blocks["'blocks': set()"]
    
    Static --> AddressTags["Address-specific tags"]
    AddressTags --> FunctionTag["'function': Function object"]
    AddressTags --> InstructionTag["'instruction': Instruction object"]
    AddressTags --> LenTag["'len': instruction length"]
    AddressTags --> TypeTag["'type': 'instruction'"]
    AddressTags --> NameTag["'name': function name"]
```

The tag system:
1. Associates metadata with specific addresses
2. Provides global collections of functions and blocks
3. Links blocks to their parent functions
4. Supports querying by address or tag type

Sources: [static2/static2.py:52-65](), [static2/model.py:503-552]()

## Testing and Evaluation

QIRA includes testing tools for Function and Block Analysis to validate detection accuracy.

The testing framework:
1. Compares detected functions with DWARF debug information
2. Reports detection success rates
3. Supports multiple architectures and compiler options
4. Helps evaluate analyzer improvements

Sources: [static2/testing.py:42-52](), [static2/testing.py:105-131]()

## Usage Example

Here is a typical workflow for using Function and Block Analysis:

1. Load a binary into QIRA
2. Wait for automatic function detection (runs on startup)
3. View function structures in the web UI
4. Create or correct functions manually if needed
5. Navigate program structure through the function view

The web interface shows:
- Function boundaries and names
- Control flow between basic blocks
- Instruction details within blocks
- Cross-references between functions

Sources: [static2/static2.py:244-267](), [web/client/static/static.js:100-140]()

---

# Page: Tracer Implementations

# Tracer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tracers/pin/.gitignore](tracers/pin/.gitignore)
- [tracers/pin/makefile](tracers/pin/makefile)
- [tracers/pin/qirapin.cpp](tracers/pin/qirapin.cpp)
- [tracers/pin/strace/gen_tables.py](tracers/pin/strace/gen_tables.py)
- [tracers/pin/strace/osx_gen.py](tracers/pin/strace/osx_gen.py)
- [tracers/pin/strace/osx_syscalls.h](tracers/pin/strace/osx_syscalls.h)
- [tracers/pin/strace/syscallents_32.h](tracers/pin/strace/syscallents_32.h)
- [tracers/pin/strace/syscallents_64.h](tracers/pin/strace/syscallents_64.h)
- [tracers/pin_build.sh](tracers/pin_build.sh)
- [tracers/qemu_build.sh](tracers/qemu_build.sh)

</details>



This page documents the tracer backends used by QIRA (QEMU Interactive Runtime Analyser) to collect runtime information from target programs. Tracers are responsible for executing binaries while recording execution details such as instructions, memory access, register values, and system calls. QIRA currently supports two main tracing backends: QEMU and PIN.

## Overview

Tracers form a critical component of QIRA's architecture, serving as the foundation for all dynamic analysis capabilities. They execute the target binary in a controlled environment, capturing detailed execution information that is stored in QIRA's trace database for later analysis and visualization.

```mermaid
flowchart TD
    subgraph "Tracer Selection"
        Binary["Target Binary"]
        Platform["Platform Detection"]
        Binary --> Platform
        Platform --> Decision{"Tracer Selection"}
        Decision -->|"Linux/ARM/MIPS/etc"| QEMU["QEMU Tracer"]
        Decision -->|"Windows/macOS/Linux x86"| PIN["PIN Tracer"]
    end
    
    subgraph "Data Collection"
        QEMU --> Trace["Trace Data"]
        PIN --> Trace
        Trace --> Database[("QIRA Trace Database")]
    end
    
    subgraph "Trace Consumption"
        Database --> WebUI["Web UI"]
        Database --> StaticAnalysis["Static Analysis"]
    end
```

Sources: [tracers/qemu_build.sh](), [tracers/pin_build.sh](), [tracers/pin/qirapin.cpp:26-59]()

## Tracer Responsibilities

All tracer implementations in QIRA are responsible for:

1. **Execution Control**: Running the target binary in a controlled environment
2. **Instruction Tracing**: Recording each instruction as it executes
3. **Memory Access Tracking**: Monitoring reads and writes to memory
4. **Register Tracking**: Recording changes to CPU registers
5. **System Call Tracing**: Capturing system calls and their parameters/results
6. **Change Logging**: Storing all state changes in QIRA's trace database format

The collected data is stored in a standardized format known as the "change log," which contains records of all changes to memory and registers during program execution.

### Trace Data Format

```mermaid
classDiagram
    class LogState {
        uint32_t change_count
        uint32_t changelist_number
        uint32_t is_filtered
        uint32_t first_changelist_number
        uint32_t parent_id
        uint32_t this_pid
    }
    
    class Change {
        uint64_t address
        uint64_t data
        uint32_t changelist_number
        uint32_t flags
    }
    
    LogState "1" -- "*" Change : contains
    
    class Flags {
        <<enumeration>>
        IS_VALID (0x80000000)
        IS_WRITE (0x40000000)
        IS_MEM (0x20000000)
        IS_START (0x10000000)
        IS_SYSCALL (0x08000000)
        SIZE_MASK (0xFF)
    }
    
    Change -- Flags : uses
```

Sources: [tracers/pin/qirapin.cpp:237-258]()

## QEMU Tracer

The QEMU tracer leverages a modified version of QEMU to capture program execution details. It provides support for a wide range of architectures, making it particularly valuable for analyzing non-x86 binaries.

### Supported Architectures

The QEMU tracer supports the following architectures:

| Architecture | Status |
|--------------|--------|
| i386         | Supported |
| x86_64       | Supported |
| ARM          | Supported |
| PowerPC      | Supported |
| AArch64      | Supported |
| MIPS         | Supported |
| MIPS Little Endian | Supported |

### Implementation

The QEMU-based tracer is built with special flags that enable TCG (Tiny Code Generator) interpreter and debug capabilities. This allows QIRA to intercept and record operations as they are translated and executed by QEMU.

```mermaid
flowchart LR
    subgraph "QEMU Tracer Architecture"
        Binary["Target Binary"] --> QEMU["Modified QEMU"]
        QEMU --> TCG["TCG Interpreter"]
        TCG --> Execution["Execution Tracking"]
        Execution --> MemAccess["Memory Access Tracking"]
        Execution --> RegChange["Register Change Tracking"]
        Execution --> Syscalls["System Call Tracking"]
        
        MemAccess --> TraceData["Trace Data"]
        RegChange --> TraceData
        Syscalls --> TraceData
    end
```

Sources: [tracers/qemu_build.sh:9-11]()

## PIN Tracer

The PIN tracer uses Intel's PIN dynamic binary instrumentation framework to monitor program execution. It offers cross-platform support for Windows, Linux, and macOS on x86/x86_64 architectures.

### Platform Support

| Platform | Architecture | Status |
|----------|--------------|--------|
| Linux    | x86, x86_64  | Fully supported |
| macOS    | x86, x86_64  | Supported |
| Windows  | x86, x86_64  | Basic support |

### Implementation Architecture

The PIN tracer inserts instrumentation code at various points in the target program's execution to collect data about its runtime behavior.

```mermaid
flowchart TD
    subgraph "PIN Tracer Components"
        Binary["Target Binary"] --> PIN["Intel PIN Framework"]
        PIN --> Instrumentation["QIRA Instrumentation Code"]
        
        Instrumentation --> InstTrace["Instruction Tracing"]
        Instrumentation --> MemTrace["Memory Access Tracing"]
        Instrumentation --> RegTrace["Register Tracing"]
        Instrumentation --> SyscallTrace["Syscall Tracing"]
        
        InstTrace --> DataCollection["Data Collection"]
        MemTrace --> DataCollection
        RegTrace --> DataCollection
        SyscallTrace --> DataCollection
        
        DataCollection --> TraceStorage["Trace Storage"]
    end
```

Sources: [tracers/pin/qirapin.cpp:514-707]()

### Key Components

The PIN tracer consists of several key components that work together to collect execution data:

1. **Thread State Management**: Maintains per-thread state information
2. **Process State Management**: Manages global process information
3. **Instrumentation Functions**: Functions that record specific program events
4. **Syscall Handling**: Special functions for capturing system call information

```mermaid
classDiagram
    class Thread_State {
        uint32_t qira_fileid
        FILE* strace_file
        MMAPFILE file_handle
        void* logstate_region
        void* mapped_region
        +logstate() LogState*
        +change(size_t i) Change*
        +strace_printf()
    }
    
    class Process_State {
        uint32_t main_id
        uint32_t threads_created
        uint32_t changelist_number
        FILE* base_file
        string* image_folder
        +init(INT pid)
        +thread_start(THREADID tid)
        +claim_changelist_number()
    }
    
    class PIN_Instrumentation {
        <<interface>>
        +RecordStart(THREADID tid, ADDRINT ip, UINT32 size)
        +RecordRegRead(THREADID tid, UINT32 regaddr, PIN_REGISTER* value, UINT32 size)
        +RecordRegWrite(THREADID tid, UINT32 regaddr, PIN_REGISTER* value, UINT32 size)
        +RecordMemRead(THREADID tid, ADDRINT addr, UINT32 size)
        +RecordMemWrite1(THREADID tid, ADDRINT addr, ADDRINT oldval)
        +RecordMemWrite2(THREADID tid, ADDRINT addr, UINT32 size)
        +RecordSyscall(THREADID tid, ADDRINT num)
    }
    
    class Syscall_Handlers {
        <<interface>>
        +SyscallEntry(THREADID tid, CONTEXT* ctx, SYSCALL_STANDARD std, VOID* v)
        +SyscallExit(THREADID tid, CONTEXT* ctx, SYSCALL_STANDARD std, VOID* v)
    }
    
    Thread_State -- Process_State : managed by
    PIN_Instrumentation -- Thread_State : uses
    Syscall_Handlers -- Thread_State : uses
    Syscall_Handlers -- Syscall_TLS : uses
```

Sources: [tracers/pin/qirapin.cpp:296-487](), [tracers/pin/qirapin.cpp:514-826]()

### Instrumentation Process

The PIN tracer uses several instrumentation functions to capture different aspects of program execution:

1. **Instruction Instrumentation**: Records the start of each instruction execution
2. **Register Access Instrumentation**: Captures register reads and writes
3. **Memory Access Instrumentation**: Records memory reads and writes
4. **Syscall Instrumentation**: Captures system call entry and exit

When an instruction is executed:
1. `RecordStart` is called to mark the beginning of a new change list
2. Register reads are recorded via `RecordRegRead`
3. Memory reads are recorded via `RecordMemRead`
4. After execution, register writes are recorded via `RecordRegWrite`
5. Memory writes are captured via `RecordMemWrite1` and `RecordMemWrite2`
6. For syscalls, `RecordSyscall`, `SyscallEntry`, and `SyscallExit` are used

Sources: [tracers/pin/qirapin.cpp:514-826]()

### Cross-Platform Considerations

The PIN tracer includes numerous abstractions to handle platform differences:

```mermaid
flowchart TD
    subgraph "Platform Abstractions"
        Platform["Platform Detection"] -->|Windows| WinImpl["Windows Implementation"]
        Platform -->|Linux/macOS| UnixImpl["Unix Implementation"]
        
        WinImpl --> WinMemory["Windows Memory Management"]
        WinImpl --> WinFile["Windows File Operations"]
        
        UnixImpl --> UnixMemory["Unix Memory Management"]
        UnixImpl --> UnixFile["Unix File Operations"]
        
        WinMemory --> CommonTrace["Common Tracing Logic"]
        WinFile --> CommonTrace
        UnixMemory --> CommonTrace
        UnixFile --> CommonTrace
    end
```

Sources: [tracers/pin/qirapin.cpp:25-209]()

## System Call Tracing

Both tracers capture system call information, providing insights into how the program interacts with the operating system.

### System Call Data Structure

System call information is captured using platform-specific header files that define the syscall numbers and argument types:

```mermaid
classDiagram
    class syscall_entry {
        char* name
        int nargs
        enum argtype args[SYSCALL_MAXARGS]
    }
    
    class argtype {
        <<enumeration>>
        ARG_INT
        ARG_PTR
        ARG_STR
        ARG_UNKNOWN
    }
    
    syscall_entry -- argtype : uses
```

Sources: [tracers/pin/strace/syscalls.h](), [tracers/pin/strace/syscallents_32.h](), [tracers/pin/strace/syscallents_64.h](), [tracers/pin/strace/osx_syscalls.h:6-11]()

## Building Tracers

QIRA includes build scripts for both tracers to simplify their compilation across supported platforms.

### QEMU Tracer Build

The QEMU tracer is built using `qemu_build.sh`, which:
1. Clones a modified version of QEMU from the qira branch
2. Configures it with appropriate flags for tracing
3. Builds it with parallel compilation for efficiency

Sources: [tracers/qemu_build.sh]()

### PIN Tracer Build

The PIN tracer is built using `pin_build.sh`, which:
1. Downloads the appropriate PIN version for the platform
2. Installs necessary dependencies
3. Compiles the tracer for both 32-bit and 64-bit architectures

The build process varies by platform:
- **Linux**: Uses g++-7 compiler with multilib support
- **macOS**: Uses the default clang compiler
- **Windows**: Requires Visual Studio 2013 (VC12)

Sources: [tracers/pin_build.sh]()

## Tracer Selection

QIRA selects the appropriate tracer based on the target binary and platform:

```mermaid
flowchart TD
    Start["Start QIRA"] --> DetectBinary["Detect Binary Type"]
    DetectBinary --> DetectPlatform["Detect Platform"]
    
    DetectPlatform --> Decision{"Select Tracer"}
    Decision -->|"Linux binary on ARM/MIPS/etc"| QEMU["Use QEMU Tracer"]
    Decision -->|"Windows binary"| PIN["Use PIN Tracer"]
    Decision -->|"macOS binary"| PIN
    Decision -->|"Linux binary on x86/x86_64"| PINorQEMU{"User Preference"}
    
    PINorQEMU -->|"Default"| QEMU
    PINorQEMU -->|"Override"| PIN
    
    QEMU --> Execute["Execute Binary"]
    PIN --> Execute
```

Sources: Based on understanding of the overall system architecture

## Comparison of Tracers

| Feature | QEMU Tracer | PIN Tracer |
|---------|------------|------------|
| **Supported Architectures** | i386, x86_64, ARM, PPC, AArch64, MIPS | x86, x86_64 |
| **Supported Platforms** | Linux | Windows, Linux, macOS |
| **Execution Model** | Full system emulation | Binary instrumentation |
| **Performance** | Slower due to emulation | Faster, native execution with instrumentation |
| **Non-native Binaries** | Can run binaries for different architectures | Only native architecture binaries |
| **Implementation Complexity** | Modified QEMU | Custom PIN tool |

Sources: [tracers/qemu_build.sh](), [tracers/pin_build.sh](), [tracers/pin/qirapin.cpp]()

## Related Pages

- For information about how trace data is stored and accessed, see [Trace Database](#2.2)
- For details about the core system architecture, see [Architecture Overview](#1.2)
- For information about program tracing concepts, see [Program Tracing](#2.1)
- For information about the QEMU tracer specifically, see [QEMU Tracer](#5.1)
- For information about the PIN tracer specifically, see [PIN Tracer](#5.2)

---

# Page: QEMU Tracer

# QEMU Tracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [middleware/qira.py](middleware/qira.py)
- [middleware/qira_analysis.py](middleware/qira_analysis.py)
- [middleware/qira_config.py](middleware/qira_config.py)
- [middleware/qira_program.py](middleware/qira_program.py)
- [middleware/qira_webserver.py](middleware/qira_webserver.py)
- [tracers/qemu_build.sh](tracers/qemu_build.sh)

</details>



The QEMU Tracer is the primary execution tracing backend for the QIRA (QEMU Interactive Runtime Analyser) system. It leverages a modified version of QEMU to record detailed program execution information including instruction execution, memory access, register changes, and system calls. This component enables the dynamic analysis capabilities of QIRA by providing a comprehensive execution trace that can be analyzed and visualized through the QIRA web interface. For information about the alternative tracing backend, see [PIN Tracer](#5.2).

## Architecture and Integration

The QEMU Tracer fits into the overall QIRA architecture as a specialized component of the tracing subsystem. It leverages QEMU's binary translation capabilities to execute and instrument the target program.

### QEMU Tracer in QIRA System

```mermaid
flowchart TD
    subgraph "QIRA System"
        Core["Core QIRA System"]
        DB["Trace Database"]
        WebServer["Web Server"]
        
        subgraph "Tracing Backend"
            direction LR
            QEMUTracer["QEMU Tracer"]
            PINTracer["PIN Tracer"]
        end
        
        Program["Program Object"]
    end
    
    Core --> Program
    Program -- "selects" --> QEMUTracer
    Program -- "selects (alternative)" --> PINTracer
    QEMUTracer -- "generates" --> TraceData["Trace Data"]
    PINTracer -- "generates" --> TraceData
    TraceData -- "stored in" --> DB
    WebServer -- "reads" --> DB
    WebServer -- "serves" --> WebUI["Web UI"]
```

Sources: [middleware/qira_program.py:42-66](), [middleware/qira_webserver.py:56-65]()

### QEMU Tracer Operation

```mermaid
sequenceDiagram
    participant User
    participant QIRACore as "QIRA Core"
    participant Program as "Program Object"
    participant QEMUTracer as "QEMU Tracer"
    participant TraceDB as "Trace Database"
    
    User->>QIRACore: Launch QIRA with binary
    QIRACore->>Program: Create Program object
    Program->>Program: identify_program()
    Program->>QEMUTracer: Select appropriate QEMU variant
    QIRACore->>QEMUTracer: Execute with target binary
    QEMUTracer->>QEMUTracer: Run binary with instrumentation
    QEMUTracer-->>TraceDB: Write trace log
    QEMUTracer-->>Program: Write assembly to /tmp/qira_asm
    QIRACore->>TraceDB: Read trace data
    QIRACore->>User: Display in Web UI
```

Sources: [middleware/qira_program.py:83-86](), [middleware/qira_program.py:383-399](), [middleware/qira.py:84-102]()

## Implementation and Configuration

The QEMU Tracer is built from a modified QEMU version that incorporates special instrumentation features for QIRA. The core implementation consists of a specialized build of QEMU with added tracing capabilities.

### Build Process

QEMU Tracer is built from a fork of QEMU specifically modified for QIRA. The build process is handled by the `qemu_build.sh` script, which:

1. Clones the QEMU repository with the QIRA-specific branch
2. Configures QEMU with specific options including multiple architecture targets
3. Builds QEMU with extra debugging and instrumentation features

Key configuration options include:
- Multiple architecture support (i386, x86_64, arm, ppc, aarch64, mips, mipsel)
- TCG interpreter enablement for fine-grained execution control
- Debug TCG mode for better tracing capability

Sources: [tracers/qemu_build.sh:1-12]()

### Architecture-Specific Tracers

QIRA maintains a set of architecture-specific QEMU tracer binaries to support different target platforms. The `Program` class selects the appropriate tracer based on the binary's architecture.

| Architecture | QEMU Binary | Register Set |
|--------------|------------|-------------|
| x86 (32-bit) | qira-i386 | X86REGS |
| x86 (64-bit) | qira-x86_64 | X64REGS |
| ARM | qira-arm | ARMREGS |
| ARM64 | qira-aarch64 | AARCH64REGS |
| MIPS | qira-mips | MIPSREGS |
| MIPSEL | qira-mipsel | MIPSREGS |
| PowerPC | qira-ppc | PPCREGS |

Sources: [middleware/qira_program.py:138-187]()

## Execution and Tracing

The QEMU Tracer is executed by QIRA to run and instrument the target binary. The tracing process involves several steps to capture comprehensive execution data.

### Trace Execution Workflow

```mermaid
flowchart TD
    Start["User runs QIRA"] --> CreateProgram["Create Program object"]
    CreateProgram --> IdentifyBinary["Identify binary type/architecture"]
    IdentifyBinary --> SelectTracer["Select appropriate QEMU tracer"]
    SelectTracer --> BuildArgs["Build QEMU arguments"]
    BuildArgs --> ExecuteQEMU["Execute QEMU tracer with binary"]
    
    ExecuteQEMU --> GenerateTrace["Generate trace data"]
    ExecuteQEMU --> GenerateAsm["Generate assembly listing"]
    
    GenerateTrace --> CreateTraceObj["Create Trace object"]
    CreateTraceObj --> LoadTrace["Load trace into database"]
    
    LoadTrace --> AnalyzeTrace["Analyze trace data"]
    GenerateAsm --> ReadAsm["Read assembly file"]
    
    AnalyzeTrace --> UpdateUI["Update Web UI"]
    ReadAsm --> UpdateUI
```

Sources: [middleware/qira_program.py:383-399](), [middleware/qira.py:84-106](), [middleware/qira_webserver.py:75-106]()

### QEMU Command Arguments

When executing the QEMU tracer, QIRA passes specific command-line arguments to enable the necessary instrumentation features:

- `-strace`: Enable system call tracing
- `-D /dev/null`: Disable debug output to terminal
- `-d in_asm`: Output instruction assembly for static analysis
- `-singlestep`: Execute one instruction at a time
- `-tracelibraries` (optional): Trace into library code

Additional arguments can be passed to the QEMU tracer for specialized purposes like gate tracing, which starts tracing only after a specific address is reached.

Sources: [middleware/qira_program.py:79-81](), [middleware/qira.py:77-81]()

## Trace Data Generation and Storage

The QEMU Tracer generates detailed execution trace data that is captured and stored in the QIRA trace database for analysis and visualization.

### Trace Data Flow

```mermaid
flowchart LR
    QEMUTracer["QEMU Tracer"] -- "generates" --> TraceFiles["Trace Files"]
    QEMUTracer -- "generates" --> AsmFile["/tmp/qira_asm"]
    
    TraceFiles -- "read by" --> TraceObj["Trace Object"]
    AsmFile -- "read by" --> Program["Program Object"]
    
    TraceObj -- "stores in" --> TraceDB["Trace Database"]
    TraceObj -- "analyzes" --> Analysis["Analysis Results"]
    
    Analysis -- "feeds" --> WebUI["Web UI Visualization"]
    TraceDB -- "queried by" --> WebUI
```

Sources: [middleware/qira_program.py:402-419](), [middleware/qira_webserver.py:56-65]()

### Trace File Structure

QIRA uses a specific file structure to organize trace data:

- Base directory: `/tmp/qira_logs/` (configurable in `qira_config.py`)
- Main trace file: `/tmp/qira_logs/<forknum>`
- System call trace: `/tmp/qira_logs/<forknum>_strace`
- Base memory state: `/tmp/qira_logs/<forknum>_base`
- Assembly output: `/tmp/qira_asm`

Each trace is indexed by a fork number, allowing QIRA to handle multiple execution paths when analyzing programs that fork.

Sources: [middleware/qira_config.py:4-12](), [middleware/qira_program.py:44-48](), [middleware/qira_program.py:295-305]()

## Data Capture Capabilities

The QEMU Tracer captures multiple types of execution data that provide comprehensive visibility into program behavior.

### Types of Captured Data

| Data Type | Description | Used For |
|-----------|-------------|----------|
| Instructions | Executed instructions and their addresses | Execution visualization, control flow analysis |
| Register Changes | Changes to register values | Data flow analysis, function call tracking |
| Memory Access | Memory reads and writes | Data flow analysis, memory state visualization |
| System Calls | System call arguments and returns | OS interaction analysis, file/network operations |
| Forking | Process fork events | Analyzing multiple execution paths |

Sources: [middleware/qira_program.py:407-419](), [middleware/qira_webserver.py:177-393]()

### Change Log Structure

The fundamental data structure in QIRA is the change log, which tracks modifications to the program state over time. Each change is associated with a change number (clnum) and contains:

- Address: Register or memory address affected
- Data: New value written or read
- Type: Type of operation (Read, Write, etc.)
- Size: Size of the operation

These changes are used by the QIRA UI to reconstruct and visualize the program state at any point in execution.

Sources: [middleware/qira_webserver.py:178-192](), [middleware/qira_webserver.py:325-334](), [middleware/qira_webserver.py:356-392]()

## Integration with Other QIRA Components

The QEMU Tracer integrates with several other QIRA components to provide a complete program analysis system.

### Static Analysis Integration

The trace data from QEMU is combined with static analysis results to provide enhanced program understanding:

- Function detection uses both static analysis and trace-based function boundary detection
- Basic block analysis uses control flow patterns from traces
- Cross-referencing between static disassembly and dynamic trace information

Sources: [middleware/qira_analysis.py:97-169](), [middleware/qira_analysis.py:258-267]()

### Web UI Integration

The QEMU Tracer data is visualized in the QIRA Web UI through multiple specialized views:

- Timeline view shows execution depth and control flow
- Register view displays register changes over time
- Memory view shows memory state at different execution points
- Instruction view shows the executed assembly with dynamic information

The web server periodically polls for updates to trace data and pushes them to the UI.

Sources: [middleware/qira_webserver.py:56-106](), [middleware/qira_webserver.py:251-324]()

## Conclusion

The QEMU Tracer is the core tracing engine that powers QIRA's dynamic analysis capabilities. By leveraging a modified QEMU with extensive instrumentation features, it captures detailed execution information that enables comprehensive program analysis. The trace data it generates forms the foundation for QIRA's visualization and analysis features, allowing users to explore program behavior at a fine-grained level.

---

# Page: PIN Tracer

# PIN Tracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tracers/pin/.gitignore](tracers/pin/.gitignore)
- [tracers/pin/makefile](tracers/pin/makefile)
- [tracers/pin/qirapin.cpp](tracers/pin/qirapin.cpp)
- [tracers/pin/strace/gen_tables.py](tracers/pin/strace/gen_tables.py)
- [tracers/pin/strace/osx_gen.py](tracers/pin/strace/osx_gen.py)
- [tracers/pin/strace/osx_syscalls.h](tracers/pin/strace/osx_syscalls.h)
- [tracers/pin/strace/syscallents_32.h](tracers/pin/strace/syscallents_32.h)
- [tracers/pin/strace/syscallents_64.h](tracers/pin/strace/syscallents_64.h)
- [tracers/pin_build.sh](tracers/pin_build.sh)

</details>



The PIN Tracer is a platform-independent tracing backend for QIRA (QEMU Interactive Runtime Analyser) that leverages Intel's PIN binary instrumentation framework. It enables dynamic program analysis on Windows, macOS, and Linux systems by instrumenting binaries at runtime to record execution details. For the alternative QEMU-based tracing implementation used primarily on Linux systems, see [QEMU Tracer](#5.1).

## 1. Overview and Architecture

The PIN Tracer implements a PIN tool that attaches to a target program and captures detailed runtime information, including instruction execution, memory access, register changes, and system calls. This data is written to a structured trace format that QIRA's core system can analyze and visualize.

```mermaid
flowchart TD
    subgraph "PIN Tracer Architecture"
        Target["Target Binary"]
        PIN["Intel PIN Framework"]
        QIRAPin["QIRA PIN Tool"]
        
        subgraph "Instrumentation Components"
            InstMgr["Instruction Instrumentation"]
            RegMgr["Register Tracking"]
            MemMgr["Memory Access Tracking"]
            SysMgr["Syscall Tracing"]
        end
        
        TraceFiles["Trace Files"]
        
        Target --> PIN
        PIN --> QIRAPin
        QIRAPin --> InstMgr
        QIRAPin --> RegMgr
        QIRAPin --> MemMgr
        QIRAPin --> SysMgr
        
        InstMgr --> TraceFiles
        RegMgr --> TraceFiles
        MemMgr --> TraceFiles
        SysMgr --> TraceFiles
    end
```

Sources: [tracers/pin/qirapin.cpp:237-553](). [tracers/pin/qirapin.cpp:706-707]().

### 1.1 Cross-Platform Support

The PIN Tracer is designed to work across multiple operating systems with both 32-bit and 64-bit architectures. This makes it particularly valuable for analyzing software on platforms where QEMU-based tracing is not practical.

| Platform | Architecture | Status |
|----------|-------------|--------|
| Linux    | x86, x86_64 | Fully supported |
| macOS    | x86_64      | Supported |
| Windows  | x86, x86_64 | Supported (standalone tracing) |

Sources: [tracers/pin_build.sh:5-62](). [tracers/pin/qirapin.cpp:17-58]().

### 1.2 Key Components

The PIN Tracer consists of several key components that work together to collect and store execution data:

```mermaid
classDiagram
    class "Process_State" {
        +int main_id
        +int threads_created
        +int changelist_number
        +FILE* base_file
        +string* image_folder
        +init(pid)
        +thread_start(tid)
        +fork_after_child(tid, pid)
        +claim_changelist_number()
    }
    
    class "Thread_State" {
        +uint32_t qira_fileid
        +FILE* strace_file
        +MMAPFILE file_handle
        +void* logstate_region
        +void* mapped_region
        +struct logstate* logstate()
        +struct change* change(size_t i)
        +strace_printf(fmt, ...)
    }
    
    class "Syscall_TLS" {
        +unsigned syscall
        +unsigned nargs
        +ADDRINT arg[SYSCALL_MAXARGS]
    }
    
    class "Instrumentation" {
        +RecordStart(tid, ip, size)
        +RecordRegRead(tid, addr, value, size)
        +RecordRegWrite(tid, addr, value, size)
        +RecordMemRead(tid, addr, size)
        +RecordMemWrite1(tid, addr, oldval)
        +RecordMemWrite2(tid, addr, size)
        +RecordSyscall(tid, num)
    }
    
    "Process_State" --> "Thread_State" : creates/manages
    "Thread_State" --> "Syscall_TLS" : uses for syscalls
    "Instrumentation" --> "Thread_State" : writes data via
```

Sources: [tracers/pin/qirapin.cpp:296-480](). [tracers/pin/qirapin.cpp:716-718]().

## 2. Trace Data Format

The PIN Tracer stores execution data in a structured format that captures all changes to registers and memory during program execution.

### 2.1 Data Structures

The core data structures used by the PIN Tracer are `logstate` and `change`:

```
struct logstate {
    uint32_t change_count;
    uint32_t changelist_number;
    uint32_t is_filtered;
    uint32_t first_changelist_number;
    uint32_t parent_id;
    uint32_t this_pid;
};

struct change {
    uint64_t address;
    uint64_t data;
    uint32_t changelist_number;
    uint32_t flags;
};
```

The `flags` field in the `change` structure uses the following bit flags to indicate the type of change:

| Flag | Value | Description |
|------|-------|-------------|
| IS_VALID | 0x80000000 | Change is valid |
| IS_WRITE | 0x40000000 | Change is a write (vs. read) |
| IS_MEM | 0x20000000 | Change is to memory (vs. register) |
| IS_START | 0x10000000 | Change marks the start of an instruction |
| IS_SYSCALL | 0x08000000 | Change is a system call |
| SIZE_MASK | 0xFF | Mask for the size in bits |

Sources: [tracers/pin/qirapin.cpp:237-258](). [tracers/pin/qirapin.cpp:330-336]().

### 2.2 File Organization

The PIN Tracer generates several files for each traced process:

```mermaid
flowchart LR
    subgraph "PIN Tracer Output Files"
        base["main_id_base
        General trace info"]
        logfile["qira_fileid
        Change log"]
        strace["qira_fileid_strace
        System call log"]
        images["main_id_images/
        Binary images"]
    end
```

- **Base file**: Contains general information about the trace, including memory maps
- **Change log**: Contains all register and memory changes
- **Strace file**: Contains system call information
- **Images directory**: Contains copies of loaded binary images (when using standalone mode)

Sources: [tracers/pin/qirapin.cpp:390-436](). [tracers/pin/qirapin.cpp:850-877]().

## 3. Instrumentation Mechanisms

The PIN Tracer uses PIN's instrumentation capabilities to monitor program execution at different granularities.

### 3.1 Instruction Instrumentation

The function `Instruction` examines each instruction and inserts calls to appropriate analysis functions:

```mermaid
flowchart TD
    INS["Instruction(ins)"] --> Filtered{"is_filtered?"}
    
    Filtered -->|No| Start["Insert RecordStart()"]
    Filtered -->|Yes| Skip["Skip start recording"]
    
    Start --> RegReads["For each read register"]
    RegReads --> InsertReadCall["Insert RecordRegRead()"]
    
    RegReads --> RegWrites["For each written register"]
    RegWrites --> InsertWriteCall["Insert RecordRegWrite()"]
    
    RegWrites --> MemOps["For each memory operand"]
    MemOps --> IsRead{"is read?"}
    IsRead -->|Yes| InsertMemReadCall["Insert RecordMemRead()"]
    
    MemOps --> IsWrite{"is write?"}
    IsWrite -->|Yes| InsertMemWrite1["Insert RecordMemWrite1()"]
    InsertMemWrite1 --> InsertMemWrite2["Insert RecordMemWrite2()"]
    
    MemOps --> IsSyscall{"is syscall?"}
    IsSyscall -->|Yes| InsertSyscallCall["Insert RecordSyscall()"]
```

Sources: [tracers/pin/qirapin.cpp:592-707]().

### 3.2 System Call Tracing

The PIN Tracer captures detailed information about system calls, including:

1. System call number and name
2. Arguments and argument types
3. Return value

System call tracing uses the following components:
- `SyscallEntry`: Called before a syscall executes
- `SyscallExit`: Called after a syscall completes
- `syscall_entry` structures: Define syscall names and argument types

For Linux, macOS, and Windows, the tracer handles different system call conventions and numbering schemes.

Sources: [tracers/pin/qirapin.cpp:748-826](). [tracers/pin/strace/osx_syscalls.h:6-380]().

## 4. Integration with QIRA

The PIN Tracer integrates with the rest of QIRA through a standardized trace format that allows the UI to visualize execution data.

```mermaid
sequenceDiagram
    participant User as "User"
    participant QIRA as "QIRA Core"
    participant PIN as "PIN Tracer"
    participant Target as "Target Program"
    
    User->>QIRA: Run program with QIRA
    QIRA->>PIN: Launch with target
    PIN->>Target: Instrument and execute
    
    loop For each instruction
        Target->>PIN: Execute instruction
        PIN->>PIN: Record changes
        PIN->>QIRA: Write to trace files
    end
    
    User->>QIRA: Interact with timeline
    QIRA->>QIRA: Process trace data
    QIRA->>User: Display execution state
```

The trace format is designed to allow efficient random access to program state at any point in execution, enabling QIRA's intuitive "time-travel debugging" interface.

Sources: [tracers/pin/qirapin.cpp:244-258](). [tracers/pin/qirapin.cpp:488-509]().

## 5. Building and Setup

The PIN Tracer requires Intel PIN to be installed. The build process is automated by the `pin_build.sh` script, which:

1. Downloads the appropriate version of PIN for the host platform
2. Sets up the build environment
3. Compiles the PIN tool for both 32-bit and 64-bit architectures

On Linux, the script also installs necessary build dependencies:

```bash
# Linux dependencies
sudo apt-get -qq -y install g++-7 gcc-7-multilib g++-7-multilib
```

Sources: [tracers/pin_build.sh:1-62](). [tracers/pin/makefile:1-48]().

### 5.1 Standalone Tracing Mode

For platforms where QIRA's web interface doesn't fully work (particularly Windows), the PIN Tracer supports a standalone tracing mode that produces a self-contained trace package:

```
-standalone  Produce trace package suitable for moving to other systems
```

In this mode, the tracer captures copies of all loaded binary images in the trace directory, making it possible to analyze the trace on a different system.

Sources: [tracers/pin/qirapin.cpp:277-285](). [tracers/pin/qirapin.cpp:850-877]().

## 6. Technical Implementation Details

### 6.1 Thread and Process Management

The PIN Tracer handles multi-threaded and multi-process applications by:

1. Creating a separate trace file for each thread
2. Supporting fork/clone operations to follow child processes
3. Maintaining per-thread state for capturing execution data

The `Process_State` class manages the global state of the traced process, while `Thread_State` instances track per-thread execution.

Sources: [tracers/pin/qirapin.cpp:390-480](). [tracers/pin/qirapin.cpp:917-934]().

### 6.2 Memory-mapped File Management

To efficiently handle large traces, the PIN Tracer uses memory-mapped files for storing trace data:

```mermaid
flowchart TB
    subgraph "Memory-Mapped File Management"
        direction LR
        open["mmap_open(path)"] --> map["mmap_map(handle, size)"]
        map --> write["Write trace data"]
        write --> shift["Shift mapping window if needed"]
        shift --> write
        write --> unmap["mmap_unmap(ptr, size)"]
        unmap --> close["mmap_close(handle)"]
    end
```

The `Thread_State::change()` method implements a sliding window approach to manage large trace files, remapping portions of the file as needed to continue recording.

Sources: [tracers/pin/qirapin.cpp:138-208](). [tracers/pin/qirapin.cpp:352-373]().

---

# Page: IDA Integration

# IDA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/bin/qira_ida66_linux.plx](ida/bin/qira_ida66_linux.plx)
- [ida/bin/qira_ida66_linux.plx64](ida/bin/qira_ida66_linux.plx64)
- [ida/build.sh](ida/build.sh)
- [ida/libs/mac_libwebsockets.a](ida/libs/mac_libwebsockets.a)
- [ida/python/qira.py](ida/python/qira.py)
- [ida/template.cpp](ida/template.cpp)
- [middleware/arch.py](middleware/arch.py)
- [web/client/ida.js](web/client/ida.js)

</details>



This page documents the integration between QIRA (QEMU Interactive Runtime Analyser) and IDA Pro. This integration allows bidirectional communication between QIRA's dynamic analysis environment and IDA Pro's static analysis capabilities, enabling synchronized navigation, sharing of metadata (such as comments and names), and enhanced reverse engineering workflow.

For information about the IDA plugin specifically, see [IDA Plugin](#6.1).

## Overview of IDA Integration

QIRA's IDA integration provides a bridge between dynamic and static analysis, allowing:

1. Synchronized navigation - Moving in one tool updates the other
2. Shared metadata - Comments and names created in one tool are reflected in the other
3. Visual cues - Execution paths can be visualized in IDA
4. Integrated workflow - Combine dynamic execution insights with static analysis capabilities

### Integration Architecture

```mermaid
flowchart TD
    subgraph "IDA Pro"
        IDAPlugin["IDA Plugin (C++ or Python)"]
        IDAHooks["IDA API Hooks"]
        IDAViews["IDA Views"]
    end
    
    subgraph "Communication"
        WebSockets["WebSocket Server (Port 3003)"]
    end
    
    subgraph "QIRA Web UI"
        JSClient["ida.js Client"]
        UIComponents["Web UI Components"]
        TracingEngine["Tracing Engine"]
    end
    
    IDAPlugin <--> WebSockets
    WebSockets <--> JSClient
    
    IDAPlugin --> IDAHooks
    IDAHooks --> IDAViews
    
    JSClient --> UIComponents
    UIComponents --> TracingEngine
    
    IDAHooks -.-> |"cursor_position, names, comments"| IDAPlugin
    JSClient -.-> |"addresses, tags, trails"| UIComponents
```

Sources: [ida/template.cpp:451-489](), [web/client/ida.js:1-44](), [ida/python/qira.py:24-56]()

## Communication Protocol

The IDA integration uses WebSockets for bidirectional communication between QIRA and IDA Pro. This allows for real-time updates without polling or frequent HTTP requests.

### Communication Flow

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "IDA Plugin"
    participant WS as "WebSocket Server (Port 3003)"
    participant Client as "ida.js Client"
    participant QIRA as "QIRA Web UI"
    
    Note over Plugin: On IDA startup
    Plugin->>WS: Start WebSocket server
    
    Note over Client: On QIRA startup
    Client->>WS: Connect to WebSocket
    WS->>Plugin: Connection established
    
    Note over IDA: User navigates in IDA
    IDA->>Plugin: cursor_position changes
    Plugin->>WS: "setiaddr 0xADDRESS"
    WS->>Client: "setiaddr 0xADDRESS"
    Client->>QIRA: Update Session.set("iaddr")
    
    Note over QIRA: User navigates in QIRA
    QIRA->>Client: Session.get('iaddr') changes
    Client->>WS: "setaddress 0xADDRESS"
    WS->>Plugin: "setaddress 0xADDRESS"
    Plugin->>IDA: jumpto(address)
    
    Note over IDA: User adds name/comment in IDA
    IDA->>Plugin: name/comment changed
    Plugin->>WS: "setname 0xADDR NAME" or "setcmt 0xADDR COMMENT"
    WS->>Client: "setname 0xADDR NAME" or "setcmt 0xADDR COMMENT"
    Client->>QIRA: stream.emit("settags", ...)
```

Sources: [ida/template.cpp:434-448](), [ida/template.cpp:379-417](), [web/client/ida.js:14-38]()

## Message Types

The IDA integration uses a simple text-based protocol for communication. These messages are exchanged via WebSockets between QIRA and IDA.

| Direction      | Message Format          | Description                                    |
|----------------|-------------------------|------------------------------------------------|
| QIRA → IDA     | `setaddress 0xADDRESS`  | Navigate IDA to specified address              |
| QIRA → IDA     | `setname 0xADDR NAME`   | Set name/symbol for specified address          |
| QIRA → IDA     | `setcmt 0xADDR COMMENT` | Set comment for specified address              |
| QIRA → IDA     | `settrail CLNUM,ADDR;...` | Set address trail for visualizing execution  |
| IDA → QIRA     | `setiaddr 0xADDRESS`    | Notify QIRA about instruction address in IDA   |
| IDA → QIRA     | `setdaddr 0xADDRESS`    | Notify QIRA about data address in IDA          |
| IDA → QIRA     | `setname 0xADDR NAME`   | Notify QIRA about name change in IDA           |
| IDA → QIRA     | `setcmt 0xADDR COMMENT` | Notify QIRA about comment change in IDA        |

Sources: [ida/template.cpp:419-427](), [web/client/ida.js:55-90](), [ida/python/qira.py:57-65]()

## Plugin Implementation

QIRA offers two implementations of the IDA plugin:

1. **C++ Plugin** - The main implementation with full functionality
2. **Python Plugin** - An alternative implementation with similar capabilities

### C++ Plugin Architecture

```mermaid
classDiagram
    class IDAP_init {
        +int init(void)
        Initializes plugin
        Hooks UI notification point
        Starts WebSocket thread
    }
    
    class IDAP_term {
        +void term(void)
        Unhooks notifications
        Exits WebSocket thread
    }
    
    class IDAP_run {
        +void run(int arg)
        Manually sends names and comments
    }
    
    class hook {
        +int hook(void*, int, va_list)
        Tracks cursor position
        Updates current address
    }
    
    class websocket_thread {
        +int thread(void*)
        Runs WebSocket server
        Processes messages
    }
    
    class queue_hdr {
        +queue_item* head
        +queue_item* foot
        Message queue for WebSocket
    }
    
    class callback_qira {
        +int callback(context, wsi, reason, user, in, len)
        Handles WebSocket messages
        Processes commands from QIRA
    }

    IDAP_init --> hook
    IDAP_init --> websocket_thread
    websocket_thread --> callback_qira
    callback_qira --> thread_safe_set_name
    callback_qira --> thread_safe_set_cmt
    callback_qira --> thread_safe_jump_to
    hook --> update_address
```

Sources: [ida/template.cpp:500-539](), [ida/template.cpp:429-448](), [ida/template.cpp:134-334]()

### Key Plugin Functions

The C++ plugin implements several key functions to handle synchronization:

| Function | Purpose |
|----------|---------|
| `init_queue` | Initializes the message queue for asynchronous communication |
| `hook` | Monitors IDA cursor changes and updates QIRA with current address |
| `update_address` | Sends current address from IDA to QIRA via WebSocket |
| `send_names` | Sends symbol names from IDA to QIRA |
| `send_comments` | Sends comments from IDA to QIRA |
| `thread_safe_jump_to` | Thread-safe function to navigate to an address in IDA |
| `thread_safe_set_name` | Thread-safe function to set a name in IDA |
| `thread_safe_set_cmt` | Thread-safe function to set a comment in IDA |
| `ws_send` | Adds message to queue for asynchronous sending via WebSocket |

Sources: [ida/template.cpp:44-132](), [ida/template.cpp:234-251](), [ida/template.cpp:379-417]()

## Client-Side Integration

The client-side integration is handled by `ida.js`, which establishes a WebSocket connection to the IDA plugin and provides an interface for QIRA's web UI to communicate with IDA.

### Key JavaScript Functions

| Function | Purpose |
|----------|---------|
| `do_ida_socket` | Establishes WebSocket connection to IDA plugin |
| `send_cmd` | Sends commands to IDA via WebSocket |
| `onmessage` handler | Processes messages from IDA and updates QIRA UI |

Sources: [web/client/ida.js:3-43](), [web/client/ida.js:45-53]()

### Reactive Data Flow

The client uses Meteor's reactive data system (Deps) to automatically send updates to IDA when relevant data changes in QIRA:

1. When the current instruction address changes in QIRA, it's sent to IDA
2. When tags (names, comments) are updated in QIRA, they're sent to IDA
3. When a trail of addresses is generated in QIRA, it's sent to IDA for visualization

Sources: [web/client/ida.js:55-90]()

## Python Plugin Alternative

In addition to the C++ plugin, QIRA also provides a Python implementation of the IDA plugin. This implementation offers similar functionality but uses Python's IDA API.

### Python Plugin Structure

```mermaid
classDiagram
    class qiraplugin_t {
        +int init()
        +void run(int arg)
        +void term()
    }
    
    class MyIDAViewWrapper {
        +void OnViewCurpos()
        Tracks cursor position
    }
    
    class idbhook {
        +int cmt_changed(a, b)
        Handles comment changes
    }
    
    class idphook {
        +int renamed(ea, new_name, local_name)
        Handles name changes
    }
    
    class uihook {
        +int current_tform_changed(a1, a2)
        Tracks UI form changes
    }
    
    class QiraServer {
        +void handleMessage()
        +void handleConnected()
        +void handleClose()
    }
    
    qiraplugin_t --> idbhook
    qiraplugin_t --> idphook
    qiraplugin_t --> uihook
    qiraplugin_t --> QiraServer
    uihook --> MyIDAViewWrapper
    QiraServer --> handle_message_queue
```

Sources: [ida/python/qira.py:114-159](), [ida/python/qira.py:67-112](), [ida/python/qira.py:809-819]()

## Setting Up and Using the IDA Integration

To use the IDA integration, the following steps are required:

1. **Install the IDA Plugin**:
   - The plugin binary must be placed in the IDA Pro plugins directory
   - The build script (`ida/build.sh`) can be used to compile the plugin for different platforms

2. **Start IDA Pro with the Plugin**:
   - The plugin should automatically load when IDA starts
   - You can verify it's loaded by looking for "QIRA server" in the Plugins menu

3. **Start QIRA**:
   - When QIRA's web UI loads, it will automatically attempt to connect to the IDA plugin
   - A successful connection will be indicated in the browser console

4. **Usage**:
   - Navigation in either tool will be synchronized
   - Names and comments created in either tool will be reflected in the other
   - Trail visualization can be used to see execution paths in IDA

Sources: [ida/build.sh:1-36](), [ida/template.cpp:500-539](), [web/client/ida.js:55-60]()

## Technical Implementation Details

### WebSocket Communication

The IDA plugin listens for WebSocket connections on port 3003. The plugin uses the libwebsockets library to handle WebSocket communication.

```mermaid
flowchart TD
    subgraph "IDA Plugin"
        WSThread["websocket_thread"] --> WSContext["libwebsocket_context"]
        WSContext --> Protocols["protocols Array"]
        Protocols --> HTTP["callback_http"]
        Protocols --> QIRA["callback_qira"]
        QIRA --> MsgQueue["Message Queue (gq)"]
    end
    
    subgraph "Message Handling"
        QIRA --> SetAddr["setaddress Handler"]
        QIRA --> SetName["setname Handler"]
        QIRA --> SetCmt["setcmt Handler"]
        QIRA --> SetTrail["settrail Handler"]
    end
    
    subgraph "IDA API"
        SetAddr --> JumpTo["thread_safe_jump_to"]
        SetName --> SetIDName["thread_safe_set_name"]
        SetCmt --> SetIDCmt["thread_safe_set_cmt"]
        SetTrail --> SetColors["set_trail_colors"]
    end
    
    WSOut["ws_send"] --> MsgQueue
    Hook["hook Function"] --> WSOut
```

Sources: [ida/template.cpp:451-499](), [ida/template.cpp:337-363](), [ida/template.cpp:134-334]()

### Thread-Safe IDA API Calls

Since the WebSocket server runs in a separate thread, the plugin needs to make thread-safe calls to the IDA API. This is achieved using UI request objects that execute in the main IDA thread.

The plugin defines thread-safe versions of key IDA API functions:

```
thread_safe_set_item_color
thread_safe_set_name
thread_safe_set_cmt
thread_safe_jump_to
```

Each of these functions creates a UI request object that safely executes the corresponding IDA API call in the main thread.

Sources: [ida/template.cpp:138-188](), [ida/template.cpp:236-251]()

### Message Queue

The plugin implements a simple message queue to handle asynchronous sending of messages over WebSockets. This ensures that messages are properly queued and sent when the WebSocket connection is not busy.

The queue consists of:
- `queue_hdr` structure containing head and foot pointers
- `queue_item` structure containing the message and its length
- `enqueue` and `dequeue` functions to manage the queue

Sources: [ida/template.cpp:27-36](), [ida/template.cpp:44-122](), [ida/template.cpp:337-363]()

## Limitations and Considerations

1. **Platform Compatibility**: The C++ plugin has been tested primarily on Linux and macOS platforms.

2. **IDA Pro Version Compatibility**: The plugin may require adjustments for different versions of IDA Pro.

3. **Performance**: The synchronization can slow down IDA Pro when working with large binaries or when rapidly navigating through code.

4. **Security**: The WebSocket server listens on localhost only, but there is no authentication mechanism. Be aware of potential security implications when running both tools on a shared system.

Sources: [ida/build.sh:4-15](), [ida/template.cpp:466-467]()

---

# Page: IDA Plugin

# IDA Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/bin/qira_ida66_linux.plx](ida/bin/qira_ida66_linux.plx)
- [ida/bin/qira_ida66_linux.plx64](ida/bin/qira_ida66_linux.plx64)
- [ida/bin/qira_ida66_mac.pmc](ida/bin/qira_ida66_mac.pmc)
- [ida/bin/qira_ida66_mac.pmc64](ida/bin/qira_ida66_mac.pmc64)
- [ida/build.sh](ida/build.sh)
- [ida/libs/mac_libwebsockets.a](ida/libs/mac_libwebsockets.a)
- [ida/python/qira.py](ida/python/qira.py)
- [ida/template.cpp](ida/template.cpp)
- [middleware/arch.py](middleware/arch.py)
- [web/client/ida.js](web/client/ida.js)

</details>



The IDA Plugin is a component of QIRA that enables bidirectional communication between QIRA's runtime analysis system and IDA Pro, a popular disassembly and debugging tool. This integration allows analysts to correlate runtime trace information with static analysis, enhancing the reverse engineering workflow.

This page covers the implementation, architecture, and usage of the IDA Plugin. For information about other static analysis tools, see [Static Analysis](#4).

## Overview and Purpose

The IDA Plugin serves as a bridge between QIRA's dynamic analysis capabilities and IDA Pro's static analysis features. It enables synchronization of:

1. Current address position between QIRA and IDA
2. Function names and symbols
3. Comments and annotations
4. Execution trail visualization

By connecting these two tools, analysts can seamlessly move between static analysis in IDA Pro and dynamic execution traces in QIRA.

```mermaid
graph TD
    subgraph "QIRA System"
        QiraCore["QIRA Core System"]
        TraceDB["Trace Database"]
        WebUI["Web UI"]
    end
    
    subgraph "IDA Pro"
        IDAPlugin["QIRA IDA Plugin"]
        IDAInterface["IDA API Interface"]
        IDAPro["IDA Pro UI"]
    end
    
    QiraCore <--> TraceDB
    QiraCore <--> WebUI
    WebUI <-- "WebSocket\nCommunication" --> IDAPlugin
    IDAPlugin <--> IDAInterface
    IDAInterface <--> IDAPro
    
    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef secondary fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class QiraCore,TraceDB,WebUI,IDAPlugin,IDAInterface,IDAPro primary;
```

Sources: [ida/template.cpp:365-541](), [web/client/ida.js:1-90](), [ida/python/qira.py:1-65]()

## Plugin Architecture

The QIRA IDA Plugin comprises three main implementations:

1. **C++ Plugin**: The primary implementation for IDA Pro, implemented in the template.cpp file
2. **Python Plugin**: An alternative implementation using IDA's Python API
3. **Web Client Integration**: JavaScript code that handles communication between QIRA Web UI and the IDA plugin

### Communication Model

The plugin uses WebSockets for bidirectional communication between QIRA and IDA Pro, operating on port 3003. The communication architecture follows a message-based pattern, with specific command formats for different types of data.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "QIRA IDA Plugin"
    participant WebSocket as "WebSocket Server"
    participant WebUI as "QIRA Web UI"
    participant Core as "QIRA Core"
    
    WebUI->>WebSocket: Connect (ws://localhost:3003)
    activate WebSocket
    WebSocket-->>WebUI: Connection established
    
    IDA->>Plugin: User moves cursor
    Plugin->>WebSocket: "setiaddr 0xADDRESS"
    WebSocket->>WebUI: Message forwarded
    WebUI->>Core: Update current instruction address
    
    WebUI->>WebSocket: "setaddress 0xADDRESS"
    WebSocket->>Plugin: Message forwarded
    Plugin->>IDA: Jump to address
    
    IDA->>Plugin: User adds comment
    Plugin->>WebSocket: "setcmt 0xADDRESS COMMENT"
    WebSocket->>WebUI: Message forwarded
    WebUI->>Core: Store comment in database
    
    IDA->>Plugin: User renames symbol
    Plugin->>WebSocket: "setname 0xADDRESS NAME"
    WebSocket->>WebUI: Message forwarded
    WebUI->>Core: Update symbol name
```

Sources: [ida/template.cpp:125-363](), [web/client/ida.js:1-45](), [ida/python/qira.py:24-66]()

## Implementation Details

### C++ Plugin Implementation

The C++ plugin is the primary implementation, built to integrate with IDA Pro's SDK. It is composed of several key components:

1. **Message Queue System**: A queue implementation for managing WebSocket messages
2. **WebSocket Server**: Handles communication with the QIRA web interface
3. **IDA Event Hooks**: Monitors cursor position changes and other events
4. **UI Request Handlers**: Thread-safe functions for updating the IDA UI

```mermaid
flowchart TB
    subgraph "Plugin Entry Points"
        init["IDAP_init()"]
        term["IDAP_term()"]
        run["IDAP_run()"]
    end
    
    subgraph "WebSocket Components"
        wsServer["WebSocket Server\nlibwebsocket"]
        callbacks["WebSocket Callbacks"]
        queue["Message Queue"]
    end
    
    subgraph "IDA Integration"
        hook["hook() Event Handler"]
        names["send_names()"]
        comments["send_comments()"]
        address["update_address()"]
    end
    
    subgraph "UI Operations"
        jumpTo["thread_safe_jump_to()"]
        setName["thread_safe_set_name()"]
        setCmt["thread_safe_set_cmt()"]
        setColor["thread_safe_set_item_color()"]
    end
    
    init --> hook
    init --> wsServer
    term --> wsServer
    run --> names
    run --> comments
    
    hook --> address
    
    wsServer --> callbacks
    callbacks --> queue
    queue --> wsServer
    
    callbacks --> jumpTo
    callbacks --> setName
    callbacks --> setCmt
    callbacks --> setColor
    
    address --> wsServer
    names --> wsServer
    comments --> wsServer
```

Sources: [ida/template.cpp:27-122](), [ida/template.cpp:366-499](), [ida/template.cpp:502-539]()

### Python Plugin Implementation

The Python plugin provides an alternative implementation using IDA's Python API. It uses similar WebSocket communication but leverages Python's libraries and IDA's Python hooks.

Key components include:
- `QiraServer`: WebSocket server implementation
- `hook` classes: Various hooks into IDA's event system
- `qiraplugin_t`: Main plugin class implementing IDA's plugin interface

Sources: [ida/python/qira.py:114-163](), [ida/python/qira.py:67-113](), [ida/python/qira.py:809-820]()

### Message Protocol

The IDA plugin and QIRA web interface communicate using a simple text-based protocol over WebSockets. The following table outlines the main message types:

| Message Type | Direction | Format | Purpose |
|--------------|-----------|--------|---------|
| `setaddress` | QIRA → IDA | `setaddress 0xADDRESS` | Jump to address in IDA |
| `setiaddr` | IDA → QIRA | `setiaddr 0xADDRESS` | Update instruction address in QIRA |
| `setdaddr` | IDA → QIRA | `setdaddr 0xADDRESS` | Update data address in QIRA |
| `setname` | Both | `setname 0xADDRESS NAME` | Set/synchronize symbol name |
| `setcmt` | Both | `setcmt 0xADDRESS COMMENT` | Set/synchronize comment |
| `settrail` | QIRA → IDA | `settrail CLNUM,ADDR;CLNUM,ADDR;...` | Visualize execution trail in IDA |

Sources: [ida/template.cpp:268-328](), [web/client/ida.js:14-38](), [ida/python/qira.py:11-22]()

## Building and Installation

### Build Process

The IDA plugin uses a build script (`ida/build.sh`) to compile for different platforms and architectures. The script detects the platform (Linux/macOS) and builds both 32-bit and 64-bit versions of the plugin.

Key build outputs:
- Linux: `qira.plx` (32-bit) and `qira.plx64` (64-bit)
- macOS: `qira.pmc` (32-bit) and `qira.pmc64` (64-bit)

The build process requires:
- IDA SDK (set via `IDA_SDK` environment variable)
- IDA installation path (set via `IDA_DIR` environment variable on Linux)
- C++ compiler with support for IDA's API
- libwebsockets library

Sources: [ida/build.sh:1-44]()

### Installation

To install the plugin:
1. Build the plugin using `ida/build.sh`
2. The script automatically copies the plugin to the IDA plugins directory
3. Alternatively, manually copy the plugin files to IDA's plugin directory

## Integration with QIRA Web UI

The QIRA Web UI communicates with the IDA plugin through a JavaScript interface defined in `web/client/ida.js`. This interface manages the WebSocket connection and handles message passing between the web UI and IDA.

Key functions in the web UI integration:
- `do_ida_socket`: Establishes and manages WebSocket connection
- `send_cmd`: Sends commands to the IDA plugin
- Event handlers for address updates, trail visualization, and tag synchronization

```mermaid
flowchart LR
    subgraph "QIRA Web UI"
        direction TB
        UI["UI Components"]
        Session["Session State"]
        Stream["Stream API"]
        IdaJS["ida.js"]
    end
    
    subgraph "IDA Plugin"
        direction TB
        WebSocket["WebSocket Server"]
        Hook["IDA Hooks"]
        IdaUI["IDA UI"]
    end
    
    UI --> Session
    Session --> IdaJS
    IdaJS <--> WebSocket
    WebSocket --> Hook
    Hook --> IdaUI
    Stream <--> IdaJS
    
    IdaJS --"setaddress"--> WebSocket
    WebSocket --"setiaddr\nsetdaddr"--> IdaJS
    IdaJS --"settrail"--> WebSocket
    WebSocket --"setname\nsetcmt"--> IdaJS
    IdaJS --"settags"--> Stream
```

Sources: [web/client/ida.js:1-90](), [ida/template.cpp:379-427]()

## Usage and Features

### Auto-Synchronization

When the plugin is active, it automatically synchronizes:
- Current address position when the cursor moves in either IDA or QIRA
- Names and symbols defined in either tool
- Comments added in either tool

This bidirectional synchronization helps maintain a consistent view between static and dynamic analysis.

### Execution Trail Visualization

The plugin can visualize QIRA's execution trail in IDA by coloring instructions according to their execution order. This feature helps analysts understand control flow during specific execution traces.

The trail visualization uses a color gradient to show the sequence of recently executed instructions, with the most recent instructions highlighted more prominently.

### Manual Synchronization

Users can manually trigger synchronization by running the plugin from IDA (Alt-X by default), which will:
1. Send all names and symbols from IDA to QIRA
2. Send all comments from IDA to QIRA

This is useful when first connecting IDA to QIRA or when synchronization needs to be refreshed.

Sources: [ida/template.cpp:379-427](), [ida/template.cpp:517-521](), [ida/python/qira.py:139-154]()

## Architecture Support

The plugin supports various CPU architectures through integration with IDA Pro's architecture support and QIRA's architecture definitions:

| Architecture | Support | Notes |
|--------------|---------|-------|
| x86 (32-bit) | Full | Complete support in both C++ and Python plugins |
| x86-64 (64-bit) | Full | Complete support in both C++ and Python plugins |
| ARM | Full | Supported via architecture detection |
| PowerPC | Full | Supported via architecture detection |
| MIPS | Full | Supported via architecture detection |
| AArch64 | Full | Supported via architecture detection |

Sources: [middleware/arch.py:1-49](), [ida/template.cpp:221-229]()

## Conclusion

The QIRA IDA Plugin provides a crucial bridge between QIRA's dynamic analysis capabilities and IDA Pro's static analysis features. By maintaining synchronization of addresses, names, and comments, it enables analysts to seamlessly move between runtime traces and disassembly views, significantly enhancing the reverse engineering workflow.

The plugin's WebSocket-based communication architecture allows for flexible integration between the two tools while maintaining responsiveness and low latency. Both the C++ and Python implementations offer the same core functionality, providing options for different environments and preferences.

---

# Page: IDA Tools

# IDA Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra/parseida/gdb.sh](extra/parseida/gdb.sh)
- [extra/parseida/ltracer.sh](extra/parseida/ltracer.sh)
- [ida/bin/qira_ida66_linux.plx](ida/bin/qira_ida66_linux.plx)
- [ida/bin/qira_ida66_linux.plx64](ida/bin/qira_ida66_linux.plx64)
- [ida/build.sh](ida/build.sh)
- [ida/libs/mac_libwebsockets.a](ida/libs/mac_libwebsockets.a)
- [ida/python/qira.py](ida/python/qira.py)
- [ida/template.cpp](ida/template.cpp)
- [middleware/arch.py](middleware/arch.py)
- [web/client/ida.js](web/client/ida.js)

</details>



This page documents the IDA Pro integration tools provided by QIRA. These tools enable bidirectional communication between QIRA and IDA Pro, allowing users to leverage the strengths of both tools simultaneously during reverse engineering sessions. For information about the overall IDA integration architecture, see [IDA Integration](#6).

## 1. Overview

The IDA Tools component of QIRA provides utilities that facilitate communication between the QIRA trace analysis environment and IDA Pro's static analysis capabilities. This integration creates a powerful workflow where runtime information from QIRA can be synchronized with IDA's static analysis views, and vice versa.

The primary tools include:
- C++ IDA plugin for direct integration with IDA Pro
- Python-based IDA plugin (alternative implementation)
- Web client code for establishing connections with the plugins
- Build utilities for different platforms and architectures

Sources: [ida/template.cpp](), [ida/python/qira.py](), [web/client/ida.js]()

## 2. Architecture

The IDA Tools integration uses a WebSocket-based client-server architecture to maintain communication between QIRA and IDA Pro.

```mermaid
flowchart TD
    subgraph "IDA Pro"
        idaPlugin["IDA Plugin"]
        style idaPlugin stroke-width:2px
        
        hooks["IDA Notification Hooks"]
        wsServer["WebSocket Server (Port 3003)"]
        
        idaPlugin --> hooks
        idaPlugin --> wsServer
    end
    
    subgraph "QIRA Web Interface"
        webClient["Web Client"]
        style webClient stroke-width:2px
        
        wsClient["WebSocket Client"]
        uiUpdates["UI Updates"]
        
        webClient --> wsClient
        webClient --> uiUpdates
    end
    
    wsServer <-- "Bidirectional Communication" --> wsClient
    
    hooks --> |"Address Changes\nNames\nComments"| wsServer
    wsClient --> |"Jump Commands\nMetadata Updates"| uiUpdates
```

The communication architecture consists of:

1. **IDA Plugin**: Runs inside IDA Pro, hooking into IDA's notification system to detect user actions
2. **WebSocket Server**: Hosted inside the IDA plugin on port 3003
3. **WebSocket Client**: Running in the QIRA web interface, connects to the IDA plugin
4. **Bidirectional Updates**: Changes in either tool are propagated to the other

Sources: [ida/template.cpp:123-134](), [ida/template.cpp:451-489](), [web/client/ida.js:1-43]()

## 3. IDA Plugin

QIRA provides two implementations of the IDA plugin:

### 3.1. C++ Plugin

The C++ plugin is the primary implementation, providing full integration with IDA Pro. It's compiled as a native IDA plugin (.plx/.plx64 on Linux, .pmc/.pmc64 on macOS).

Key components:

```mermaid
classDiagram
    class "IDA_Plugin" {
        +IDAP_init()
        +IDAP_term()
        +IDAP_run()
        -hook()
        -WebSocket_thread()
    }
    
    class "WebSocket_Server" {
        -callback_qira()
        -callback_http()
        -start_websocket_thread()
        -exit_websocket_thread()
    }
    
    class "Synchronization" {
        -update_address()
        -send_names()
        -send_comments()
        -ws_send()
    }
    
    class "IDA_API_Wrappers" {
        -thread_safe_set_item_color()
        -thread_safe_set_name()
        -thread_safe_set_cmt()
        -thread_safe_jump_to()
    }
    
    "IDA_Plugin" --> "WebSocket_Server"
    "IDA_Plugin" --> "Synchronization"
    "Synchronization" --> "IDA_API_Wrappers"
    "WebSocket_Server" --> "Synchronization"
```

The plugin features:
- WebSocket server running on port 3003
- Thread-safe IDA API wrappers for UI updates
- Bidirectional synchronization for addresses, names, and comments
- Visual code path trail rendering

Sources: [ida/template.cpp:501-539](), [ida/template.cpp:366-427](), [ida/template.cpp:257-334]()

### 3.2. Python Plugin

The Python implementation provides similar functionality but is implemented in Python, leveraging IDA's Python API.

Key features:
- WebSocket server implementation in pure Python
- IDA hooks for UI events
- Address and metadata synchronization
- Cross-platform compatibility

Sources: [ida/python/qira.py:1-163](), [ida/python/qira.py:809-820]()

### 3.3. Plugin Installation

The build script compiles the C++ plugin for both 32-bit and 64-bit architectures:

| Platform | Architecture | Output File |
|----------|--------------|-------------|
| Linux    | 32-bit       | qira.plx    |
| Linux    | 64-bit       | qira.plx64  |
| macOS    | 32-bit       | qira.pmc    |
| macOS    | 64-bit       | qira.pmc64  |

The compiled plugins are automatically installed to the IDA Pro plugins directory specified by environment variables.

Sources: [ida/build.sh:1-44]()

## 4. Communication Protocol

The integration uses WebSockets for real-time bidirectional communication between QIRA and IDA Pro.

### 4.1. Message Types

The protocol uses simple text-based messages with the following formats:

| Direction       | Message Type  | Format                  | Purpose                               |
|-----------------|---------------|-------------------------|---------------------------------------|
| QIRA → IDA      | setaddress    | `setaddress 0xADDRESS`  | Jump to address in IDA                |
| QIRA → IDA      | setname       | `setname 0xADDR NAME`   | Set symbol name at address            |
| QIRA → IDA      | setcmt        | `setcmt 0xADDR COMMENT` | Set comment at address                |
| QIRA → IDA      | settrail      | `settrail CLNUM,ADDR;`  | Visual execution trail                |
| IDA → QIRA      | setiaddr      | `setiaddr 0xADDRESS`    | Set instruction address in QIRA       |
| IDA → QIRA      | setdaddr      | `setdaddr 0xADDRESS`    | Set data address in QIRA              |
| IDA → QIRA      | setname       | `setname 0xADDR NAME`   | Update symbol name in QIRA            |
| IDA → QIRA      | setcmt        | `setcmt 0xADDR COMMENT` | Update comment in QIRA                |

Sources: [ida/template.cpp:273-328](), [web/client/ida.js:14-38]()

### 4.2. Connection Sequence

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro Plugin"
    participant QIRA as "QIRA Web Interface"
    
    Note over IDA: Plugin initialization
    IDA->>IDA: Start WebSocket server on port 3003
    
    Note over QIRA: User loads QIRA interface
    QIRA->>IDA: Connect to WebSocket (ws://localhost:3003)
    IDA->>QIRA: Connection established
    
    Note over QIRA,IDA: Initial synchronization
    IDA->>QIRA: Send all names (setname messages)
    IDA->>QIRA: Send all comments (setcmt messages)
    
    Note over QIRA,IDA: Ongoing synchronization
    QIRA->>IDA: setaddress when QIRA position changes
    IDA->>QIRA: setiaddr/setdaddr when IDA cursor moves
    
    Note over QIRA,IDA: Metadata synchronization
    QIRA->>IDA: setname/setcmt when user adds metadata
    IDA->>QIRA: setname/setcmt when user adds metadata
```

Sources: [ida/template.cpp:517-521](), [web/client/ida.js:3-53]()

## 5. Features

### 5.1. Address Synchronization

The tools enable cursor position synchronization between QIRA and IDA Pro:

- When navigating in QIRA, the corresponding address is automatically highlighted in IDA
- When navigating in IDA, the QIRA view updates to show the relevant trace data for that address
- Different handling for code addresses (`setiaddr`) and data addresses (`setdaddr`)

Sources: [ida/template.cpp:429-447](), [web/client/ida.js:55-58]()

### 5.2. Metadata Synchronization

Bidirectional synchronization of analysis metadata:

- Symbol names defined in either tool are propagated to the other
- Comments added in either tool are synchronized
- Tags and analysis markers can be shared between the environments

Sources: [ida/template.cpp:378-427](), [web/client/ida.js:60-74]()

### 5.3. Execution Trail Visualization

The plugin can visualize QIRA's execution trace directly within IDA:

```mermaid
flowchart LR
    subgraph "QIRA"
        trailData["Trail Data"]
        trailMsg["settrail Message"]
    end
    
    subgraph "IDA Pro"
        parseTrail["Parse Trail"]
        colorBlocks["Color Instruction Blocks"]
        gradient["Apply Color Gradient"]
    end
    
    trailData --> trailMsg
    trailMsg --> parseTrail
    parseTrail --> colorBlocks
    colorBlocks --> gradient
```

The trail visualization:
- Uses a color gradient to show the execution path
- Most recent instructions have brighter colors
- Older instructions fade to white
- Limited to the most recent 15 instructions for clarity

Sources: [ida/template.cpp:189-230](), [web/client/ida.js:76-90]()

## 6. Time-Based Optimizations

The IDA plugin includes optimizations to handle the high volume of updates that can occur during active analysis:

```mermaid
flowchart TD
    userAction["User Action in QIRA/IDA"]
    checkTime["Check Time Since Last Update"]
    decision{"Sufficient Time Elapsed?"}
    updateView["Update View"]
    skip["Skip Update"]
    
    userAction --> checkTime
    checkTime --> decision
    decision -- "Yes" --> updateView
    decision -- "No" --> skip
```

Key optimizations include:
- Delayed trail drawing (200ms delay) to prevent IDA UI race conditions
- Queue-based message processing to prevent overwhelming the IDA UI
- Thread-safe UI update wrappers for all IDA API calls

Sources: [ida/template.cpp:23-23](), [ida/template.cpp:44-122](), [ida/template.cpp:138-152]()

## 7. Building the Tools

The build process for the IDA plugin is managed by the `ida/build.sh` script, which:

1. Detects the host platform (Linux or macOS)
2. Sets appropriate output filenames based on platform
3. Compiles 32-bit and 64-bit versions of the plugin
4. Links against the necessary libraries (including libwebsockets)
5. Installs the plugins to the IDA Pro plugins directory
6. Copies the plugins to QIRA's bin directory for distribution

Environment variables required:
- `IDA_SDK`: Path to the IDA SDK
- `IDA_DIR`: Path to the IDA installation directory (Linux only)

Sources: [ida/build.sh:1-44]()

## 8. Debugging and Development

For plugin developers, QIRA provides additional tools for debugging the IDA integration:

- `parseida/ltracer.sh`: ltrace-based function call tracing for the plugin
- `parseida/gdb.sh`: GDB debugging script for the Python plugin

These tools help developers understand the internal behavior of IDA Pro and troubleshoot integration issues.

Sources: [extra/parseida/ltracer.sh:1-3](), [extra/parseida/gdb.sh:1-3]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [fetchlibs.sh](fetchlibs.sh)
- [requirements.txt](requirements.txt)
- [run_tests.sh](run_tests.sh)
- [run_tests_static.sh](run_tests_static.sh)

</details>



This document provides essential information for developers who want to work with or contribute to the QIRA (QEMU Interactive Runtime Analyser) codebase. It covers setting up a development environment, running tests, and contributing to the project. For an overview of QIRA's architecture, see [Architecture Overview](#1.2).

## Development Environment Setup

Setting up a development environment for QIRA requires a few steps to ensure all dependencies are properly installed and configured.

### Prerequisites

- Python 2.7
- GCC/G++ (4.8+ recommended)
- Clang (for some components)
- Git

### Setting Up Your Environment

1. Clone the repository
2. Install dependencies
3. Set up the virtual environment

```bash
git clone https://github.com/geohot/qira.git
cd qira
./install.sh
source venv/bin/activate
```

The `install.sh` script handles the installation of all required dependencies, including setting up a Python virtual environment.

### Dependencies

QIRA relies on several Python packages and system libraries:

```mermaid
graph TD
    subgraph "Python Dependencies"
        Flask["Flask (Web server)"]
        SocketIO["Flask-SocketIO (WebSocket)"]
        Capstone["Capstone (Disassembly)"]
        Pyelftools["pyelftools (ELF parsing)"]
        Pillow["Pillow (Image processing)"]
    end
    
    subgraph "System Components"
        QEMU["QEMU (Tracing backend)"]
        PIN["PIN (Alternative tracer)"]
    end
    
    QIRA["QIRA Core"] --> Flask
    QIRA --> SocketIO
    QIRA --> Capstone
    QIRA --> Pyelftools
    QIRA --> Pillow
    QIRA --> QEMU
    QIRA --> PIN
```

The exact version requirements for Python packages are defined in the requirements.txt file:

Sources: [requirements.txt:1-28]()

## Project Structure and Workflow

The QIRA codebase is organized into several components, each with a specific role in the system.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Dev["Developer"] -->|"1. Makes changes"| Code["Code"]
        Code -->|"2. Run unit tests"| UnitTests["Unit Tests"]
        UnitTests -->|"3. Run integration tests"| IntegrationTests["Integration Tests"]
        IntegrationTests -->|"4. Submit PR"| PR["Pull Request"]
    end
    
    subgraph "Testing Components"
        UnitTests -->|"Uses"| Nose["nose (Test runner)"]
        IntegrationTests -->|"Uses"| RunTests["run_tests.sh"]
        StaticTests["Static Analysis Tests"] -->|"Uses"| RunTestsStatic["run_tests_static.sh"]
    end
    
    Dev -->|"Can also run"| StaticTests
```

### Development Workflow

1. Make changes to the codebase
2. Run unit tests to verify functionality
3. Run integration tests to ensure system-wide compatibility
4. Submit a pull request with your changes

Sources: [run_tests.sh:1-28](), [run_tests_static.sh:1-15](), [.travis.yml:1-25]()

## Testing

Testing is a critical part of the QIRA development process. The project includes several types of tests to ensure functionality across different components.

### Running Tests

QIRA provides several scripts for running tests:

| Script | Purpose | Command |
|--------|---------|---------|
| `run_tests.sh` | Run unit and integration tests | `./run_tests.sh` |
| `run_tests_static.sh` | Run static analysis tests | `./run_tests_static.sh` |
| `run_tests.sh distrib` | Test distribution package | `./run_tests.sh distrib` |

### Unit Tests

Unit tests use the `nose` testing framework and can be run with:

```bash
source venv/bin/activate
nosetests -v -s
```

### Integration Tests

Integration tests launch QIRA with a test binary and verify that the web interface loads correctly:

```bash
./qira qira_tests/bin/loop &
# Wait for QIRA to start
curl http://localhost:3002/ | grep "<title>qira</title>"
```

### Static Analysis Tests

Static analysis tests verify the functionality of QIRA's static analysis components:

```bash
cd tests_auto
python autogen.py --dwarf
cd ../static2
python testing.py
```

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant TestRunner as "Test Runner"
    participant QIRA as "QIRA Core"
    participant Web as "Web Server"
    
    Dev->>TestRunner: ./run_tests.sh
    TestRunner->>TestRunner: Activate virtual environment
    TestRunner->>TestRunner: Run unit tests with nose
    TestRunner->>QIRA: Start QIRA with test binary
    QIRA->>Web: Start web server
    TestRunner->>Web: Verify web interface loads
    Web-->>TestRunner: Return HTML response
    TestRunner-->>Dev: Report test results
```

Sources: [run_tests.sh:12-26](), [run_tests_static.sh:3-14]()

## Cross-Platform Development

QIRA supports multiple architectures through its tracing backends. The `fetchlibs.sh` script is used to fetch libraries for different architectures during development.

```mermaid
graph TD
    subgraph "Supported Architectures"
        X86["x86/x86_64"]
        ARM["ARM (armhf, armel, arm64)"]
        PowerPC["PowerPC"]
        MIPS["MIPS/MIPSEL"]
    end
    
    subgraph "Tracing Backends"
        QEMU["QEMU Tracer"]
        PIN["PIN Tracer"]
    end
    
    FetchLibs["fetchlibs.sh"] -->|"Downloads libraries for"| X86
    FetchLibs -->|"Downloads libraries for"| ARM
    FetchLibs -->|"Downloads libraries for"| PowerPC
    FetchLibs -->|"Downloads libraries for"| MIPS
    
    X86 --> QEMU
    ARM --> QEMU
    PowerPC --> QEMU
    MIPS --> QEMU
    
    X86 --> PIN
```

The `fetchlibs.sh` script uses debootstrap to download the necessary libraries for different architectures:

Sources: [fetchlibs.sh:1-70]()

## Continuous Integration

QIRA uses Travis CI for continuous integration testing. The CI pipeline runs the test suite on each pull request to ensure code quality.

```mermaid
flowchart TD
    PR["Pull Request"] -->|"Triggers"| Travis["Travis CI"]
    Travis -->|"1. Install dependencies"| Install["./install.sh"]
    Install -->|"2. Run tests"| Tests["./run_tests.sh"]
    Tests -->|"3. Run static tests"| StaticTests["./run_tests_static.sh"]
    StaticTests -->|"Pass/Fail"| Result["Build Result"]
    Result -->|"Report back to"| PR
```

The Travis CI configuration specifies:
- Python 2.7 environment
- GCC/G++ 4.8
- Clang for some components

Sources: [.travis.yml:1-25]()

## Contributing Guidelines

When contributing to QIRA, developers should follow these guidelines:

### Code Structure

```mermaid
flowchart TD
    subgraph "QIRA Component Structure"
        Core["qira.py (Core entry point)"]
        Middleware["middleware/ (Data processing)"]
        Web["web/ (Web interface)"]
        Tracers["tracers/ (Execution tracing)"]
        Static["static2/ (Static analysis)"]
        Tests["tests/ (Test suite)"]
    end
    
    Developer["Developer"] -->|"1. Identify component"| Core
    Developer -->|"May modify"| Middleware
    Developer -->|"May modify"| Web
    Developer -->|"May modify"| Tracers
    Developer -->|"May modify"| Static
    Developer -->|"Should add"| Tests
```

### Contribution Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure tests pass (`./run_tests.sh` and `./run_tests_static.sh`)
5. Submit a pull request

### Testing Requirements

All new features or bug fixes should include appropriate tests:
- Unit tests for individual components
- Integration tests for system-wide changes
- Static analysis tests for static analysis features

Sources: [run_tests.sh:1-28](), [run_tests_static.sh:1-15]()

## Distribution Building

QIRA supports building distribution packages for easier deployment. The distribution process is tested with:

```bash
./run_tests.sh distrib
```

This runs:
1. `./bdistrib.sh` to build the distribution package
2. Installs the package from the `distrib/qira` directory
3. Runs tests against the installed distribution

Sources: [run_tests.sh:4-10]()

## Development Tools and Utilities

QIRA provides several utilities to help with development:

### Testing Utilities

- `qira_tests/bin/loop`: Test binary for integration tests
- `tests_auto/autogen.py`: Generates test cases for static analysis
- `static2/testing.py`: Tests for the static analysis component

Sources: [run_tests.sh:16](), [run_tests_static.sh:9-13]()

### Environment Management

The Python virtual environment is used to isolate the QIRA dependencies from the system Python installation:

```bash
source venv/bin/activate  # Activate the virtual environment
deactivate                # Deactivate when finished
```

Sources: [run_tests.sh:12](), [run_tests_static.sh:3]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [qira_tests/test_qiradb.py](qira_tests/test_qiradb.py)
- [requirements.txt](requirements.txt)
- [run_tests.sh](run_tests.sh)
- [run_tests_static.sh](run_tests_static.sh)

</details>



This document explains QIRA's testing infrastructure, how to run tests, and the organization of the test components. It is intended for developers who want to contribute to QIRA or verify that their changes don't break existing functionality.

For information about contributing to QIRA beyond testing, see [Contributing](#7.2).

## Testing Infrastructure Overview

QIRA employs several types of tests:
- Unit tests for core components
- Integration tests for the web interface and binary execution
- Static analysis tests for verifying the static analysis engine

The testing infrastructure consists of shell scripts, test files, and continuous integration configuration.

### Testing Components Diagram

```mermaid
graph TD
    TestSuite["QIRA Test Suite"] --> UnitTests["Unit Tests"]
    TestSuite --> IntegrationTests["Integration Tests"]
    TestSuite --> StaticTests["Static Analysis Tests"]
    
    UnitTests --> Nose["nose Test Runner"]
    UnitTests --> QiraDBTests["QiraDB Tests (test_qiradb.py)"]
    
    IntegrationTests --> WebTest["Web Interface Test (curl test)"]
    IntegrationTests --> BinaryTest["Binary Execution Test (bin/loop)"]
    
    StaticTests --> DwarfTests["DWARF Tests (autogen.py)"]
    StaticTests --> Static2Tests["Static2 Tests (testing.py)"]
    
    RunTests["run_tests.sh"] --> Nose
    RunTests --> WebTest
    RunTests --> BinaryTest
    
    RunTestsStatic["run_tests_static.sh"] --> DwarfTests
    RunTestsStatic --> Static2Tests
    
    TravisCI[".travis.yml"] --> RunTests
    TravisCI --> RunTestsStatic
```

Sources: [run_tests.sh:1-28](), [run_tests_static.sh:1-15](), [.travis.yml:1-25]()

## Test Execution Scripts

QIRA provides two main test execution scripts:

1. **run_tests.sh**: Executes unit tests and integration tests
   - Activates the Python virtual environment
   - Runs nose tests for Python unit tests
   - Launches QIRA with a test binary for integration testing
   - Tests the web interface using curl

2. **run_tests_static.sh**: Executes static analysis tests
   - Activates the Python virtual environment
   - Runs DWARF tests using `autogen.py`
   - Runs static analysis tests using `testing.py`

### Execution Flow

```mermaid
flowchart TD
    Start["Start Testing"] --> RunMainTests["run_tests.sh"]
    Start --> RunStaticTests["run_tests_static.sh"]
    
    RunMainTests --> ActivateVenv["Activate Virtual Environment<br>source venv/bin/activate"]
    ActivateVenv --> RunNoseTests["Run Unit Tests<br>nosetests -v -s"]
    
    RunMainTests --> StartQIRA["Start QIRA with Test Binary<br>./qira qira_tests/bin/loop"]
    StartQIRA --> TestWebInterface["Test Web Interface<br>curl http://localhost:3002/"]
    
    RunStaticTests --> ActivateVenv2["Activate Virtual Environment<br>source venv/bin/activate"]
    ActivateVenv2 --> RunAutogen["Run DWARF Tests<br>autogen.py --dwarf"]
    RunAutogen --> RunStatic2["Run Static Analysis Tests<br>testing.py"]
    
    RunNoseTests --> CheckResults["Check Test Results"]
    TestWebInterface --> CheckResults
    RunStatic2 --> CheckResults
```

Sources: [run_tests.sh:1-28](), [run_tests_static.sh:1-15]()

## Core Test Components

### QiraDB Tests

The `test_qiradb.py` file tests the core database functionality in QIRA, which is responsible for storing and retrieving trace data.

| Test Function | Description | Expected Result |
|---------------|-------------|-----------------|
| Creation of PyTrace | Creates a trace object from hello_trace binary | Trace initialized |
| get_maxclnum() | Gets maximum change number | 116 |
| get_minclnum() | Gets minimum change number | 0 |
| fetch_clnums_by_address_and_type() | Retrieves change numbers by memory address and type | [0,2] |
| fetch_registers() | Retrieves register values at a specific change | Specific register values |
| fetch_memory() | Retrieves memory contents at various changes | Memory contents valid |
| fetch_changes_by_clnum() | Retrieves all changes for a specific change number | Changes for clnum 2 |
| get_pmaps() | Retrieves process memory maps | Valid memory maps |

The test creates a `PyTrace` object from the test binary, waits for updates, then verifies that various database operations return expected results.

Sources: [qira_tests/test_qiradb.py:1-62]()

### Integration Tests

The integration test in `run_tests.sh` verifies that QIRA can:
1. Start correctly with a test binary (`qira_tests/bin/loop`)
2. Serve the web interface on port 3002
3. Return the expected HTML content from the web interface

This test ensures that the entire QIRA pipeline from binary loading to web interface presentation works correctly.

Sources: [run_tests.sh:15-24]()

## Continuous Integration

QIRA uses Travis CI for continuous integration testing. The `.travis.yml` file configures:

- Python 2.7 environment
- Required compiler tools (gcc-4.8, g++-4.8, clang)
- QIRA installation via `./install.sh`
- Test execution via `./run_tests.sh` and `./run_tests_static.sh`

| CI Step | Description |
|---------|-------------|
| Environment Setup | Configures Python 2.7 and compilers |
| Installation | Runs `./install.sh` to set up QIRA |
| Test Execution | Runs both test scripts |

Sources: [.travis.yml:1-25]()

## Static Analysis Tests

The static analysis tests verify QIRA's ability to analyze binaries statically.

```mermaid
graph TD
    StaticTests["Static Analysis Tests"] --> TestsAuto["tests_auto Directory"]
    StaticTests --> Static2["static2 Directory"]
    
    TestsAuto --> Autogen["autogen.py --dwarf"]
    Autogen --> DWARF["DWARF Debug Info Testing"]
    
    Static2 --> Testing["testing.py"]
    Testing --> FunctionAnalysis["Function Detection & Analysis"]
    Testing --> BasicBlocks["Basic Block Analysis"]
    Testing --> ControlFlow["Control Flow Graph Construction"]
```

The DWARF tests in `tests_auto` verify that QIRA correctly processes debugging information in binaries.

The static2 tests verify the core static analysis functionality, including function detection, basic block analysis, and control flow graph construction.

Sources: [run_tests_static.sh:1-15]()

## Running Tests

### Running All Tests

To run all tests, execute:

```bash
./run_tests.sh
./run_tests_static.sh
```

### Running Specific Tests

To run only unit tests:

```bash
source venv/bin/activate
nosetests -v -s
```

To run a specific test file:

```bash
source venv/bin/activate
python -m nose qira_tests/test_qiradb.py
```

### Test Dependencies

The test system requires these Python packages (specified in requirements.txt):

- nose: Python test runner
- socketIO-client: For testing WebSocket communication
- requests: For HTTP API testing

Sources: [requirements.txt:1-29]()

## Adding New Tests

When adding new tests to QIRA:

1. For unit tests:
   - Create Python files with the prefix `test_`
   - Use the Python `assert` statement to verify expected behavior
   - Ensure tests can be discovered by nose

2. For integration tests:
   - Add test binaries to `qira_tests/bin/`
   - Update the integration test script if necessary

3. For static analysis tests:
   - Add test cases to the appropriate directory under `tests_auto` or `static2`

## Troubleshooting

Common issues when running tests:

- **Missing dependencies**: Ensure all dependencies are installed via `./install.sh`
- **Virtual environment not active**: Run `source venv/bin/activate` before testing
- **Port conflicts**: Ensure no other service is using port 3002 for integration tests
- **Permissions issues**: Make sure test binaries are executable

If tests fail, examine the detailed output for specific error messages. The `-v` flag for nosetests provides verbose output to help diagnose issues.

For debugging test failures, you can add additional print statements to the test scripts or run individual tests to isolate the problem.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [fetchlibs.sh](fetchlibs.sh)
- [requirements.txt](requirements.txt)
- [run_tests.sh](run_tests.sh)
- [run_tests_static.sh](run_tests_static.sh)

</details>



This document provides technical guidance for developers who want to contribute to QIRA (QEMU Interactive Runtime Analyser). It covers development environment setup, testing procedures, code organization, and contribution workflow.

For information about using QIRA, see [Overview](#1). For testing details, see [Testing](#7.1).

## Development Environment Setup

### Prerequisites

Before contributing to QIRA, you need to install the following dependencies:

| Dependency | Purpose |
|------------|---------|
| Python 2.7 | Runtime environment |
| GCC/G++ 4.8+ | Compilation tools |
| Clang | Alternative compiler |
| debootstrap | Cross-architecture library fetching |
| debian-archive-keyring | Library verification |

### Repository Setup

1. Fork the QIRA repository on GitHub
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/qira.git
   cd qira
   ```
3. Run the installation script:
   ```bash
   ./install.sh
   ```

The installation script creates a Python virtual environment and installs all dependencies specified in `requirements.txt`.

Sources: [requirements.txt:1-28](), [.travis.yml:1-24]()

### Python Dependencies

QIRA relies on several critical Python packages:

```mermaid
graph TD
    subgraph "QIRA Dependencies"
        QIRA["QIRA System"] -->|"Web Server"| Flask["Flask"]
        QIRA -->|"WebSockets"| SocketIO["Flask-SocketIO"]
        QIRA -->|"Disassembly"| Capstone["Capstone"]
        QIRA -->|"ELF Parsing"| PyELFTools["pyelftools"]
        QIRA -->|"Memory Visualization"| Hexdump["hexdump"]
        QIRA -->|"Graph Generation"| PyDot["pydot"]
        Flask -->|"Template Engine"| Jinja["Jinja2"]
        SocketIO -->|"Engine"| EngineIO["python-engineio"]
    end
```

Always activate the virtual environment before development:

```bash
source venv/bin/activate
```

Sources: [requirements.txt:1-28](), [run_tests.sh:12]()

## Contribution Workflow

The following diagram shows the standard workflow for contributing to QIRA:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Repository"
    participant Tests as "Test Suite"
    participant Fork as "Forked Repository"
    participant Upstream as "geohot/qira"
    participant CI as "Travis CI"

    Dev->>Local: git checkout -b feature-branch
    Dev->>Local: Make code changes
    Dev->>Tests: Run ./run_tests.sh
    Tests-->>Dev: Test results
    opt Static Analysis Changes
        Dev->>Tests: Run ./run_tests_static.sh
    end
    alt Tests pass
        Dev->>Local: git commit changes
        Dev->>Fork: git push to fork
        Dev->>Upstream: Create Pull Request
        Upstream->>CI: Trigger Travis CI tests
        CI-->>Upstream: Test results
        alt CI passes
            Upstream->>Upstream: Review process
            Upstream->>Upstream: Merge PR
        else CI fails
            Upstream-->>Dev: Request changes
        end
    else Tests fail
        Tests-->>Dev: Fix failing tests
    end
```

Sources: [.travis.yml:17-23](), [run_tests.sh:1-28]()

## Testing Your Changes

QIRA uses multiple testing mechanisms to ensure code quality. Always run all tests before submitting a pull request.

### Basic Testing Infrastructure

The following diagram shows how the testing infrastructure relates to QIRA components:

```mermaid
graph TD
    subgraph "QIRA Components"
        Core["qira.py"]
        Tracers["qemu_build/"]
        WebUI["middleware.py, web/"]
        DB["db/"]
        Static["static2/"]
    end
    
    subgraph "Testing Infrastructure"
        RunTests["run_tests.sh"]
        RunTestsStatic["run_tests_static.sh"]
        Nose["nosetests"]
        Integration["Browser Test"]
        StaticTests["static2/testing.py"]
        AutoTests["tests_auto/autogen.py"]
    end
    
    RunTests -->|"Tests"| Core
    RunTests -->|"Tests"| WebUI
    RunTests -->|"Runs"| Nose
    RunTests -->|"Runs"| Integration
    
    RunTestsStatic -->|"Tests"| Static
    RunTestsStatic -->|"Runs"| StaticTests
    RunTestsStatic -->|"Runs"| AutoTests
    
    Nose -.->|"Unit Tests"| Core
    Nose -.->|"Unit Tests"| Tracers
    Nose -.->|"Unit Tests"| DB
    
    Integration -.->|"Tests"| WebUI
    Integration -.->|"Calls"| Core
    
    StaticTests -.->|"Tests"| Static
    AutoTests -->|"--dwarf option"| StaticTests
```

Sources: [run_tests.sh:12-24](), [run_tests_static.sh:3-13]()

### Running Tests

To execute the basic test suite:

```bash
./run_tests.sh
```

This script:
1. Activates the Python virtual environment
2. Runs `nosetests -v -s` for unit tests
3. Launches QIRA with a test binary (`qira_tests/bin/loop`)
4. Verifies the web UI is accessible on port 3002

For static analysis testing:

```bash
./run_tests_static.sh
```

This script:
1. Activates the virtual environment
2. Runs DWARF debugging tests in the `tests_auto` directory
3. Executes static analysis tests via `static2/testing.py`

To test distribution packaging:

```bash
./run_tests.sh distrib
```

Sources: [run_tests.sh:1-28](), [run_tests_static.sh:1-14]()

## Cross-Architecture Development

QIRA supports multiple CPU architectures. When implementing features that may behave differently across architectures, you should test on relevant platforms.

### Fetching Architecture Libraries

The `fetchlibs.sh` script downloads required libraries for various architectures:

```bash
./fetchlibs.sh
```

The following architectures are supported:

| Architecture | Distribution | Suite |
|--------------|-------------|-------|
| armhf | Ubuntu | trusty |
| armel | Ubuntu | precise |
| powerpc | Ubuntu | trusty |
| arm64 | Ubuntu | trusty |
| i386 | Ubuntu | trusty |
| mips | Debian | jessie |
| mipsel | Debian | jessie |

Sources: [fetchlibs.sh:59-66]()

## Continuous Integration

QIRA uses Travis CI for automated testing. Every pull request triggers CI builds to verify code quality before merging.

The CI configuration in `.travis.yml` defines:
- Python 2.7 environment
- GCC 4.8 and G++ 4.8
- Clang compiler
- Automatic test execution

```mermaid
graph TD
    subgraph "Travis CI Pipeline"
        PR["Pull Request"]
        Install["./install.sh"]
        Tests["./run_tests.sh"]
        StaticTests["./run_tests_static.sh"]
        Result["Build Result"]
    end
    
    PR -->|"Triggers"| Install
    Install -->|"Runs"| Tests
    Tests -->|"Followed by"| StaticTests
    StaticTests -->|"Determines"| Result
    Result -->|"Pass/Fail"| PR
```

Sources: [.travis.yml:1-24]()

## Pull Request Guidelines

1. Create a focused branch for your changes
2. Ensure all tests pass locally before submitting
3. Follow the existing code style
4. Add appropriate tests for new functionality
5. Update relevant documentation
6. Submit a pull request with a clear description of changes
7. Be responsive to review feedback

## Documentation Standards

- Update relevant documentation for user-facing changes
- Include code comments for complex logic
- Consider updating or creating wiki pages for significant features