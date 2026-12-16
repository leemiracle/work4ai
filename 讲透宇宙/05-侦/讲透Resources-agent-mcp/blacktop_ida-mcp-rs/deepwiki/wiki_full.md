# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of `ida-mcp`, a headless IDA Pro MCP (Model Context Protocol) server that enables AI agents to perform automated reverse engineering tasks. It covers the system's purpose, major components, key design decisions, and data flow patterns.

`ida-mcp` bridges the gap between modern AI reasoning and the industry-standard binary analysis capabilities of IDA Pro. By exposing IDA's internal API through a standardized protocol, it allows LLMs to "see" and "interact" with binary code in a structured way.

Sources: [README.md:1-15](), [Cargo.toml:1-11]()

## What is ida-mcp?

`ida-mcp` is a Rust application that exposes IDA Pro's analysis capabilities through the Model Context Protocol (MCP), allowing AI agents like Claude, Cursor, and Codex to interact with IDA Pro for binary analysis, disassembly, and decompilation tasks. The server operates in headless mode, requiring no GUI, and provides structured access to IDA's features through 60+ categorized tools.

The project bridges two complex systems:
- **IDA Pro SDK** (C++ native libraries) via the `idalib` Rust wrapper [Cargo.toml:15-15]()
- **MCP Protocol** via the `rmcp` library for server implementation [Cargo.toml:16-16]()

**Key capabilities:**
- Open and analyze binary files (ELF, PE, Mach-O) and IDA databases (`.idb`, `.i64`)
- Disassemble and decompile code at arbitrary addresses
- Query function lists, cross-references, imports/exports, and control flow
- Search for strings, bytes, and patterns
- Execute IDAPython scripts for custom analysis
- Load and analyze Apple `dyld_shared_cache` modules
- Support both single-client (stdio) and multi-client (HTTP/SSE) operation

Sources: [README.md:1-15](), [Cargo.toml:1-11](), [README.md:166-188]()

## System Architecture

The following diagram shows the major architectural layers and their corresponding code modules:

### System Component Diagram
```mermaid
graph TB
    subgraph "Client Layer"
        AIAgent["AI Agent<br/>(Claude, Cursor, Codex)"]
    end
    
    subgraph "Transport Layer - src/"
        StdioTransport["main.rs::Command::Serve<br/>stdio() transport<br/>JSONL over stdin/stdout"]
        HttpTransport["main.rs::Command::ServeHttp<br/>StreamableHttpService<br/>HTTP/SSE transport"]
    end
    
    subgraph "Server Layer - src/server/"
        McpServer["mod.rs::IdaMcpServer<br/>ServerMode enum<br/>Tool routing + execution"]
        ToolRegistry["src/tool_registry.rs::TOOL_REGISTRY<br/>LazyLock<Vec<ToolInfo>><br/>60+ tool definitions"]
        RequestStructs["requests.rs<br/>40+ request structs<br/>serde + schemars validation"]
    end
    
    subgraph "Worker Layer - src/ida/"
        IdaWorker["worker.rs::IdaWorker<br/>mpsc::sync_channel<64><br/>Async → sync bridge"]
        TaskRegistry["tasks.rs::TaskRegistry<br/>HashMap<task_id, status><br/>Background idat processes"]
    end
    
    subgraph "IDA Integration - src/ida/"
        IdalibWrapper["mod.rs::ida_* functions<br/>Safe Rust wrappers"]
        Lock["lock.rs::McpLock<br/>fcntl-based .imcp files<br/>Concurrency control"]
    end
    
    subgraph "Native Layer"
        Idalib["idalib crate<br/>idalib-sys FFI<br/>autocxx/cxx bindings"]
        IDA["IDA Pro 9.4+ SDK<br/>libida.dylib/so/dll"]
    end
    
    AIAgent -->|MCP protocol| StdioTransport
    AIAgent -->|MCP protocol| HttpTransport
    
    StdioTransport --> McpServer
    HttpTransport --> McpServer
    
    McpServer --> ToolRegistry
    McpServer --> RequestStructs
    McpServer --> IdaWorker
    McpServer --> TaskRegistry
    
    IdaWorker --> IdalibWrapper
    TaskRegistry --> IdalibWrapper
    
    IdalibWrapper --> Lock
    IdalibWrapper --> Idalib
    
    Idalib --> IDA
```

**Layer Responsibilities:**

| Layer | Key Components | Purpose |
|-------|---------------|---------|
| **Client** | AI agents | Initiate MCP tool calls and consume results |
| **Transport** | `stdio()`, `StreamableHttpService` | Protocol serialization (JSON-RPC) and connection management |
| **Server** | `IdaMcpServer`, `TOOL_REGISTRY` | Route tool calls, validate requests, manage sessions |
| **Worker** | `IdaWorker`, `TaskRegistry` | Bridge async server to synchronous IDA operations |
| **Integration** | `ida_*` wrappers, `McpLock` | Provide safe Rust API to IDA, handle concurrency |
| **Native** | `idalib` crate, IDA SDK | C++ FFI boundary and native IDA functionality |

Sources: [README.md:1-15](), [Cargo.toml:12-31](), [src/main.rs](), [src/server/mod.rs](), [src/tool_registry.rs]()

## Key Design Decisions

### Threading Architecture: Main Thread Requirement

IDA Pro's libraries **must execute on the main thread**. To accommodate this constraint while providing an async MCP server, `ida-mcp` implements a dual-threaded model:

### Threading and Communication Model
```mermaid
graph LR
    subgraph "Background Thread"
        AsyncServer["tokio runtime<br/>IdaMcpServer<br/>Async MCP handlers"]
    end
    
    subgraph "Main Thread"
        IDALoop["ida::run_ida_loop<br/>while let Ok(msg) = rx.recv()<br/>Synchronous IDA calls"]
    end
    
    subgraph "Communication"
        Channel["mpsc::sync_channel<64><br/>IdaMessage enum<br/>Bounded queue"]
    end
    
    AsyncServer -->|"send(IdaMessage)"| Channel
    Channel -->|"recv()"| IDALoop
    IDALoop -->|"oneshot::Sender"| AsyncServer
```

**Implementation details:**
- `main.rs` spawns the tokio runtime on a background thread.
- `src/ida/worker.rs` provides `IdaWorker` with a bounded channel (capacity 64).
- `IdaMessage` enum variants represent different IDA operations.
- Each message includes a `oneshot::Sender` for returning results.
- `src/ida/mod.rs` contains the `run_ida_loop` which processes messages sequentially on the main thread.

This pattern ensures IDA's thread-safety requirements while maintaining async performance for I/O operations.

Sources: [src/main.rs](), [src/ida/worker.rs](), [src/ida/mod.rs]()

### Database Concurrency: McpLock System

Multiple processes or clients attempting to access the same IDA database simultaneously will cause corruption. The `McpLock` system prevents this using filesystem-level advisory locks.

**Implementation:**
- `src/ida/lock.rs:McpLock` creates a `.imcp` file alongside the database.
- Uses `fcntl(F_SETLK)` on Unix for non-blocking advisory locks.
- Stores PID in lockfile for stale lock detection.
- Windows implementation uses `windows-sys` for registry and threading checks. [Cargo.toml:36-42]()
- Locks are automatically released on process exit or database closure.

Sources: [src/ida/lock.rs](), [Cargo.toml:36-42]()

### Dependency Chain: C++ FFI Complexity

The integration with IDA Pro requires a complex dependency chain to bridge Rust and C++:

```mermaid
graph TB
    Application["ida-mcp application<br/>Pure Rust code"]
    IdalibCrate["idalib crate<br/>High-level Rust API<br/>Safe wrappers"]
    IdalibSys["idalib-sys<br/>Low-level FFI bindings<br/>autocxx-generated"]
    Autocxx["autocxx 0.27<br/>Automatic C++ binding<br/>generation"]
    Cxx["cxx 1.0<br/>Safe FFI bridge<br/>Type safety"]
    SDK["IDA Pro SDK 9.4<br/>C++ headers + libraries<br/>libida.dylib/so/dll"]
    
    Application --> IdalibCrate
    IdalibCrate --> IdalibSys
    IdalibSys --> Autocxx
    IdalibSys --> Cxx
    Autocxx --> Cxx
    IdalibSys --> SDK
```

**Build-time configuration:**
- `build.rs` uses `idalib-build` to locate IDA installation via `IDADIR`. [Cargo.toml:46-46]()
- Configures RPATH for runtime library resolution on macOS/Linux.
- `.cargo/config.toml` sets linker flags to resolve symbol duplication from `autocxx`.

Sources: [Cargo.lock:127-228](), [Cargo.toml:44-47](), [Cargo.lock:869-907]()

## Request Processing Flow

The following sequence illustrates how a tool invocation (e.g., `disasm_by_name`) flows through the system:

```mermaid
sequenceDiagram
    participant Client as AI Agent
    participant Transport as stdio/HTTP Transport
    participant Server as IdaMcpServer
    participant Registry as TOOL_REGISTRY
    participant Worker as IdaWorker
    participant Main as Main Thread
    participant IDA as idalib

    Client->>Transport: tools/call: disasm_by_name
    Transport->>Server: CallToolRequest
    Server->>Registry: Lookup "disasm_by_name"
    Registry-->>Server: Tool definition found
    Server->>Server: Deserialize DisasmByNameRequest
    Server->>Server: Validate parameters
    
    alt Synchronous Tool
        Server->>Worker: send(IdaMessage::DisasmByName)
        Worker->>Main: mpsc::sync_channel.send()
        Main->>IDA: ida_disasm_at_ea()
        IDA-->>Main: Result<String>
        Main->>Worker: oneshot::Sender.send()
        Worker-->>Server: Result<DisasmResult>
    else Async Tool (e.g., open_dsc)
        Server->>Registry: TaskRegistry::spawn
        Registry-->>Server: task_id
        Server-->>Client: Task started, poll task_status
    end
    
    Server->>Transport: CallToolResult
    Transport->>Client: JSON response
```

Sources: [src/server/mod.rs](), [src/tool_registry.rs](), [src/server/requests.rs](), [src/ida/worker.rs]()

## Component Overview

### Core Modules

| Module | Purpose |
|--------|---------|
| **Server** (`src/server/mod.rs`) | Implements `IdaMcpServer`, routes calls, manages sessions. |
| **Tool Registry** (`src/tool_registry.rs`) | Global `TOOL_REGISTRY` containing 60+ tool definitions and metadata. |
| **Requests** (`src/server/requests.rs`) | 40+ `serde`-derived structs for validating tool parameters. |
| **Worker** (`src/ida/worker.rs`) | Bridges async requests to the synchronous IDA main thread. |
| **Tasks** (`src/ida/tasks.rs`) | Manages background `idat` processes for long-running analysis. |

### Operational Modes

`ida-mcp` supports three operational modes defined in `src/main.rs`:

1. **Stdio Mode** (`Command::Serve`): The default for AI agents. Uses JSON-RPC over stdin/stdout.
2. **HTTP Mode** (`Command::ServeHttp`): Supports multi-client access via SSE (Server-Sent Events) and session management. [README.md:190-203]()
3. **Probe Mode** (`Command::Probe`): A CLI utility for testing IDA connectivity and performing direct operations without a server.

Sources: [src/main.rs](), [src/server/mod.rs](), [README.md:190-203]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This page guides you through installing `ida-mcp`, configuring your environment, and running your first reverse engineering session with an AI agent. It covers the essential steps needed to integrate `ida-mcp` with AI tools like Claude, Cursor, or Codex for headless IDA Pro analysis.

For detailed installation instructions, see [Installation](#2.1). For environment configuration and IDA Pro setup, see [Prerequisites and Setup](#2.2). For comprehensive tool usage and examples, see [Basic Usage](#2.3).

---

## Quick Start Overview

Getting `ida-mcp` operational involves four steps:

```mermaid
graph LR
    A["1. Install IDA Pro 9.4+<br/>with valid license"]
    B["2. Install ida-mcp<br/>binary"]
    C["3. Configure environment<br/>for library linking"]
    D["4. Add to AI agent<br/>configuration"]
    E["5. Open database and<br/>start analysis"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

**Sources:** [README.md:17-189]()

The following table summarizes platform-specific considerations:

| Platform | IDA Installation Path | Binary Distribution | Library Configuration |
|----------|----------------------|---------------------|----------------------|
| macOS | `/Applications/IDA*.app` | Homebrew or release | Auto-detected via RPATH |
| Linux | `~/ida-pro-9.4` or `/opt/ida-pro-9.4` | Homebrew, Snap, or release | `IDADIR` or `LD_LIBRARY_PATH` |
| Windows | `C:\Program Files\IDA*` | Scoop or release | Add to `PATH` or place in IDA dir |

**Sources:** [README.md:58-138](), [snap/snapcraft.yaml:9-14]()

---

## Prerequisites

Before installing `ida-mcp`, verify you have:

### Required Software

1. **IDA Pro 9.4** (or matching version) with a valid license [README.md:19]().
   - Professional, Home, or Essential editions supported [README.md:73-75]().
   - Hex-Rays decompiler optional but required for `decompile` tools [README.md:183-184]().
   - The version of `ida-mcp` must mirror the IDA Pro version (e.g., `v9.4.x` for IDA 9.4) [README.md:56]().

2. **Platform-specific tooling**
   - **Linux (Snap)**: Requires IDA to be installed in `$HOME` due to strict confinement [snap/snapcraft.yaml:23-26]().
   - **Windows**: Requires `ida.dll` and `idalib.dll` to be discoverable [README.md:122]().

**Sources:** [README.md:17-20](), [README.md:56-57](), [snap/snapcraft.yaml:9-14]()

### Architecture Support

`ida-mcp` is distributed for the following architectures:

```mermaid
graph TB
    subgraph "Supported Platforms"
        macOS["macOS arm64<br/>(Apple Silicon)"]
        Linux["Linux x86_64 & arm64"]
        Windows["Windows x86_64"]
    end
    
    subgraph "IDA Pro SDK"
        IDA["IDA Pro 9.4+ SDK<br/>libida.dylib/so/ida.dll"]
    end
    
    macOS --> IDA
    Linux --> IDA
    Windows --> IDA
```

**Sources:** [README.md:30-40](), [snap/snapcraft.yaml:28-34]()

---

## Installation Methods

For details, see [Installation](#2.1).

### Method 1: Package Managers

- **macOS / Linux (Homebrew)**: `brew install blacktop/tap/ida-mcp` [README.md:25-28]().
- **Windows (Scoop)**: `scoop install blacktop/ida-mcp` [README.md:36-39]().
- **Linux (Snap)**: `snap install ida-mcp` (Note: requires IDA in `$HOME`) [snap/snapcraft.yaml:1-26]().
- **Linux (Nix)**: `nix shell github:blacktop/nur#ida-mcp` [README.md:44-48]().

### Method 2: GitHub Releases

Download platform-specific archives from [GitHub Releases](https://github.com/blacktop/ida-mcp-rs/releases). Archives include `Linux_x86_64`, `Linux_arm64`, `Darwin_arm64`, and `Windows_x86_64`.

**Sources:** [README.md:50](), [snap/snapcraft.yaml:58-64]()

---

## Environment Configuration

For details, see [Prerequisites and Setup](#2.2).

### Library Resolution Flow

The binary requires access to IDA's shared libraries at runtime.

```mermaid
graph TB
    Start["ida-mcp binary launches"]
    AutoDetect{"Standard IDA path<br/>detected?"}
    UsesRPATH["Uses baked RPATH<br/>to load libida"]
    ChecksEnv{"Environment variable<br/>configured?"}
    UsesEnv["Uses DYLD_LIBRARY_PATH<br/>IDADIR or PATH"]
    Fails["Library load failure<br/>Error message"]
    Success["IDA library loaded<br/>Server starts"]
    
    Start --> AutoDetect
    AutoDetect -->|"Yes (macOS/Linux)"| UsesRPATH
    AutoDetect -->|No| ChecksEnv
    ChecksEnv -->|Yes| UsesEnv
    ChecksEnv -->|No| Fails
    UsesRPATH --> Success
    UsesEnv --> Success
```

**Sources:** [README.md:129-138]()

---

## AI Agent Integration

`ida-mcp` implements the Model Context Protocol (MCP), allowing AI agents to call IDA Pro tools as functions.

### Supported AI Agents

```mermaid
graph TB
    subgraph "AI Agent Clients"
        Claude["Claude Code<br/>claude mcp add"]
        Cursor["Cursor IDE<br/>.cursor/mcp.json"]
        Gemini["Gemini CLI"]
    end
    
    subgraph "Transport Layer"
        Stdio["stdio transport<br/>JSON-RPC"]
        Http["HTTP/SSE transport<br/>serve-http"]
    end
    
    subgraph "ida-mcp Server"
        Server["IdaMcpServer"]
    end
    
    Claude --> Stdio
    Cursor --> Stdio
    Gemini --> Stdio
    Stdio --> Server
    Http --> Server
```

**Sources:** [README.md:141-164](), [README.md:190-204]()

---

## Your First Analysis Session

For details, see [Basic Usage](#2.3).

### Basic Workflow

```mermaid
sequenceDiagram
    participant User as "AI Agent"
    participant MCP as "ida-mcp Server"
    participant IDA as "idalib (IDA Pro)"
    
    User->>MCP: open_idb(path: "~/malware")
    MCP->>IDA: Open database
    IDA-->>MCP: Analysis started
    MCP-->>User: Success (Quick return)
    
    User->>MCP: list_functions(limit: 20)
    MCP->>IDA: Query functions
    IDA-->>MCP: Function list
    MCP-->>User: JSON response
    
    User->>MCP: analyze_funcs(background: true)
    MCP-->>User: returns task_id
    
    User->>MCP: task_status(task_id: "analyze-1")
    MCP-->>User: Progress status
```

**Sources:** [README.md:166-188]()

### Example Commands
- `open_idb(path: "...")`: Opens a binary for analysis [README.md:172]().
- `list_functions(limit: 20)`: Retrieves function metadata [README.md:175]().
- `decompile(address: "...")`: Generates C-like pseudocode [README.md:184]().
- `analyze_funcs(background: true)`: Starts full auto-analysis in the background [README.md:180]().
- `tool_catalog(query: "...")`: Semantically searches for available tools [README.md:187]().

**Sources:** [README.md:171-188]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This page describes how to install pre-built `ida-mcp` binaries on macOS, Linux, and Windows. `ida-mcp` versions are designed to mirror IDA Pro versions (e.g., `v9.4.x` for IDA 9.4). A version mismatch between the tool and your IDA installation will result in a startup error [README.md:56-56]().

## Installation Methods Overview

`ida-mcp` is distributed through several package managers and direct releases:

| Platform | Primary Method | Alternative |
|----------|---------------|-------------|
| **macOS** | Homebrew tap (`blacktop/tap`) | Nix (NUR), GitHub Releases |
| **Linux** | Snap / Homebrew / Nix | GitHub Releases |
| **Windows** | Scoop (`blacktop` bucket) | GitHub Releases |

Sources: [README.md:23-50](), [snap/snapcraft.yaml:1-26]()

---

## Distribution Pipeline

The following diagram associates the distribution channels with the build entities and platform-specific requirements.

```mermaid
graph TB
    subgraph "GitHub Actions CI/CD"
        Tag["git tag v9.4.1"]
        BuildJob["build.yml workflow"]
    end
    
    subgraph "Build Artifacts"
        LinuxBin["ida-mcp_Linux_x86_64.tar.gz"]
        MacOSBin["ida-mcp_Darwin_arm64.tar.gz"]
        WinBin["ida-mcp_Windows_x86_64.zip"]
    end
    
    subgraph "Package Managers"
        Brew["Homebrew (macOS/Linux)<br/>blacktop/tap/ida-mcp"]
        Scoop["Scoop (Windows)<br/>blacktop/ida-mcp"]
        Snap["Snapcraft (Linux)<br/>snap install ida-mcp"]
        Nix["NUR (macOS/Linux)<br/>github:blacktop/nur#ida-mcp"]
    end

    Tag --> BuildJob
    BuildJob --> LinuxBin
    BuildJob --> MacOSBin
    BuildJob --> WinBin
    
    MacOSBin --> Brew
    WinBin --> Scoop
    LinuxBin --> Snap
    LinuxBin --> Nix
    
    Brew -->|"Links against libida.dylib"| MacOS["macOS User"]
    Scoop -->|"Links against ida.dll"| Win["Windows User"]
    Snap -->|"Links against libida.so"| Linux["Linux User"]
```

Sources: [.github/workflows/build.yml:89-134](), [README.md:25-50](), [snap/snapcraft.yaml:57-64]()

---

## macOS Installation

### Via Homebrew (Recommended)

For the latest IDA Pro version (currently 9.4):
```bash
brew install blacktop/tap/ida-mcp
```

For older IDA releases (specifically on Apple Silicon), use versioned casks:
```bash
brew install blacktop/tap/ida-mcp@9.3    # For IDA 9.3/9.3sp1
brew install blacktop/tap/ida-mcp@9.2    # For IDA 9.2
```

Standard installations in `/Applications` are auto-detected [README.md:62-65](). If you encounter `Library not loaded: @rpath/libida.dylib`, you must set `DYLD_LIBRARY_PATH` [README.md:67-70]().

Sources: [README.md:25-34](), [README.md:60-76]()

---

## Linux Installation

### Via Snap
The Snap package uses `strict` confinement and requires IDA to be installed in the default `~/ida-pro-9.4` directory to access `libida.so` via the `home` interface [snap/snapcraft.yaml:9-14]().

```bash
snap install ida-mcp
```

### Via Homebrew or Nix
```bash
# Homebrew
brew install blacktop/tap/ida-mcp

# Nix
nix shell github:blacktop/nur#ida-mcp --extra-experimental-features 'nix-command flakes'
```

### Manual Installation
Download the archive from [GitHub Releases](https://github.com/blacktop/ida-mcp-rs/releases), extract it, and set `IDADIR` if using a non-default path [README.md:84-87]().

Sources: [snap/snapcraft.yaml:1-26](), [README.md:44-50](), [README.md:77-89]()

---

## Windows Installation

### Via Scoop
Scoop is the recommended method as it handles IDA detection and environment variable setup [README.md:100-101]().

```powershell
scoop bucket add blacktop https://github.com/blacktop/scoop-bucket
scoop install blacktop/ida-mcp
```

### Manual Installation
You can place `ida-mcp.exe` directly into your IDA installation directory (e.g., `C:\Program Files\IDA Professional 9.4`). This allows the OS to find `ida.dll` and `idalib.dll` without additional configuration [README.md:93-98]().

Sources: [README.md:36-40](), [README.md:91-128]()

---

## Technical Data Flow: Library Resolution

This diagram explains how `ida-mcp` locates the IDA engine (`idalib`) across different platforms during the initialization phase.

```mermaid
flowchart TD
    Start["ida-mcp process start"] --> Platform{Platform?}
    
    Platform -- "macOS" --> MacDetect{"Check /Applications/IDA*.app"}
    MacDetect -- "Found" --> LinkMac["Load libida.dylib via RPATH"]
    MacDetect -- "Not Found" --> EnvMac["Read DYLD_LIBRARY_PATH"]
    
    Platform -- "Linux" --> LinuxDetect{"Check $IDADIR or ~/ida-pro-9.4"}
    LinuxDetect -- "Found" --> LinkLinux["Load libida.so via RUNPATH"]
    
    Platform -- "Windows" --> WinDetect{"Check exe directory"}
    WinDetect -- "Found dlls" --> LinkWin["Load ida.dll / idalib.dll"]
    WinDetect -- "Not Found" --> EnvWin["Check $IDADIR and $PATH"]

    LinkMac --> Ready["IDA Engine Initialized"]
    LinkLinux --> Ready
    LinkWin --> Ready
```

Sources: [README.md:131-138](), [snap/snapcraft.yaml:9-14](), [README.md:122-128]()

---

## Verification

To verify the installation, run the `probe` command. This will attempt to initialize the IDA engine and report connectivity status.

```bash
ida-mcp probe
```

**Expected output:**
- Successful initialization of `idalib`.
- Version check against the linked IDA library.
- Status of the analysis engine.

Sources: [README.md:56-56](), [README.md:187-188]()

---

# Page: Prerequisites and Setup

# Prerequisites and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [build.rs](build.rs)

</details>



This document details the required dependencies and environment configuration needed to run `ida-mcp`. It covers IDA Pro version requirements, platform-specific environment variables, and runtime library resolution.

For installation instructions, see [Installation](#2.1). For guidance on using the server after setup, see [Basic Usage](#2.3). For deeper technical details on runtime library resolution mechanisms, see [Runtime Library Resolution](#4.4).

## Core Requirements

`ida-mcp` requires the following software to be installed on your system:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| IDA Pro | 9.2, 9.3, or 9.4 | Core disassembly engine accessed via `idalib` |
| Valid IDA License | - | Required for `libida.dylib`/`libida.so`/`ida.dll` to initialize |
| Rust toolchain | Stable | Only required if building from source |

The `ida-mcp` binary dynamically links against IDA Pro's shared libraries at runtime. A valid IDA Pro installation with an active license is mandatory. `ida-mcp` versions mirror IDA Pro versions (e.g., `v9.4.x` for IDA 9.4). A version mismatch is detected at startup with a clear error message [README.md:56-56]().

**Supported IDA Pro Editions:**
- IDA Professional (all features)
- IDA Home (limited features, no Hex-Rays decompiler)
- IDA Essential (basic features only)

**IDA Pro Features Used:**
- `idalib` API for database operations.
- `idat` binary for batch processing (e.g., `dyld_shared_cache` analysis).
- Optional: Hex-Rays decompiler plugin for `decompile` tool.

Sources: [README.md:17-19](), [README.md:56-56](), [build.rs:59-117]()

## Runtime Library Resolution

The `ida-mcp` binary must locate IDA Pro's shared libraries at runtime. The resolution mechanism varies by platform and follows this priority order:

### Library Path Discovery Flow

```mermaid
graph TB
    [Start] --> [MacStart]
    [Start] --> [LinuxStart]
    [Start] --> [WinStart]

    subgraph "macOS: libida.dylib"
        [MacStart] --> [MacRPATH]
        [MacRPATH] -- "Found" --> [MacSuccess]
        [MacRPATH] -- "Not Found" --> [MacEnv]
        [MacEnv] -- "Set" --> [MacSuccess]
        [MacEnv] -- "Not Set" --> [MacFail]
    end
    
    subgraph "Linux: libida.so"
        [LinuxStart] -- "Check RPATH" --> [LinuxRPATH]
        [LinuxRPATH] -- "Found" --> [LinuxSuccess]
        [LinuxRPATH] -- "Not Found" --> [LinuxIDADIR]
        [LinuxIDADIR] -- "Set" --> [LinuxSuccess]
        [LinuxIDADIR] -- "Not Set" --> [LinuxLD]
        [LinuxLD] -- "Set" --> [LinuxSuccess]
        [LinuxLD] -- "Not Set" --> [LinuxFail]
    end
    
    subgraph "Windows: ida.dll"
        [WinStart] -- "Check Directory" --> [WinLocal]
        [WinLocal] -- "Found" --> [WinSuccess]
        [WinLocal] -- "Not Found" --> [WinPATH]
        [WinPATH] -- "In PATH" --> [WinSuccess]
        [WinPATH] -- "Not In PATH" --> [WinFail]
    end

    [MacRPATH] ["Embedded RPATH:<br/>/Applications/IDA*.app/Contents/MacOS"]
    [MacEnv] ["DYLD_LIBRARY_PATH"]
    [MacSuccess] ["Load libida.dylib"]
    [MacFail] ["Error: Library not loaded"]
    
    [LinuxRPATH] ["Embedded RPATH:<br/>/opt/idapro-*"]
    [LinuxIDADIR] ["IDADIR environment"]
    [LinuxLD] ["LD_LIBRARY_PATH"]
    [LinuxSuccess] ["Load libida.so"]
    [LinuxFail] ["Error: cannot open shared object"]
    
    [WinLocal] ["Same directory as exe"]
    [WinPATH] ["PATH environment"]
    [WinSuccess] ["Load ida.dll"]
    [WinFail] ["Error: Module not found"]
```

Sources: [README.md:131-138](), [build.rs:39-51]()

## Platform-Specific Configuration

### macOS

**Auto-Detection Paths:**
The binary embeds RPATH entries for standard IDA installations. These paths are searched automatically based on the targeted version:

| Path | IDA Version |
|------|-------------|
| `/Applications/IDA Professional 9.4.app/Contents/MacOS` | 9.4 |
| `/Applications/IDA Home 9.4.app/Contents/MacOS` | 9.4 |
| `/Applications/IDA Professional 9.3.app/Contents/MacOS` | 9.3 |
| `/Applications/IDA Professional 9.2.app/Contents/MacOS` | 9.2 |

**Manual Configuration:**
If you installed IDA to a non-standard location, set `DYLD_LIBRARY_PATH`:

```bash
# For Claude Code or similar MCP clients
claude mcp add ida -e DYLD_LIBRARY_PATH='/Custom/Path/IDA.app/Contents/MacOS' -- ida-mcp
```

Sources: [README.md:60-76](), [build.rs:65-90]()

### Linux

**Auto-Detection Paths:**
The binary checks these standard locations via embedded RPATH:

| Path | Version |
|------|---------|
| `~/idapro-9.4` | 9.4 |
| `/opt/idapro-9.4` | 9.4 |
| `/usr/local/idapro-9.4` | 9.4 |
| `~/idapro-9.3` | 9.3 |

**Manual Configuration:**
For custom installations, set `IDADIR` (which the launcher script reads) or `LD_LIBRARY_PATH`:

```bash
# IDADIR (recommended)
claude mcp add ida -e IDADIR='/path/to/ida' -- ida-mcp
```

Sources: [README.md:77-90](), [build.rs:91-122]()

### Windows

**Standard Installation Paths:**
Windows relies on the `PATH` environment variable or local file placement for DLL resolution:

| Path | IDA Edition |
|------|-------------|
| `C:\Program Files\IDA Professional 9.4` | Professional |
| `C:\Program Files\IDA Home 9.4` | Home |

**Manual Configuration:**
The simplest approach is to place `ida-mcp.exe` directly into your IDA directory [README.md:93-98](). Alternatively, add the IDA directory to your `PATH` and set `IDADIR` [README.md:107-122]().

Sources: [README.md:91-128](), [.github/workflows/build.yml:49-62]()

## Environment Variable Reference

### Runtime Library Resolution Matrix

```mermaid
graph LR
    subgraph "Environment Variables"
        [DYLD] ["DYLD_LIBRARY_PATH<br/>(macOS)"]
        [IDADIR] ["IDADIR<br/>(Linux/Win)"]
        [LDPATH] ["LD_LIBRARY_PATH<br/>(Linux)"]
        [PATH] ["PATH<br/>(Windows)"]
    end
    
    subgraph "Binary Artifacts"
        [Binary] ["ida-mcp executable"]
        [RPATH] ["Embedded RPATH entries"]
    end
    
    subgraph "Library Files"
        [MacLib] ["libida.dylib"]
        [LinuxLib] ["libida.so"]
        [WinLib] ["ida.dll"]
    end
    
    [DYLD] --> [MacLib]
    [IDADIR] --> [LinuxLib]
    [LDPATH] --> [LinuxLib]
    [PATH] --> [WinLib]
    
    [RPATH] --> [Binary]
    [Binary] --> [MacLib]
    [Binary] --> [LinuxLib]
    [Binary] --> [WinLib]
```

| Variable | Platform | Phase | Purpose |
|----------|----------|-------|---------|
| `IDADIR` | Linux, Windows | Build + Runtime | Primary IDA location [build.rs:6-8]() |
| `DYLD_LIBRARY_PATH` | macOS | Runtime | Override RPATH [README.md:67-70]() |
| `LD_LIBRARY_PATH` | Linux | Runtime | Library search path [README.md:136-136]() |
| `PATH` | Windows | Runtime | DLL search path [README.md:122-122]() |

Sources: [README.md:133-138](), [build.rs:1-8]()

## Verification Steps

### 1. Library Loading Test
Use `probe` mode to verify IDA library resolution:

```bash
# macOS/Linux
ida-mcp probe --path /bin/ls --list 5
```

**Common Errors:**

| Error Message | Cause | Solution |
|---------------|-------|----------|
| `Library not loaded: @rpath/libida.dylib` | macOS RPATH not resolved | Set `DYLD_LIBRARY_PATH` |
| `error while loading shared libraries: libida.so` | Linux library not found | Set `IDADIR` or `LD_LIBRARY_PATH` |
| `The specified module could not be found` | Windows DLL not in PATH | Add IDA dir to `PATH` |

Sources: [README.md:67-70](), [README.md:122-122]()

### 2. Full Integration Test
Test with an AI agent client:

```bash
# Configure Claude Code
claude mcp add ida -- ida-mcp

# Test in Claude
# Query: "Open /bin/ls and list the first 5 functions"
```

Sources: [README.md:141-144](), [README.md:170-177]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/TOOLS.md](docs/TOOLS.md)

</details>



This page demonstrates how to interact with ida-mcp through AI agents and shows common tool invocation patterns. It covers the basic workflow of opening databases, discovering tools, and performing common reverse engineering operations through natural language interactions.

For installation instructions, see [Installation](#2.1). For detailed documentation of all 70+ available tools organized into categories, see [Tool Registry and Discovery](#5.1). For information about the underlying transport protocols (stdio vs HTTP), see [Transport Protocols](#3.6).

---

## Configuration with AI Agents

ida-mcp integrates with AI agents through the MCP (Model Context Protocol). Once installed, you configure your AI agent to communicate with the ida-mcp binary via stdio transport.

### Supported AI Agents

| Agent | Configuration Command |
|-------|----------------------|
| Claude Code | `claude mcp add ida -- ida-mcp` |
| Codex CLI | `codex mcp add ida -- ida-mcp` |
| Gemini CLI | `gemini mcp add ida -- ida-mcp` |
| Cursor | Add to `.cursor/mcp.json` (see below) |

**Cursor Configuration**

For Cursor, create or edit `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "ida": { "command": "ida-mcp" }
  }
}
```

### Environment Configuration

If IDA Pro is not installed in a standard location, configure environment variables:

| Platform | Variable | Example |
|----------|----------|---------|
| macOS | `DYLD_LIBRARY_PATH` | `claude mcp add ida -e DYLD_LIBRARY_PATH='/Applications/IDA Professional 9.4.app/Contents/MacOS' -- ida-mcp` |
| Linux | `IDADIR` | `claude mcp add ida -e IDADIR='/opt/ida-pro-9.4' -- ida-mcp` |
| Windows | `PATH` | `$env:PATH = "C:\Program Files\IDA Professional 9.4;$env:PATH"` |

Sources: [README.md:58-128](), [README.md:139-164]()

---

## Basic Workflow

The typical workflow when using ida-mcp follows this pattern:

```mermaid
graph LR
    User["AI Agent User"]
    Open["open_idb()"]
    Discover["tool_catalog()"]
    Analyze["Analysis Tools<br/>list_functions()<br/>disasm_by_name()<br/>decompile()"]
    Close["close_idb()"]
    
    User -->|"1. Open binary"| Open
    Open -->|"2. Discover capabilities"| Discover
    Discover -->|"3. Perform analysis"| Analyze
    Analyze -->|"4. Release locks"| Close
```

### Step 1: Open a Database

The `open_idb` tool accepts both existing IDA databases and raw binaries:

```python
# Open an existing .i64/.idb database
open_idb(path: "~/samples/malware.i64")

# Open a raw binary (Mach-O, ELF, PE)
# IDA will auto-analyze and create a .i64 alongside the input
open_idb(path: "~/samples/malware")
```

**Automatic dSYM Loading**: If a raw binary has a sibling `.dSYM` directory and no existing `.i64` database, DWARF debug information is loaded automatically. [docs/TOOLS.md:16-17]()

Sources: [README.md:170-172](), [docs/TOOLS.md:13-17]()

### Step 2: Discover Available Tools

Use `tool_catalog` to find tools by semantic query or category:

```python
# Search for tools by intent
tool_catalog(query: "find callers")

# List tools in a category
tool_catalog(category: "decompile")
```

Get detailed documentation for a specific tool:

```python
# View schema and examples
tool_help(name: "disasm_by_name")
```

**Note**: The default `tools/list` response includes all 70+ tools. Use `tool_catalog` to avoid flooding the AI context window. [docs/TOOLS.md:8-10]()

Sources: [README.md:186-188](), [docs/TOOLS.md:8-10]()

### Step 3: Perform Analysis

Execute tools based on your analysis needs. Tools are organized into 12 categories (see [Tool Categories](#5.2) for complete list).

### Step 4: Close the Database

Release database locks when finished:

```python
close_idb()
```

In HTTP/SSE mode with multiple clients, coordinate closure using the `close_token` returned by `open_idb`. [docs/TOOLS.md:11]()

Sources: [docs/TOOLS.md:11](), [docs/TOOLS.md:26]()

---

## Common Operations

### Opening Databases

```mermaid
graph TB
    User["AI Agent"]
    OpenIdb["open_idb"]
    
    subgraph "Input Types"
        RawBinary["Raw Binary<br/>Mach-O/ELF/PE"]
        ExistingDb["Existing .i64/.idb"]
        DSYM["Sibling .dSYM<br/>(optional)"]
    end
    
    subgraph "IdaMcpServer Processing"
        Validation["Validate path<br/>Check file exists"]
        AutoAnalysis["Auto-analysis<br/>(if raw binary)"]
        DwarfLoad["Load DWARF<br/>(if .dSYM found)"]
        Lock["Acquire McpLock<br/>.imcp file"]
    end
    
    subgraph "IDA Integration"
        IdalibInit["idalib::init_library()"]
        DbOpen["idalib::open_database()"]
    end
    
    Response["Return:<br/>database path<br/>close_token<br/>arch/endian/compiler"]
    
    User -->|"path, options"| OpenIdb
    OpenIdb --> Validation
    
    RawBinary --> Validation
    ExistingDb --> Validation
    DSYM -.->|"Auto-detected"| DwarfLoad
    
    Validation --> Lock
    Lock --> IdalibInit
    IdalibInit --> DbOpen
    DbOpen --> AutoAnalysis
    AutoAnalysis --> DwarfLoad
    DwarfLoad --> Response
    Response --> User
```

The `open_idb` tool handles multiple input types and automatically saves analyzed binaries as `.i64` databases alongside the original file.

Sources: [README.md:171-172](), [docs/TOOLS.md:13-17](), [docs/TOOLS.md:32]()

### Function Analysis

```python
# List all functions with pagination
list_functions(limit: 20, offset: 0)

# Find function by name
resolve_function(name: "main")

# Batch lookup multiple functions
lookup_funcs(names: ["main", "start", "_entry"])

# Find function containing an address
function_at(address: "0x100000f00")

# Check auto-analysis progress
analysis_status()

# Trigger analysis (background returns task_id)
analyze_funcs(background: true)
```

Sources: [README.md:175-181](), [docs/TOOLS.md:42-50]()

### Disassembly and Decompilation

```python
# Disassemble by function name
disasm_by_name(name: "main", count: 20)

# Disassemble at specific address
disasm(address: "0x100000f00", count: 10)

# Decompile to C pseudocode (requires Hex-Rays license)
decompile(address: "0x100000f00")

# Get pseudocode for specific address/range
pseudocode_at(address: "0x100000f10")
```

**Note**: Decompilation tools require a valid Hex-Rays decompiler license.

Sources: [README.md:176-184](), [docs/TOOLS.md:56-68]()

### Cross-References

```mermaid
graph LR
    subgraph "Xref Tools"
        XrefsTo["xrefs_to<br/>(who calls me)"]
        XrefsFrom["xrefs_from<br/>(who do I call)"]
        XrefMatrix["xref_matrix<br/>(bidirectional)"]
        XrefsToField["xrefs_to_field<br/>(struct field usage)"]
        XrefsToString["xrefs_to_string<br/>(string references)"]
    end
    
    Function["Function/Address"]
    Struct["Struct Field"]
    String["String Data"]
    
    XrefsTo -->|"References TO"| Function
    XrefsFrom -->|"References FROM"| Function
    XrefMatrix -->|"Matrix analysis"| Function
    XrefsToField -->|"Field usage"| Struct
    XrefsToString -->|"String refs"| String
```

```python
# Find all callers of a function
xrefs_to(address: "0x100000f00")

# Find all callees from a function
xrefs_from(address: "0x100000f00")

# Find references to strings matching pattern
xrefs_to_string(query: "password")
```

Sources: [docs/TOOLS.md:70-80]()

### Memory Operations

```python
# Read raw bytes
get_bytes(address: "0x100000f00", size: 16)

# Read typed values
get_u64(address: "0x100000f00")

# Read string at address
get_string(address: "0x100002000")

# Read global variable
get_global_value(name: "_errno")
```

Sources: [docs/TOOLS.md:98-107]()

---

## Special Features

### dyld_shared_cache Analysis

The `open_dsc` tool enables analysis of individual modules from Apple's dyld_shared_cache:

```mermaid
graph TB
    User["AI Agent"]
    OpenDsc["open_dsc"]
    
    subgraph "Initial Request"
        DscPath["DSC path"]
        Arch["Architecture<br/>arm64e/arm64"]
        Module["Module path<br/>/usr/lib/libobjc.A.dylib"]
    end
    
    subgraph "TaskRegistry Processing"
        CheckCache["Check for existing<br/>.i64 in cache dir"]
        IdatProc["Launch idat subprocess<br/>Background extraction"]
        TaskId["Return task_id"]
    end
    
    subgraph "Completion Flow"
        PollStatus["task_status(task_id)"]
        LoadDb["Load extracted .i64"]
    end
    
    User -->|"Request"| OpenDsc
    
    DscPath --> OpenDsc
    Arch --> OpenDsc
    Module --> OpenDsc
    
    OpenDsc --> CheckCache
    CheckCache -->|"Cache miss"| IdatProc
    CheckCache -->|"Cache hit"| LoadDb
    
    IdatProc --> TaskId
    TaskId --> User
    User -->|"Poll until done"| PollStatus
    PollStatus -->|"Complete"| LoadDb
    
    LoadDb --> User
```

**First-time extraction**:

```python
# Open a module from DSC
open_dsc(
    path: "/path/to/dyld_shared_cache_arm64e",
    arch: "arm64e",
    module: "/usr/lib/libobjc.A.dylib"
)

# If background task started, poll status
task_status(task_id: "dsc-1")
```

Sources: [README.md:180-181](), [docs/TOOLS.md:31-34]()

### IDAPython Scripting

The `run_script` tool executes Python code through IDA's IDAPython engine:

```python
run_script(code: """
import idautils
for f in idautils.Functions():
    print(hex(f))
""")
```

Sources: [docs/TOOLS.md:174]()

---

## Best Practices

### Tool Discovery

Always use `tool_catalog` to discover relevant tools rather than relying on the full tool list:

```python
# Good: Semantic search
tool_catalog(query: "find callers")

# Good: Category filtering
tool_catalog(category: "decompile")
```

### Address Formats

Tools accept multiple address formats, though hex with `0x` prefix is recommended. [docs/TOOLS.md:180]()

### Database Cleanup

Always close databases to release locks:

```python
# At end of analysis session
close_idb()
```

Sources: [docs/TOOLS.md:11](), [docs/TOOLS.md:26]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/main.rs](src/main.rs)
- [src/server/mod.rs](src/server/mod.rs)
- [src/server/task.rs](src/server/task.rs)

</details>



This document provides a comprehensive technical overview of ida-mcp's internal architecture and design decisions. It explains how the application integrates IDA Pro's native libraries with an asynchronous MCP server to provide headless reverse engineering capabilities to AI agents.

For information about building the application from source, see [Building from Source](#4). For details about individual tools and their implementations, see [Tool System](#5). For runtime operational modes, see [Operational Modes](#7).

## High-Level Architecture Overview

ida-mcp follows a **dual-threaded architecture** necessitated by IDA Pro's requirement that all library operations run on the main thread. The application creates a background thread for the async MCP server while the main thread runs the IDA worker loop.

```mermaid
graph TB
    subgraph "External Clients"
        AI["AI Agents<br/>(Claude, Cursor, etc)"]
    end
    
    subgraph "main.rs:7-36"
        Main["main()<br/>Parse CLI args"]
        ServerThread["Background Thread<br/>tokio::runtime"]
        MainThread["Main Thread<br/>ida::run_ida_loop()"]
    end
    
    subgraph "Server Layer (Background Thread)"
        StdioTransport["stdio()<br/>rmcp::transport::stdio"]
        HttpTransport["StreamableHttpService<br/>rmcp::transport"]
        IdaMcpServer["IdaMcpServer<br/>src/server/mod.rs"]
        ToolMux["ToolMux<br/>Route tool calls"]
        ToolRegistry["TOOL_REGISTRY<br/>src/tool_registry.rs"]
    end
    
    subgraph "Worker Layer (Inter-thread Communication)"
        IdaWorker["IdaWorker<br/>src/ida/worker.rs"]
        Channel["mpsc::sync_channel<br/>Capacity: 64"]
    end
    
    subgraph "IDA Layer (Main Thread)"
        IDALoop["run_ida_loop(rx)<br/>src/ida/mod.rs"]
        IdalibRust["idalib crate<br/>Rust wrapper"]
        McpLock["McpLock<br/>src/ida/lock.rs"]
        IDANative["IDA Pro Native<br/>libida.dylib/so/dll"]
    end
    
    AI -->|"JSON-RPC"| StdioTransport
    AI -->|"HTTP/SSE"| HttpTransport
    
    StdioTransport --> IdaMcpServer
    HttpTransport --> IdaMcpServer
    IdaMcpServer --> ToolMux
    ToolMux --> ToolRegistry
    ToolMux --> IdaWorker
    
    IdaWorker -->|"tx.send()"| Channel
    Channel -->|"rx.recv()"| IDALoop
    
    IDALoop --> IdalibRust
    IdalibRust --> McpLock
    IdalibRust --> IDANative
    
    Main -.->|"thread::spawn"| ServerThread
    Main -.->|"runs on"| MainThread
    ServerThread -.-> IdaMcpServer
    MainThread -.-> IDALoop
    
    style Channel fill:#f9f9f9
    style IdaWorker fill:#f9f9f9
    style IDALoop fill:#f9f9f9
```

**Key Design Constraints:**

| Constraint | Architectural Impact |
|------------|---------------------|
| IDA must run on main thread | Dual-threaded design with channel-based communication [src/main.rs:7-8]() |
| Async server requires tokio | Background thread hosts tokio runtime [src/main.rs:8]() |
| Multiple concurrent requests | Bounded channel (`REQUEST_QUEUE_CAPACITY=64`) provides backpressure [src/main.rs:42]() |
| Database locking across processes | `McpLock` implements file-based locks with stale detection [src/ida/lock.rs:1-10]() |

Sources: [src/main.rs:1-42](), [Cargo.toml:1-35](), [src/ida/lock.rs:1-10]()

## Component Architecture

The system consists of three primary layers that bridge from external clients to IDA Pro's native libraries. For a detailed breakdown of each component, see [System Components](#3.1).

```mermaid
graph LR
    subgraph "Transport Layer"
        stdio["stdio()<br/>Single client<br/>JSON-RPC over pipes"]
        http["StreamableHttpService<br/>Multi-client<br/>HTTP/SSE"]
    end
    
    subgraph "Server Layer"
        IdaMcpServer["IdaMcpServer<br/>ServerMode enum<br/>Factory pattern"]
        SanitizedWrapper["SanitizedIdaServer<br/>Wraps responses"]
        ToolMux["ToolMux<br/>matches tool name"]
        RequestStructs["Request Structs<br/>src/server/requests.rs"]
        TaskRegistry["TaskRegistry<br/>Background tasks<br/>(DSC loading)"]
    end
    
    subgraph "Worker Layer"
        IdaWorker["IdaWorker<br/>Clone-safe handle"]
        SyncChannel["mpsc::sync_channel<br/>REQUEST_QUEUE_CAPACITY=64"]
        WorkerRequest["WorkerRequest enum<br/>OpenIDB, CloseIDB, etc."]
    end
    
    subgraph "IDA Integration"
        IDALoop["run_ida_loop()<br/>Main thread loop"]
        IDB["IDB struct<br/>idalib::idb::IDB"]
        McpLock["McpLock<br/>.imcp lock files"]
        IdalibSys["idalib-sys<br/>FFI bindings"]
    end
    
    stdio --> IdaMcpServer
    http --> IdaMcpServer
    IdaMcpServer --> SanitizedWrapper
    SanitizedWrapper --> ToolMux
    ToolMux --> RequestStructs
    ToolMux --> TaskRegistry
    ToolMux --> IdaWorker
    
    IdaWorker -->|"tx.send(WorkerRequest)"| SyncChannel
    SyncChannel -->|"rx.recv()"| IDALoop
    IDALoop --> IDB
    IDALoop --> McpLock
    IDB --> IdalibSys
```

Sources: [src/main.rs:42-67](), [src/server/mod.rs:62-76](), [src/server/task.rs:132-135](), [src/ida/worker.rs:15-17]()

### Transport Layer

ida-mcp supports two transport protocols, selected via CLI subcommands. For details on implementation, see [Transport Protocols](#3.6).

| Mode | Implementation | Use Case | Multi-client | Session Management |
|------|---------------|----------|--------------|-------------------|
| `serve` (default) | `rmcp::transport::stdio` | Single AI agent via stdin/stdout | No | N/A |
| `serve-http` | `rmcp::transport::streamable_http_server` | Multiple clients via HTTP | Yes | `PooledSessionManager` [src/main.rs:13-15]() |

The **stdio mode** ([src/main.rs:58-59]()) runs a single MCP server instance that communicates via JSON-RPC over standard input/output. This is the primary mode for AI agent integration.

The **HTTP mode** ([src/main.rs:60-61]()) wraps the MCP server in `StreamableHttpService` which provides Server-Sent Events (SSE) for streaming responses and maintains sessions via a process pool of workers ([src/main.rs:175-191]()).

Sources: [src/main.rs:56-67](), [src/main.rs:143-191]()

### Server Layer

The `IdaMcpServer` ([src/server/mod.rs:62-76]()) implements the MCP protocol and routes tool calls via `ToolMux`. For a deep dive into the server implementation, see [Server Implementation](#3.2).

**Task Management**: The `TaskRegistry` ([src/server/task.rs:132-135]()) manages long-running background operations like `open_dsc` ([src/server/mod.rs:121-126]()), allowing clients to poll for status without blocking the main worker loop.

Sources: [src/server/mod.rs:62-76](), [src/server/task.rs:1-27]()

### IDA Pro Integration Layer

The application integrates with IDA Pro through the `idalib` crate ([Cargo.toml:15]()), which provides a Rust-native interface to the C++ SDK. This layer handles the FFI boundary using `autocxx` and `cxx`. For details, see [IDA Pro Integration Layer](#3.3).

Sources: [Cargo.toml:13-17](), [Cargo.toml:44-46]()

## Concurrency and Threading Model

The dual-threaded architecture creates a clear separation between async I/O and synchronous IDA operations. For details on the communication between these threads, see [Concurrency and Threading Model](#3.4).

**Thread Responsibilities:**

| Thread | Runtime | Responsibilities |
|--------|---------|------------------|
| Main | Blocking I/O | IDA operations, database I/O, `McpLock` management [src/main.rs:7]() |
| Background | tokio multi-thread | MCP protocol, JSON parsing, async I/O [src/main.rs:8]() |

Sources: [src/main.rs:1-9](), [src/ida/worker.rs:15-17]()

## Database Locking and Concurrency Control

The `McpLock` system prevents multiple processes from accessing the same IDA database simultaneously by using `.imcp` lock files and `fcntl`-based locking on Unix systems. For details on the locking mechanism and stale lock detection, see [Database Locking and Concurrency Control](#3.5).

Sources: [src/ida/lock.rs:1-10]()

## Request Processing Pipeline

The `ToolMux` routes incoming tool calls to specific handlers based on the tool name ([src/server/mod.rs:86-118]()). Each request is deserialized into a specific struct from `src/server/requests.rs` before being sent to the `IdaWorker`.

Sources: [src/server/mod.rs:86-118](), [src/server/requests.rs:1-10]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida/mod.rs](src/ida/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)
- [src/server/task.rs](src/server/task.rs)

</details>



This document describes the major architectural components of ida-mcp and their interactions. For implementation details of the server's request processing, see [Server Implementation](#3.2). For details on the IDA Pro integration layer's C++ FFI, see [IDA Pro Integration Layer](#3.3). For information about the threading model, see [Concurrency and Threading Model](#3.4).

## Overview

The ida-mcp system is structured as a layered architecture with five primary component groups:

1.  **Server Layer**: `IdaMcpServer` orchestrates tool execution and manages MCP protocol compliance.
2.  **Transport Layer**: `stdio()` and `StreamableHttpService` handle client communication via JSONL or HTTP/SSE.
3.  **Worker Layer**: `IdaWorker` bridges async server code to synchronous IDA operations on the main thread.
4.  **Integration Layer**: `idalib` Rust crate provides safe wrappers around IDA Pro's C++ SDK.
5.  **Supporting Components**: Tool registry, task management, request validation, and database locking.

The system is designed to accommodate IDA Pro's requirement that all SDK calls occur on the main thread while still providing an asynchronous MCP server interface [src/lib.rs:9-15]().

## Core Component Diagram

```mermaid
graph TB
    subgraph "Application Entry [src/main.rs]"
        Main["main()<br/>[main.rs:171]"]
        RunServer["run_server()<br/>[main.rs:213]"]
        RunServerHttp["run_server_http()<br/>[main.rs:291]"]
        RunProbe["run_probe()<br/>[main.rs:402]"]
    end
    
    subgraph "Server Layer [src/server/]"
        IdaMcpServer["IdaMcpServer<br/>[src/lib.rs:24]"]
        ToolMux["ToolMux<br/>Route tool calls"]
        SanitizedIdaServer["SanitizedIdaServer<br/>[src/main.rs:18]"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["stdio()<br/>[rmcp crate]<br/>JSONL over stdin/stdout"]
        StreamableHttp["StreamableHttpService<br/>[src/main.rs:28]<br/>HTTP/SSE transport"]
        OriginCheck["HttpAccessService<br/>[src/main.rs:12]<br/>CORS/Host validation"]
    end
    
    subgraph "Worker Layer [src/ida/worker.rs]"
        IdaWorker["IdaWorker<br/>[src/ida/worker.rs]<br/>Async → Sync bridge"]
        SyncChannel["mpsc::sync_channel<br/>Capacity: 64<br/>[src/main.rs:42]"]
        IdaLoop["run_ida_loop()<br/>[src/ida/mod.rs:19]<br/>Main thread"]
    end
    
    subgraph "IDA Integration [idalib crate]"
        Idalib["idalib::IDB<br/>[src/main.rs:26]<br/>Safe Rust API"]
        IdalibSys["idalib-sys<br/>FFI bindings"]
        IDAProSDK["IDA Pro SDK<br/>libida64.so/.dylib/.dll"]
    end
    
    subgraph "Supporting Components"
        ToolRegistry["TOOL_REGISTRY<br/>[src/lib.rs:97]<br/>60+ tools"]
        TaskRegistry["TaskRegistry<br/>[src/server/task.rs:133]<br/>Background ops"]
        McpLock["McpLock<br/>[src/ida/lock.rs]"]
    end
    
    Main --> RunServer
    Main --> RunServerHttp
    Main --> RunProbe
    
    RunServer --> SyncChannel
    RunServer --> StdioTransport
    RunServerHttp --> SyncChannel
    RunServerHttp --> StreamableHttp
    
    StdioTransport --> SanitizedIdaServer
    StreamableHttp --> OriginCheck
    OriginCheck --> SanitizedIdaServer
    
    SanitizedIdaServer --> IdaMcpServer
    IdaMcpServer --> IdaWorker
    IdaMcpServer --> ToolRegistry
    IdaMcpServer --> TaskRegistry
    
    IdaWorker --> SyncChannel
    SyncChannel --> IdaLoop
    IdaLoop --> Idalib
    
    Idalib --> McpLock
    Idalib --> IdalibSys
    IdalibSys --> IDAProSDK
    
    RunProbe -.Direct call.-> Idalib
```

**Sources**: [src/main.rs:1-42](), [src/lib.rs:1-25](), [src/server/task.rs:1-150](), [src/ida/mod.rs:1-23]()

## Server Layer

### IdaMcpServer

`IdaMcpServer` is the central coordinator defined in the server module. It implements the MCP server protocol and routes tool invocations to appropriate handlers [src/lib.rs:19-20]().

**Key characteristics**:
*   Maintains a reference to `IdaWorker` for executing IDA operations [src/lib.rs:24]().
*   Supports two operational modes: `ServerMode::Stdio` (single-client) and `ServerMode::Http` (multi-client) [src/lib.rs:96]().
*   Routes tool calls based on tool names defined in the `TOOL_REGISTRY` [src/lib.rs:97]().
*   Manages database lifecycle (open, close, state tracking) through tool calls like `open_idb` and `close_idb` [src/lib.rs:25-28]().

**Server modes**:
| Mode | Transport | Concurrency | Use Case |
| :--- | :--- | :--- | :--- |
| `ServerMode::Stdio` | JSON-RPC over stdin/stdout | Single client | AI agent integration (Claude/Cursor) |
| `ServerMode::Http` | HTTP with SSE | Multiple clients / Pooled | Web-based clients, remote access |

**Sources**: [src/main.rs:24-25](), [src/lib.rs:19-25](), [src/lib.rs:96-97]()

## Transport Layer

### Stdio Transport

The stdio transport uses `rmcp::transport::stdio` to provide JSONL-based communication [src/main.rs:27]().
*   Reads JSON-RPC messages from `stdin`.
*   Writes responses to `stdout`.
*   Designed for single-client, persistent connection.
*   Used by default when running the `Serve` command [src/main.rs:59]().

### HTTP/SSE Transport

The HTTP transport uses `StreamableHttpService` for modern MCP connectivity [src/main.rs:28]().

**Configuration and Security**:
*   **Origin/Host validation**: Enforced by `HttpAccessService` to prevent unauthorized cross-origin requests [src/main.rs:12]().
*   **Session management**: Supports pooled sessions via `WorkerPool` for multi-client isolation [src/main.rs:22]().
*   **Stateless mode**: Optional POST-only mode without persistent sessions [src/main.rs:158-159]().
*   **Keep-alive**: Configurable SSE keep-alive intervals to maintain long-lived connections [src/main.rs:149-150]().

**Sources**: [src/main.rs:12-28](), [src/main.rs:144-191]()

## Worker Architecture

### IdaWorker and Channel Communication

`IdaWorker` bridges the async server (background thread) to the synchronous IDA loop (main thread) [src/lib.rs:11-17]().

```mermaid
graph LR
    subgraph "Background Thread (Tokio Runtime)"
        Server["IdaMcpServer<br/>async tool handlers"]
        Worker["IdaWorker<br/>[src/ida/worker.rs]<br/>tx: SyncSender"]
    end
    
    subgraph "Channel [src/main.rs:42]"
        Channel["mpsc::sync_channel<br/>Capacity: 64"]
    end
    
    subgraph "Main Thread (IDA Required)"
        Loop["run_ida_loop(rx)<br/>[src/ida/mod.rs:19]"]
        IDA["idalib operations<br/>Must be on main thread"]
    end
    
    Server -->|"await"| Worker
    Worker -->|"send(IdaRequest)"| Channel
    Channel -->|"recv()"| Loop
    Loop -->|"execute"| IDA
    IDA -.->|"result"| Loop
    Loop -.->|"oneshot reply"| Worker
    Worker -.->|"return"| Server
```

**Key design elements**:
*   **Channel type**: `mpsc::sync_channel<IdaRequest>` [src/main.rs:34](), [src/ida/mod.rs:20]().
*   **Capacity**: 64 messages (defined as `REQUEST_QUEUE_CAPACITY`) [src/main.rs:42]().
*   **Threading**: IDA operations are strictly bound to the main thread via `run_ida_loop` [src/main.rs:7-8]().
*   **Response mechanism**: Each `IdaRequest` carries a return channel for the result [src/ida/mod.rs:20]().

**Sources**: [src/main.rs:7-42](), [src/lib.rs:9-17](), [src/ida/mod.rs:1-23]()

## IDA Integration Layer

The IDA integration uses a safe Rust wrapper around the C++ SDK:

| Component | Entity | Role |
| :--- | :--- | :--- |
| **High-Level API** | `idalib::IDB` | Safe handle for an open IDA database [src/main.rs:26](). |
| **FFI Layer** | `autocxx`/`cxx` | C++ interop generators for IDA SDK symbols. |
| **Runtime** | `libida64` | The native IDA Pro library loaded at runtime. |
| **Lifecycle** | `init_ida_library` | Initializes the IDA engine and plugins [src/ida/mod.rs:19](). |

**Sources**: [src/main.rs:26](), [src/ida/mod.rs:1-23]()

## Supporting Components

### Task Registry

`TaskRegistry` manages long-running background operations that shouldn't block the main IDA loop or need to survive client disconnects [src/server/task.rs:1-5]().

*   **Lifecycle**: Tracks tasks through `Running`, `Completed`, `Failed`, and `Cancelled` states [src/server/task.rs:22-27]().
*   **Deduplication**: Uses a `key` (e.g., output path) to prevent redundant background tasks [src/server/task.rs:43]().
*   **Retention**: Maintains a history of terminal tasks up to `TERMINAL_TASK_CAP` [src/server/task.rs:15]().
*   **Cancellation**: Supports aborting tasks via `CancellationToken` [src/server/task.rs:13]().

**Sources**: [src/server/task.rs:1-182]()

### Tool Registry

`TOOL_REGISTRY` serves as the source of truth for all capabilities exposed to the LLM [src/lib.rs:97](). It organizes 60+ tools into categories such as `Functions`, `Disassembly`, `Decompile`, and `Memory` [src/lib.rs:30-75]().

**Sources**: [src/lib.rs:30-75](), [src/lib.rs:97]()

---

# Page: Server Implementation

# Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/mod.rs](src/server/mod.rs)
- [src/server/operation.rs](src/server/operation.rs)
- [src/tool_registry.rs](src/tool_registry.rs)

</details>



This page provides a detailed examination of the MCP server implementation in `ida-mcp`, focusing on the `IdaMcpServer` struct, tool routing via `ToolMux`, request processing patterns, and the execution model for synchronous and asynchronous operations.

## Overview

The server implementation centers on `IdaMcpServer`, which orchestrates 60+ tools exposed via the Model Context Protocol (MCP). The server uses the `rmcp` crate's `tool_router` macro to define tools declaratively, and `ToolMux` to route incoming requests to the appropriate handlers. Request validation is performed through strongly-typed Rust structs with JSON Schema support, and tools execute either synchronously through the `IdaWorker` channel or asynchronously via background tasks.

**Sources:** [src/server/mod.rs:1-36]()

## IdaMcpServer Structure

### Core Components

```mermaid
graph TB
    subgraph "IdaMcpServer (src/server/mod.rs:61-76)"
        Server["IdaMcpServer"]
        Worker["WorkerBackend<br/>Main thread bridge"]
        ToolMuxInst["ToolMux&lt;IdaMcpServer&gt;<br/>Tool router"]
        Mode["ServerMode<br/>Stdio | Http | Worker"]
        TaskReg["TaskRegistry<br/>Background tasks"]
        OpReg["OperationRegistry<br/>Foreground tracking"]
        Filter["ToolFilter<br/>Server-side filtering"]
    end
    
    subgraph "ToolMux (src/server/mod.rs:86-118)"
        CallRouter["ToolRouter&lt;S&gt;<br/>rmcp router"]
        MapRoute["map: HashMap&lt;name, route&gt;<br/>Tool lookup"]
    end
    
    subgraph "Tool Methods (src/server/mod.rs:495-2566)"
        OpenIdb["#[tool] open_idb()"]
        ListFuncs["#[tool] list_functions()"]
        Disasm["#[tool] disasm()"]
        Decompile["#[tool] decompile()"]
        XrefsTo["#[tool] xrefs_to()"]
        Others["... 55+ more tools"]
    end
    
    Server --> Worker
    Server --> ToolMuxInst
    Server --> Mode
    Server --> TaskReg
    Server --> OpReg
    Server --> Filter
    
    ToolMuxInst --> CallRouter
    CallRouter --> MapRoute
    
    MapRoute --> OpenIdb
    MapRoute --> ListFuncs
    MapRoute --> Disasm
    MapRoute --> Decompile
    MapRoute --> XrefsTo
    MapRoute --> Others
    
    OpenIdb -.->|uses| Worker
    ListFuncs -.->|uses| Worker
    Disasm -.->|uses| Worker
```

**Diagram: IdaMcpServer component structure and tool method registry**

The `IdaMcpServer` struct maintains several key fields to manage state and communication:

| Field | Type | Purpose |
|-------|------|---------|
| `worker` | `WorkerBackend` | Channel to main thread for IDA operations [src/server/mod.rs:63]() |
| `tool_mux` | `ToolMux<IdaMcpServer>` | Routes tool calls to handler methods [src/server/mod.rs:64]() |
| `mode` | `ServerMode` | Determines behavior (Stdio, Http, or Worker) [src/server/mod.rs:65]() |
| `task_registry` | `task::TaskRegistry` | Manages long-running background tasks [src/server/mod.rs:66]() |
| `operation_registry` | `OperationRegistry` | Tracks active and recent foreground operations [src/server/mod.rs:67]() |
| `session_id` | `String` | Unique ID to track server instance restarts [src/server/mod.rs:72]() |
| `filter` | `Arc<ToolFilter>` | Server-side tool filtering [src/server/mod.rs:75]() |

**Sources:** [src/server/mod.rs:61-76]()

### Server Modes

The `ServerMode` enum distinguishes between different operational environments:

```mermaid
graph LR
    ServerMode["ServerMode<br/>(src/server/mod.rs:79-83)"]
    
    Stdio["Stdio<br/>Single client<br/>JSONL over stdin"]
    Http["Http<br/>Multi-client<br/>SSE + JSON-RPC"]
    Worker["Worker<br/>Internal processing"]
    
    ServerMode --> Stdio
    ServerMode --> Http
    ServerMode --> Worker
```

**Diagram: ServerMode variants**

**Sources:** [src/server/mod.rs:79-83]()

## Tool Routing via ToolMux

### ToolMux Implementation

`ToolMux` is a thin wrapper around `rmcp::ToolRouter` that provides tool discovery and routing:

```mermaid
graph TB
    subgraph "ToolMux Implementation"
        ToolMux["ToolMux&lt;S&gt;<br/>(src/server/mod.rs:86-118)"]
        CallRouter["call_router: ToolRouter&lt;S&gt;<br/>rmcp's router"]
    end
    
    subgraph "ToolMux Operations"
        Call["call(context)<br/>Route to handler"]
        ListAll["list_all()<br/>Return all Tool attrs"]
        Get["get(name)<br/>Lookup single Tool"]
    end
    
    subgraph "Tool Registry Integration"
        ToolReg["tool_registry::all_tools()<br/>(src/tool_registry.rs)"]
    end
    
    ToolMux --> CallRouter
    ToolMux --> Call
    ToolMux --> ListAll
    ToolMux --> Get
    
    ListAll --> ToolReg
```

**Diagram: ToolMux routing and tool discovery operations**

The `ToolMux` provides three key operations:

1. **`call(context)`**: Routes an incoming tool call to the appropriate handler method by name [src/server/mod.rs:98-103]().
2. **`list_all()`**: Returns all registered tools by iterating through `tool_registry::all_tools()` and looking up their metadata in the router [src/server/mod.rs:105-113]().
3. **`get(name)`**: Retrieves a single tool's metadata by name [src/server/mod.rs:115-117]().

**Sources:** [src/server/mod.rs:86-118]()

### Tool Registration

Tools are registered using the `#[tool_router]` attribute macro. The server implementation block `impl IdaMcpServer` contains over 60 tool definitions annotated with `#[tool]`.

**Sources:** [src/server/mod.rs:493-494]()

## Request Structures and Validation

### Request Parameter Pattern

All tool methods accept parameters via the `Parameters<T>` wrapper, which handles deserialization and validation using `serde` and `JsonSchema`.

```mermaid
graph TB
    subgraph "Request Flow (src/server/requests.rs)"
        JSON["Incoming JSON"]
        Parameters["Parameters&lt;T&gt;<br/>rmcp wrapper"]
        Struct["Request Struct<br/>#[derive(JsonSchema)]"]
    end
    
    subgraph "Tool Handler"
        Handler["async fn tool_name(<br/>  &self,<br/>  Parameters(req): Parameters&lt;T&gt;<br/>)"]
    end
    
    JSON --> Parameters
    Parameters --> Struct
    Struct --> Handler
```

**Diagram: Request parameter deserialization and validation**

**Sources:** [src/server/mod.rs:495-512](), [src/server/requests.rs:9-36]()

### Common Request Patterns

The codebase defines dozens of request structures in `src/server/requests.rs`. Common patterns include:

| Pattern | Example Struct | Purpose |
|---------|----------------|---------|
| Address input | `AddressRequest` | Accepts single/multiple addresses as hex/dec [src/server/requests.rs:59-70]() |
| Pagination | `ListFunctionsRequest` | `offset`, `limit`, and `timeout_secs` [src/server/requests.rs:85-94]() |
| Cross-references | `XrefsRequest` | `address` and `max_results` [src/server/requests.rs:170-176]() |

**Sources:** [src/server/requests.rs:1-300]()

## Tool Execution Model

### Synchronous Operations via IdaWorker

Most tools execute synchronously through the `WorkerBackend`, which communicates with the IDA main thread via MPSC channels.

```mermaid
sequenceDiagram
    participant Client
    participant Server as IdaMcpServer
    participant Worker as WorkerBackend
    participant Main as IDA Main Thread
    
    Client->>Server: tools/call "list_functions"
    Server->>Worker: list_functions(req).await
    Worker->>Main: Send request over MPSC
    Main->>Main: Execute IDA API (idalib)
    Main-->>Worker: Return result via oneshot
    Worker-->>Server: Result<Vec<Function>>
    Server-->>Client: CallToolResult
```

**Diagram: Synchronous tool execution flow**

**Sources:** [src/server/mod.rs:741-782]() (list_functions example)

### Asynchronous Operations via TaskRegistry

Operations that take a long time (e.g., DSC loading) are handled as background tasks.

```mermaid
graph TB
    subgraph "open_dsc Tool (src/server/mod.rs:2417-2566)"
        OpenDsc["open_dsc() handler"]
        CreateTask["Create task ID"]
        Spawn["tokio::spawn(background_work)"]
    end
    
    subgraph "Background Task"
        Work["Execute idat subprocess<br/>or heavy analysis"]
        Update["Update TaskRegistry status"]
    end
    
    OpenDsc --> CreateTask
    CreateTask --> Spawn
    Spawn --> Work
    Work --> Update
```

**Diagram: Asynchronous task flow**

Background tasks use the `TaskRegistry` to store state and allow clients to poll for progress via the `task_status` tool.

**Sources:** [src/server/mod.rs:2417-2566](), [src/server/task.rs:1-100]()

### Foreground Operation Tracking

The `OperationRegistry` provides observability for active foreground operations, allowing agents to see what the server is currently processing.

**Sources:** [src/server/operation.rs:55-75]()

### Address and Byte Parsing

The server includes robust utility functions for parsing client inputs:

- **`parse_address`**: Handles hex (0x), binary (0b), and decimal strings [src/server/mod.rs:153-166]().
- **`value_to_addresses`**: Converts JSON values (strings, numbers, or arrays) into a vector of addresses [src/server/mod.rs:205-221]().
- **`value_to_bytes`**: Converts hex strings or numeric arrays into raw byte vectors [src/server/mod.rs:223-310]().

**Sources:** [src/server/mod.rs:153-310]()

## Response Handling

All tool handlers return a `Result<CallToolResult, rmcp::ErrorData>`. 

- **Success**: The handler serializes the result into a `CallToolResult` containing text content [src/server/mod.rs:777-782]().
- **Tool Errors**: Errors from the IDA worker are converted into `CallToolResult` with `is_error: true` to provide feedback to the AI agent without crashing the session [src/server/mod.rs:569-570]().

**Sources:** [src/server/mod.rs:495-571]()

---

# Page: IDA Pro Integration Layer

# IDA Pro Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [src/ida/handlers/mod.rs](src/ida/handlers/mod.rs)
- [src/ida/loop_impl.rs](src/ida/loop_impl.rs)

</details>



This page explains how ida-mcp integrates with the native IDA Pro libraries through the Rust `idalib` wrapper crate. It covers the multi-layer FFI boundary, build-time linkage configuration, and runtime library resolution across platforms.

For information about how the integrated IDA functionality is exposed to MCP clients, see [Tool System](#5). For details on the threading model required by IDA's main-thread constraint, see [Concurrency and Threading Model](#3.4).

## Integration Architecture Overview

The integration between Rust and IDA Pro's C++ SDK involves a three-layer architecture with careful build-time and runtime configuration:

```mermaid
graph TB
    subgraph "Rust Application Layer"
        IdaMcp["ida-mcp Application<br/>src/server/mod.rs<br/>src/ida/mod.rs"]
    end
    
    subgraph "idalib Wrapper Stack"
        Idalib["idalib crate<br/>High-level Rust API<br/>Safe abstractions"]
        IdalibSys["idalib-sys crate<br/>Raw FFI bindings<br/>Unsafe C++ interop"]
        IdalibBuild["idalib-build crate<br/>Build script utilities<br/>Path detection"]
    end
    
    subgraph "C++ Interop Layer"
        Autocxx["autocxx 0.27<br/>Auto-generated bindings<br/>From C++ headers"]
        Cxx["cxx 1.0<br/>Manual safe FFI<br/>Bridge macros"]
    end
    
    subgraph "Native IDA Layer"
        IdaSdk["IDA Pro SDK 9.x<br/>C++ headers<br/>libida64.dylib/so/dll"]
    end
    
    subgraph "Build Configuration"
        BuildRs["build.rs<br/>RPATH setup<br/>Link configuration"]
        CargoConfig[".cargo/config.toml<br/>Linker flags<br/>Symbol deduplication"]
    end
    
    IdaMcp --> Idalib
    Idalib --> IdalibSys
    IdalibSys --> Autocxx
    IdalibSys --> Cxx
    Autocxx --> IdaSdk
    Cxx --> IdaSdk
    
    BuildRs -.-> IdalibBuild
    IdalibBuild -.-> IdalibSys
    CargoConfig -.-> IdalibSys
    
    BuildRs -->|"Sets RPATH to"| IdaSdk
```

**Sources:** [Cargo.lock:869-907](), [build.rs:1-90](), [.cargo/config.toml:1-10]()

## The idalib Crate Hierarchy

The integration uses three cooperating crates from the `idalib` project:

| Crate | Version | Purpose |
|-------|---------|---------|
| `idalib` | 0.7.3+9.3.260213 | High-level safe Rust API wrapping IDA functionality |
| `idalib-sys` | 0.7.3+9.3.260213 | Low-level unsafe FFI bindings to IDA SDK |
| `idalib-build` | 0.7.3+9.3.260213 | Build script helpers for path detection and linkage |

These crates are sourced from `git+https://github.com/blacktop/idalib.git?branch=sdk-9.3` as shown in [Cargo.lock:869-907](). The version suffix `+9.3.260213` indicates they target IDA Pro SDK 9.x.

### Dependency Flow

```mermaid
graph LR
    IdaMcp["ida-mcp<br/>Cargo.toml"]
    Idalib["idalib<br/>High-level API"]
    IdalibBuild["idalib-build<br/>Build utilities"]
    IdalibSys["idalib-sys<br/>FFI layer"]
    
    IdaMcp -->|"depends on"| Idalib
    IdaMcp -->|"build-depends on"| IdalibBuild
    Idalib -->|"depends on"| IdalibSys
    Idalib -->|"build-depends on"| IdalibBuild
    IdalibSys -->|"build-depends on"| IdalibBuild
```

**Sources:** [Cargo.lock:843-866](), [Cargo.lock:869-907]()

## C++ FFI Boundary Strategy

The FFI layer employs a dual-tool strategy to bridge Rust and C++:

### autocxx: Automatic Binding Generation

`autocxx` (version 0.27) parses C++ headers and automatically generates Rust FFI code:

```mermaid
graph LR
    Headers["IDA SDK Headers<br/>.h/.hpp files"]
    AutocxxEngine["autocxx-engine<br/>Parser"]
    AutocxxBindgen["autocxx-bindgen<br/>Based on bindgen"]
    RustBindings["Generated Rust<br/>bindings.rs"]
    
    Headers --> AutocxxBindgen
    AutocxxBindgen --> AutocxxEngine
    AutocxxEngine --> RustBindings
```

Dependencies in this chain:
- `autocxx` [Cargo.lock:127-136]()
- `autocxx-bindgen` [Cargo.lock:139-156]()
- `autocxx-engine` [Cargo.lock:171-197]()
- `autocxx-build` [Cargo.lock:159-168]()

### cxx: Manual Safe FFI

`cxx` (version 1.0.192) provides a safer manual FFI framework using bridge macros:

```mermaid
graph LR
    RustCode["Rust code<br/>with #[cxx::bridge]"]
    CxxMacro["cxxbridge-macro<br/>Proc macro"]
    CxxBuild["cxx-build<br/>C++ codegen"]
    BridgeCode["Generated bridge<br/>Rust ↔ C++"]
    
    RustCode --> CxxMacro
    CxxMacro --> BridgeCode
    CxxBuild --> BridgeCode
```

Dependencies:
- `cxx` [Cargo.lock:420-432]()
- `cxx-build` [Cargo.lock:435-447]()
- `cxxbridge-macro` [Cargo.lock:483-492]()
- `cxx-gen` [Cargo.lock:450-460]()

**Sources:** [Cargo.lock:127-492](), [Cargo.lock:869-907]()

### Symbol Duplication Problem

The dual approach creates duplicate symbol definitions because:
1. `autocxx` generates bindings for many IDA SDK functions
2. Manual `cxx` bridges may re-export some of the same functions
3. Both sets of symbols end up in the final binary

This is resolved through platform-specific linker flags in [.cargo/config.toml:1-10]():

| Platform | Linker Flag | Purpose |
|----------|-------------|---------|
| Windows (MSVC) | `/FORCE:MULTIPLE` | Force linker to accept duplicate symbols |
| Linux (GNU) | `--allow-multiple-definition` | Allow multiple symbol definitions |
| macOS | (default behavior) | Clang linker tolerates duplicates |

**Sources:** [.cargo/config.toml:1-10]()

## Build-Time Configuration

The [build.rs:1-90]() script configures IDA integration during compilation:

### IDADIR Detection and Linkage

```mermaid
graph TB
    BuildScript["build.rs::main()"]
    IdalibBuild["idalib_build::idalib_install_paths_with(false)"]
    CheckPaths{"IDA paths exist?"}
    ConfigureLink["idalib_build::configure_linkage()"]
    ConfigureSdk["idalib_build::configure_idasdk_linkage()"]
    SetRpath["set_rpath(install_path)"]
    
    BuildScript --> IdalibBuild
    IdalibBuild -->|"Returns:<br/>(install_path, ida_path, idalib_path)"| CheckPaths
    CheckPaths -->|"Yes"| ConfigureLink
    CheckPaths -->|"No"| ConfigureSdk
    ConfigureLink --> SetRpath
    ConfigureSdk --> SetRpath
    
    ConfigureLink -.->|"Links against"| IdaLibs["libida64.dylib/so/dll"]
    SetRpath -.->|"Embeds paths to"| IdaLibs
```

Key build script operations:

1. **Path Detection** [build.rs:5](): Calls `idalib_build::idalib_install_paths_with(false)` to locate IDA installation
   - Checks `IDADIR` environment variable
   - Falls back to common installation paths
   - Returns `(install_path, ida_path, idalib_path)` tuple

2. **Conditional Linkage** [build.rs:7-13]():
   - If IDA found: `configure_linkage()` links against actual IDA libraries
   - If not found: `configure_idasdk_linkage()` uses SDK stubs (development mode)

3. **RPATH Configuration** [build.rs:18](): Always sets runtime library search paths (see next section)

**Sources:** [build.rs:1-21]()

## Runtime Library Resolution

At runtime, the `ida-mcp` binary must locate IDA's shared libraries. The strategy differs by platform:

### RPATH Embedding (macOS and Linux)

The [build.rs:23-89]() `set_rpath()` function embeds library search paths directly into the binary:

```mermaid
graph TB
    SetRpath["set_rpath(install_path)"]
    AddPrimary["add_rpath(install_path)"]
    DetectOS{"Target OS?"}
    MacOSPaths["Add macOS default paths<br/>IDA 9.2, 9.3, 9.4 variants<br/>Professional, Home, Essential"]
    LinuxPaths["Add Linux default paths<br/>~/idapro-*, /opt/idapro-*<br/>IDA 9.2, 9.3, 9.4"]
    RustcLink["println! cargo::rustc-link-arg<br/>-Wl,-rpath,PATH"]
    
    SetRpath --> AddPrimary
    AddPrimary --> DetectOS
    DetectOS -->|"macos"| MacOSPaths
    DetectOS -->|"linux"| LinuxPaths
    MacOSPaths --> RustcLink
    LinuxPaths --> RustcLink
    
    RustcLink -.->|"Embeds in binary"| IdaMcpBinary["ida-mcp executable"]
```

**macOS RPATH entries** [build.rs:41-60]():
The build script embeds paths for IDA 9.2, 9.3, and 9.4 across all editions (Professional, Home, Essential).

**Linux RPATH entries** [build.rs:61-84]():
The build script embeds common installation paths in `/opt`, `/usr/local`, and the home directory for IDA 9.2, 9.3, and 9.4.

The linker argument is emitted via [build.rs:87-89]():
```rust
fn add_rpath(path: &Path) {
    println!("cargo::rustc-link-arg=-Wl,-rpath,{}", path.display());
}
```

**Sources:** [build.rs:23-89]()

## Environment and Initialization

Beyond linking, the integration layer manages IDA's runtime environment and safety checks in [src/ida/loop_impl.rs]().

### Runtime Version and License Checks
The system performs critical checks before initializing the IDA library:
- **Version Check**: [src/ida/loop_impl.rs:120-132]() queries `idalib::version()` to ensure ABI compatibility between the compiled SDK and the runtime library.
- **License Validation**: [src/ida/loop_impl.rs:134-172]() verifies the license is valid and has not expired. If the license is expired, it prevents initialization to avoid IDA's `init_database()` terminating the process.

### Environment Isolation
To ensure a clean headless environment, `ida-mcp` isolates the IDA user directory:
- **IDAUSR Isolation**: [src/ida/loop_impl.rs:198-232]() identifies or creates a temporary IDA user directory.
- **Thread-Safe Environment**: [src/ida/loop_impl.rs:101-113]() uses IDA's internal `qsetenv` API to update the `IDAUSR` variable safely.

```mermaid
graph TD
    Start["IdaInitState::deferred"]
    CheckVer["check_ida_version()"]
    CheckLic["check_license_expiry()"]
    Isolate["prepare_isolated_idausr()"]
    Init["idalib::enable_idat_mode()"]
    
    Start --> CheckVer
    CheckVer --> CheckLic
    CheckLic --> Isolate
    Isolate --> Init
```

**Sources:** [src/ida/loop_impl.rs:52-63](), [src/ida/loop_impl.rs:101-113](), [src/ida/loop_impl.rs:120-172]()

## Integration API Surface

The `idalib` crate (version 0.7.3+9.3.260213) exposes IDA functionality to `ida-mcp` through a Rust API. Key handlers in [src/ida/handlers/mod.rs]() bridge these APIs to MCP tools:

| Handler Module | Functionality | Code Reference |
|-------------|---------------|----------------|
| `address` | Address resolution and parsing | [src/ida/handlers/address.rs]() |
| `functions` | Function listing and metadata | [src/ida/handlers/functions.rs]() |
| `disasm` | Disassembly generation | [src/ida/handlers/disasm.rs]() |
| `xrefs` | Cross-reference queries | [src/ida/handlers/xrefs.rs]() |
| `memory` | Direct memory/byte access | [src/ida/handlers/memory.rs]() |

Common utilities like `resolve_address` [src/ida/handlers/mod.rs:77-97]() and `parse_address_str` [src/ida/handlers/mod.rs:31-43]() provide robust input handling for the high-level tool routing.

**Sources:** [src/ida/handlers/mod.rs:1-97](), [Cargo.lock:869-880]()

---

# Page: Concurrency and Threading Model

# Concurrency and Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida/loop_impl.rs](src/ida/loop_impl.rs)
- [src/ida/worker.rs](src/ida/worker.rs)
- [src/main.rs](src/main.rs)
- [src/server/task.rs](src/server/task.rs)

</details>



## Purpose and Scope

This page documents ida-mcp's dual-threaded concurrency architecture, which splits execution between a main thread (running IDA Pro operations) and a background thread (running the async MCP server). This design is necessitated by IDA Pro's requirement that all library operations execute on the application's main thread. For information about database-level concurrency control (file locking), see [3.5 Database Locking and Concurrency Control](). For details on transport-specific session management, see [3.6 Transport Protocols]().

## The Main Thread Requirement

IDA Pro's `idalib` library enforces a strict threading requirement: all database operations must execute on the process's main thread. This constraint stems from IDA's internal use of thread-local storage and its event-driven architecture. Attempting to call IDA functions from background threads results in undefined behavior or crashes.

This requirement conflicts with modern async Rust server architectures, which typically run request handlers on a thread pool managed by the tokio runtime. The solution is a dual-threaded architecture where:

1.  **Main thread**: Runs the IDA worker loop (via `ida::run_ida_loop`) as IDA requires the main thread [src/main.rs:6-7]().
2.  **Background thread**: Runs the tokio runtime with the async MCP server [src/main.rs:8-8]().

**Sources:** [src/main.rs:1-9]()

## Thread Architecture Overview

The following diagram illustrates the threading model and communication flow:

**Diagram: Dual-Threaded Process Architecture**
```mermaid
graph TB
    subgraph ProcessBoundary["Process: ida-mcp"]
        subgraph MainThread["Main Thread"]
            IDAInit["idalib::init_library()<br/>(Deferred until first request)"]
            IDALoop["ida::run_ida_loop(rx)<br/>Blocking loop"]
            IDALib["idalib operations<br/>Sequential execution"]
            
            IDAInit --> IDALoop
            IDALoop --> IDALib
        end
        
        subgraph BackgroundThread["Background Thread (tokio runtime)"]
            TokioRT["tokio::runtime::Builder<br/>current_thread or multi_thread"]
            McpServer["IdaMcpServer<br/>Arc&lt;IdaWorker&gt;"]
            Transport["Transport Layer<br/>stdio or HTTP/SSE"]
            ToolHandlers["async tool handlers<br/>await worker.method()"]
            
            TokioRT --> Transport
            Transport --> McpServer
            McpServer --> ToolHandlers
        end
        
        Channel["mpsc::sync_channel<br/>Capacity: 64<br/>Bounded queue"]
        
        ToolHandlers -->|"Send IdaRequest<br/>(blocks if full)"| Channel
        Channel -->|"Receive IdaRequest<br/>(blocks if empty)"| IDALoop
        IDALoop -->|"Send Result<br/>(oneshot channel)"| ToolHandlers
    end
    
    Client["MCP Client<br/>(AI agent)"] -->|"JSON-RPC"| Transport
    ToolHandlers -->|"JSON result"| Client
```

**Sources:** [src/main.rs:42](), [src/main.rs:276-289](), [src/main.rs:380-399]()

## Channel-Based Communication

The two threads communicate via a bounded synchronous MPSC (multi-producer, single-consumer) channel with a fixed capacity:

| Property | Value | Rationale |
| :--- | :--- | :--- |
| Type | `std::sync::mpsc::SyncSender<IdaRequest>` | Synchronous (blocking) send for backpressure [src/ida/worker.rs:137]() |
| Capacity | 64 requests | Prevents unbounded memory growth from fast clients [src/main.rs:42]() |
| Producers | Multiple (`IdaWorker` clones) | Each async tool handler or HTTP session uses a clone [src/ida/worker.rs:135-139]() |
| Consumer | Single (Main thread loop) | IDA loop processes one request at a time sequentially |

The bounded channel provides natural backpressure: if the main thread is busy processing IDA operations and the queue fills to capacity, subsequent send operations block until space becomes available. This is implemented in `IdaWorker::try_send` which returns `ToolError::Busy` if the channel is full [src/ida/worker.rs:170-176]().

**Sources:** [src/main.rs:42](), [src/ida/worker.rs:134-176]()

## Request Processing Flow

**Diagram: Async-to-Sync Request Sequence**
```mermaid
sequenceDiagram
    participant C as Client
    participant T as Transport<br/>(tokio task)
    participant S as IdaMcpServer<br/>(async)
    participant W as IdaWorker<br/>(bridge)
    participant Ch as sync_channel<br/>[64]
    participant Loop as ida::run_ida_loop<br/>(main thread)
    participant IDA as idalib API

    C->>T: tools/call (JSON-RPC)
    T->>S: route to tool handler
    S->>W: worker.open/disasm/etc().await
    Note over W: Creates oneshot::channel for response
    W->>Ch: tx.try_send(IdaRequest + oneshot_tx)
    Note over Ch: Returns ToolError::Busy if full
    Ch->>Loop: rx.recv() (blocking)
    Loop->>IDA: Synchronous idalib call
    IDA-->>Loop: Result
    Loop->>W: oneshot_tx.send(Result)
    W-->>S: Result
    S-->>T: CallToolResult
    T-->>C: JSON-RPC response
```

This sequence shows how an async tool handler bridges to synchronous IDA execution:

1.  **Async layer**: The tool handler awaits on an `IdaWorker` method (e.g., `open`, `disasm`) [src/ida/worker.rs:224-255]().
2.  **Bridge layer**: `IdaWorker` packages the request into an `IdaRequest` enum variant along with a `oneshot::Sender` [src/ida/request.rs:1-10]().
3.  **Sync layer**: `ida::run_ida_loop` in `src/ida/loop_impl.rs` receives the request, executes the corresponding IDA handler, and sends the response back via the oneshot channel.
4.  **Timeout**: The async side enforces a default timeout of 120 seconds (max 600) via `tokio::time::timeout` while waiting for the response [src/ida/worker.rs:17-20](), [src/ida/worker.rs:203-216]().

**Sources:** [src/ida/worker.rs:17-20](), [src/ida/worker.rs:134-216](), [src/ida/request.rs:1-10]()

## The IdaWorker Bridge

The `IdaWorker` struct acts as the primary interface for async code to interact with the main thread.

**Diagram: IdaWorker Entity Mapping**
```mermaid
classDiagram
    class IdaWorker {
        -tx: SyncSender~IdaRequest~
        -close_token: Arc~CloseTokenState~
        +new(tx) IdaWorker
        +open(path, ...) Result~DbInfo~
        +close(session_id, ...) Result~()~
        +list_functions(...) Result~FunctionListResult~
        +disasm(ea, ...) Result~String~
        -try_send(req) Result~()~
        -recv_with_timeout(rx, ...) Result~T~
    }
    
    class IdaRequest {
        <<enumeration>>
        Open
        Close
        ListFunctions
        Disasm
        Decompile
        ...
    }
    
    IdaWorker ..> IdaRequest : sends to channel
    IdaWorker ..> CloseTokenState : manages close auth
```

Each `IdaWorker` method handles the lifecycle of a request:
1.  Creates a `tokio::sync::oneshot` channel [src/ida/worker.rs:232]().
2.  Sends the `IdaRequest` variant to the main thread [src/ida/worker.rs:239]().
3.  Awaits the result with a timeout using `recv_with_timeout` [src/ida/worker.rs:242]().

**Sources:** [src/ida/worker.rs:134-255](), [src/ida/request.rs:1-10]()

## Operational Mode Differences

The threading model adapts to the server mode, specifically in how the `tokio` runtime is initialized in `src/main.rs`.

### Stdio Mode
*   **Runtime**: `tokio::runtime::Builder::new_current_thread()` [src/main.rs:276-279]().
*   **Rationale**: Optimized for single-client interaction (e.g., an AI agent spawning the process). Minimal overhead.
*   **Threads**: 1 Main thread (IDA) + 1 Background thread (Tokio).

### HTTP Mode
*   **Runtime**: `tokio::runtime::Builder::new_multi_thread()` [src/main.rs:380-383]().
*   **Rationale**: Handles multiple concurrent HTTP/SSE connections. Requires a multi-threaded scheduler to manage I/O and session timers effectively.
*   **Threads**: 1 Main thread (IDA) + N Tokio worker threads.

**Sources:** [src/main.rs:276-279](), [src/main.rs:380-383]()

## Background Task Registry

For long-running operations that shouldn't block the MCP request-response cycle (like `open_dsc`), ida-mcp uses a `TaskRegistry`.

*   **TaskRegistry**: A thread-safe `Arc<Mutex<HashMap<String, TaskEntry>>>` [src/server/task.rs:132-135]().
*   **TaskEntry**: Stores the `JoinHandle` and a `CancellationToken` for the background tokio task [src/server/task.rs:47-51]().
*   **Lifecycle**: Tasks are created in `Running` state and transitioned to `Completed`, `Failed`, or `Cancelled` [src/server/task.rs:22-27]().
*   **Pruning**: The registry automatically prunes terminal tasks when the cap (256) is reached [src/server/task.rs:15](), [src/server/task.rs:291-305]().

**Sources:** [src/server/task.rs:1-135](), [src/server/task.rs:291-305]()

## Concurrency Constraints

1.  **Sequential IDA Access**: Even in multi-threaded HTTP mode, all IDA database calls are serialized through the single `mpsc` channel to the main thread.
2.  **Backpressure**: The `REQUEST_QUEUE_CAPACITY` of 64 ensures the server doesn't consume infinite memory if IDA is slow [src/main.rs:42]().
3.  **Timeouts**: Requests are bounded by `MAX_TIMEOUT_SECS` (600 seconds) to prevent async tasks from hanging indefinitely if the main thread wedges [src/ida/worker.rs:20]().
4.  **Close Authorization**: The `CloseTokenState` inside `IdaWorker` ensures that only the session that opened a database (or one with the correct token) can close it, preventing cross-session interference in HTTP mode [src/ida/worker.rs:48-132]().

**Sources:** [src/main.rs:42](), [src/ida/worker.rs:20](), [src/ida/worker.rs:48-132]()

---

# Page: Database Locking and Concurrency Control

# Database Locking and Concurrency Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida/handlers/database.rs](src/ida/handlers/database.rs)
- [src/ida/lock.rs](src/ida/lock.rs)

</details>



## Purpose and Scope

This page documents the database locking and concurrency control mechanisms in `ida-mcp`. The system prevents multiple processes from simultaneously accessing IDA Pro databases, which could lead to corruption or undefined behavior. The locking is implemented through `.imcp` lock files combined with operating system-level advisory locks.

For information about the broader threading and concurrency architecture (main thread requirement, mpsc channels), see **3.4 Concurrency and Threading Model**. For multi-client session management in HTTP mode, see **3.6 Transport Protocols**.

## Lock File System Overview

The locking system uses auxiliary `.imcp` files alongside IDA database files. When a database is opened, `ida-mcp` creates a corresponding lock file that contains process metadata and holds an OS-level advisory lock.

### Natural Language to Code Entity Mapping: Lock System

```mermaid
graph TB
    subgraph "Database Files"
        IDB["example.i64<br/>(IDA Database)"]
        ID0["example.id0"]
        ID1["example.id1"]
        NAM["example.nam"]
    end
    
    subgraph "Lock Management"
        IMCP["example.imcp<br/>(Lock File)"]
        ProcInfo["Process Metadata:<br/>pid, host, exe, timestamp"]
        FcntlLock["fcntl Advisory Lock<br/>(Unix only)"]
    end
    
    subgraph "Lock Holder"
        Process["ida-mcp Process<br/>PID 12345"]
        IdaWorker["IdaWorker"]
        McpLockStruct["McpLock struct [src/ida/lock.rs]"]
    end
    
    Process --> McpLockStruct
    McpLockStruct --> IMCP
    IMCP --> ProcInfo
    IMCP --> FcntlLock
    
    IdaWorker -.->|"opens database"| IDB
    McpLockStruct -.->|"prevents concurrent access"| IDB
```

**Lock File Contents**

The `.imcp` file stores metadata about the process holding the lock:

| Field | Description | Source |
|-------|-------------|--------|
| `pid` | Process ID | `std::process::id()` |
| `host` | Hostname | `$HOSTNAME` or `$HOST` environment variable |
| `exe` | Executable path | `std::env::current_exe()` |
| `opened_at` | Unix timestamp | `SystemTime::now()` |

Sources: [src/ida/lock.rs:64-84]()

## The McpLock Structure

The `McpLock` struct manages the lifecycle of a lock file and ensures proper cleanup even during abnormal termination.

```mermaid
graph TB
    subgraph "McpLock Struct [src/ida/lock.rs]"
        File["file: File<br/>(Open lock file)"]
        Path["path: PathBuf<br/>(Lock file location)"]
        Transferred["transferred: bool<br/>(Ownership flag)"]
    end
    
    subgraph "Lifecycle Events"
        Acquire["acquire_mcp_lock()<br/>[src/ida/lock.rs]"]
        Transfer["into_parts()<br/>[src/ida/lock.rs]"]
        Drop["Drop trait<br/>[src/ida/lock.rs]"]
    end
    
    subgraph "Outcomes"
        NormalRelease["release_mcp_lock_file()<br/>[src/ida/lock.rs]"]
        AutoCleanup["Automatic cleanup<br/>(panic/error path)"]
        NoCleanup["No cleanup<br/>(transferred=true)"]
    end
    
    Acquire --> File
    Acquire --> Path
    Acquire --> Transferred
    
    File --> Transfer
    Path --> Transfer
    Transferred --> Transfer
    
    Transfer --> NormalRelease
    
    File --> Drop
    Path --> Drop
    Transferred --> Drop
    
    Drop -->|"transferred=false"| AutoCleanup
    Drop -->|"transferred=true"| NoCleanup
```

**Ownership Transfer Mechanism**

The `into_parts()` method allows the caller to take ownership of the file and path, preventing automatic cleanup. This uses `ManuallyDrop` and unsafe pointer reads to extract fields while bypassing the `Drop` implementation:

Sources: [src/ida/lock.rs:11-41]()

## Lock Acquisition and Release

### Acquisition Flow

When opening an IDA database via `handle_open` [src/ida/handlers/database.rs:143-159](), `ida-mcp` attempts to acquire an exclusive lock through a multi-step process:

```mermaid
graph TB
    Start["acquire_mcp_lock(db_path)"]
    CreatePath["Construct lock_path<br/>.set_extension('imcp')"]
    OpenFile["OpenOptions::new()<br/>.read(true).write(true)<br/>.create(true).truncate(false)<br/>.open(lock_path)"]
    TryLock["try_lock_file(file)<br/>(fcntl F_SETLK)"]
    CheckLock{Lock acquired?}
    ReadPID["Read existing PID<br/>from fcntl"]
    ErrorLocked["Return DatabaseLocked<br/>(with PID if available)"]
    WriteMeta["Write metadata:<br/>pid, host, exe, timestamp"]
    ReturnLock["Return McpLock"]
    
    Start --> CreatePath
    CreatePath --> OpenFile
    OpenFile --> TryLock
    TryLock --> CheckLock
    CheckLock -->|No| ReadPID
    ReadPID --> ErrorLocked
    CheckLock -->|Yes| WriteMeta
    WriteMeta --> ReturnLock
```

**Platform-Specific Locking**

On Unix systems, the lock uses `fcntl` with `F_SETLK` (non-blocking) and `F_WRLCK` (write lock):

```mermaid
graph LR
    subgraph "Unix (Linux, macOS) [src/ida/lock.rs]"
        Fcntl["fcntl(fd, F_SETLK, flock)<br/>Advisory lock<br/>l_type = F_WRLCK"]
        GetLock["fcntl(fd, F_GETLK, flock)<br/>Query lock holder<br/>Returns PID"]
        ProcessCheck["is_process_running(pid)<br/>kill(pid, 0)"]
    end
    
    subgraph "Windows (Stub) [src/ida/lock.rs]"
        Stub["try_lock_file() -> Ok(())<br/>No actual locking"]
    end
    
    Fcntl -.->|"Lock failed"| GetLock
    GetLock -.->|"For cleanup"| ProcessCheck
```

Sources: [src/ida/lock.rs:268-294](), [src/ida/lock.rs:296-328]()

### Release Operations

The lock system provides multiple release paths:

| Function | Use Case | Behavior |
|----------|----------|----------|
| `release_mcp_lock()` | Normal closure | Takes mutable references, removes file |
| `release_mcp_lock_file()` | Explicit cleanup | Consumes `McpLock`, removes file |
| `remove_mcp_lock_for_pid()` | Worker pool cleanup | Removes lock for specific PID |
| `Drop` trait | Error/panic path | Automatic cleanup if not transferred |

Sources: [src/ida/lock.rs:94-105](), [src/ida/lock.rs:108-133](), [src/ida/lock.rs:34-41]()

## Stale Lock Detection

When a process crashes or is forcibly terminated, it may leave behind orphaned lock files. The stale lock detection system identifies and removes these locks automatically via `clean_stale_mcp_lock`.

```mermaid
graph TB
    Start["clean_stale_mcp_lock(db_path)"]
    CheckExists{"Lock file<br/>exists?"}
    NoLock["Return None"]
    ReadPID["read_lock_file_pid(lock_path)"]
    HasPID{"PID found?"}
    
    TryOpen["Open lock file<br/>for read/write"]
    TryFcntl["try_lock_file(file)<br/>Attempt fcntl lock"]
    GotLock{"Lock<br/>acquired?"}
    RemoveNoPID["Remove file<br/>(no PID, no fcntl lock)"]
    
    IsRunning["is_process_running(pid)"]
    Running{"Process<br/>alive?"}
    ValidLock["Return None<br/>(valid lock)"]
    RemoveStale["Remove lock file"]
    ReturnInfo["Return StaleLockInfo"]
    
    Start --> CheckExists
    CheckExists -->|No| NoLock
    CheckExists -->|Yes| ReadPID
    ReadPID --> HasPID
    
    HasPID -->|No| TryOpen
    TryOpen --> TryFcntl
    TryFcntl --> GotLock
    GotLock -->|Yes| RemoveNoPID
    RemoveNoPID --> ReturnInfo
    GotLock -->|No| NoLock
    
    HasPID -->|Yes| IsRunning
    IsRunning --> Running
    Running -->|Yes| ValidLock
    Running -->|No| RemoveStale
    RemoveStale --> ReturnInfo
```

**Process Liveness Checking**

The system uses platform-specific mechanisms to determine if a process is still running:

*   **Unix**: Uses `kill(pid, 0)` which doesn't send an actual signal but checks if the process exists:
    *   Returns 0: Process exists.
    *   Returns -1 with `EPERM`: Process exists but we lack permission (still running).
    *   Returns -1 with `ESRCH`: No such process (stale lock).
*   **Windows**: Conservative approach always returns `true`, preventing automatic cleanup to avoid incorrectly removing valid locks.

Sources: [src/ida/lock.rs:145-205](), [src/ida/lock.rs:330-359]()

## Lock Detection for Database Open Errors

When IDA Pro fails to open a database, `ida-mcp` attempts to determine if the failure is due to locking by checking multiple related files via `detect_db_lock` [src/ida/lock.rs:216-264]().

This function checks not just the `.imcp` file but also the actual database component files (`.id0`, `.id1`, `.nam`) which IDA Pro itself may lock using its internal mechanism.

Sources: [src/ida/lock.rs:216-264]()

## Integration with IDA Operations

The lock system integrates with the `handle_open` and `handle_close` functions to ensure databases are protected during operations.

### Natural Language to Code Entity Mapping: Database Handlers

```mermaid
graph TB
    subgraph "database.rs [src/ida/handlers/database.rs]"
        HandleOpen["handle_open()"]
        HandleClose["handle_close()"]
        BuildDbInfo["build_db_info()"]
    end
    
    subgraph "lock.rs [src/ida/lock.rs]"
        Acquire["acquire_mcp_lock()"]
        CleanStale["clean_stale_mcp_lock()"]
        Release["release_mcp_lock()"]
    end
    
    subgraph "idalib [External]"
        IDBOpen["IDBOpenOptions::open()"]
    end
    
    HandleOpen --> CleanStale
    CleanStale --> Acquire
    Acquire --> IDBOpen
    IDBOpen --> BuildDbInfo
    
    HandleClose --> Release
```

**Multi-Client Coordination**

In HTTP/SSE mode with multiple clients, the locking system works in conjunction with the `close_token` mechanism:

*   **Lock Level**: Prevents multiple `ida-mcp` processes from opening the same database.
*   **Token Level**: Prevents multiple HTTP clients connected to the same `ida-mcp` instance from closing each other's databases.

Sources: [src/ida/handlers/database.rs:143-220](), [src/ida/lock.rs:43-91]()

## Platform Differences Summary

| Feature | Unix (Linux, macOS) | Windows |
|---------|---------------------|---------|
| Advisory locking | `fcntl` with `F_SETLK` / `F_WRLCK` | Stub (always succeeds) |
| Lock detection | `fcntl` with `F_GETLK` returns PID | Always returns None |
| Process liveness | `kill(pid, 0)` checks existence | Always returns true |
| Stale lock cleanup | Automatic when process dead | Manual removal only |

Sources: [src/ida/lock.rs:268-294](), [src/ida/lock.rs:296-359]()

---

# Page: Transport Protocols

# Transport Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRANSPORTS.md](docs/TRANSPORTS.md)
- [src/error.rs](src/error.rs)
- [src/ida/remote.rs](src/ida/remote.rs)
- [src/server/http_config.rs](src/server/http_config.rs)
- [test/http_observability.sh](test/http_observability.sh)

</details>



## Purpose and Scope

This document describes the two transport protocol implementations in ida-mcp: **stdio (JSONL)** and **HTTP/SSE**. It covers the protocol details, session management, security mechanisms (CORS), and the `close_token` coordination system for multi-client scenarios. For operational usage of these modes, see [Stdio Mode](#7.1) and [HTTP/SSE Mode](#7.2). For the broader server architecture that sits above these transports, see [Server Implementation](#3.2).

---

## Transport Mode Comparison

ida-mcp supports two transport protocols, selected via command-line arguments:

| Aspect | Stdio Transport | HTTP/SSE Transport |
|--------|----------------|-------------------|
| **Protocol** | JSON-RPC over stdin/stdout | JSON-RPC over HTTP + Server-Sent Events |
| **Client Model** | Single client | Multi-client concurrent |
| **Command** | `ida-mcp` (default) | `ida-mcp serve-http` |
| **Session Management** | Implicit (process lifecycle) | Explicit (`Mcp-Session-Id` header) |
| **Security** | None (local pipe) | CORS origin and Host validation |
| **Database Coordination** | Not required | `close_token` mechanism |
| **Keep-Alive** | Not applicable | Configurable SSE pings (default: 15s) |
| **Concurrency** | Serialized through one IDA instance | Pooled workers (if `--max-workers > 1`) |

Sources: [docs/TRANSPORTS.md:3-32](), [src/server/http_config.rs:18-26]()

---

## Stdio Transport Architecture

### Protocol Details

The stdio transport implements the MCP protocol as **JSON-RPC 2.0 messages over stdin/stdout**, with each message on a single line (JSONL format). The server reads from `stdin` and writes to `stdout`, making it suitable for integration with tools that spawn subprocesses.

```mermaid
graph TB
    subgraph "Client Process (AI Agent)"
        Client["AI Agent<br/>(Claude, Cursor, etc)"]
        Stdin["stdin pipe"]
        Stdout["stdout pipe"]
    end
    
    subgraph "ida-mcp Process"
        MainThread["Main Thread<br/>ida::run_ida_loop"]
        BgThread["Background Thread<br/>tokio runtime"]
        StdioTransport["rmcp::transport::stdio()<br/>JSONL reader/writer"]
        McpServer["IdaMcpServer<br/>ServerMode::Stdio"]
        Channel["mpsc::sync_channel<br/>Capacity: 64"]
    end
    
    Client -->|"Write JSON-RPC"| Stdin
    Stdin --> StdioTransport
    StdioTransport --> BgThread
    BgThread --> McpServer
    McpServer -->|"IDA operations"| Channel
    Channel --> MainThread
    MainThread -->|"Results"| Channel
    Channel --> McpServer
    McpServer --> BgThread
    BgThread --> StdioTransport
    StdioTransport --> Stdout
    Stdout -->|"Read JSON-RPC"| Client
```

**Diagram: Stdio Transport Data Flow**

Sources: [docs/TRANSPORTS.md:3-21](), [src/ida/remote.rs:1-6]()

### Implementation

The stdio transport is the default mode. It utilizes the `rmcp` crate's stdio transport implementation.

1. **Progress Observability**: Unlike the HTTP transport, the stdio server does not emit MCP `notifications/progress` messages. This is because fast tools (under 100ms) often cause race conditions in Node-based clients where the response retires the `progressToken` before the notification is processed [docs/TRANSPORTS.md:14-21]().
2. **Single-Client Model**: Stdio mode is inherently **single-client**: only one client can connect to the stdin/stdout pipes. The `close_token` mechanism is **not used** in this mode.

Sources: [docs/TRANSPORTS.md:3-21](), [src/ida/remote.rs:143-151]()

---

## HTTP/SSE Transport Architecture

### Protocol Details

The HTTP transport implements MCP over **HTTP with Server-Sent Events (SSE)**. Clients make HTTP POST requests for RPC calls and subscribe to SSE streams for server-initiated messages.

```mermaid
graph TB
    subgraph "Client Browser/Tool"
        HttpClient["HTTP Client"]
    end
    
    subgraph "ida-mcp HTTP Server"
        TcpListener["tokio::net::TcpListener"]
        OriginCheck["OriginCheckService<br/>CORS/Host validation"]
        StreamableHttp["StreamableHttpService<br/>SSE keep-alive: 15s"]
        SessionMgr["PooledSessionManager<br/>Session management"]
    end
    
    subgraph "Worker Pool"
        McpServerInst["IdaMcpServer instance"]
        WorkerLease["IdaWorker Lease"]
        ChildProcess["ida-mcp worker process<br/>(if max-workers > 1)"]
    end
    
    HttpClient -->|"POST /<br/>Mcp-Session-Id: xyz"| TcpListener
    TcpListener --> OriginCheck
    OriginCheck --> StreamableHttp
    StreamableHttp -->|"Lookup session"| SessionMgr
    SessionMgr -->|"Route to worker"| McpServerInst
    McpServerInst --> WorkerLease
    WorkerLease --> ChildProcess
```

**Diagram: HTTP/SSE Transport Architecture**

Sources: [docs/TRANSPORTS.md:23-53](), [src/server/http_config.rs:5-16]()

### Implementation and Session Management

The HTTP transport is built using a custom `PooledSessionManager` which wraps the standard `LocalSessionManager` from the `rmcp` crate [src/server/http_config.rs:64-67]().

1. **Pooled Session Management**: The `PooledSessionManager` tracks active SSE streams. If a client drops its standalone SSE stream without an explicit HTTP `DELETE`, the server closes the abandoned session after a `disconnect_grace` period [src/server/http_config.rs:52-61]().
2. **Session Persistence**: Sessions are associated with an `Mcp-Session-Id` header. In stateful mode, the session inactivity timeout defaults to 1800s (30 minutes) to accommodate long IDA analyses [src/server/http_config.rs:39-50]().
3. **Stateless Mode**: If `--stateless` is passed, the server operates in POST-only mode with no sessions [src/server/http_config.rs:22-23]().

Sources: [src/server/http_config.rs:28-61](), [docs/TRANSPORTS.md:60-74]()

### Security: CORS and Host Checking

To prevent unauthorized access, the HTTP server validates both `Origin` and `Host` headers [docs/TRANSPORTS.md:30-32]().

- **Origin Validation**: Rejects requests from unauthorized origins. Configurable via `--allow-origin` (default: `http://localhost,http://127.0.0.1`) [docs/TRANSPORTS.md:57]().
- **Host Validation**: Rejects requests where the `Host` header does not match the bind address or an allowed DNS name. Extra DNS names can be added via `--allow-host` [docs/TRANSPORTS.md:58-59]().

Sources: [docs/TRANSPORTS.md:30-32](), [docs/TRANSPORTS.md:57-59]()

---

## Database Coordination: close_token Mechanism

### Ownership and Safety

In multi-client HTTP mode, the `close_token` mechanism prevents one client from closing another's database [docs/TRANSPORTS.md:129-136]().

1. **Token Issuance**: When a database is opened via `open_idb`, the server generates a unique `close_token` and returns it in the tool response [test/http_observability.sh:129-131]().
2. **Token Requirement**: Subsequent calls to `close_idb` must provide this token to prove ownership of the database session [test/http_observability.sh:131-136]().
3. **Worker Metadata**: The server strips these internal tokens and metadata (like `session_id`, `close_owner_session_id`) before returning structured results to the client to ensure the internal coordination state is not leaked unnecessarily [src/ida/remote.rs:26-40]().

```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "HTTP Server"
    participant W as "Worker Process"
    
    C->>S: call_tool("open_idb", {path: "..."})
    S->>W: IDA Open IDB
    W-->>S: Success
    S->>S: Generate close_token
    S-->>C: Result { "close_token": "secret-123", ... }
    
    Note over C: Performs analysis...
    
    C->>S: call_tool("close_idb", { "close_token": "secret-123" })
    S->>W: IDA Close IDB
    W-->>S: Success
    S-->>C: Result { "status": "closed" }
```

**Diagram: close_token Coordination Flow**

Sources: [src/ida/remote.rs:26-40](), [test/http_observability.sh:129-136]()

---

## Error Handling across Transports

Errors occurring during transport or tool execution are classified into `ToolError` variants [src/error.rs:11-87]().

- **Remote Protocol Errors**: If a child worker returns malformed JSON or an unexpected response format, the transport layer raises `ToolError::RemoteProtocol` [src/ida/remote.rs:17-24]().
- **Worker Lifecycle Errors**: If a worker process crashes or the communication channel is severed, the system returns `ToolError::WorkerClosed` [src/error.rs:82-83]().
- **Timeout Handling**: The system distinguishes between general timeouts and detailed worker operation timeouts [src/ida/remote.rs:90-95]().

Sources: [src/error.rs:11-87](), [src/ida/remote.rs:85-100]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Cargo.toml](Cargo.toml)
- [build.rs](build.rs)

</details>



This page provides a comprehensive guide to building `ida-mcp` from source code across Linux, macOS, and Windows platforms. It covers the prerequisites, build system architecture, and platform-specific considerations required to successfully compile the project.

**Scope**: This page focuses on the overall build process and requirements. For detailed information on:
- Build system internals and `build.rs` configuration, see [Build System Overview](#4.1)
- Platform-Specific toolchain setup and instructions, see [Platform-Specific Build Instructions](#4.2)
- Dependency resolution and C++ interop, see [Dependency Management and Linking](#4.3)
- Runtime library discovery mechanisms, see [Runtime Library Resolution](#4.4)

## Overview

Building `ida-mcp` from source requires compiling Rust code that links against IDA Pro's native libraries at build time. The project targets **IDA Pro 9.2+** (specifically tested with 9.4) [Cargo.toml:15,46]().

The build process is managed by Cargo and a custom [build.rs:1-37](). Key challenges addressed by the build system include:
1.  **Native Linkage**: Linking against `libida64` using `idalib` bindings [build.rs:21]().
2.  **RPATH Configuration**: Embedding search paths so the binary finds IDA libraries at runtime without manual environment variable hacks [build.rs:34]().
3.  **C++ Interop**: Handling complex C++ headers via `autocxx` and `cxx`, which requires a functional LLVM/Clang toolchain [.github/workflows/build.yml:65-70]().
4.  **Crash Guard**: Compiling a native C component (`src/crash_guard.c`) for signal isolation on Unix systems [build.rs:25-29]().

**Sources**: [Cargo.toml:1-47](), [build.rs:1-37](), [.github/workflows/build.yml:1-63]()

## Prerequisites Summary

| Component | Requirement | Purpose |
| :--- | :--- | :--- |
| **IDA Pro** | Version 9.2+ (9.4 recommended) | Provides native libraries (`libida64`) for linkage [Cargo.toml:15]() |
| **Rust** | Version 1.89+ (2024 edition) | Project uses latest Rust features [Cargo.toml:4-5]() |
| **LLVM/Clang** | Version 20 (Windows) / System (Unix) | Required for `autocxx` and FFI bridge generation [.github/workflows/build.yml:69]() |
| **IDADIR** | Environment Variable | Points to the IDA installation directory during build [build.rs:6]() |

**Sources**: [Cargo.toml:1-47](), [.github/workflows/build.yml:21-63](), [build.rs:1-10]()

## Build Process Flow

The following diagram maps the high-level build flow from source to the final binary, highlighting the interaction between the Rust compiler and the IDA environment.

```mermaid
graph TD
    subgraph "Input_Layer"
        Src["Rust Source<br/>(src/*.rs)"]
        Env["IDADIR Env Var<br/>(.github/workflows/build.yml:91)"]
        IDAInstall["IDA Installation<br/>(libida64)"]
    end

    subgraph "Build_Logic"
        BuildRS["build.rs<br/>(build.rs:4)"]
        IdalibBuild["idalib-build<br/>(Cargo.toml:46)"]
        CrashGuard["crash_guard.c<br/>(build.rs:27)"]
    end

    subgraph "Linker_Actions"
        LinkIDA["configure_linkage<br/>(build.rs:21)"]
        SetRpath["set_rpath<br/>(build.rs:42)"]
        RpathArg["rustc-link-arg: -rpath<br/>(build.rs:131)"]
    end

    Env --> BuildRS
    BuildRS --> IdalibBuild
    IdalibBuild --> LinkIDA
    LinkIDA --> IDAInstall
    BuildRS --> CrashGuard
    BuildRS --> SetRpath
    SetRpath --> RpathArg
    
    Src --> CargoBuild["cargo build --release"]
    RpathArg --> CargoBuild
    CrashGuard --> CargoBuild
    
    CargoBuild --> Binary["ida-mcp Binary"]

    style Binary fill:#f9f9f9
    style BuildRS fill:#f9f9f9
```

**Sources**: [build.rs:4-37](), [build.rs:131](), [Cargo.toml:46](), [.github/workflows/build.yml:91]()

## Quick Start by Platform

### macOS & Linux
On Unix-like systems, the build script automatically compiles a signal-based crash guard [build.rs:25-29]().

```bash
# Set IDA path (Example for macOS IDA 9.4)
export IDADIR="/Applications/IDA Professional 9.4.app/Contents/MacOS"

# Build the project
cargo build --release --locked
```
**Sources**: [build.rs:25-29](), [.github/workflows/build.yml:89-94]()

### Windows
Windows requires LLVM to be installed and the `LIBCLANG_PATH` environment variable to be set for the C++ interop layers to function [.github/workflows/build.yml:65-75]().

```powershell
# Set IDA path
$env:IDADIR = "C:\Program Files\IDA Professional 9.4"

# Build for x64
cargo build --release --locked
```
**Sources**: [.github/workflows/build.yml:49-60](), [.github/workflows/build.yml:75]()

## Build System Components

This diagram associates natural language build concepts with specific code entities and file paths.

```mermaid
graph LR
    subgraph "Natural_Language_Concepts"
        PathDiscovery["IDA Path Discovery"]
        LinkageConfig["Linkage Configuration"]
        RuntimeSearch["Runtime Search Paths"]
        UnixSafety["Unix Signal Safety"]
    end

    subgraph "Code_Entity_Space"
        PathFn["idalib_install_paths_with<br/>(build.rs:8)"]
        LinkFn["configure_linkage<br/>(build.rs:21)"]
        RpathFn["set_rpath<br/>(build.rs:42)"]
        GuardFile["src/crash_guard.c<br/>(build.rs:27)"]
    end

    PathDiscovery --- PathFn
    LinkageConfig --- LinkFn
    RuntimeSearch --- RpathFn
    UnixSafety --- GuardFile

    PathFn -.-> BuildRS["build.rs"]
    LinkFn -.-> BuildRS
    RpathFn -.-> BuildRS
    GuardFile -.-> BuildRS
```

**Sources**: [build.rs:8](), [build.rs:21](), [build.rs:27](), [build.rs:42]()

## Platform-Specific IDA Paths

The build script `set_rpath` function contains hardcoded fallback paths for common IDA 9.2, 9.3, and 9.4 installations to ensure the binary is portable across standard installations [build.rs:65-122]().

| Platform | Default Search Locations |
| :--- | :--- |
| **macOS** | `/Applications/IDA Professional 9.4.app/Contents/MacOS` (and 9.3/9.2 variants) [build.rs:69-86]() |
| **Linux** | `/opt/idapro-9.4`, `~/idapro-9.4`, `/usr/local/idapro-9.4` [build.rs:95-116]() |
| **Windows** | Relies on `IDADIR` or `PATH` as RPATH is not used on Windows [build.rs:48-50]() |

**Sources**: [build.rs:65-122]()

## Next Steps

For more granular details, please refer to the following sub-pages:
- **[Build System Overview](#4.1)**: Deep dive into `build.rs` logic and `cargo::rerun-if-env-changed` triggers.
- **[Platform-Specific Build Instructions](#4.2)**: Step-by-step setup for Windows ARM64 cross-compilation and Linux LLVM requirements.
- **[Dependency Management and Linking](#4.3)**: Details on `autocxx`, `cxx`, and resolving symbol duplication in the linker.
- **[Runtime Library Resolution](#4.4)**: How the final binary uses the embedded RPATH to load `libida64` at runtime.

---

# Page: Build System Overview

# Build System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [build.rs](build.rs)

</details>



This document explains the Cargo-based build system for ida-mcp, focusing on the build-time configuration performed by `build.rs`, RPATH setup for runtime library discovery, and the `IDADIR` environment variable requirements.

## Purpose and Scope

The ida-mcp build system must solve a unique challenge: linking against IDA Pro's native libraries at build time while ensuring the resulting binary can locate those libraries at runtime. This requires coordination between Cargo, the custom `build.rs` script, and the `idalib-build` crate. The system supports IDA Pro 9.2, 9.3, and 9.4 across macOS, Linux, and Windows.

## Build System Architecture

The build system consists of three primary components working together to produce a functional binary:

```mermaid
graph TB
    subgraph "Build_Inputs"
        CargoToml["Cargo.toml<br/>Project definition<br/>Dependencies"]
        BuildRS["build.rs<br/>Custom build script"]
        SourceFiles["src/**/*.rs<br/>Application source"]
        IDADIR_ENV["IDADIR env var<br/>IDA installation path"]
    end
    
    subgraph "Build-Time_Dependencies"
        IdalibBuild["idalib-build crate"]
        IdalibBuildFns["idalib_install_paths_with()<br/>configure_linkage()<br/>configure_idasdk_linkage()"]
    end
    
    subgraph "Build_Process"
        Discovery["IDA Path Discovery<br/>Checks ida_path.exists()<br/>Checks idalib_path.exists()"]
        LinkageConfig["Linkage Configuration<br/>Links to libida.dylib/so/dll"]
        RPATHSetup["RPATH Setup<br/>set_rpath(install_path)<br/>add_rpath() for each path"]
        CrashGuard["Crash Guard Compilation<br/>cc::Build(src/crash_guard.c)"]
    end
    
    subgraph "Platform-Specific_RPATH"
        MacOSRPATH["macOS RPATH<br/>-Wl,-rpath,/Applications/IDA*.app/Contents/MacOS"]
        LinuxRPATH["Linux RPATH<br/>-Wl,-rpath,/opt/idapro-9.4"]
        WindowsNote["Windows<br/>No RPATH support<br/>Uses PATH/IDADIR at runtime"]
    end
    
    subgraph "Build_Output"
        Binary["target/release/ida-mcp<br/>Executable with embedded RPATH"]
    end
    
    CargoToml --> BuildRS
    BuildRS --> IdalibBuild
    IdalibBuild --> IdalibBuildFns
    IDADIR_ENV --> IdalibBuildFns
    
    IdalibBuildFns --> Discovery
    Discovery --> LinkageConfig
    LinkageConfig --> RPATHSetup
    BuildRS --> CrashGuard
    
    RPATHSetup --> MacOSRPATH
    RPATHSetup --> LinuxRPATH
    RPATHSetup --> WindowsNote
    
    MacOSRPATH --> Binary
    LinuxRPATH --> Binary
    WindowsNote --> Binary
    CrashGuard --> Binary
    
    SourceFiles --> Binary
```

**Diagram: Build System Data Flow**

The build process flows from environment detection through linkage configuration to RPATH embedding, with platform-specific branches for runtime library discovery.

Sources: [build.rs:1-37](), [.github/workflows/build.yml:15-106]()

## Linker Configuration (.cargo/config.toml)

Due to the complex C++ interop involving `autocxx` and manual C++ wrappers in the underlying `idalib-sys` crate, the linker must be configured to handle duplicate symbols. The project uses platform-specific `rustflags` to force successful linking despite these overlaps.

| Target Platform | Linker Flag | Purpose |
|-----------------|-------------|---------|
| Windows (MSVC) | `/FORCE:MULTIPLE` | Allow multiple definitions during linking |
| Linux (GNU) | `-Wl,--allow-multiple-definition` | Allow multiple definitions in the linker |

Sources: [.cargo/config.toml:1-16]()

## The build.rs Script

Cargo executes `build.rs` before compiling the main crate. This script performs four essential tasks:

1. **IDA Installation Discovery** - Locates IDA Pro on the build system.
2. **Build-Time Linkage Configuration** - Links against IDA libraries during compilation.
3. **C Crash Guard Compilation** - Compiles the signal isolation layer for Unix systems.
4. **Runtime RPATH Configuration** - Embeds paths for runtime library discovery.

### IDA Path Discovery and Linkage

The script delegates path detection to `idalib-build`. If the environment variable `IDADIR` is changed, the build system triggers a re-run [build.rs:6-6]().

```mermaid
graph LR
    BuildRS["build.rs::main()"]
    IdalibBuildCall["idalib_build::idalib_install_paths_with(false)"]
    PathTuple["Returns:<br/>(install_path, ida_path, idalib_path)"]
    ExistsCheck{"ida_path.exists() &&<br/>idalib_path.exists()?"}
    RealLinkage["configure_linkage()<br/>Link to real IDA libs"]
    SDKStubs["configure_idasdk_linkage()<br/>Use SDK stubs"]
    
    BuildRS --> IdalibBuildCall
    IdalibBuildCall --> PathTuple
    PathTuple --> ExistsCheck
    ExistsCheck -->|"true"| RealLinkage
    ExistsCheck -->|"false"| SDKStubs
```

**Diagram: IDA Installation Discovery Logic**

If a local IDA installation is missing (common in CI), the build uses SDK stubs [build.rs:10-22]().

### C Crash Guard

On Unix-based systems (macOS and Linux), `build.rs` uses the `cc` crate to compile `src/crash_guard.c`. This provides `sigsetjmp`-based signal isolation to prevent IDA Pro crashes from taking down the MCP server [build.rs:24-29]().

### RPATH Configuration

The `set_rpath()` function embeds multiple library search paths into the binary. This is critical for runtime library discovery on macOS and Linux, allowing the binary to find IDA libraries without requiring `DYLD_LIBRARY_PATH` or `LD_LIBRARY_PATH` to be set manually [build.rs:31-36]().

The script detects if it is targeting IDA 9.4 by checking the installation path components [build.rs:59-63]().

**Common RPATH Search Logic:**
- **macOS**: Includes paths for IDA Professional, Pro, Home, and Essential across versions 9.2, 9.3, and 9.4 [build.rs:65-90]().
- **Linux**: Includes paths in `$HOME`, `/opt`, and `/usr/local` for versions 9.2, 9.3, and 9.4 [build.rs:91-121]().

Sources: [build.rs:42-132]()

## Continuous Integration (GitHub Actions)

The build system is automated via GitHub Actions, targeting multiple architectures and operating systems.

| OS | Architecture | IDA Version | Runner |
|----|--------------|-------------|--------|
| Linux | x86_64 / arm64 | 9.4 | ubuntu-24.04 / ubuntu-24.04-arm |
| macOS | x86_64 / arm64 | 9.4 | macos-15-intel / macos-15 |
| Windows | x86_64 / arm64 | 9.4 | windows-2025 |

On Windows, the CI environment installs LLVM 20 to provide the necessary `libclang` for the `autocxx` binding generation process [.github/workflows/build.yml:65-75]().

Sources: [.github/workflows/build.yml:19-62]()

## Build Outputs

The build process produces platform-specific binaries in the `target/release` directory.

| Platform | Path | Artifact Name |
|----------|------|---------------|
| Linux | `target/release/ida-mcp` | `ida-mcp-linux-<arch>` |
| macOS | `target/release/ida-mcp` | `ida-mcp-macos-<arch>` |
| Windows | `target/release/ida-mcp.exe` | `ida-mcp-windows-<arch>` |

The CI pipeline packages these artifacts into `.tar.gz` (Unix) and `.zip` (Windows) files, generates checksums, and creates a GitHub Release when a version tag is pushed [.github/workflows/build.yml:107-141]().

Sources: [.github/workflows/build.yml:26-62]()

## Environment Variables

### IDADIR (Build Time)

The `IDADIR` environment variable is the primary mechanism for telling the build system where IDA Pro is installed. 

```bash
# Example build command
IDADIR="/opt/idapro-9.4" cargo build --release
```

The build script uses this variable to determine where to link libraries and what paths to embed in the RPATH.

Sources: [build.rs:6-8](), [.github/workflows/build.yml:90-99]()

## Summary

The ida-mcp build system is a sophisticated Cargo-based setup that handles:
1. **Multi-platform support**: Tailored RPATHs for macOS/Linux and `PATH` handling for Windows.
2. **Dynamic Linkage**: Automatic discovery of IDA Pro 9.x installations via `idalib-build`.
3. **Symbol Conflict Resolution**: Linker flags in `.cargo/config.toml` to handle duplicate C++ symbols.
4. **Resilience**: A C-based crash guard compiled at build time to handle native signals.
5. **Automation**: A comprehensive CI pipeline that builds for six distinct OS/Architecture combinations.

Sources: [build.rs:1-132](), [.cargo/config.toml:1-16](), [.github/workflows/build.yml:1-141]()

---

# Page: Platform-Specific Build Instructions

# Platform-Specific Build Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.rs](build.rs)
- [docs/BUILDING.md](docs/BUILDING.md)
- [src/ida/handlers/controlflow.rs](src/ida/handlers/controlflow.rs)
- [src/ida/handlers/imports.rs](src/ida/handlers/imports.rs)

</details>



This page provides detailed instructions for building `ida-mcp` from source on macOS, Linux, and Windows. Each platform requires a native build with IDA Pro 9.2+ installed at build time due to direct linkage against IDA's native libraries.

For information about the overall build system architecture and `build.rs` functionality, see [Build System Overview](#4.1). For details on dependency management and linker configuration, see [4.3 Dependency Management and Linking](). For runtime library resolution after building, see [4.4 Runtime Library Resolution]().

## Prerequisites

All platforms require the following components:

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| **IDA Pro** | 9.2+ | Native library linkage via `idalib` |
| **Rust** | 1.89+ | Stable toolchain (required for standard-library APIs) |
| **LLVM/Clang** | 20 (Windows) | C++ binding generation via `bindgen` / `autocxx` |
| **IDA SDK** | 9.2+ (CI/Stubs) | Header files for FFI bindings |
| **just** | Latest | Task runner for automated build steps |

The `IDADIR` environment variable must point to the IDA installation directory containing the native libraries (`libida64.dylib`, `libida64.so`, or `ida64.dll`) at build time.

**Sources:** [docs/BUILDING.md:3-10](), [.github/workflows/build.yml:11-13](), [build.rs:6-7]()

## Build Flow Architecture

The following diagram shows how the build process differs across platforms and the critical role of `IDADIR` in both linkage and `RPATH` configuration.

### Build Entity Relationship
```mermaid
graph TB
    subgraph "Build Environment"
        Checkout["git clone<br/>ida-mcp-rs"]
        Rust["Rust Toolchain<br/>1.89+ stable"]
        IDA["IDA Pro 9.4+<br/>Installation"]
    end
    
    subgraph "Platform-Specific Toolchain"
        MacTools["macOS:<br/>Xcode Command Line Tools<br/>clang from Xcode"]
        LinuxTools["Linux:<br/>build-essential<br/>llvm<br/>clang<br/>libclang-dev"]
        WinTools["Windows:<br/>LLVM 20<br/>LIBCLANG_PATH"]
    end
    
    subgraph "Environment Configuration"
        IDADIR["IDADIR environment variable"]
        Paths["build.rs: set_rpath()"]
    end
    
    subgraph "Build Process"
        CargoBuild["cargo build --release"]
        BuildRS["build.rs: configure_linkage()"]
        AutoCxx["autocxx + cxx<br/>C++ binding generation"]
        CrashGuard["src/crash_guard.c<br/>(Unix only)"]
    end
    
    subgraph "Platform-Specific Outputs"
        MacBin["target/release/ida-mcp<br/>RPATH embedded"]
        LinuxBin["target/release/ida-mcp<br/>RPATH embedded"]
        WinBin["target/release/ida-mcp.exe<br/>PATH dependent"]
    end
    
    Checkout --> Rust
    Rust --> CargoBuild
    
    MacTools --> BuildRS
    LinuxTools --> BuildRS
    WinTools --> BuildRS
    
    IDA --> IDADIR
    IDADIR --> Paths
    Paths --> BuildRS
    
    BuildRS --> AutoCxx
    BuildRS --> CrashGuard
    AutoCxx --> MacBin
    AutoCxx --> LinuxBin
    AutoCxx --> WinBin
```
**Sources:** [build.rs:4-36](), [.github/workflows/build.yml:64-100](), [docs/BUILDING.md:12-78]()

## macOS (ARM64 / x86_64)

### Toolchain Setup
macOS builds require Xcode Command Line Tools for `clang`. Rust 1.89+ is required due to standard-library APIs used in the codebase.

```bash
xcode-select --install
# Clone and build
git clone https://github.com/blacktop/ida-mcp-rs.git
cd ida-mcp-rs
just release
```
**Sources:** [docs/BUILDING.md:14-24]()

### IDA Directory Configuration
The build process searches for IDA in standard locations. The default path for 9.4 is `/Applications/IDA Professional 9.4.app/Contents/MacOS`. `build.rs` automatically adds common paths for 9.2, 9.3, and 9.4 to the `RPATH`.

To override:
```bash
env IDADIR='/Applications/IDA Home 9.4.app/Contents/MacOS' just release
```
**Sources:** [build.rs:65-90](), [docs/BUILDING.md:26-31]()

### RPATH and Output
The binary is produced at `target/release/ida-mcp`. The `build.rs` script uses `add_rpath` to embed the IDA library path into the binary, allowing it to find `libida64.dylib` at runtime without `DYLD_LIBRARY_PATH`.

**Sources:** [build.rs:130-132](), [docs/BUILDING.md:94-96]()

## Linux (x86_64 / ARM64)

### Toolchain Setup
Linux builds require LLVM and Clang for `autocxx` bindings.

```bash
sudo apt-get update
sudo apt-get install -y build-essential llvm clang libclang-dev
```
**Sources:** [docs/BUILDING.md:36-38]()

### IDA Directory Configuration
Set `IDADIR` to the installation path. `build.rs` includes logic to detect if the path contains "9.4" to adjust search logic.

```bash
export IDADIR=/opt/idapro-9.4
just release
```
**Sources:** [docs/BUILDING.md:44](), [build.rs:91-121]()

### Unix Crash Guard
On Linux and macOS, `build.rs` compiles `src/crash_guard.c`. This provides `sigsetjmp`-based signal isolation to prevent IDA internal crashes from taking down the MCP server.

**Sources:** [build.rs:25-29]()

## Windows (x86_64 / ARM64)

### Toolchain Setup
Windows requires LLVM 20 for `bindgen`. The `LIBCLANG_PATH` must be configured so the Rust compiler can find the LLVM headers and libraries.

```powershell
# Install LLVM
winget install LLVM.LLVM
# Set environment
$env:IDADIR = "C:\Program Files\IDA Professional 9.4"
$env:PATH = "$env:IDADIR;$env:PATH"
$env:PATH = "C:\Program Files\LLVM\bin;$env:PATH"
```
**Sources:** [docs/BUILDING.md:54-72](), [.github/workflows/build.yml:65-76]()

### Linking and Output
Windows does not support `RPATH`. The binary `target/release/ida-mcp.exe` requires the IDA directory to be in the system `PATH` at runtime to locate `ida64.dll`.

For ARM64 Windows builds, the CI uses the `--target aarch64-pc-windows-msvc` flag and links against IDA SDK stubs.

**Sources:** [docs/BUILDING.md:98-100](), [.github/workflows/build.yml:57-62]()

## Build System Data Flow

The following diagram maps the relationship between environment variables and the code entities in `build.rs` that handle them.

### Environment to Code Mapping
```mermaid
graph LR
    subgraph "Environment Space"
        E1["IDADIR"]
        E2["CARGO_CFG_TARGET_OS"]
        E3["IDASDKDIR"]
    end

    subgraph "Code Entity Space (build.rs)"
        F1["idalib_build::idalib_install_paths_with()"]
        F2["set_rpath()"]
        F3["configure_linkage()"]
        F4["configure_idasdk_linkage()"]
    end

    E1 --> F1
    E2 --> F2
    F1 --> F2
    F1 --> F3
    E3 --> F4
    
    subgraph "Resulting Flags"
        R1["-Wl,-rpath (Unix)"]
        R2["SDK Stubs (CI)"]
    end
    
    F2 --> R1
    F4 --> R2
```
**Sources:** [build.rs:1-37](), [docs/BUILDING.md:85-91]()

## Build Verification

After building, use the `probe` mode to verify that the binary can correctly interface with `idalib` and the native IDA libraries.

```bash
# Test IDA connectivity and list functions from an IDB
./target/release/ida-mcp probe --path /path/to/binary.idb --list 10
```
Successful output of function names (handled via `idalib::IDB::function_at` and `name()`) confirms that the linkage and `RPATH` are correct.

**Sources:** [docs/BUILDING.md:114-116](), [src/ida/handlers/controlflow.rs:64-75]()

## Cross-Compilation
While the GitHub Actions workflow demonstrates cross-compiling for Windows ARM64 using SDK stubs, local runtime tests still require the matching IDA architecture. Most cross-compilation combinations are not supported because `idalib` requires native libraries for the target architecture.

**Sources:** [docs/BUILDING.md:118-121](), [build.rs:10-22]()

---

# Page: Dependency Management and Linking

# Dependency Management and Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)

</details>



This document describes the dependency management strategy and linking configuration for `ida-mcp`. The project relies on over 200 crates to provide async runtime capabilities, HTTP/MCP protocol support, and critically, C++ FFI bindings to the IDA Pro SDK. This page focuses on the dependency graph structure, the dual C++ interop strategy (`autocxx` + `cxx`), and platform-specific linker configurations required to resolve symbol duplication issues.

For information about the build system that orchestrates these dependencies, see [Build System Overview](#4.1). For runtime library resolution (RPATH, `LD_LIBRARY_PATH`), see [Runtime Library Resolution](#4.4).

## Dependency Graph Overview

The `ida-mcp` project's dependency tree spans multiple layers, from high-level protocol handling down to low-level C++ FFI. The [Cargo.lock:1-2037]() file locks approximately 200 crates, creating a complex but necessary ecosystem to bridge Rust async programming with IDA Pro's synchronous C++ API.

```mermaid
graph TB
    subgraph "Application Layer"
        IdaMcp["ida-mcp<br/>Main binary"]
    end
    
    subgraph "Protocol & Server Layer"
        Rmcp["rmcp 2.2.0<br/>MCP protocol implementation"]
        Axum["axum 0.8.9<br/>HTTP server framework"]
        Hyper["hyper 1.6.0<br/>HTTP 1/2 implementation"]
    end
    
    subgraph "Async Runtime Layer"
        Tokio["tokio 1.43.0<br/>Multi-threaded runtime"]
        TokioUtil["tokio-util 0.7.13<br/>Codec, framing"]
        Futures["futures-util 0.3.31<br/>Future combinators"]
    end
    
    subgraph "Serialization Layer"
        Serde["serde 1.0.217<br/>Serialization framework"]
        SerdeJson["serde_json 1.0.138<br/>JSON codec"]
        Schemars["schemars 1.0.0-alpha.17<br/>JSON Schema generation"]
    end
    
    subgraph "IDA Integration Layer"
        Idalib["idalib (git sdk-9.4.0)<br/>High-level IDA bindings"]
        IdalibSys["idalib-sys<br/>Raw FFI bindings"]
        IdalibBuild["idalib-build<br/>Build-time helpers"]
    end
    
    subgraph "C++ Interop Layer"
        Autocxx["autocxx 0.27.0<br/>Automatic binding generation"]
        AutocxxBuild["autocxx-build 0.27.1<br/>Build script support"]
        AutocxxBindgen["autocxx-bindgen 0.71.1<br/>C++ parsing"]
        Cxx["cxx 1.0.141<br/>Safe C++ FFI"]
        CxxBuild["cxx-build 1.0.141<br/>Bridge codegen"]
    end
    
    subgraph "Build Tools Layer"
        Cc["cc 1.2.10<br/>C/C++ compiler invocation"]
        ClangSys["clang-sys 1.8.1<br/>libclang bindings"]
    end
    
    subgraph "Observability Layer"
        Tracing["tracing 0.1.41<br/>Structured logging"]
        TracingSub["tracing-subscriber 0.3.19<br/>Log collection"]
    end
    
    IdaMcp --> Rmcp
    IdaMcp --> Tokio
    IdaMcp --> Serde
    IdaMcp --> Idalib
    IdaMcp --> Tracing
    
    Rmcp --> Axum
    Rmcp --> Schemars
    Rmcp --> SerdeJson
    
    Axum --> Hyper
    Hyper --> Tokio
    
    Rmcp --> Futures
    Futures --> Tokio
    
    Serde --> SerdeJson
    Schemars --> Serde
    
    Idalib --> IdalibSys
    Idalib --> IdalibBuild
    Idalib --> Autocxx
    Idalib --> Cxx
    
    IdalibSys --> Autocxx
    IdalibSys --> AutocxxBindgen
    IdalibSys --> AutocxxBuild
    IdalibSys --> Cxx
    IdalibSys --> CxxBuild
    
    Autocxx --> Cxx
    AutocxxBuild --> AutocxxBindgen
    AutocxxBindgen --> ClangSys
    
    CxxBuild --> Cc
    
    TracingSub --> Tracing
    
    style Idalib fill:#e8e8e8
    style IdalibSys fill:#e8e8e8
    style Autocxx fill:#d8d8d8
    style Cxx fill:#d8d8d8
```

**Sources:** [Cargo.toml:13-34](), [Cargo.lock:1-2037]()

## Core Dependency Categories

The dependency graph can be organized into functional categories, each serving a specific architectural role:

| Category | Key Crates | Purpose | Version Constraints |
|----------|------------|---------|---------------------|
| **Async Runtime** | `tokio` 1.43, `futures-util` 0.3.31 | Multi-threaded async execution, background server operation | Required for `mpsc` channel bridge between IDA/Server threads |
| **HTTP/Web** | `axum` 0.8.9, `hyper` 1.6.0 | HTTP server, SSE streaming, request routing | [Cargo.toml:14-14]() |
| **MCP Protocol** | `rmcp` 2.2.0 | JSON-RPC 2.0 over stdio/HTTP, tool schema generation | [Cargo.toml:16-16]() |
| **Serialization** | `serde` 1.0.217, `serde_json` 1.0.138, `schemars` 1.0 | Request/response serialization, JSON Schema for tool discovery | [Cargo.toml:19-21]() |
| **IDA Integration** | `idalib` (git: `sdk-9.4.0` branch) | IDA Pro SDK bindings | [Cargo.toml:15-15]() |
| **C++ Interop** | `autocxx` 0.27, `cxx` 1.0.141 | Dual-mode C++ FFI (automatic + manual) | [Cargo.lock:127-136](), [Cargo.lock:420-432]() |
| **Build Tools** | `cc` 1.2.10, `idalib-build` | C++ compilation, IDA path detection | [Cargo.toml:45-46]() |
| **Observability** | `tracing` 0.1.41, `tracing-subscriber` 0.3.19 | Structured logging, debug instrumentation | [Cargo.toml:24-25]() |

**Sources:** [Cargo.toml:13-34](), [Cargo.lock:127-136](), [Cargo.lock:420-432]()

## IDA Integration Dependency Stack

The IDA integration layer consists of three tightly coupled crates from the same Git repository ([github.com/blacktop/idalib.git](https://github.com/blacktop/idalib.git), `sdk-9.4.0` branch):

```mermaid
graph TB
    subgraph "Application Code"
        AppCode["src/main.rs<br/>src/server.rs"]
    end
    
    subgraph "idalib Crate (High-Level)"
        IdalibTypes["Type wrappers<br/>Address, Segment, Function"]
        IdalibSafe["Safe interfaces<br/>Error handling"]
    end
    
    subgraph "idalib-sys Crate (FFI Layer)"
        AutocxxGenerated["autocxx-generated<br/>Automatic bindings"]
        ManualWrappers["Manual C++ wrappers<br/>Complex APIs"]
        CxxBridge["cxx::bridge!<br/>Safe FFI declarations"]
    end
    
    subgraph "idalib-build Crate (Build Support)"
        IdadirLocator["IDADIR locator<br/>Platform detection"]
        LinkSetup["Link configuration<br/>Library paths"]
    end
    
    subgraph "IDA Pro SDK"
        IDAHeaders["C++ headers<br/>loader.hpp, segment.hpp"]
        IDALibs["Shared libraries<br/>libida.dylib/so/dll"]
    end
    
    AppCode --> IdalibTypes
    AppCode --> IdalibSafe
    
    IdalibTypes --> AutocxxGenerated
    IdalibTypes --> ManualWrappers
    IdalibSafe --> CxxBridge
    
    AutocxxGenerated --> IDAHeaders
    ManualWrappers --> IDAHeaders
    CxxBridge --> IDAHeaders
    
    IdadirLocator -.->|build.rs time| IDAHeaders
    LinkSetup -.->|link time| IDALibs
    
    AutocxxGenerated -.->|symbol conflict| ManualWrappers
    
    style AutocxxGenerated fill:#e8e8e8
    style ManualWrappers fill:#e8e8e8
    style CxxBridge fill:#d8d8d8
```

**Sources:** [Cargo.toml:15-15](), [Cargo.toml:46-46](), [Cargo.lock:869-880]()

### idalib (Git: sdk-9.4.0)

The high-level crate providing idiomatic Rust interfaces. It abstracts the raw FFI calls into safe Rust types like `Address` and `Segment`. It depends on `idalib-sys` for the actual FFI calls and `idalib-build` for build-time configuration.

[Cargo.toml:15-15](), [Cargo.lock:869-880]()

### idalib-sys

The raw FFI bindings layer. This is where the complexity of bridging Rust and C++ resides:
- Uses `autocxx` 0.27 to automatically generate bindings from the 700+ headers in the IDA SDK.
- Uses `cxx` 1.0.141 for manual, safe FFI bridges where `autocxx` lacks coverage (e.g., complex callbacks).
- Requires `autocxx-build` 0.27.1 in its `build.rs` for code generation.

[Cargo.lock:892-907](), [Cargo.lock:159-168]()

### idalib-build

Build-time utilities used by both `idalib` and the main `ida-mcp` `build.rs`:
- Locates the `IDADIR` environment variable to find the SDK.
- Detects IDA installation paths across macOS, Linux, and Windows.
- Configures linker search paths and provides RPATH configuration helpers.

[Cargo.toml:46-46](), [Cargo.lock:883-889]()

## Dual C++ Interop Strategy

The project uses **both** `autocxx` and `cxx` for C++ interop. While `autocxx` provides broad coverage of the IDA API, `cxx` is used for specific manual bridges that require finer control over memory management or complex C++ features.

```mermaid
graph LR
    subgraph "Rust Application Code"
        HighLevel["High-level operations<br/>decompile_function<br/>get_xrefs"]
    end
    
    subgraph "Why autocxx"
        AutocxxUse["autocxx 0.27<br/>Automatic generation"]
        AutocxxReason["Covers majority of IDA API<br/>Classes, methods, enums"]
    end
    
    subgraph "Why cxx"
        CxxUse["cxx 1.0.141<br/>Manual bridges"]
        CxxReason["Complex APIs<br/>Callbacks, templates<br/>Custom memory management"]
    end
    
    subgraph "Generated Code"
        AutocxxGen["autocxx-generated<br/>qstring, qvector wrappers"]
        CxxGen["cxx::bridge! macros<br/>Custom function wrappers"]
    end
    
    subgraph "Symbol Space"
        DupSymbols["Duplicate symbols<br/>Some IDA classes<br/>appear in both"]
    end
    
    HighLevel --> AutocxxUse
    HighLevel --> CxxUse
    
    AutocxxUse --> AutocxxGen
    CxxUse --> CxxGen
    
    AutocxxGen --> DupSymbols
    CxxGen --> DupSymbols
    
    DupSymbols -.->|Requires linker flags| HighLevel
```

**Sources:** [Cargo.lock:127-136](), [Cargo.lock:420-432]()

### Why autocxx (0.27.0)

`autocxx` automatically generates Rust bindings from C++ headers using libclang. It handles approximately 80% of the IDA API surface, including simple classes, methods, and enums.

**Key dependencies:**
- `autocxx-bindgen` 0.71.1: The Clang-based C++ parser. [Cargo.lock:139-156]()
- `autocxx-build` 0.27.1: Build script integration. [Cargo.lock:159-168]()
- `autocxx-engine` 0.27.1: The core code generation engine. [Cargo.lock:171-197]()

### Why cxx (1.0.141)

`cxx` provides manual, safe FFI bridges for complex scenarios that `autocxx` cannot handle, such as custom memory management (IDA's allocator) and template specializations.

**Key components:**
- `cxx-build` 1.0.141: Generates the C++ glue code. [Cargo.lock:435-447]()
- `cxxbridge-macro` 1.0.141: The procedural macro for `bridge!` blocks. [Cargo.lock:483-492]()

## Symbol Duplication and Linker Configuration

The dual C++ interop strategy creates a critical linking challenge: some IDA SDK types (like `qstring`) get bindings generated by **both** `autocxx` and `cxx`, resulting in duplicate symbols at link time.

### Platform-Specific Linker Flags

The [.cargo/config.toml:1-16]() file configures platform-specific linker flags to allow duplicate symbols, which is essential for the binary to link successfully.

#### Windows (MSVC Linker)

```toml
[target.x86_64-pc-windows-msvc]
rustflags = ["-C", "link-arg=/FORCE:MULTIPLE"]

[target.aarch64-pc-windows-msvc]
rustflags = ["-C", "link-arg=/FORCE:MULTIPLE"]
```

The `/FORCE:MULTIPLE` flag tells the MSVC linker to create a valid output file even if symbols are defined more than once.

**Sources:** [.cargo/config.toml:5-9]()

#### Linux (GNU ld)

```toml
[target.x86_64-unknown-linux-gnu]
rustflags = ["-C", "link-arg=-Wl,--allow-multiple-definition"]

[target.aarch64-unknown-linux-gnu]
rustflags = ["-C", "link-arg=-Wl,--allow-multiple-definition"]
```

The `--allow-multiple-definition` flag tells the GNU linker to permit multiple definitions of the same symbol and use the first one encountered.

**Sources:** [.cargo/config.toml:11-15]()

## Dependency Version Constraints

### Git Dependencies

The IDA integration layer uses Git dependencies to track specific SDK versions precisely:

```toml
[dependencies]
idalib = { git = "https://github.com/blacktop/idalib.git", branch = "sdk-9.4.0" }
```

**Rationale:**
- IDA SDK versions (9.2, 9.3, 9.4) are not ABI-compatible.
- The `sdk-9.4.0` branch ensures compatibility with the latest IDA Pro 9.2+ headless capabilities.

**Sources:** [Cargo.toml:15-15](), [Cargo.toml:46-46]()

### Key Version Pinning

| Crate | Version | Pinning Reason |
|-------|---------|----------------|
| `axum` | 0.8 | HTTP server stability. [Cargo.toml:14-14]() |
| `rmcp` | 2.2.0 | MCP protocol versioning. [Cargo.toml:16-16]() |
| `tokio` | 1 | Standard async runtime. [Cargo.toml:17-17]() |
| `autocxx` | 0.27.0 | Specific C++ interop ABI. [Cargo.lock:127-127]() |

## Build-Time vs Runtime Dependencies

### Build-Time Only Dependencies

These crates are used during compilation (in `build.rs`) but are not linked into the final binary:

| Crate | Purpose | Used By |
|-------|---------|---------|
| `cc` | Invokes C++ compiler for glue code. | `idalib-sys` |
| `idalib-build` | Locates IDA and configures RPATH. | `ida-mcp` |
| `autocxx-build` | Generates FFI bindings from headers. | `idalib-sys` |

**Sources:** [Cargo.toml:44-47]()

### Runtime Dependencies

These crates are linked into the final `ida-mcp` binary:

- **Async runtime:** `tokio`, `futures-util`, `tokio-util`.
- **HTTP/MCP:** `axum`, `rmcp`, `hyper`.
- **Serialization:** `serde`, `serde_json`, `schemars`.
- **IDA integration:** `idalib`, `idalib-sys` (raw FFI).
- **Platform support:** `libc` (Linux/macOS), `windows-sys` (Windows). [Cargo.toml:27-27](), [Cargo.toml:36-42]()

---

**Sources:** [Cargo.lock:1-2037](), [Cargo.toml:1-47](), [.cargo/config.toml:1-16]()

---

# Page: Runtime Library Resolution

# Runtime Library Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.rs](build.rs)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This document explains how the `ida-mcp` binary locates IDA Pro's shared libraries at runtime. After building the binary, the application must find `libida.dylib` (macOS), `libida.so` (Linux), or `ida.dll` (Windows) to function. This page covers the platform-specific mechanisms used to achieve this: RPATH embedding on macOS/Linux and PATH resolution on Windows.

For information about build-time linking configuration, see [4.1 Build System Overview](). For dependency management and linker flags, see [4.3 Dependency Management and Linking]().

## Overview of Runtime Library Loading

When `ida-mcp` starts, the operating system's dynamic linker must locate IDA Pro's shared libraries. The build system configures this resolution at compile-time by embedding search paths (RPATH) into the binary on Unix-like systems. Windows relies on PATH environment variables at runtime.

### Build-to-Runtime Data Flow

The following diagram illustrates how the `IDADIR` environment variable at build time translates into runtime search behavior.

**Diagram: Build-to-Runtime Library Resolution Path**
```mermaid
graph TB
    subgraph "Build Time (build.rs)"
        BuildScript["build.rs::main()"]
        SetRpath["set_rpath(install_path)"]
        AddRpath["add_rpath(path)"]
        LinkerArgs["rustc-link-arg=-Wl,-rpath,PATH"]
    end
    
    subgraph "Binary Artifact"
        ELF["ELF/Mach-O Binary<br/>with embedded RPATH entries"]
    end
    
    subgraph "Runtime (OS Dynamic Linker)"
        Start["Application Start"]
        DynLinker["Dynamic Linker<br/>dyld (macOS)<br/>ld.so (Linux)<br/>LoadLibrary (Windows)"]
        SearchRPATH["Search RPATH entries<br/>(macOS/Linux only)"]
        SearchEnv["Search LD_LIBRARY_PATH<br/>or PATH"]
        LoadLib["Load libida.dylib/so/dll"]
    end
    
    subgraph "IDA Installation"
        IDAMacOS["/Applications/IDA*.app/Contents/MacOS"]
        IDALinux["/opt/idapro-9.4<br/>$HOME/idapro-9.4"]
        IDAWindows["C:\Program Files\IDA Professional 9.4"]
    end
    
    BuildScript --> SetRpath
    SetRpath --> AddRpath
    AddRpath --> LinkerArgs
    LinkerArgs --> ELF
    
    ELF --> Start
    Start --> DynLinker
    DynLinker --> SearchRPATH
    DynLinker --> SearchEnv
    
    SearchRPATH --> IDAMacOS
    SearchRPATH --> IDALinux
    SearchEnv --> IDALinux
    SearchEnv --> IDAWindows
    
    IDAMacOS --> LoadLib
    IDALinux --> LoadLib
    IDAWindows --> LoadLib
```

**Sources:** [build.rs:4-37](), [.github/workflows/build.yml:88-100]()

## Platform-Specific Resolution Mechanisms

### macOS: Embedded RPATH

On macOS, the build system embeds multiple RPATH entries directly into the Mach-O binary using linker flags. At runtime, `dyld` (the dynamic linker) searches these paths in order.

The `set_rpath` function in `build.rs` adds the following search paths based on the detected IDA version:

| Priority | Path Pattern (IDA 9.4) | Example |
|----------|--------------|---------|
| 1 | `install_path` (from `IDADIR`) | `/Applications/IDA Professional 9.4.app/Contents/MacOS` |
| 2-5 | IDA 9.4 variants | `IDA Professional 9.4.app`, `IDA Pro 9.4.app`, `IDA Home 9.4.app`, `IDA Essential 9.4.app` |
| 6-13 | IDA 9.3 & 9.2 variants | Fallback for older versions |

**Key characteristics:**
- **No runtime environment variables required** - The binary "just works" if IDA is in a standard location.
- Multiple fallback paths ensure compatibility across IDA editions (Professional, Home, Essential) [build.rs:67-87]().
- Paths are baked in at compile-time via `-Wl,-rpath` linker arguments [build.rs:130-132]().

**Sources:** [build.rs:42-90](), [.github/workflows/build.yml:35-48]()

### Linux: RPATH and LD_LIBRARY_PATH

Linux uses the same RPATH mechanism as macOS, but the dynamic linker (`ld.so`) also respects `LD_LIBRARY_PATH`. For Snap distributions, the `snapcraft.yaml` defines how the binary finds `libida.so` within the confined environment.

The build system adds these default paths for Linux:

| Priority | Path Pattern (IDA 9.4) | Example |
|----------|--------------|---------|
| 1 | `install_path` | `/opt/idapro-9.4` |
| 2-3 | User home | `$HOME/idapro-9.4`, `$HOME/ida-pro-9.4` |
| 4-6 | System paths | `/opt/idapro-9.4`, `/opt/ida-pro-9.4`, `/usr/local/idapro-9.4` |

**Snap Confinement:**
The Snap package uses `strict` confinement and requires the `home` and `dot-idapro` plugs to access `~/ida-pro-9.4/libida.so` and the license file in `~/.idapro` [snap/snapcraft.yaml:23-50]().

**Sources:** [build.rs:91-121](), [snap/snapcraft.yaml:1-50](), [.github/workflows/build.yml:21-34]()

### Windows: PATH Environment Variable

Windows does not support RPATH. The `LoadLibrary` API searches for `ida.dll` using the `PATH` environment variable.

**Runtime search order:**
1. Application directory.
2. Current working directory.
3. System directories.
4. Directories in `PATH` environment variable.

**Required setup:**
Users must ensure the IDA installation directory (e.g., `C:\Program Files\IDA Professional 9.4`) is in their `PATH` [.github/workflows/build.yml:52-59]().

**Sources:** [.github/workflows/build.yml:49-62]()

## Build-Time Configuration Logic

The `build.rs` script determines which paths to embed based on the `IDADIR` environment variable and the target OS.

**Diagram: build.rs Logic Flow**
```mermaid
graph LR
    subgraph "build.rs Entry"
        Main["main()"]
        GetPaths["idalib_build::idalib_install_paths_with(false)"]
        CheckStubs["using_sdk_stubs?"]
    end
    
    subgraph "Path Logic"
        SetRpath["set_rpath(install_path, using_sdk_stubs)"]
        DetectOS["env::var('CARGO_CFG_TARGET_OS')"]
        Target94["targeting_94? (Check path for '9.4')"]
    end
    
    subgraph "Linker Action"
        AddRpath["add_rpath(path)"]
        RustcArg["println!('cargo::rustc-link-arg=-Wl,-rpath,...')"]
    end
    
    Main --> GetPaths
    GetPaths --> CheckStubs
    CheckStubs --> SetRpath
    SetRpath --> DetectOS
    SetRpath --> Target94
    Target94 --> AddRpath
    AddRpath --> RustcArg
```

**Sources:** [build.rs:4-36](), [build.rs:42-64](), [build.rs:130-132]()

### IDADIR Resolution

The `idalib_build` crate is used to determine the IDA installation path. If `IDADIR` is not set and no default installation is found, the build script issues a warning and falls back to SDK stubs [build.rs:10-18](). However, for targets that require local IDA libraries (like Linux/macOS), the build will error out if no installation is found [build.rs:12-16]().

**Sources:** [build.rs:8-22]()

### Version-Specific Path Selection

The build script detects if it is targeting IDA 9.4 by inspecting the path components of the detected installation [build.rs:59-63](). It then selects the appropriate set of hardcoded fallback paths for that version to embed as RPATH entries.

**Sources:** [build.rs:67-87](), [build.rs:94-117]()

## Troubleshooting Runtime Library Issues

### Common Errors

| Platform | Symptom | Resolution |
|----------|---------|------------|
| macOS | `Library not loaded: @rpath/libida.dylib` | Ensure IDA is in `/Applications` or set `DYLD_LIBRARY_PATH`. |
| Linux | `libida.so: cannot open shared object file` | Set `LD_LIBRARY_PATH` to your IDA directory. |
| Windows | `ida.dll was not found` | Add the IDA folder to the system `PATH`. |

### Verification Commands

- **macOS:** `otool -l ida-mcp | grep RPATH`
- **Linux:** `readelf -d ida-mcp | grep RPATH`
- **Snap:** `snap connections ida-mcp` (ensure `home` and `dot-idapro` are connected) [snap/snapcraft.yaml:39-43]().

**Sources:** [snap/snapcraft.yaml:23-26](), [build.rs:131-131]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOLS.md](docs/TOOLS.md)
- [src/server/requests.rs](src/server/requests.rs)
- [src/tool_registry.rs](src/tool_registry.rs)

</details>



## Purpose and Scope

This document describes ida-mcp's tool system, which provides 60+ tools organized into 12 categories for interacting with IDA Pro. The tool system includes:

- The `TOOL_REGISTRY` static registry containing all tool metadata.
- Tool discovery mechanisms (`tool_catalog`, `tool_help`).
- Request structures with JSON Schema validation.
- Integration with the server's routing and execution layers.

For information about how tools are routed and executed, see [Server Implementation](#3.2). For details on specific operational modes, see [Operational Modes](#7).

Sources: [src/tool_registry.rs:1-979](), [docs/TOOLS.md:1-175]()

## Tool Registry Architecture

The tool system is built around a static registry defined in `TOOL_REGISTRY`, which contains metadata for all available tools. This design allows for dynamic tool discovery without requiring code generation or reflection.

### Core Data Structures

Tool Registry Entity Relationship
```mermaid
classDiagram
    class TOOL_REGISTRY {
        &[ToolInfo] static
        +all_tools() Iterator~ToolInfo~
        +get_tool(name) Option~ToolInfo~
        +search_tools(query, limit) Vec
    }
    
    class ToolInfo {
        +name: &str
        +category: ToolCategory
        +short_desc: &str
        +full_desc: &str
        +example: &str
        +default: bool
        +keywords: &[&str]
    }
    
    class ToolCategory {
        <<enumeration>>
        Core
        Functions
        Disassembly
        Decompile
        Xrefs
        ControlFlow
        Memory
        Search
        Metadata
        Types
        Editing
        Scripting
        +as_str() &str
        +description() &str
    }
    
    TOOL_REGISTRY "1" *-- "60+" ToolInfo
    ToolInfo "1" --> "1" ToolCategory
```

The `ToolInfo` structure [src/tool_registry.rs:127-142]() captures all metadata needed for tool discovery and documentation:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `&'static str` | Unique tool identifier (e.g., `"list_functions"`) |
| `category` | `ToolCategory` | Category enum for grouping |
| `short_desc` | `&'static str` | One-line description (<100 chars) for catalog results |
| `full_desc` | `&'static str` | Complete documentation with usage details |
| `example` | `&'static str` | JSON example invocation |
| `default` | `bool` | Whether included in core toolset |
| `keywords` | `&'static [&'static str]` | Keywords for semantic search |

The `ToolCategory` enum [src/tool_registry.rs:10-41]() defines 12 categories, each with a description accessible via `description()` method [src/tool_registry.rs:63-80](). Categories support flexible string parsing with normalization (e.g., `"control_flow"`, `"controlflow"`, and `"cfg"` all map to `ControlFlow`) [src/tool_registry.rs:102-125]().

Sources: [src/tool_registry.rs:10-142](), [src/tool_registry.rs:866-884]()

## Tool Categories

The 60+ tools are organized into 12 categories based on their functionality:

| Category | Count | Description | Key Tools |
|----------|-------|-------------|-----------|
| **Core** | 12 | Database open/close and discovery | `open_idb`, `open_dsc`, `tool_catalog`, `tool_help`, `close_idb` |
| **Functions** | 6 | List, search, and resolve functions | `list_functions`, `resolve_function`, `function_at` |
| **Disassembly** | 3 | Disassemble code at addresses | `disasm`, `disasm_by_name`, `disasm_function_at` |
| **Decompile** | 2 | Decompile to pseudocode (requires Hex-Rays) | `decompile`, `pseudocode_at` |
| **Xrefs** | 5 | Cross-reference analysis | `xrefs_to`, `xrefs_from`, `xrefs_to_string` |
| **ControlFlow** | 5 | Basic blocks, call graphs | `callgraph`, `callers`, `callees`, `find_paths` |
| **Memory** | 8 | Read bytes, strings, and data | `get_bytes`, `get_string`, `get_u32`, `get_u64` |
| **Search** | 7 | Search for bytes, strings, patterns | `find_string`, `find_bytes`, `strings`, `find_insns` |
| **Metadata** | 8 | Database info, segments, imports | `segments`, `imports`, `exports`, `addr_info` |
| **Types** | 11 | Types, structs, stack variables | `structs`, `struct_info`, `apply_types`, `stack_frame` |
| **Editing** | 5 | Patching and renaming | `patch`, `rename`, `set_comments`, `patch_asm` |
| **Scripting** | 1 | Execute Python scripts | `run_script` (full IDAPython access) |

### Category Distribution Diagram

```mermaid
graph TB
    subgraph "Core Tools (12)"
        open_idb["open_idb"]
        open_dsc["open_dsc"]
        close_idb["close_idb"]
        tool_catalog["tool_catalog"]
        tool_help["tool_help"]
        task_status["task_status"]
        idb_meta["idb_meta"]
        analysis_status["analysis_status"]
        load_debug_info["load_debug_info"]
        recent_ops["recent_operations"]
    end
    
    subgraph "Analysis Tools (22)"
        list_functions["list_functions"]
        resolve_function["resolve_function"]
        disasm["disasm"]
        decompile["decompile"]
        xrefs_to["xrefs_to"]
        xrefs_from["xrefs_from"]
        callgraph["callgraph"]
        basic_blocks["basic_blocks"]
    end
    
    subgraph "Data Access Tools (15)"
        get_bytes["get_bytes"]
        get_string["get_string"]
        find_string["find_string"]
        strings["strings"]
        segments["segments"]
        imports["imports"]
        exports["exports"]
    end
    
    subgraph "Type System Tools (11)"
        structs["structs"]
        struct_info["struct_info"]
        apply_types["apply_types"]
        stack_frame["stack_frame"]
        declare_type["declare_type"]
    end
    
    subgraph "Editing Tools (5)"
        patch["patch"]
        rename["rename"]
        set_comments["set_comments"]
        lumina_apply["lumina_apply"]
    end
    
    subgraph "Scripting Tools (1)"
        run_script["run_script<br/>(IDAPython)"]
    end
```

The **Core** category tools are marked with `default: true` [src/tool_registry.rs:147-256](), making them immediately available to clients. Non-core tools must be discovered via `tool_catalog`.

Sources: [src/tool_registry.rs:145-864](), [docs/TOOLS.md:17-168]()

## Tool Discovery Workflow

The tool system supports a three-stage discovery workflow designed for AI agents:

```mermaid
sequenceDiagram
    participant Client as "AI Agent Client"
    participant List as "tools/list"
    participant Catalog as "tool_catalog"
    participant Help as "tool_help"
    participant Execute as "Tool Execution"
    
    Note over Client,Execute: Stage 1: Enumerate Available Tools
    Client->>List: tools/list
    List-->>Client: Full tool set names
    
    Note over Client,Execute: Stage 2: Semantic Discovery
    Client->>Catalog: tool_catalog(query="find callers")
    Note over Catalog: search_tools() in src/tool_registry.rs:886-950
    Note over Catalog: Score by keyword match:<br/>name=10, desc=5, keyword=3
    Catalog-->>Client: Top results:<br/>- callers (score 13)<br/>- callgraph (score 8)<br/>- xrefs_to (score 5)
    
    Note over Client,Execute: Stage 3: Get Full Documentation
    Client->>Help: tool_help(name="callers")
    Help-->>Client: Full ToolInfo:<br/>- description<br/>- parameter schema<br/>- example JSON
    
    Note over Client,Execute: Stage 4: Execute Tool
    Client->>Execute: tools/call(name="callers", arguments={...})
    Execute-->>Client: Result
```

### Discovery Mechanisms

**1. `tools/list`** - Returns the full tool set names (currently 73 tools) for clients that register tools at connection time [docs/TOOLS.md:8]().

**2. `tool_catalog(query, category?, limit?)`** - Semantic search using the `search_tools()` function [src/tool_registry.rs:886-950](). The scoring algorithm:
   - Name match: +10 points per query word [src/tool_registry.rs:911-917]()
   - Description match: +5 points per query word [src/tool_registry.rs:926-932]()
   - Keyword match: +3 points per query word [src/tool_registry.rs:918-925]()
   - Category match: +2 points per query word [src/tool_registry.rs:934-940]()

**3. `tool_help(name)`** - Returns complete `ToolInfo` for a specific tool, including full documentation and parameter schema [docs/TOOLS.md:10]().

Sources: [src/tool_registry.rs:886-950](), [docs/TOOLS.md:6-11]()

## Request Processing Pipeline

Tools are invoked via the MCP protocol's `tools/call` endpoint, which routes through the server implementation to appropriate handlers.

### Request Structure Patterns

The 40+ request structures in `src/server/requests.rs` follow consistent patterns:

**Address Resolution**: Many tools accept flexible address inputs. For example, `AddrInfoRequest` [src/server/requests.rs:189-193]() aliases `address` to `ea`, `addr`, and `addresses`.

**Pagination**: List operations like `ListFunctionsRequest` [src/server/requests.rs:149-163]() support `offset` and `limit` (default 100, max 10000).

**Auto-Analysis**: `OpenIdbRequest` [src/server/requests.rs:9-49]() includes an `auto_analyse` flag and `timeout_secs` to control initial analysis behavior.

### JSON Schema Validation

Request structures derive `JsonSchema` [src/server/requests.rs:5]() to provide type information and constraints (like ranges) to clients. For example, `ListFunctionsRequest.limit` is constrained to `min = 0, max = 10000` [src/server/requests.rs:155]().

Sources: [src/server/requests.rs:1-193](), [docs/TOOLS.md:171-182]()

## Special Features

### run_script: IDAPython Access

The `run_script` tool [src/tool_registry.rs:848-863]() provides an escape hatch for operations not covered by structured tools, allowing execution of arbitrary Python code via IDAPython.

### dyld_shared_cache Support

The `open_dsc` tool [src/tool_registry.rs:166-178]() handles Apple's dyld_shared_cache files. Because these files are large, the operation can be routed to a background task, returning a `task_id` for polling via `task_status` [src/tool_registry.rs:234-245]().

### Background Task Management

Operations that exceed standard timeouts or involve heavy processing (like large binary analysis) use a task system.
- `analyze_funcs` can be run with `background: true` [src/server/requests.rs:166-180]().
- `task_status` allows monitoring these long-running operations [src/tool_registry.rs:234-245]().

Sources: [src/tool_registry.rs:166-245](), [src/server/requests.rs:166-180]()

## Tool Categories Reference

For a complete list of tools and their specific parameters, refer to the following child pages:
- [Tool Categories](#5.2) — Detailed breakdown of all 12 categories.
- [Request and Response Structures](#5.3) — Technical definitions of parameter structs.
- [Special Features](#5.5) — Deep dive into DSC and Scripting capabilities.

Sources: [docs/TOOLS.md:19-168](), [src/tool_registry.rs:145-864]()

---

# Page: Tool Registry and Discovery

# Tool Registry and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOLS.md](docs/TOOLS.md)
- [src/bin/gen_tools_doc.rs](src/bin/gen_tools_doc.rs)
- [src/tool_registry.rs](src/tool_registry.rs)

</details>



This document describes the tool registry system that enables dynamic discovery of ida-mcp's 70+ analysis tools. The registry provides structured metadata for each tool, supporting semantic search and automated documentation generation through the `tool_catalog` and `tool_help` tools.

For information about the actual tool implementations and their parameters, see [Tool Categories](#5.2). For request/response structures, see [Request and Response Structures](#5.3).

---

## Purpose and Architecture

The tool registry serves as the central metadata system for all MCP tools exposed by ida-mcp. Rather than requiring clients to know tool names upfront, the registry enables discovery workflows where AI agents can search for tools based on their analysis goals.

### Registry Structure

The registry is implemented as a static array `TOOL_REGISTRY` in [src/tool_registry.rs:145-864]() containing `ToolInfo` metadata for each tool. This approach ensures zero runtime overhead and compile-time validation of tool metadata.

### System Interaction Diagram

This diagram shows how the static `TOOL_REGISTRY` in the code space provides the metadata used by the `IdaMcpServer` to respond to natural language discovery requests.

```mermaid
graph TB
    subgraph "Natural Language Space (Client Intent)"
        UI["User Query: 'How do I find callers?'"]
        CAT_REQ["Browse: 'Show me xref tools'"]
    end

    subgraph "Code Entity Space (src/tool_registry.rs)"
        TOOL_REGISTRY["static TOOL_REGISTRY: &[ToolInfo]"]
        ToolInfo["struct ToolInfo"]
        ToolCategory["enum ToolCategory"]
        
        search_tools["fn search_tools(query, limit)"]
        get_tool["fn get_tool(name)"]
        
        TOOL_REGISTRY --> ToolInfo
        ToolInfo --> ToolCategory
        search_tools -.-> TOOL_REGISTRY
        get_tool -.-> TOOL_REGISTRY
    end
    
    subgraph "Server Implementation (src/server/mod.rs)"
        ToolMux["struct ToolMux"]
        catalog_handler["fn tool_catalog handler"]
        help_handler["fn tool_help handler"]
        
        catalog_handler --> search_tools
        help_handler --> get_tool
    end
    
    UI --> catalog_handler
    CAT_REQ --> catalog_handler

    style TOOL_REGISTRY stroke-width:4px
    style search_tools stroke-dasharray: 5 5
```

**Sources:** [src/tool_registry.rs:1-979](), [src/server/mod.rs:1-70]()

---

## ToolInfo Metadata Structure

Each tool entry contains comprehensive metadata to support discovery and documentation:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `&'static str` | Tool identifier matching the handler function name |
| `category` | `ToolCategory` | Organizational category (1 of 14) |
| `short_desc` | `&'static str` | One-line description shown in `tool_catalog` |
| `full_desc` | `&'static str` | Complete usage documentation shown in `tool_help` |
| `example` | `&'static str` | JSON example invocation |
| `default` | `bool` | Whether tool is in the core set (always exposed) |
| `keywords` | `&[&'static str]` | Search terms for semantic matching |

**Example from registry:**

```rust
ToolInfo {
    name: "callers",
    category: ToolCategory::ControlFlow,
    short_desc: "Find all callers of a function",
    full_desc: "Find all functions that call the specified function. \
                Returns caller addresses and names.",
    example: r#"{"address": "0x1000"}"#,
    default: false,
    keywords: &["callers", "called", "by", "references", "xrefs"],
}
```

**Sources:** [src/tool_registry.rs:127-142](), [src/tool_registry.rs:432-441]()

---

## Tool Categories

Tools are organized into 14 categories defined by the `ToolCategory` enum [src/tool_registry.rs:12-41]().

| Category | ID | Description |
|----------|----|-------------|
| Core | `core` | Database open/close and discovery tools |
| Functions | `functions` | List, search, and resolve functions |
| Disassembly | `disassembly` | Disassemble code at addresses |
| Decompile | `decompile` | Decompile functions to pseudocode (requires Hex-Rays) |
| Xrefs | `xrefs` | Cross-reference analysis (xrefs to/from) |
| Control Flow | `control_flow` | Basic blocks, call graphs, control flow |
| Memory | `memory` | Read bytes, strings, and data |
| Search | `search` | Search for bytes, strings, patterns |
| Metadata | `metadata` | Database info, segments, imports, exports |
| Types | `types` | Types, structs, and stack variable info |
| Editing | `editing` | Patching, renaming, and comment editing |
| Scripting | `scripting` | Execute Python scripts via IDAPython |

**Sources:** [src/tool_registry.rs:12-80](), [docs/TOOLS.md:19-175]()

---

## Discovery Workflow

The recommended tool discovery pattern follows a two-step process: broad search with `tool_catalog`, then detailed lookup with `tool_help`.

### Discovery Flow Diagram

This diagram maps the client's conceptual steps to the specific code functions that execute the discovery.

```mermaid
sequenceDiagram
    participant C as AI Agent
    participant CH as tool_catalog handler [server/mod.rs]
    participant ST as search_tools() [tool_registry.rs]
    participant HH as tool_help handler [server/mod.rs]
    participant TR as TOOL_REGISTRY [tool_registry.rs]
    
    Note over C: "I need to find cross-references"
    C->>CH: tool_catalog(query="cross references")
    CH->>ST: search_tools("cross references", limit=5)
    ST->>TR: Iterate & Score Keywords
    TR-->>ST: ToolInfo { name: "xrefs_to", ... }
    ST-->>CH: Result List
    CH-->>C: JSON list of tool names/descriptions
    
    Note over C: "Tell me how to use xrefs_to"
    C->>HH: tool_help(name="xrefs_to")
    HH->>TR: get_tool("xrefs_to")
    TR-->>HH: ToolInfo metadata
    HH-->>C: Full documentation + JSON Schema
```

**Sources:** [src/server/mod.rs:640-758](), [src/tool_registry.rs:887-950](), [docs/TOOLS.md:6-11]()

---

## Semantic Search Algorithm

The `search_tools()` function [src/tool_registry.rs:887-950]() implements keyword-based semantic search with weighted scoring.

### Scoring Rules

The algorithm tokenizes the query and matches against multiple `ToolInfo` fields:

| Match Location | Score Weight | Code Reference |
|----------------|--------------|----------------|
| Tool name | +10 per word | [src/tool_registry.rs:913-917]() |
| Short description | +5 per word | [src/tool_registry.rs:919-923]() |
| Keywords array | +3 per match | [src/tool_registry.rs:925-929]() |
| Category string | +2 per word | [src/tool_registry.rs:931-935]() |

**Sources:** [src/tool_registry.rs:887-950]()

---

## Tool Catalog Implementation

The `tool_catalog` tool is implemented as an MCP handler in [src/server/mod.rs:640-719](). It provides three modes of operation:

1.  **Query Mode**: Uses `search_tools` to find tools by intent.
2.  **Category Mode**: Uses `tools_by_category` to filter tools by their `ToolCategory`.
3.  **List Mode**: (No arguments) Returns a summary of all categories and their tool counts.

### Usage Examples

**1. Semantic search:**
```json
{
  "name": "tool_catalog",
  "arguments": { "query": "decompile function", "limit": 5 }
}
```

**2. Browse by category:**
```json
{
  "name": "tool_catalog",
  "arguments": { "category": "metadata" }
}
```

**Sources:** [src/server/mod.rs:640-719](), [docs/TOOLS.md:9]()

---

## Tool Help Implementation

The `tool_help` tool [src/server/mod.rs:725-758]() returns complete documentation for a specific tool. If the requested tool name is not found, it automatically uses `search_tools` to suggest the top 3 closest matches [src/server/mod.rs:749-755]().

It combines data from two sources:
1.  **Registry Metadata**: `full_desc`, `example`, and `keywords` from `ToolInfo`.
2.  **Parameter Schema**: The JSON Schema generated by the `rmcp` framework for the tool's input struct.

**Sources:** [src/server/mod.rs:725-758](), [src/tool_registry.rs:877-879]()

---

## Automated Documentation

The documentation in `docs/TOOLS.md` is automatically generated from the `TOOL_REGISTRY` using a dedicated utility: `src/bin/gen_tools_doc.rs`.

This utility:
1.  Groups tools by `ToolCategory` [src/bin/gen_tools_doc.rs:42-45]().
2.  Identifies tools that are unsupported in headless mode [src/bin/gen_tools_doc.rs:24-33]().
3.  Generates Markdown tables for each category [src/bin/gen_tools_doc.rs:118-123]().

**Sources:** [src/bin/gen_tools_doc.rs:1-150](), [docs/TOOLS.md:1-4]()

---

# Page: Tool Categories

# Tool Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOLS.md](docs/TOOLS.md)
- [src/server/requests.rs](src/server/requests.rs)
- [src/server/tool_filter.rs](src/server/tool_filter.rs)
- [test/stdio_tool_filter.sh](test/stdio_tool_filter.sh)

</details>



This page documents the 12 active tool categories that organize `ida-mcp`'s 73 tools into logical groupings. Categories enable semantic discovery through the `tool_catalog` command and support server-side tool filtering for security and access control.

## Purpose and Organization

Tool categories provide a hierarchical organization system for the tools exposed by `ida-mcp`. Each tool belongs to exactly one category, defined by the `ToolCategory` enum in [src/tool_registry.rs:17-41](). Categories serve four primary functions:

1.  **Discovery**: The `tool_catalog` command accepts category filters to narrow search results [docs/TOOLS.md:9]().
2.  **Documentation**: Auto-generated documentation groups tools by category [docs/TOOLS.md:19-175]().
3.  **Semantic Search**: Category names and descriptions are indexed for keyword matching [src/tool_registry.rs:928-934]().
4.  **Filtering**: Servers can be started with specific toolsets enabled via the `--toolsets` flag [src/server/tool_filter.rs:84-90]().

```mermaid
graph TB
    subgraph "Operational Categories"
        Core["Core<br/>Database lifecycle"]
        Functions["Functions<br/>Function enumeration"]
        Disassembly["Disassembly<br/>Instruction decoding"]
        Decompile["Decompile<br/>Pseudocode generation"]
        Xrefs["Xrefs<br/>Cross-references"]
        ControlFlow["ControlFlow<br/>CFG analysis"]
        Memory["Memory<br/>Data reading"]
        Search["Search<br/>Pattern matching"]
        Metadata["Metadata<br/>Binary structure"]
        Types["Types<br/>Type system"]
        Editing["Editing<br/>Patching"]
        Scripting["Scripting<br/>IDAPython execution"]
    end
    
    subgraph "Unsupported Categories"
        Debug["Debug<br/>Debugger operations"]
        Ui["Ui<br/>Cursor/UI helpers"]
    end
    
    Registry["ToolCategory enum<br/>src/tool_registry.rs:17-41"]
    
    Registry --> Core
    Registry --> Functions
    Registry --> Disassembly
    Registry --> Decompile
    Registry --> Xrefs
    Registry --> ControlFlow
    Registry --> Memory
    Registry --> Search
    Registry --> Metadata
    Registry --> Types
    Registry --> Editing
    Registry --> Scripting
    Registry --> Debug
    Registry --> Ui
```

Sources: [src/tool_registry.rs:17-41](), [src/server/tool_filter.rs:17](), [docs/TOOLS.md:6-11]()

## ToolCategory Enum

The `ToolCategory` enum defines the categories with serialization support. The enum provides conversion methods for string parsing and category metadata retrieval.

| Enum Variant | Serialized Name | Description Method |
|--------------|-----------------|-------------------|
| `Core` | `"core"` | Database open/close and discovery tools |
| `Functions` | `"functions"` | List, search, and resolve functions |
| `Disassembly` | `"disassembly"` | Disassemble code at addresses |
| `Decompile` | `"decompile"` | Decompile functions to pseudocode |
| `Xrefs` | `"xrefs"` | Cross-reference analysis |
| `ControlFlow` | `"control_flow"` | Basic blocks, call graphs, control flow |
| `Memory` | `"memory"` | Read bytes, strings, and data |
| `Search` | `"search"` | Search for bytes, strings, patterns |
| `Metadata` | `"metadata"` | Database info, segments, imports, exports |
| `Types` | `"types"` | Types, structs, and stack variable info |
| `Editing` | `"editing"` | Patching, renaming, and comment editing |
| `Scripting` | `"scripting"` | Execute Python scripts via IDAPython |

The enum implements `FromStr` [src/tool_registry.rs:102-125]() with flexible parsing that accepts variants like `"cfg"` → `ControlFlow` and `"disasm"` → `Disassembly`.

Sources: [src/tool_registry.rs:17-41](), [src/tool_registry.rs:43-80](), [src/tool_registry.rs:102-125]()

## Category Descriptions

### Core Category
**Purpose**: Essential database lifecycle and discovery operations. These tools are typically preserved even in `--read-only` mode [src/server/tool_filter.rs:19-22]().
**Key Tools**: `open_idb`, `open_dsc`, `close_idb`, `tool_catalog`, `tool_help`, `task_status`.
Sources: [docs/TOOLS.md:19-37](), [src/server/tool_filter.rs:23-38]()

### Functions Category
**Purpose**: Function enumeration and resolution.
**Key Tools**: `list_functions`, `resolve_function`, `function_at`, `analyze_funcs`.
Sources: [docs/TOOLS.md:38-50]()

### Disassembly Category
**Purpose**: Instruction-level disassembly.
**Key Tools**: `disasm`, `disasm_by_name`, `disasm_function_at`.
Sources: [docs/TOOLS.md:51-60]()

### Decompile Category
**Purpose**: Pseudocode generation (requires Hex-Rays).
**Key Tools**: `decompile`, `pseudocode_at`.
Sources: [docs/TOOLS.md:61-69]()

### Xrefs Category
**Purpose**: Cross-reference analysis.
**Key Tools**: `xrefs_to`, `xrefs_from`, `xrefs_to_string`, `xref_matrix`.
Sources: [docs/TOOLS.md:70-81]()

### ControlFlow Category
**Purpose**: CFG analysis and call graphs.
**Key Tools**: `basic_blocks`, `callers`, `callees`, `callgraph`, `find_paths`.
Sources: [docs/TOOLS.md:82-93]()

### Memory Category
**Purpose**: Raw memory reading and typed data extraction.
**Key Tools**: `get_bytes`, `get_string`, `get_u64`, `int_convert`.
Sources: [docs/TOOLS.md:94-108]()

### Search Category
**Purpose**: Pattern matching and string analysis.
**Key Tools**: `find_bytes`, `find_insns`, `strings`, `analyze_strings`.
Sources: [docs/TOOLS.md:109-122]()

### Metadata Category
**Purpose**: Binary structure information.
**Key Tools**: `segments`, `addr_info`, `imports`, `exports`, `list_globals`.
Sources: [docs/TOOLS.md:123-137]()

### Types Category
**Purpose**: Type system and struct layout operations.
**Key Tools**: `local_types`, `structs`, `struct_info`, `stack_frame`, `declare_type`.
Sources: [docs/TOOLS.md:138-155]()

### Editing Category
**Purpose**: Database modification (patching, renaming).
**Key Tools**: `patch`, `patch_asm`, `rename`, `set_comments`.
Sources: [docs/TOOLS.md:156-167]()

### Scripting Category
**Purpose**: IDAPython execution.
**Key Tool**: `run_script`.
Sources: [docs/TOOLS.md:168-175]()

## Tool Filtering Implementation

The `ToolFilter` struct manages which categories and tools are active. It supports inclusive filtering (`--toolsets`, `--tools`) and exclusive filtering (`--exclude-tools`, `--read-only`) [src/server/tool_filter.rs:6-11]().

```mermaid
graph TD
    Input["CLI Flags / Env Vars"]
    Filter["ToolFilter::from_inputs<br/>src/server/tool_filter.rs:64"]
    
    subgraph "Filter Logic"
        Base["Start: All Tools<br/>or Empty if includes present"]
        AddSets["Add ToolCategory Union<br/>src/server/tool_filter.rs:84-90"]
        AddIndiv["Add Individual Tools<br/>src/server/tool_filter.rs:92-96"]
        SubtractExcl["Subtract Exclude List<br/>src/server/tool_filter.rs:98-103"]
        SubtractRO["Subtract READ_ONLY_DENY_LIST<br/>src/server/tool_filter.rs:107-112"]
    end
    
    Final["Enabled HashSet<&'static str>"]
    
    Input --> Filter
    Filter --> Base
    Base --> AddSets
    AddSets --> AddIndiv
    AddIndiv --> SubtractExcl
    SubtractExcl --> SubtractRO
    SubtractRO --> Final
```

### Read-Only Mode
When `--read-only` is active, a curated `READ_ONLY_DENY_LIST` [src/server/tool_filter.rs:23-38]() is used to remove mutating tools. Lifecycle and discovery tools like `open_idb` and `tool_catalog` are preserved [src/server/tool_filter.rs:19-22]().

Sources: [src/server/tool_filter.rs:1-143](), [test/stdio_tool_filter.sh:78-133]()

## Code Entity Mapping

| System Concept | Code Entity | File Location |
|----------------|-------------|---------------|
| Category Definition | `enum ToolCategory` | [src/tool_registry.rs:17-41]() |
| Tool Registry | `static TOOL_REGISTRY` | [src/tool_registry.rs:145]() |
| Filter Logic | `struct ToolFilter` | [src/server/tool_filter.rs:54-59]() |
| Mutating Deny List | `READ_ONLY_DENY_LIST` | [src/server/tool_filter.rs:23-38]() |
| Search Algorithm | `search_tools` | [src/tool_registry.rs:887-950]() |
| Category Iterator | `tools_by_category` | [src/tool_registry.rs:882-884]() |

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Search for functions'"]
        Intent["Intent: Category=Functions"]
    end

    subgraph "Code Entity Space"
        Registry["TOOL_REGISTRY<br/>[src/tool_registry.rs:145]"]
        CatEnum["ToolCategory::Functions<br/>[src/tool_registry.rs:22]"]
        SearchFn["search_tools()<br/>[src/tool_registry.rs:887]"]
        FilterObj["ToolFilter<br/>[src/server/tool_filter.rs:54]"]
    end

    UserQuery --> SearchFn
    Intent --> CatEnum
    SearchFn --> Registry
    CatEnum --> Registry
    Registry --> FilterObj
```

Sources: [src/tool_registry.rs:17-41](), [src/tool_registry.rs:145](), [src/server/tool_filter.rs:54-59]()

---

# Page: Request and Response Structures

# Request and Response Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida/request.rs](src/ida/request.rs)
- [src/ida/types.rs](src/ida/types.rs)
- [src/server/requests.rs](src/server/requests.rs)

</details>



## Purpose and Scope

This page documents the request parameter structures and response formats used by ida-mcp's tool system. It covers the 40+ request structs defined in [src/server/requests.rs](), common input patterns (address resolution, pagination, timeout controls), JSON Schema validation, and the type conversion utilities that transform flexible MCP inputs into strongly-typed Rust values.

For information about tool registration and discovery, see **5.1 Tool Registry and Discovery**. For details on error handling and error response formats, see **5.4 Error Handling**.

---

## Request Processing Architecture

The following diagram illustrates how MCP requests flow through validation and type conversion before reaching tool handlers:

**Diagram: MCP Request Flow and Validation**
```mermaid
graph TB
    McpClient["MCP Client<br/>(AI Agent)"]
    JsonRpc["JSON-RPC Message<br/>{method: 'tools/call',<br/>params: {...}}"]
    
    subgraph "rmcp Framework Layer"
        Parameters["Parameters<T><br/>Generic wrapper"]
        Serde["serde::Deserialize<br/>JSON → Rust struct"]
        Schemars["schemars::JsonSchema<br/>Validation"]
    end
    
    subgraph "Request Structs (src/server/requests.rs)"
        OpenIdbRequest["OpenIdbRequest<br/>{path, load_debug_info, ...}"]
        DisasmRequest["DisasmRequest<br/>{address: Value, count}"]
        ListFunctionsRequest["ListFunctionsRequest<br/>{offset, limit, filter, timeout_secs}"]
        FindStringRequest["FindStringRequest<br/>{query, exact, case_insensitive, ...}"]
        OtherRequests["...40+ other request structs"]
    end
    
    subgraph "Type Conversion (src/server/mod.rs)"
        ParseAddress["parse_address()<br/>Hex/Dec/Bin → u64"]
        ValueToAddresses["value_to_addresses()<br/>Value → Vec<u64>"]
        ValueToBytes["value_to_bytes()<br/>Value → Vec<u8>"]
        ValueToStrings["value_to_strings()<br/>Value → Vec<String>"]
    end
    
    subgraph "Tool Handlers"
        ToolHandler["async fn tool_name()<br/>Processes typed request<br/>Returns CallToolResult"]
    end
    
    McpClient --> JsonRpc
    JsonRpc --> Parameters
    Parameters --> Serde
    Serde --> Schemars
    
    Schemars --> OpenIdbRequest
    Schemars --> DisasmRequest
    Schemars --> ListFunctionsRequest
    Schemars --> FindStringRequest
    Schemars --> OtherRequests
    
    DisasmRequest --> ValueToAddresses
    FindStringRequest --> ValueToStrings
    OpenIdbRequest --> ParseAddress
    
    ValueToAddresses --> ToolHandler
    ValueToStrings --> ToolHandler
    ParseAddress --> ToolHandler
    
    ToolHandler --> CallToolResult["CallToolResult<br/>{content: [Content::text()],<br/>isError: false}"]
```

**How Request Processing Works:**

1. MCP clients send JSON-RPC messages with tool parameters.
2. `rmcp::Parameters<T>` wrapper extracts and deserializes the `arguments` field [src/server/requests.rs:9-49]().
3. `serde` converts JSON to the appropriate request struct (e.g., `OpenIdbRequest`) [src/server/requests.rs:10]().
4. `schemars` validates the structure against the JSON Schema [src/server/requests.rs:5]().
5. Tool handlers use type conversion utilities to normalize flexible inputs.
6. Handlers return `CallToolResult` containing text content or errors.

Sources: [src/server/requests.rs:1-49](), [src/server/requests.rs:149-163](), [src/server/requests.rs:189-200]()

---

## Common Request Patterns

### Address Resolution

Addresses can be specified in multiple formats and the server normalizes them to `u64`. The `AddrInfoRequest` [src/server/requests.rs:189-200]() demonstrates the flexible alias system used for addresses.

**Diagram: Address Input Normalization**
```mermaid
graph LR
    subgraph "Input Formats"
        Hex["'0x1000'<br/>'0X1000'<br/>'0x1_000'"]
        Dec["'4096'<br/>4096"]
        Bin["'0b1000000000000'"]
        Oct["'0o10000'"]
        Array["['0x1000', '0x2000']"]
    end
    
    subgraph "Code Entities (src/server/requests.rs)"
        AddrInfoRequest["AddrInfoRequest<br/>{address: Value}"]
        ResolveFunctionRequest["ResolveFunctionRequest<br/>{name: String}"]
    end
    
    subgraph "Conversion Logic"
        ParseAddr["parse_address(s: &str)<br/>→ Result<u64, ToolError>"]
    end
    
    subgraph "Output"
        U64["u64 address"]
    end
    
    Hex --> AddrInfoRequest
    Dec --> AddrInfoRequest
    Bin --> AddrInfoRequest
    Array --> AddrInfoRequest
    
    AddrInfoRequest --> ParseAddr
    ParseAddr --> U64
```

**Address Parsing Features:**

| Feature | Example | Description |
|---------|---------|-------------|
| Hexadecimal | `"0x1000"`, `"0X1000"` | Case-insensitive prefix |
| Underscores | `"0x1_000"` | Ignored for readability |
| Binary | `"0b1000000000000"` | Binary literals |
| Octal | `"0o10000"` | Octal literals |
| Decimal | `"4096"`, `4096` | String or JSON number |
| Arrays | `["0x1000", "0x2000"]` | Batch operations |

Implementation Details: `OpenIdbRequest` uses normalization methods like `normalized_debug_info_path` [src/server/requests.rs:52-54]() to clean input strings.

Sources: [src/server/requests.rs:51-70](), [src/server/requests.rs:189-200](), [src/server/requests.rs:105-120]()

---

### Pagination Pattern

List operations use a consistent pagination structure, clamped to safe ranges using `schemars` attributes.

| Request Struct | Max Limit | Default Limit | Source |
|----------------|-----------|---------------|--------|
| `ListFunctionsRequest` | 10,000 | 100 | [src/server/requests.rs:149-163]() |
| `EmptyParams` | N/A | N/A | [src/server/requests.rs:146]() |

**Field Aliases for Compatibility:**
- `limit` aliases: `count` [src/server/requests.rs:154]()
- `filter` aliases: `query`, `queries`, `filter` [src/server/requests.rs:158]()

### Timeout Controls

Long-running operations accept timeout parameters to prevent indefinite blocking. The `timeout_secs` field is typically range-limited to a maximum of 600 seconds.

| Parameter | Default | Maximum | Source |
|-----------|---------|---------|--------|
| `timeout_secs` | 120/300 | 600 | [src/server/requests.rs:41](), [src/server/requests.rs:161]() |

---

## Request Struct Organization

### Core Operations

| Request Struct | Fields | Purpose | Source |
|----------------|--------|---------|--------|
| `OpenIdbRequest` | `path`, `force`, `rebuild`, `auto_analyse`, `timeout_secs` | Open database or binary | [src/server/requests.rs:10-49]() |
| `CloseIdbRequest` | `token`, `force` | Close database (with ownership token) | [src/server/requests.rs:124-133]() |
| `LoadDebugInfoRequest` | `path`, `verbose` | Load external debug symbols | [src/server/requests.rs:136-143]() |

**Special Field: `force` (Stale Lock Recovery):**
The `force` parameter (alias `recover`) in `OpenIdbRequest` [src/server/requests.rs:25]() enables cleanup of stale lock files from crashed sessions. In `CloseIdbRequest` [src/server/requests.rs:132](), it allows force-closing even if the original session token is lost.

Sources: [src/server/requests.rs:10-49](), [src/server/requests.rs:124-133]()

---

### IDA Worker Internal Requests

The `IdaRequest` enum in [src/ida/request.rs]() defines the internal messages sent to the IDA worker thread. These are strictly typed and include `oneshot::Sender` channels for returning results.

| Variant | Data Type | Purpose | Source |
|---------|-----------|---------|--------|
| `Open` | `DbInfo` | Initialize IDA and open file | [src/ida/request.rs:12-26]() |
| `ListFunctions` | `FunctionListResult` | Paginated function retrieval | [src/ida/request.rs:46-50]() |
| `Decompile` | `String` | Hex-Rays decompilation | [src/ida/request.rs:66-69]() |
| `XRefsTo` | `XRefListResult` | Cross-reference lookup | [src/ida/request.rs:167-172]() |

Sources: [src/ida/request.rs:11-246]()

---

## Response Structures

Responses are categorized into high-level MCP results and internal IDA types.

### Internal IDA Types

These types are defined in [src/ida/types.rs]() and represent the raw data returned from the IDA integration layer.

| Struct | Description | Source |
|--------|-------------|--------|
| `DbInfo` | Metadata about the opened IDB (bits, processor, etc.) | [src/ida/types.rs:7-15]() |
| `AnalysisStatus` | State of IDA's auto-analysis engine | [src/ida/types.rs:25-31]() |
| `FunctionInfo` | Basic function metadata (address, name, size) | [src/ida/types.rs:86-90]() |
| `FrameInfo` | Detailed stack frame layout and members | [src/ida/types.rs:187-201]() |
| `XRefInfo` | Cross-reference source and destination | [src/ida/types.rs:270-275]() |

Sources: [src/ida/types.rs:7-275]()

### Response Data Flow

**Diagram: Worker to MCP Response Transformation**
```mermaid
graph LR
    subgraph "IDA Worker Thread (src/ida/request.rs)"
        IdaRes["Result<T, ToolError>"]
    end
    
    subgraph "Communication Channel"
        Oneshot["oneshot::Sender<Result<T, ToolError>>"]
    end
    
    subgraph "MCP Server (src/server/mod.rs)"
        McpRes["CallToolResult"]
        TextContent["Content::text(json_pretty)"]
    end
    
    IdaRes --> Oneshot
    Oneshot --> McpRes
    McpRes --> TextContent
```

1. The IDA worker completes an operation and sends a `Result` through a `oneshot` channel [src/ida/request.rs:25]().
2. The server thread receives the result and serializes it to JSON using `serde_json::to_string_pretty`.
3. The JSON string is wrapped in a `CallToolResult::success` with `Content::text`.

Sources: [src/ida/request.rs:11-26](), [src/ida/types.rs:7-15]()

---

## JSON Schema Validation

All request structs derive `JsonSchema` [src/server/requests.rs:9](), enabling automatic validation:

1. **Field Descriptions**: Provided via `#[schemars(description = "...")]` [src/server/requests.rs:11]().
2. **Range Constraints**: Enforced via `#[schemars(range(min = 0, max = 600))]` [src/server/requests.rs:41]().
3. **Skipped Fields**: Internal worker arguments are hidden from the MCP schema using `#[schemars(skip)]` [src/server/requests.rs:44]().

Sources: [src/server/requests.rs:5-49]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/error.rs](src/error.rs)
- [src/ida/loop_impl.rs](src/ida/loop_impl.rs)
- [src/ida/remote.rs](src/ida/remote.rs)
- [src/server/http_config.rs](src/server/http_config.rs)

</details>



This page documents how errors are represented, propagated, and communicated in the `ida-mcp` tool system. It covers the `ToolError` enum, the conversion process to MCP-compliant results, and how the system distinguishes between tool-level failures and protocol-level errors.

## Overview

The `ida-mcp` error handling system distinguishes between two categories of errors:

1.  **Tool execution errors**: Domain-specific failures during IDA operations (e.g., database not open, function not found, decompiler unavailable). These are represented by the `ToolError` enum [src/error.rs:10-87]() and returned with `is_error: true` in a `CallToolResult` [src/error.rs:89-94]().
2.  **Protocol errors**: MCP-level failures like invalid tool names or malformed JSON-RPC requests. These are handled by the `rmcp` framework and result in standard JSON-RPC error responses [src/error.rs:3-5]().

This separation ensures that tool execution failures are communicated as structured tool results, allowing AI agents to understand why a specific command failed without breaking the communication session.

Sources: [src/error.rs:1-10](), [src/error.rs:89-94]()

## Error Type System

### ToolError Enum

The `ToolError` enum defines all tool execution error variants that can occur during IDA operations. It utilizes `thiserror` for generating descriptive error messages.

```mermaid
graph TB
    subgraph "ToolError Enum [src/error.rs:10-87]"
        TE["ToolError"]
        
        subgraph "Database & Lifecycle"
            NoDB["NoDatabaseOpen"]
            AlreadyOpen["DatabaseAlreadyOpen"]
            OpenFailed["OpenFailed"]
            Locked["DatabaseLocked"]
        end
        
        subgraph "Validation & Input"
            InvAddr["InvalidAddress"]
            InvPath["InvalidPath"]
            InvParams["InvalidParams"]
            InvTool["InvalidToolName"]
        end
        
        subgraph "IDA & Worker State"
            FuncNotFound["FunctionNotFound"]
            Decomp["DecompilerUnavailable"]
            Timeout["Timeout / TimeoutDetailed"]
            WorkerClosed["WorkerClosed"]
            Crashed["WorkerCrashed"]
            IdaErr["IdaError"]
        end
        
        TE --> NoDB
        TE --> AlreadyOpen
        TE --> OpenFailed
        TE --> Locked
        TE --> InvAddr
        TE --> InvPath
        TE --> InvParams
        TE --> InvTool
        TE --> FuncNotFound
        TE --> Decomp
        TE --> Timeout
        TE --> WorkerClosed
        TE --> Crashed
        TE --> IdaErr
    end
```
Sources: [src/error.rs:10-87]()

### Error Variant Details

| Variant | Description | Typical Trigger |
| :--- | :--- | :--- |
| `NoDatabaseOpen` | No database is currently open. | Calling analysis tools before `open_idb`. |
| `DatabaseAlreadyOpen(String)` | A database is already open. | Calling `open_idb` while a session is active. |
| `DatabaseLocked(String)` | Database is locked by another instance. | Attempting to open an IDB already in use by another `ida-mcp` or IDA Pro. |
| `InvalidAddress(String)` | Malformed address string. | Passing a non-hex string to an address parameter. |
| `FunctionNotFound(u64)` | No function at the specified address. | Requesting decompilation of data or undefined code. |
| `Timeout(u64)` | Operation exceeded time limit. | Long-running analysis or search tasks. |
| `WorkerClosed` | The communication channel to IDA is dead. | The IDA worker thread has crashed or the process is shutting down. |
| `SdkVersionMismatch(String)` | Runtime IDA version vs SDK mismatch. | Running the binary against an incompatible IDA installation. |

Sources: [src/error.rs:11-87]()

## Error Conversion and Result Flow

### CallToolResult Conversion

The `to_tool_result()` method converts a `ToolError` into the MCP-compatible `CallToolResult` structure. This sets the `is_error` flag to `true` and places the error message into a `ContentBlock::text`.

```mermaid
graph LR
    subgraph "Error Conversion Logic [src/error.rs:89-94]"
        TE["ToolError Variant"]
        TTR["to_tool_result()"]
        CTR["CallToolResult"]
        
        subgraph "CallToolResult Fields"
            IE["is_error: true"]
            CB["content: [Content::text(msg)]"]
        end
        
        TE --> TTR
        TTR --> CTR
        CTR --> IE
        CTR --> CB
    end
```
Sources: [src/error.rs:89-94]()

### Foreign Error Conversions

The system implements `From` for several external error types to streamline propagation:
*   **`idalib::IDAError`**: Converted to `ToolError::IdaError` [src/error.rs:96-100]().
*   **`mpsc::SendError`**: Converted to `ToolError::WorkerClosed` [src/error.rs:102-106]().
*   **`oneshot::error::RecvError`**: Converted to `ToolError::WorkerClosed` [src/error.rs:108-112]().

## Worker Communication and Remote Errors

When the server acts as a controller for a remote worker (e.g., in a pooled worker architecture), it must classify errors returned by the child process.

### Classification Logic

The `classify_child_error` function in `src/ida/remote.rs` parses error strings returned by child workers to reconstruct appropriate `ToolError` variants.

```mermaid
graph TD
    subgraph "Remote Error Classification [src/ida/remote.rs:85-100]"
        Msg["Error Message String"]
        Check1{"Contains 'closed'?"}
        Check2{"Contains 'timeout'?"}
        Check3{"Contains 'cancelled'?"}
        
        Msg --> Check1
        Check1 -- Yes --> WClosed["ToolError::WorkerClosed"]
        Check1 -- No --> Check2
        Check2 -- Yes --> TOut["ToolError::TimeoutDetailed"]
        Check2 -- No --> Check3
        Check3 -- Yes --> Can["ToolError::Cancelled"]
        Check3 -- No --> Generic["ToolError::IdaError"]
    end
```
Sources: [src/ida/remote.rs:85-100]()

### Remote Tool Invocation Flow

1.  **Call**: `call_tool` is invoked using a `Peer<RoleClient>` [src/ida/remote.rs:143-151]().
2.  **Capture**: The result is captured as a `CallToolResult`.
3.  **Classify**: `result_error` checks if `is_error` is true and uses `classify_child_error` to return a `ToolError` [src/ida/remote.rs:77-83]().
4.  **Parse**: `parse_json` or `parse_value` strips internal worker metadata (like `session_id` or `close_token`) before returning the final data to the caller [src/ida/remote.rs:102-141]().

Sources: [src/ida/remote.rs:26-40](), [src/ida/remote.rs:77-83](), [src/ida/remote.rs:102-124](), [src/ida/remote.rs:143-151]()

## HTTP Session Error Management

In HTTP/SSE mode, the `PooledSessionManager` handles errors related to session lifecycle. If a client abandons an SSE stream without a proper `DELETE` call, the `SessionDisconnectRegistry` manages a grace period before cleaning up resources.

*   **Graceful Disconnect**: `disconnect_grace` duration determines how long a session survives after its last stream is dropped [src/server/http_config.rs:55-61]().
*   **Registry Poisoning**: If the internal mutex for session states is poisoned, a warning is logged and the system defaults to a safe (non-cleaning) state [src/server/http_config.rs:187-190]().

Sources: [src/server/http_config.rs:55-61](), [src/server/http_config.rs:178-190]()

---

# Page: Special Features

# Special Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dsc.rs](src/dsc.rs)
- [src/ida/handlers/dscu.rs](src/ida/handlers/dscu.rs)
- [src/ida/handlers/script.rs](src/ida/handlers/script.rs)
- [src/main.rs](src/main.rs)
- [src/server/task.rs](src/server/task.rs)

</details>



This page documents specialized capabilities in ida-mcp that go beyond standard static analysis tools. These features handle scenarios that require extended processing time (dyld_shared_cache loading), custom analysis logic (IDAPython scripting), or asynchronous operation management (background task system).

For information about the standard tool catalog and discovery workflow, see **5.1 Tool Registry and Discovery**. For the tool category organization, see **5.2 Tool Categories**.

---

## Overview

ida-mcp includes three special features that extend its capabilities beyond synchronous IDA Pro operations:

| Feature | Purpose | Key Tools | Typical Duration |
|---------|---------|-----------|------------------|
| **dyld_shared_cache Loading** | Extract and analyze individual modules from Apple's DSC files | `open_dsc`, `task_status` | 2-10 minutes (first time), instant (cached) |
| **IDAPython Scripting** | Execute arbitrary Python code with full IDA API access | `run_script` | Seconds to minutes |
| **Background Task Management** | Track and control long-running asynchronous operations | `task_status`, MCP task protocol | N/A (management layer) |

These features share a common characteristic: they cannot complete synchronously within typical tool call timeouts, requiring special handling for asynchronous execution and progress tracking.

**Sources:** [src/server/mod.rs:71-80](), [src/server/task.rs:1-18]()

---

## dyld_shared_cache Loading

### Problem Statement

Apple's `dyld_shared_cache` files contain multiple frameworks and libraries in a single optimized cache. Standard `open_idb` cannot directly load individual modules from these caches. The `open_dsc` tool addresses this by:

1. Launching `idat` (IDA's batch processor) in a subprocess to extract the module.
2. Creating a `.i64` database for the specific module.
3. Loading additional frameworks for cross-module reference resolution.

This initial extraction can take 2-10 minutes depending on cache size and module complexity.

**Sources:** [src/dsc.rs:7-10](), [src/server/mod.rs:2463-2594]()

### DSC Loading Workflow

```mermaid
flowchart TD
    Client["Client calls open_dsc"]
    Validate["Validate path and parameters<br/>src/server/mod.rs:2479-2489"]
    CheckI64["Check if .i64 exists<br/>src/server/mod.rs:2497"]
    
    FastPath["Fast Path:<br/>open_dsc_i64<br/>src/server/mod.rs:313-360"]
    OpenIdalib["idalib::open_database"]
    IssueToken["Issue close_token if HTTP mode"]
    ReturnDbInfo["Return db_info + frameworks"]
    
    SlowPath["Slow Path:<br/>Create background task"]
    FindIdat["Locate idat binary<br/>crate::dsc::find_idat"]
    WriteScript["Write DSC load script<br/>ida_mcp_dsc_load.py<br/>src/server/mod.rs:2508-2516"]
    CreateTask["TaskRegistry::create_keyed<br/>src/server/mod.rs:2541-2556"]
    SpawnBackground["Spawn tokio task<br/>run_dsc_background<br/>src/server/mod.rs:2581-2584"]
    ReturnTaskId["Return task_id + status:started"]
    
    BgPhase1["Phase 1: Run idat subprocess<br/>src/server/mod.rs:380-416"]
    BgEnv["Set IDA_DYLD_CACHE_MODULE<br/>Remove IDADIR, DYLD_LIBRARY_PATH"]
    BgWait["Wait for idat completion"]
    BgCheckExit["Check exit code + .i64 exists"]
    
    BgPhase2["Phase 2: Open with idalib<br/>src/server/mod.rs:454-466"]
    BgOpen["worker.open i64_str"]
    BgComplete["TaskRegistry::complete<br/>with db_info"]
    
    Client --> Validate
    Validate --> CheckI64
    CheckI64 -->|".i64 exists"| FastPath
    CheckI64 -->|".i64 missing"| SlowPath
    
    FastPath --> OpenIdalib
    OpenIdalib --> IssueToken
    IssueToken --> ReturnDbInfo
    
    SlowPath --> FindIdat
    FindIdat --> WriteScript
    WriteScript --> CreateTask
    CreateTask --> SpawnBackground
    SpawnBackground --> ReturnTaskId
    
    SpawnBackground -.->|"async"| BgPhase1
    BgPhase1 --> BgEnv
    BgEnv --> BgWait
    BgWait --> BgCheckExit
    BgCheckExit -->|"success"| BgPhase2
    BgCheckExit -->|"failure"| BgFail["TaskRegistry::fail"]
    
    BgPhase2 --> BgOpen
    BgOpen --> BgComplete
```

**Fast Path (Cached .i64):**
- The `.i64` database already exists from a previous run.
- `open_dsc_i64` [src/server/mod.rs:313-360]() opens it synchronously via `worker.open`.
- Returns immediately with database info, identical to `open_idb` behavior.

**Slow Path (First-Time Loading):**
- Creates a deduplication key from the output `.i64` path [src/server/mod.rs:2540]().
- `TaskRegistry::create_keyed` prevents concurrent `idat` processes for the same file [src/server/task.rs:153-182]().
- Spawns `run_dsc_background` [src/server/mod.rs:363-488]() as a tokio task.
- Returns task ID immediately, allowing client to poll `task_status`.

**Sources:** [src/server/mod.rs:2463-2594](), [src/server/mod.rs:313-360](), [src/server/mod.rs:363-488](), [src/server/task.rs:153-182]()

### Background Task Execution

```mermaid
sequenceDiagram
    participant Client
    participant IdaMcpServer
    participant TaskRegistry
    participant IdatSubprocess
    participant IdaWorker
    
    Client->>IdaMcpServer: open_dsc(path, arch, module)
    IdaMcpServer->>IdaMcpServer: .i64 not found
    IdaMcpServer->>TaskRegistry: create_keyed(dedup_key)
    TaskRegistry-->>IdaMcpServer: task_id: "dsc-{uuid}"
    IdaMcpServer->>IdaMcpServer: tokio::spawn(run_dsc_background)
    IdaMcpServer-->>Client: {"status": "started", "task_id": "..."}
    
    Note over IdaMcpServer: Background task starts
    IdaMcpServer->>TaskRegistry: update_message("Running idat...")
    IdaMcpServer->>IdatSubprocess: spawn idat with DSC args
    Note over IdatSubprocess: 2-10 minutes
    IdatSubprocess-->>IdaMcpServer: exit code 0, .i64 created
    
    IdaMcpServer->>TaskRegistry: update_message("Opening with idalib...")
    IdaMcpServer->>IdaWorker: open(.i64, dsc=true, frameworks)
    IdaWorker-->>IdaMcpServer: db_info
    IdaMcpServer->>TaskRegistry: complete(task_id, db_info)
    
    Client->>IdaMcpServer: task_status(task_id)
    IdaMcpServer->>TaskRegistry: get(task_id)
    TaskRegistry-->>IdaMcpServer: state {status: Completed, result: db_info}
    IdaMcpServer-->>Client: {"status": "completed", "result": {...}}
```

**Key Implementation Details:**

1. **Subprocess Isolation:** The `idat` subprocess [src/server/mod.rs:389-415]() removes `IDADIR` and `DYLD_LIBRARY_PATH` from its environment to prevent license conflicts when the parent process has `idalib` linked.
2. **Task Deduplication:** `create_keyed` [src/server/task.rs:153-182]() returns the existing task ID if another client already started the same DSC extraction.
3. **Database Auto-Open:** Unlike standard tools, a completed DSC task leaves the database already open in the worker [src/server/mod.rs:454-466]().
4. **Log Capture:** Optional `log_path` parameter [src/server/mod.rs:2518-2535]() captures `idat` output for debugging.

**Sources:** [src/server/mod.rs:363-488](), [src/server/task.rs:153-182](), [src/server/mod.rs:2541-2556]()

### DSC Context and Requirements

The DSC loading system requires specific IDA Pro components and environment setup:

```mermaid
graph TB
    OpenDsc["open_dsc tool"]
    FindIdat["find_idat function<br/>src/dsc.rs"]
    
    subgraph "IDA Installation Requirements"
        IdatBin["idat binary<br/>Batch processor"]
        DscLoader["DSC loader plugin<br/>Bundled with IDA 9.x"]
        DscuPlugin["dscu plugin<br/>DSC utilities"]
    end
    
    subgraph "Environment Variables"
        Idadir["IDADIR<br/>Points to IDA installation"]
        ModuleEnv["IDA_DYLD_CACHE_MODULE<br/>Set by run_dsc_background"]
    end
    
    subgraph "Generated Artifacts"
        LoadScript["ida_mcp_dsc_load.py<br/>Temporary load script"]
        I64Out[".i64 database<br/>Cached output"]
        LogFile["Optional log file"]
    end
    
    OpenDsc --> FindIdat
    FindIdat --> Idadir
    FindIdat --> IdatBin
    
    OpenDsc --> LoadScript
    LoadScript --> ModuleEnv
    ModuleEnv --> IdatBin
    
    IdatBin --> DscLoader
    IdatBin --> DscuPlugin
    
    IdatBin --> I64Out
    IdatBin -.->|"stderr + optional"| LogFile
    
    I64Out -.->|"Fast path next time"| OpenDsc
```

**Path Detection Logic:**
- `find_idat()` searches standard installation paths and the `IDADIR` environment variable [src/dsc.rs:47-95]().
- `dsc_file_type` builds the IDA `-T` loader string based on version [src/dsc.rs:34-41]().

**Sources:** [src/dsc.rs:34-95](), [src/server/mod.rs:2503-2535]()

---

## IDAPython Script Execution

The `run_script` tool provides direct access to IDA Pro's Python interpreter.

### Script Execution Model

```mermaid
flowchart TD
    Client["Client calls run_script"]
    ValidateInput["Validate code XOR file<br/>src/server/mod.rs:2659-2688"]
    ReadFile["Read file if path provided"]
    ParseTimeout["Parse timeout_secs<br/>min 600s"]
    
    SendWorker["Send to IdaWorker<br/>via mpsc channel"]
    MainThread["Main thread receives<br/>ida/worker.rs"]
    
    subgraph "Python Execution (Main Thread)"
        InitCapture["Setup stdout/stderr capture"]
        PyRun["Execute in IDA Python<br/>db.run_python"]
        CaptureOutput["Collect stdout/stderr"]
    end
    
    ReturnResult["Return RunScriptResult<br/>{stdout, stderr, success}"]
    
    Client --> ValidateInput
    ValidateInput -->|"code provided"| ParseTimeout
    ValidateInput -->|"file provided"| ReadFile
    ReadFile --> ParseTimeout
    ParseTimeout --> SendWorker
    
    SendWorker --> MainThread
    MainThread --> InitCapture
    InitCapture --> PyRun
    PyRun --> CaptureOutput
    CaptureOutput --> ReturnResult
```

**Input Validation:**
- Mutually exclusive: either `code` or `file` must be provided [src/server/mod.rs:2659-2688]().
- `handle_run_script` in [src/ida/handlers/script.rs:46-104]() manages the execution within the `idalib` context, capturing `stdout`, `stderr`, and classifying errors using `classify_python_error` [src/ida/handlers/script.rs:23-44]().

**Sources:** [src/server/mod.rs:2646-2696](), [src/ida/handlers/script.rs:23-104]()

---

## Background Task Management

### TaskRegistry Architecture

The `TaskRegistry` [src/server/task.rs:133-135]() provides a thread-safe registry for tracking asynchronous operations.

```mermaid
graph TB
    subgraph "TaskRegistry (Arc<Mutex<HashMap<String, TaskEntry>>>)"
        Tasks["TaskEntry Map<br/>task_id -> TaskEntry"]
    end
    
    subgraph "TaskState Fields"
        Id["id: String"]
        Status["status: TaskStatus<br/>{Running, Completed, Failed, Cancelled}"]
        Message["message: String"]
        Result["result: Option<Value>"]
        CreatedAt["created_at: Instant"]
        CreatedIso["created_at_iso: String"]
    end
    
    subgraph "TaskEntry Internal"
        Handle["handle: Option<JoinHandle>"]
        Token["cancel_token: Option<CancellationToken>"]
    end
    
    Tasks --> TaskState
    Tasks --> TaskEntry
    TaskEntry --> Handle
    TaskEntry --> Token
```

**Key Implementation Details:**
1. **Keyed Creation:** `create_keyed` prevents duplicate tasks for the same logical operation [src/server/task.rs:153-182]().
2. **Handle Management:** `TaskEntry` owns the `JoinHandle` and `CancellationToken` [src/server/task.rs:47-51]().
3. **Pruning:** The registry automatically prunes terminal tasks when the cap (256) is reached [src/server/task.rs:15, 204]().

**Sources:** [src/server/task.rs:1-224]()

### MCP Task Protocol Integration

ida-mcp implements the native MCP task protocol (SEP-1686) via `ServerHandler` methods in `src/server/mod.rs`.

| MCP Method | ida-mcp Handler | Behavior |
|------------|----------------|----------|
| `tasks/create` | `enqueue_task` [src/server/mod.rs:2891-2934]() | Spawns a tool as a background task. |
| `tasks/list` | `list_tasks` [src/server/mod.rs:2936-2952]() | Returns all registered tasks. |
| `tasks/get` | `get_task_info` [src/server/mod.rs:2954-2964]() | Returns current status/metadata. |
| `tasks/result` | `get_task_result` [src/server/mod.rs:2966-2993]() | Returns the final JSON payload. |
| `tasks/cancel` | `cancel_task` [src/server/mod.rs:2995-3009]() | Triggers task cancellation. |

**Status Mapping:**
`TaskStatus` values are mapped to protocol-standard strings: `working`, `completed`, `failed`, or `cancelled` [src/server/mod.rs:2860-2866]().

**Sources:** [src/server/mod.rs:2860-3009](), [src/server/task.rs:21-27]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTING.md](docs/TESTING.md)
- [justfile](justfile)
- [test/justfile](test/justfile)

</details>



This page provides a guide for developers contributing to or extending `ida-mcp`. It covers the development environment setup, automated workflows via `justfile`, code quality tools, and common development tasks. For detailed information on testing infrastructure, see [Testing](#6.1). For the release and distribution workflow, see [Release Process](#6.2). For project-level configuration files, see [Project Configuration](#6.3).

## Development Environment Setup

**Prerequisites**:
- Rust toolchain (stable channel)
- IDA Pro 9.2+ with valid license
- `IDADIR` environment variable set to IDA installation path [justfile:17, 25]()
- [just](https://github.com/casey/just) command runner (optional but recommended)
- Git for version control

**Initial Setup**:
```bash
# Clone repository
git clone https://github.com/blacktop/ida-mcp-rs.git
cd ida-mcp-rs

# Set IDADIR (macOS example)
export IDADIR="/Applications/IDA Professional 9.4.app/Contents/MacOS"

# Build debug binary
just build
# or: cargo build

# Run tests
just test
```

The `IDADIR` variable is required at **build time** because the build system configures linker paths to the IDA SDK. On macOS, RPATH is embedded into the binary. On Linux/Windows, see [Runtime Library Resolution](#4.4) for additional configuration.

Sources: [justfile:1-180](), [docs/TESTING.md:1-57]()

## Automation with Just

The `justfile` provides task automation for common development workflows. It acts as a central entry point for building, testing, releasing, and maintaining code quality.

### Development Cycle Workflow

```mermaid
graph LR
    subgraph "CodeChanges"
        [EditSourceFiles]
    end
    
    subgraph "QualityChecks"
        [cargo_fmt]
        [cargo_clippy]
        [cargo_test]
    end
    
    subgraph "BuildSpace"
        [just_build]
        [just_release]
    end
    
    subgraph "IntegrationTesting"
        [just_test_stdio]
        [just_test_http]
    end
    
    subgraph "VersionControl"
        [git_commit]
        [git_push]
        [just_bump]
    end
    
    [EditSourceFiles] --> [cargo_fmt]
    [cargo_fmt] --> [cargo_clippy]
    [cargo_clippy] --> [cargo_test]
    [cargo_test] --> [just_build]
    [just_build] --> [just_test_stdio]
    [just_test_stdio] --> [just_test_http]
    [just_test_http] --> [git_commit]
    [git_commit] --> [git_push]
    [git_push] --> [just_bump]
    [just_bump] --> [just_release]
```

**Common Development Loop**:
1. **Edit code** → `just check` (format + lint + unit tests)
2. **Build debug** → `just build` [justfile:8-9]()
3. **Run integration tests** → `just test` [justfile:138-139]() and `just test-http` [justfile:146-147]()
4. **Commit changes** → `git commit`

Sources: [justfile:1-200]()

### Just Recipe Reference

The `justfile` defines the following recipes:

| Recipe | Command | Purpose | Dependencies |
|--------|---------|---------|--------------|
| `default` | `just --list` | Show available recipes | None |
| `build` | `cargo build` | Build debug binary | None |
| `release` | `cargo build --release` | Build release binary | None |
| `test` | `test/` suite | Run stdio JSONL test | `build` |
| `test-http` | `test/` suite | Run HTTP/SSE test | `build` |
| `test-decompile`| `test/` suite | Verify Hex-Rays license/SDK | `build` |
| `cargo-test` | `cargo test` | Run unit tests | None |
| `prerelease` | Multi-step | Build + release + Homebrew beta | `update-beta-cask` |
| `release-sync` | Script | Sync Scoop, NUR, and Casks | `release-fetch-checksums` |

Sources: [justfile:4-136](), [test/justfile:1-180]()

## Build Commands

### Debug Build
```bash
just build
```
Invokes `cargo build` to create a debug binary at `target/debug/ida-mcp` [justfile:9]().

### Release Build
```bash
just release
```
Invokes `cargo build --release` to create an optimized binary at `target/release/ida-mcp` [justfile:13]().

### Build with Specific IDA Version
```bash
just release-against 9.4
```
The `release-against` recipe allows building against a specific IDA installation by setting `IDADIR` dynamically [justfile:16-17]().

Sources: [justfile:8-17]()

## Testing Commands

### Integration Tests

The project includes multiple integration test suites that exercise the MCP server with real IDA operations:

**Stdio Test** [justfile:138-139]():
```bash
just test
```
Runs the stdio JSONL integration test. It uses `test/payloads/mini.jsonl` to simulate client requests [test/justfile:71]().

**HTTP Test** [justfile:146-147]():
```bash
just test-http
```
Runs the HTTP/SSE integration test, verifying protocol versions `2024-11-05` and `2025-11-25` [test/justfile:163]().

**Recovery and Pool Tests**:
- `just test-http-recovery`: Tests close-ownership recovery [justfile:150-151]().
- `just test-pool`: Tests worker-pool concurrency [justfile:153-154]().
- `just test-pool-crash`: Verifies crash containment [justfile:157-158]().

**Unit Tests** [docs/TESTING.md:49-52]():
```bash
just cargo-test
```
Runs Rust unit tests for `src/dsc.rs` and `src/server/task.rs`. These do not require IDA.

### Test Fixture System

Integration tests use `test/fixtures/mini.c` [test/justfile:5](), a minimal C program. The `test-bootstrap` recipe [test/justfile:21-47]() creates a deterministic `.i64` fixture to avoid waiting for auto-analysis during every test run.

Sources: [justfile:138-180](), [test/justfile:1-100](), [docs/TESTING.md:1-57]()

## Code Quality Commands

### Formatting and Linting
```bash
cargo fmt --all
cargo clippy -- -D warnings
```
Developers should ensure code is formatted and linted before submission. The CI pipeline enforces these checks.

## Development Task Relationships

```mermaid
graph TB
    subgraph "CodeSpace"
        [src/main.rs]
        [src/server/mod.rs]
        [test/fixtures/mini.c]
    end
    
    subgraph "VerificationActions"
        [just_test]
        [just_test_http]
        [just_test_decompile]
    end
    
    subgraph "BuildOutputs"
        [target_debug_ida_mcp]
        [target_release_ida_mcp]
    end
    
    subgraph "ReleaseActions"
        [just_prerelease]
        [just_release_sync]
    end
    
    [src/main.rs] --> [target_debug_ida_mcp]
    [src/server/mod.rs] --> [target_debug_ida_mcp]
    
    [target_debug_ida_mcp] --> [just_test]
    [target_debug_ida_mcp] --> [just_test_http]
    
    [test/fixtures/mini.c] --> [just_test]
    
    [just_test] --> [just_prerelease]
    [just_test_http] --> [just_prerelease]
    
    [target_release_ida_mcp] --> [just_release_sync]
```

**Key Relationships**:
- **`just build`** is a prerequisite for all integration tests [justfile:138, 146]().
- **`test-bootstrap`** generates the `mini.i64` used by advanced tests like `test-decompile` [test/justfile:21, 99]().
- **`release-fetch-checksums`** is required before syncing Scoop or Homebrew manifests [justfile:105, 116, 128]().

Sources: [justfile:1-180](), [test/justfile:1-180]()

## Environment Variables for Development

| Variable | Purpose | Example |
|----------|---------|---------|
| `IDADIR` | IDA installation path | `/Applications/IDA Professional 9.4.app/Contents/MacOS` |
| `SERVER_BIN` | Path to binary under test | `../target/debug/ida-mcp` |
| `RUST_LOG` | Logging level | `ida_mcp=trace` |
| `MCP_PROTOCOL_VERSION` | Test specific MCP version | `2025-11-25` |

Sources: [test/justfile:9-10, 166]()

## Debugging Tips

### Enable Trace Logging
```bash
RUST_LOG=ida_mcp=trace ./target/debug/ida-mcp serve
```
Integration tests automatically enable trace logging to capture detailed execution flow [test/justfile:10, 71]().

### Debug Integration Tests
To debug a specific test failure, navigate to the `test/` directory and run the relevant shell script or `just` recipe with verbose logging:
```bash
cd test
RUST_LOG=ida_mcp=trace SERVER_BIN=../target/debug/ida-mcp ./http_integration.sh
```

Sources: [justfile:139](), [test/justfile:46, 71]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTING.md](docs/TESTING.md)
- [justfile](justfile)
- [test/README.md](test/README.md)
- [test/http_integration.sh](test/http_integration.sh)
- [test/justfile](test/justfile)

</details>



This page documents the testing infrastructure for `ida-mcp`, including integration tests (which require IDA Pro) and unit tests (which do not). The testing system validates MCP protocol compliance, tool functionality, transport layers, and background task management.

For information about the build system and compilation, see [Build System Overview](). For details about the release CI/CD pipeline, see [Release Process]().

---

## Test Infrastructure Overview

`ida-mcp` uses a two-tier testing strategy: **integration tests** that validate end-to-end functionality with IDA Pro, and **unit tests** that validate isolated components without IDA dependencies. All tests are orchestrated through `justfile` commands.

### Prerequisites

Integration tests require:
- IDA Pro 9.2+ with a valid license [docs/TESTING.md:14-14]().
- Compiled binary: `cargo build` [docs/TESTING.md:14-14]().
- `IDADIR` environment variable set (for locating IDA libraries).
- Platform-specific library paths (`DYLD_LIBRARY_PATH` on macOS, `LD_LIBRARY_PATH` on Linux).
- `curl` and `jq` for HTTP and elicitation tests [test/README.md:7-8]().

Unit tests have no IDA dependency and can run with `just cargo-test` [docs/TESTING.md:11-11]().

### Test Fixture System

All integration tests use the same test fixture: [`test/fixtures/mini.c`](test/fixtures/mini.c:1-51)(), a minimal C program compiled into a Mach-O binary [docs/TESTING.md:55-55](). This fixture contains:
- A small `main` function.
- An `interesting_function` that is intentionally easy to search for.
- Minimal binary size for fast test execution.

Tests invoke `open_idb` with the raw binary path. IDA auto-analyzes the binary and writes an `.i64` database alongside it [docs/TESTING.md:56-57]().

**Sources:** [`docs/TESTING.md:47-57`](), [`test/README.md:1-17`](), [`test/justfile:3-8`]()

---

## Test Commands

All test execution is managed through `justfile` recipes, which handle environment setup and binary paths:

| Command | Purpose | Prerequisites |
|---------|---------|---------------|
| `just test` | Stdio JSONL integration test [justfile:138-139]() | IDA Pro, compiled binary |
| `just test-http` | HTTP/SSE integration test [justfile:146-147]() | IDA Pro, compiled binary |
| `just test-script` | IDAPython script execution [docs/TESTING.md:8-8]() | IDA Pro, compiled binary |
| `just test-dsc <path>` | DSC background loading [justfile:179-180]() | IDA Pro, compiled binary, real DSC file |
| `just test-elicitation`| Background task elicitation [justfile:182-183]() | IDA Pro, compiled binary |
| `just cargo-test` | Unit tests [docs/TESTING.md:11-11]() | None (no IDA required) |

**Sources:** [`docs/TESTING.md:3-12`](), [`justfile:137-183`](), [`test/justfile:1-174`]()

---

## Integration Test Types

### Stdio Integration Test

The stdio test (`just test`) validates the primary MCP protocol transport mode, exercising the JSON-RPC over stdin/stdout channel. This is the default transport used by AI agents like Claude and Cursor.

#### Test Implementation

The test script ([`test/justfile:50-95`]()) performs the following:
1. **Fixture Check:** Ensures `fixtures/mini` is compiled [test/justfile:50-50]().
2. **Lock Cleanup:** Detects and removes stale `.imcp` lock files [test/justfile:58-67]().
3. **Execution:** Pipes `test/payloads/mini.jsonl` into the server and captures output [test/justfile:71-71]().
4. **Validation:** Checks for expected JSON-RPC error counts and ensures `open_idb` and `close_idb` completed successfully [test/justfile:76-92]().

#### Test Coverage

**Protocol Layer:**
- MCP handshake (`initialize` / `notifications/initialized`)
- Tool discovery (`tool_catalog`, `tool_help`)

**Database Operations:**
- `open_idb` — opens raw binary, triggers auto-analysis [docs/TESTING.md:21-21]().
- `close_idb` — releases database locks [docs/TESTING.md:21-21]().
- `idb_meta` and `analysis_status` [docs/TESTING.md:21-21]().

**Analysis Tools:**
- `list_functions`, `resolve_function`, `disasm_by_name`, `find_insns`, `find_insn_operands` [docs/TESTING.md:22-22]().

**Editing Tools:**
- `set_comments`, `rename`, `patch`, `patch_asm` [docs/TESTING.md:23-23]().

**Type System:**
- `declare_type`, `apply_types`, `infer_types`, `stack_frame`, `declare_stack`, `delete_stack` [docs/TESTING.md:24-24]().

**Metadata Tools:**
- `segments`, `strings`, `imports`, `exports`, `structs`, `xrefs_to_field`, `search_structs` [docs/TESTING.md:25-25]().

**Sources:** [`docs/TESTING.md:18-25`](), [`test/justfile:50-95`]()

---

### HTTP/SSE Integration Test

The HTTP test (`just test-http`) validates the multi-client HTTP transport with Server-Sent Events (SSE). This mode supports concurrent connections and requires session management.

#### Test Implementation

The test is implemented as a bash script ([`test/http_integration.sh`](test/http_integration.sh:1-153)()) that:

1. **Launches Server:** Spawns `ida-mcp serve-http` with `--bind` and `--allow-origin` CORS configuration [test/http_integration.sh:36-53]().
2. **Establishes Session:** Sends `initialize` request, extracts `Mcp-Session-Id` header from response [test/http_integration.sh:57-83]().
3. **Session Lifecycle:** Sends `notifications/initialized` with session ID [test/http_integration.sh:86-90]().
4. **Tool Discovery:** Calls `tools/list`, validates presence of core tools (`open_idb`, `xrefs_to`, `recent_operations`) [test/http_integration.sh:93-112]().
5. **Database Operations:** Opens test fixture, verifies function list contains `interesting_function` [test/http_integration.sh:115-137]().
6. **Close Token Validation:** Extracts `close_token` from `open_idb` response, uses it in `close_idb` call [test/http_integration.sh:139-150]().

#### Session Management Flow

```mermaid
sequenceDiagram
    participant T as "test/http_integration.sh"
    participant S as "HttpServer (Axum)"
    participant I as "IdaWorker (Main Thread)"

    T->>S: "POST / (initialize)"
    S-->>T: "200 + Mcp-Session-Id header"
    Note over T: "Extract session_id"
    
    T->>S: "POST / (notifications/initialized)<br/>Header: Mcp-Session-Id"
    S-->>T: "200"
    
    T->>S: "POST / (tools/list)<br/>Header: Mcp-Session-Id"
    S-->>T: "tools array (60+ tools)"
    Note over T: "Validate open_idb, xrefs_to present"
    
    T->>S: "POST / (tools/call open_idb)<br/>Header: Mcp-Session-Id"
    S->>I: "mpsc::Sender::send(ToolCall)"
    I-->>S: "Database opened"
    S-->>T: "function_count + close_token"
    Note over T: "Extract close_token"
    
    T->>S: "POST / (tools/call close_idb)<br/>Header: Mcp-Session-Id<br/>Args: close_token"
    S->>I: "mpsc::Sender::send(ToolCall)"
    I-->>S: "Database closed"
    S-->>T: "200"
```

**Sources:** [`docs/TESTING.md:27-31`](), [`test/http_integration.sh:1-153`](), [`test/justfile:142-170`]()

---

### Script Execution Test

The script test (`just test-script`) validates IDAPython script execution via the `run_script` tool.

#### Test Coverage

The test validates:
- **Inline Python Execution:** Executes Python code provided as a string and captures `stdout`/`stderr` [docs/TESTING.md:33-34]().
- **Error Handling:** Triggers a Python division-by-zero exception and verifies error reporting [docs/TESTING.md:35-35]().
- **File-Based Execution:** Loads and executes `.py` files from the filesystem [docs/TESTING.md:36-36]().

**Sources:** [`docs/TESTING.md:32-36`](), [`justfile:176-177`]()

---

### Background Task & DSC Loading Tests

#### Elicitation Test (`just test-elicitation`)
- Creates a sparse Mach-O fixture > 50 MiB [docs/TESTING.md:39-39]().
- Verifies `open_idb(auto_analyse=true)` routes analysis to a background task when the client lacks elicitation capabilities [docs/TESTING.md:40-40]().
- Verifies elicitation-capable clients receive `elicitation/create` and return an `analysis_task_id` [docs/TESTING.md:41-41]().

#### DSC Test (`just test-dsc`)
- Tests the native IDA 9.4 `dscu` path for Apple `dyld_shared_cache` files [docs/TESTING.md:45-45]().
- Polls `task_status` until completion and verifies the database is usable [docs/TESTING.md:46-47]().

**Sources:** [`docs/TESTING.md:38-48`](), [`justfile:179-183`]()

---

## Unit Tests

Unit tests validate isolated components without requiring IDA Pro. These tests run via `just cargo-test`.

### Unit Test Architecture

```mermaid
graph TB
    subgraph "Unit Test Modules"
        DscTests["src/dsc.rs<br/>#[cfg(test)]"]
        TaskTests["src/server/task.rs<br/>#[cfg(test)]"]
    end
    
    subgraph "Logic Under Test"
        DscLogic["DSC Metadata Detection<br/>idat argument generation<br/>Python string escaping"]
        TaskLogic["TaskRegistry Lifecycle<br/>Task Deduplication<br/>ISO Timestamp formatting"]
    end
    
    DscTests --> DscLogic
    TaskTests --> TaskLogic
    
    subgraph "Code Entities"
        DscFunc["detect_shared_cache_file_type()<br/>escape_python_string()"]
        TaskFunc["TaskRegistry::new()<br/>TaskStatus::to_iso_string()"]
    end

    DscLogic --> DscFunc
    TaskLogic --> TaskFunc
```

**Sources:** [`docs/TESTING.md:49-52`](), [`src/dsc.rs:1-100`](), [`src/server/task.rs:1-100`]()

---

## Test Execution Flow

The following diagram illustrates the interaction between the test runners and the server components:

```mermaid
graph LR
    subgraph "Test Runners"
        J["justfile"]
        HIS["test/http_integration.sh"]
        MJ["test/payloads/mini.jsonl"]
    end

    subgraph "ida-mcp Binary"
        TR["Transport Layer<br/>(Stdio/HttpServer)"]
        IMS["IdaMcpServer"]
        IW["IdaWorker<br/>(Main Thread)"]
    end

    subgraph "IDA Pro"
        IL["idalib"]
        IF["mini.i64 / mini.imcp"]
    end

    J --> HIS
    J --> MJ
    HIS --> TR
    MJ --> TR
    TR --> IMS
    IMS --> IW
    IW --> IL
    IL --> IF
```

**Key Data Flows:**
- **Stdio:** JSONL payloads from `test/payloads/` are piped to `stdin` [test/justfile:71-71]().
- **HTTP:** `curl` commands send JSON-RPC to the `HttpServer` [test/http_integration.sh:115-137]().
- **Locking:** The `test-bootstrap` recipe manages `mini.imcp` to ensure deterministic state [test/justfile:21-47]().

**Sources:** [`test/justfile:1-174`](), [`test/http_integration.sh:1-153`](), [`justfile:137-183`]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.rs](build.rs)
- [ci.just](ci.just)
- [justfile](justfile)
- [scripts/gen-scoop-manifest.py](scripts/gen-scoop-manifest.py)
- [test/justfile](test/justfile)

</details>



This document describes the release workflow for `ida-mcp-rs`, including version management, CI/CD automation, and distribution channels. The release process follows a dual-track approach: automated prerelease builds for rapid iteration and semi-automated stable releases with quality gates across multiple package managers (Homebrew, Scoop, NUR).

For information about installing releases, see [Installation](#2.1). For details on the build system mechanics, see [Building from Source](#4).

## Overview

The release process consists of three main phases:

1.  **Version Management**: Using `svu` (Semantic Version Util) to determine the next version and creating Git tags.
2.  **CI/CD Pipeline**: GitHub Actions builds for Linux (x86_64/ARM64), macOS (x86_64/ARM64), and Windows (x86_64/ARM64) on tag push.
3.  **Distribution Sync**: Artifact packaging, checksum generation, and downstream repository updates (Homebrew tap, Scoop bucket, Nix User Repository).

## Version Bumping

Version bumping is handled through the `svu` tool and automated via `just` recipes. The project uses semantic versioning (`MAJOR.MINOR.PATCH`).

**Sources:** [justfile:23](), [justfile:40](), [justfile:49]()

### Versioning Logic
The version is primarily defined in `Cargo.toml`. Release scripts extract this version using `grep` and `sed` to drive artifact naming and release metadata [justfile:23-24]().

## CI/CD Pipeline Architecture

The CI/CD pipeline defined in [.github/workflows/build.yml]() runs parallel build jobs for each platform. The release job only executes when a tag matching `v*` is pushed and does not contain prerelease identifiers unless explicitly intended.

```mermaid
graph TB
    subgraph "Triggers"
        Tag["Tag push (v*)"]
    end
    
    subgraph "Parallel Build Matrix"
        Linux_x64["Linux x86_64<br/>ubuntu-24.04"]
        Linux_ARM["Linux arm64<br/>ubuntu-24.04-arm"]
        Mac_x64["macOS x86_64<br/>macos-15-intel"]
        Mac_ARM["macOS arm64<br/>macos-15"]
        Win_x64["Windows x86_64<br/>windows-2025"]
        Win_ARM["Windows arm64<br/>windows-2025<br/>target: aarch64"]
    end
    
    subgraph "Build Process (Common)"
        Checkout["Checkout + Submodules"]
        Rust["Install Rust stable"]
        Build["cargo build --release --locked"]
    end

    subgraph "Release Job"
        Artifacts["Download All Artifacts"]
        JustPkg["just ci-package-artifacts"]
        JustSum["just ci-generate-checksums"]
        GHRelease["softprops/action-gh-release"]
    end
    
    Tag --> Linux_x64 & Linux_ARM & Mac_x64 & Mac_ARM & Win_x64 & Win_ARM
    Linux_x64 --> Checkout
    Win_ARM --> Rust
    Rust --> Build
    Build --> Artifacts
    Artifacts --> JustPkg
    JustPkg --> JustSum
    JustSum --> GHRelease
```
**Diagram: GitHub Actions CI/CD Pipeline**
**Sources:** [.github/workflows/build.yml:17-63](), [.github/workflows/build.yml:107-134]()

### Build Job Details

#### Linux Build (x86_64 & ARM64)
- **Runner**: `ubuntu-24.04` and `ubuntu-24.04-arm`.
- **IDADIR**: `/opt/idapro-9.4` [.github/workflows/build.yml:24]().
- **Artifact**: `target/release/ida-mcp`.

#### macOS Build (x86_64 & ARM64)
- **Runner**: `macos-15-intel` and `macos-15`.
- **IDADIR**: `/Applications/IDA Professional 9.4.app/Contents/MacOS` [.github/workflows/build.yml:38]().
- **Artifact**: `target/release/ida-mcp` with embedded RPATHs for runtime library discovery [build.rs:34-90]().

#### Windows Build (x86_64 & ARM64)
- **Runner**: `windows-2025`.
- **Prerequisites**: LLVM 20 installation via `KyleMayes/install-llvm-action` for `autocxx` FFI generation [.github/workflows/build.yml:67-70]().
- **IDADIR**: `C:\Program Files\IDA Professional 9.4` [.github/workflows/build.yml:52]().
- **Artifact**: `ida-mcp.exe`.

## Artifact Packaging and Checksums

Packaging is centralized in `ci.just` to ensure consistency between CI and local release runs.

### Package Types
| Platform | Format | Contents |
| :--- | :--- | :--- |
| **Linux** | `.tar.gz` | Wrapper script (`ida-mcp`), binary (`ida-mcp-bin`), README, LICENSE [ci.just:18-65]() |
| **macOS** | `.tar.gz` | Binary, README, LICENSE [ci.just:9-16]() |
| **Windows** | `.zip` | Binary, README, LICENSE [ci.just:67-74]() |

### Linux Wrapper Script
The Linux package includes a shell wrapper that automatically sets `LD_LIBRARY_PATH` to find IDA libraries in standard locations like `~/ida-pro-9.4` or `/opt/idapro-9.4`, and handles Snap strict confinement by setting `IDAUSR` [ci.just:41-56]().

### Checksums
The `generate-checksums` recipe uses `shasum -a 256` to create a `checksums.txt` file containing hashes for all platform archives [ci.just:83-87]().

## Distribution Sync (Post-Release)

Once the GitHub release is created, the `release-sync` recipe automates the update of downstream package managers.

```mermaid
graph LR
    subgraph "GitHub Release"
        Release["vX.Y.Z Assets"]
        Sums["checksums.txt"]
    end

    subgraph "Sync Logic (just release-sync)"
        Fetch["just release-fetch-checksums"]
        Cask["just publish-cask"]
        Scoop["just publish-scoop"]
        NUR["just publish-nur"]
    end

    subgraph "Downstream Repos"
        BrewTap["blacktop/homebrew-tap"]
        ScoopBuck["blacktop/scoop-bucket"]
        NixRepo["Nix User Repository (NUR)"]
    end

    Release --> Fetch
    Fetch --> Cask & Scoop & NUR
    Cask --> BrewTap
    Scoop --> ScoopBuck
    NUR --> NixRepo
```
**Diagram: Post-Release Distribution Flow**
**Sources:** [justfile:120-135](), [ci.just:89-188]()

### Homebrew Tap
Updates `Casks/ida-mcp.rb`. The process involves downloading the new release checksums and updating the Ruby formula with the new version and SHA256 hashes [justfile:46-51](), [ci.just:89-98]().

### Scoop (Windows)
The `publish-scoop` recipe triggers `scripts/gen-scoop-manifest.py` [ci.just:114-116]().
- **Auto-detection**: The generated manifest includes a `post_install` PowerShell script that searches standard paths (e.g., `C:\Program Files\IDA Professional 9.4`) for `idalib.dll` and sets the `IDADIR` environment variable and `PATH` automatically [scripts/gen-scoop-manifest.py:45-73]().

### Nix User Repository (NUR)
The `publish-nur` recipe generates a `ida-mcp-default.nix` file. It converts SHA256 hashes to Nix SRI format using `nix_sri()` [ci.just:151-153]() and populates a platform-specific URL/hash mapping for `x86_64-linux`, `aarch64-linux`, `x86_64-darwin`, and `aarch64-darwin` [ci.just:172-188]().

## Release Tracks

### Prerelease Track
- **Trigger**: `just prerelease ida_version="9.4"` [justfile:20]().
- **Target**: Local macOS ARM64 build.
- **Action**: Creates a GitHub release tagged as `--prerelease` and updates the beta cask `ida-mcp@beta` [justfile:29-34]().

### Stable Track
- **Trigger**: Pushing a standard `v*` tag (e.g., `v0.1.0`).
- **Target**: All matrix platforms in GitHub Actions.
- **Action**: Full distribution sync via `just release-sync` [justfile:120]().

## Verification Checklist
1.  **Build**: `cargo build --release` [justfile:12]().
2.  **Test**: `just test` (Stdio) and `just test-http` (SSE) [justfile:138-147]().
3.  **Decompile Test**: `just test-decompile` to verify Hex-Rays SDK compatibility [justfile:142](), [test/justfile:99-102]().
4.  **License Test**: `just test-license` to verify IDA Pro license health [test/justfile:105-139]().

**Sources:** [justfile:138-155](), [test/justfile:49-139]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.gitignore](.gitignore)
- [.rustfmt.toml](.rustfmt.toml)
- [LICENSE](LICENSE)

</details>



This document covers project-level configuration files that control build behavior, version control, and licensing for `ida-mcp`. These files establish foundational settings that affect all developers working with the codebase, particularly regarding the complex linking requirements of IDA Pro integration.

## Overview

The `ida-mcp` project uses three primary configuration files to manage its environment:

| File | Purpose | Scope |
|------|---------|-------|
| `.cargo/config.toml` | Platform-specific linker flags and target overrides | Build time |
| `.gitignore` | Version control exclusions for artifacts and SDKs | Development |
| `LICENSE` | MIT license terms | Distribution |
| `.rustfmt.toml` | Code formatting standards (Edition 2024) | Development |

## Cargo Linker Configuration

The [.cargo/config.toml:1-16]() file configures platform-specific linker behavior to resolve symbol duplication issues arising from the C++ FFI layer. This is critical because `idalib-sys` (the underlying binding crate) has duplicate symbol definitions between `autocxx`-generated code and manual C++ wrapper files [.cargo/config.toml:2-3]().

### Symbol Duplication Resolution

The build process involves two distinct C++ interop paths that may define identical symbols. The configuration suppresses these errors with platform-specific flags to allow successful linking.

**Linker Configuration Architecture**

```mermaid
graph TB
    subgraph "CodeEntities"
        ["autocxx_gen"]
        ["manual_cpp_wrappers"]
    end
    
    subgraph "LinkerFlags"
        ["FORCE:MULTIPLE"]
        ["allow-multiple-definition"]
    end
    
    subgraph "Targets"
        ["x86_64-pc-windows-msvc"]
        ["aarch64-pc-windows-msvc"]
        ["x86_64-unknown-linux-gnu"]
        ["aarch64-unknown-linux-gnu"]
    end

    ["autocxx_gen"] --> ["CargoConfig"]
    ["manual_cpp_wrappers"] --> ["CargoConfig"]
    
    ["CargoConfig"] -.-> ["Targets"]
    
    ["x86_64-pc-windows-msvc"] --> ["FORCE:MULTIPLE"]
    ["aarch64-pc-windows-msvc"] --> ["FORCE:MULTIPLE"]
    ["x86_64-unknown-linux-gnu"] --> ["allow-multiple-definition"]
    ["aarch64-unknown-linux-gnu"] --> ["allow-multiple-definition"]
```
Sources: [.cargo/config.toml:1-16]()

### Target-Specific Rustflags

The configuration covers both x86_64 and ARM64 architectures for Windows and Linux:

*   **Windows (MSVC)**: For both `x86_64` and `aarch64` targets, the linker is passed `/FORCE:MULTIPLE` [.cargo/config.toml:6,9](). This tells the MSVC linker to create a valid executable even if a symbol is defined more than once.
*   **Linux (GNU)**: For both `x86_64` and `aarch64` targets, the linker is passed `-Wl,--allow-multiple-definition` [.cargo/config.toml:12,15](). The `-Wl` prefix passes the following flag directly to the GNU linker (`ld`).

## Version Control Configuration

The [.gitignore:1-28]() file excludes build artifacts, IDE metadata, and proprietary SDK files from the repository.

### Exclusion Categories

| Category | Patterns | Rationale |
|:---|:---|:---|
| **Cargo Artifacts** | `target`, `debug` | Compiled binaries and intermediate objects [.gitignore:3-4]() |
| **Debug Info** | `*.pdb` | Windows-specific MSVC debugging symbols [.gitignore:10]() |
| **Testing** | `**/mutants.out*/` | Data generated by `cargo-mutants` testing [.gitignore:14]() |
| **Local SDK** | `sdk/` | The IDA Pro SDK, which contains proprietary headers/libs [.gitignore:24]() |
| **Distribution** | `dist/` | Final release archives for deployment [.gitignore:27]() |

**Git Exclusion Mapping**

```mermaid
graph LR
    subgraph "FileSystem"
        ["target/"]
        ["sdk/"]
        ["dist/"]
        ["mutants.out/"]
        ["dot_idea/"]
    end

    subgraph "GitStatus"
        ["Ignored"]
    end

    ["target/"] -- "Cargo Build" --> ["Ignored"]
    ["sdk/"] -- "Proprietary SDK" --> ["Ignored"]
    ["dist/"] -- "Release Assets" --> ["Ignored"]
    ["mutants.out/"] -- "Mutation Testing" --> ["Ignored"]
    ["dot_idea/"] -- "JetBrains Metadata" --> ["Ignored"]
```
Sources: [.gitignore:1-28]()

## Code Formatting

The project enforces strict formatting via [.rustfmt.toml:1-5]().
*   **Edition**: Uses Rust `2024` edition [.rustfmt.toml:1]().
*   **Style**: Adheres to `2021` style edition [.rustfmt.toml:2]().
*   **Constraints**: `max_width` is set to `100` characters [.rustfmt.toml:4](), and `newline_style` is forced to `Unix` [.rustfmt.toml:3]().

## License

The project is licensed under the **MIT License** [.LICENSE:1]().

### Terms and Conditions
*   **Permissions**: Grants free use, copying, modification, merging, publication, and distribution, including the right to sell the software [.LICENSE:5-9]().
*   **Requirement**: The copyright notice (Copyright (c) 2026 blacktop) and the permission notice must be included in all copies or substantial portions of the software [.LICENSE:10-13]().
*   **Disclaimer**: The software is provided "AS IS", without warranty of any kind, and the authors are not liable for any claims or damages [.LICENSE:15-21]().

Sources: [LICENSE:1-22]()

---

# Page: Operational Modes

# Operational Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRANSPORTS.md](docs/TRANSPORTS.md)
- [src/main.rs](src/main.rs)
- [src/server/task.rs](src/server/task.rs)
- [test/http_observability.sh](test/http_observability.sh)

</details>



## Purpose and Scope

This document describes the three operational modes of `ida-mcp`: **Stdio**, **HTTP/SSE**, and **Probe**. These modes determine how the server communicates with clients and whether it operates as a persistent server or a one-shot CLI tool. Each mode has distinct architectural characteristics, threading models, and use cases.

For detailed information about each mode's operation, see:
- [Stdio Mode](#7.1) — Single-client design for AI agents.
- [HTTP/SSE Mode](#7.2) — Multi-client support with worker pooling and session management.
- [Probe Mode](#7.3) — CLI-based debugging and direct library testing.

For information about the underlying concurrency architecture shared by server modes, see [Concurrency and Threading Model](#3.4).

---

## Command-Line Interface

The operational mode is selected via the `Command` enum defined in [src/main.rs:56-67](). The application parses CLI arguments using `clap` and dispatches to one of three command handlers:

```mermaid
graph TB
    CLI["main()<br/>[src/main.rs:205-235]()"]
    Parse["Cli::parse()<br/>clap Parser"]
    
    Serve["Command::Serve<br/>(Default)"]
    ServeHttp["Command::ServeHttp<br/>serve-http"]
    Probe["Command::Probe<br/>probe"]
    Worker["Command::Worker<br/>(Internal Pool Worker)"]
    
    RunServer["run_server()<br/>[src/main.rs:269-350]()"]
    RunServerHttp["run_server_http(args)<br/>[src/main.rs:352-474]()"]
    RunProbe["run_probe(args)<br/>[src/main.rs:476-581]()"]
    RunWorker["run_worker()<br/>[src/main.rs:583-625]()"]
    
    CLI --> Parse
    Parse --> Serve
    Parse --> ServeHttp
    Parse --> Probe
    Parse --> Worker
    
    Serve --> RunServer
    ServeHttp --> RunServerHttp
    Probe --> RunProbe
    Worker --> RunWorker
```

**Sources:** [src/main.rs:45-67](), [src/main.rs:205-235]()

---

## Architectural Overview

The three modes employ fundamentally different architectures to interface with the IDA Pro backend:

```mermaid
graph TB
    subgraph "Stdio Mode [src/main.rs:269-350]()"
        StdioMain["Main Thread<br/>run_ida_loop()"]
        StdioBg["Background Thread<br/>tokio runtime<br/>IdaMcpServer"]
        StdioChannel["mpsc::sync_channel<br/>capacity: 64"]
        StdioTransport["stdio() transport<br/>stdin/stdout"]
        
        StdioTransport --> StdioBg
        StdioBg --> StdioChannel
        StdioChannel --> StdioMain
    end
    
    subgraph "HTTP/SSE Mode [src/main.rs:352-474]()"
        HttpParent["Parent Process<br/>Axum Server"]
        HttpPool["WorkerPool<br/>[src/ida/pool.rs]()"]
        HttpChild["Child Worker Process<br/>ida-mcp worker"]
        
        HttpParent -- "Spawns" --> HttpChild
        HttpParent -- "JSON-RPC over Stdio" --> HttpChild
    end
    
    subgraph "Probe Mode [src/main.rs:476-581]()"
        ProbeMain["Main Thread Only<br/>Synchronous execution"]
        ProbeIdalib["idalib::init_library()<br/>Direct calls"]
        
        ProbeMain --> ProbeIdalib
    end
```

**Sources:** [src/main.rs:269-350](), [src/main.rs:352-474](), [src/main.rs:476-581](), [docs/TRANSPORTS.md:23-29]()

---

## Mode Comparison

| Feature | Stdio | HTTP/SSE | Probe |
|---------|-------|----------|-------|
| **Client Support** | Single | Multiple (Concurrent) | N/A (CLI) |
| **Transport** | stdin/stdout (JSONL) | HTTP + SSE | Direct |
| **Threading Model** | Dual-threaded | Multi-process (Pooled) | Single-threaded |
| **IDA Initialization** | Deferred to first request | Per-worker process | Immediate (`init_library()`) |
| **Session Management** | Implicit (process lifetime) | `McpSessionManager` | N/A |
| **CORS Protection** | N/A | Yes (`HttpAccessService`) | N/A |
| **Multi-IDB** | No (Single context) | Yes (via `--max-workers > 1`) | No |
| **Use Case** | AI agent integration | Browser/shared environment | Testing, debugging |
| **Primary Entry Point** | [src/main.rs:269]() | [src/main.rs:352]() | [src/main.rs:476]() |

**Sources:** [src/main.rs:143-191](), [docs/TRANSPORTS.md:23-53](), [docs/TRANSPORTS.md:75-89]()

---

## Mode Selection Guidelines

### When to Use Stdio Mode

- **Default choice** for AI agent integration (Claude Desktop, Cursor, VS Code).
- Standard MCP protocol compliance over JSONL.
- Simplest setup without network configuration.
- Single-client, single-database scenarios.

Example invocation:
```bash
./ida-mcp
```

**Sources:** [docs/TRANSPORTS.md:3-9]()

### When to Use HTTP/SSE Mode

- Multiple concurrent clients or browser-based access.
- Need for concurrent multi-IDB analysis via worker pooling.
- Long-lived connections with SSE keep-alive heartbeats.
- Exposing IDA capabilities over a LAN with CORS and Host header validation.

Example invocation (Pooled Mode):
```bash
./ida-mcp serve-http --bind 127.0.0.1:8765 --max-workers 4 --min-workers 1
```

Key Options ([src/main.rs:143-191]()):
- `--bind`: TCP socket address (default: `127.0.0.1:8765`).
- `--max-workers`: Maximum child processes for concurrent sessions (default: 1).
- `--allow-origin`: CORS allowlist (default: `localhost`, `127.0.0.1`).
- `--worker-idle-timeout-secs`: How long idle workers persist before reaping.

**Sources:** [src/main.rs:143-191](), [docs/TRANSPORTS.md:23-53]()

### When to Use Probe Mode

- **Testing** IDA library connectivity and license availability.
- **Debugging** database opening issues or auto-analysis behavior.
- **Quick inspection** of functions or disassembly without a full server.

Example invocations ([src/main.rs:476-581]()):
```bash
# List first 10 functions
./ida-mcp probe --path binary.i64 --list 10

# Decompile at address
./ida-mcp probe --path binary.i64 --decompile-addr 0x1000
```

**Sources:** [src/main.rs:197-203](), [src/main.rs:476-581]()

---

## Implementation Details

### Stdio Mode Implementation
The Stdio mode uses `rmcp::transport::stdio` [src/main.rs:27](). It spawns a background thread to run the async `IdaMcpServer` [src/main.rs:280-285](), while the main thread enters the blocking `ida::run_ida_loop` [src/main.rs:341]().

### HTTP/SSE Mode Implementation
HTTP mode leverages `axum` and `rmcp::transport::streamable_http_server` [src/main.rs:28](). It supports two execution models:
1. **In-process (Legacy)**: If `--max-workers` is 1, it shares a single IDA worker loop.
2. **Pooled (Multi-process)**: If `--max-workers > 1`, the server manages a `WorkerPool` [src/main.rs:22]() of child `ida-mcp worker` processes. Each client session is leased to a dedicated worker [docs/TRANSPORTS.md:75-89]().

### Probe Mode Implementation
Probe mode is a synchronous CLI tool. It calls `idalib::init_library()` immediately [src/main.rs:482]() and executes requested operations (like `list_functions` or `decompile_addr`) directly on the main thread without any IPC or async overhead [src/main.rs:544-577]().

**Sources:** [src/main.rs:269-625](), [docs/TRANSPORTS.md:75-89]()

---

# Page: Stdio Mode

# Stdio Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/TRANSPORTS.md](docs/TRANSPORTS.md)
- [src/ida/handlers/xrefs.rs](src/ida/handlers/xrefs.rs)
- [src/main.rs](src/main.rs)
- [src/server/task.rs](src/server/task.rs)
- [test/http_observability.sh](test/http_observability.sh)
- [test/payloads/mini.jsonl](test/payloads/mini.jsonl)

</details>



## Purpose and Scope

This document explains the stdio operational mode of **ida-mcp**, which provides single-client MCP server access over standard input/output streams. Stdio mode is the default operational mode and is designed for direct integration with AI agents (Claude Desktop, Cursor, GitHub Copilot, etc.) that communicate via the MCP protocol over stdio/JSONL transport.

For multi-client HTTP/SSE server mode, see **7.2 HTTP/SSE Mode**. For direct CLI testing without the MCP server, see **7.3 Probe Mode**. For general architecture and threading model details, see **3.4 Concurrency and Threading Model**.

## Overview

Stdio mode implements the Model Context Protocol (MCP) over a JSON-RPC 2.0 transport using JSON Lines (JSONL) format on stdin/stdout. This is a single-client, single-session mode where:

- The MCP server reads JSON-RPC requests from **stdin**.
- Responses and notifications are written to **stdout**.
- Logging output is directed to **stderr** to avoid protocol contamination.
- The server lifecycle is tied to the client connection (closes when stdin closes).

This mode is invoked via:
```bash
ida-mcp serve          # explicit
ida-mcp                # implicit default
```

Sources: [src/main.rs:58-59](), [src/main.rs:46-54](), [docs/TRANSPORTS.md:3-9]()

## Architecture

### Threading Model

Stdio mode uses a dual-threaded architecture to satisfy IDA Pro's main-thread requirement while providing async MCP server functionality. The `main` function initializes the `mpsc::sync_channel` and spawns a background thread for the `tokio` runtime.

**Code Entity Bridge: System Components to Code Entities**

| System Name | Code Entity | File Reference |
| :--- | :--- | :--- |
| Main Entry | `fn main()` | [src/main.rs:171-184]() |
| IDA Worker Loop | `ida::run_ida_loop(rx)` | [src/main.rs:279-280]() |
| Request Channel | `mpsc::sync_channel(64)` | [src/main.rs:217-217]() |
| Background Thread | `thread::spawn` | [src/main.rs:223-223]() |
| Async Worker Interface | `IdaWorker` | [src/lib.rs:24-24]() |
| MCP Server Logic | `IdaMcpServer` | [src/lib.rs:24-24]() |

**Data Flow Diagram: Stdio Request Handling**

Title: "Stdio Mode Data Flow"
```mermaid
graph TB
    subgraph "MainProcess [Process: ida-mcp]"
        subgraph "MainThread [Main Thread]"
            Main["main()"]
            RunServer["run_server()"]
            SyncChannel["mpsc::sync_channel<br/>(REQUEST_QUEUE_CAPACITY=64)"]
            IdaLoop["ida::run_ida_loop(rx)"]
            IdalibOps["idalib operations<br/>(IDB context)"]
        end
        
        subgraph "BgThread [Background Thread]"
            TokioRT["tokio::runtime::Builder<br/>new_current_thread()"]
            IdaMcpServer["IdaMcpServer::new<br/>(ServerMode::Stdio)"]
            SanitizedWrapper["SanitizedIdaServer"]
            StdioTransport["stdio() transport<br/>(rmcp::transport::stdio)"]
        end
        
        subgraph "Worker [IdaWorker]"
            WorkerTx["tx: SyncSender"]
            WorkerAsync["async request()"]
        end
    end
    
    subgraph "Client [AI Agent Client]"
        StdinWrite["writes to stdin"]
        StdoutRead["reads from stdout"]
        StderrRead["reads logs from stderr"]
    end
    
    StdinWrite -->|"JSON-RPC (JSONL)"| StdioTransport
    StdioTransport --> IdaMcpServer
    IdaMcpServer --> SanitizedWrapper
    SanitizedWrapper --> WorkerAsync
    WorkerAsync -->|"send(envelope)"| WorkerTx
    WorkerTx --> SyncChannel
    SyncChannel -->|"blocking recv"| IdaLoop
    IdaLoop --> IdalibOps
    IdalibOps -->|"oneshot response"| WorkerAsync
    WorkerAsync --> StdoutRead
    
    Main --> RunServer
    RunServer --> SyncChannel
    RunServer --> BgThread
    RunServer --> IdaLoop
```

Sources: [src/main.rs:213-289](), [src/main.rs:42-42](), [src/main.rs:225-228]()

### Transport Mechanism

The stdio transport uses the `rmcp::transport::stdio()` function. Each JSON-RPC message is a single line terminated by `\n`. The `tracing_subscriber` is explicitly configured to write to `stderr` to prevent log lines from corrupting the JSON-RPC stream on `stdout`.

Sources: [src/main.rs:27-27](), [src/main.rs:173-176](), [docs/TRANSPORTS.md:14-19]()

## Lifecycle and Request Processing

### Progress and Tasks

In Stdio mode, the server does not emit standard MCP `notifications/progress` messages. This is a design choice to avoid race conditions in Node-based clients (like Claude Code) where fast tool responses retire the `progressToken` before the notification handler runs. 

Instead, long-running work is managed through the `TaskRegistry`:
1. Use `enqueue_task` to start work.
2. Poll `task_status` for updates.
3. Recent operations are surfaced via the `recent_operations` tool.

Sources: [docs/TRANSPORTS.md:14-21](), [src/server/task.rs:1-13]()

### Shutdown Sequence

The server listens for `SIGINT`, `SIGTERM`, and `SIGQUIT`. Upon receiving a signal or detecting a closed `stdin` (EOF), it attempts to close the open database before exiting.

**Code Entity Bridge: Shutdown Signals to Handlers**

Title: "Shutdown Signal Handling"
```mermaid
graph LR
    subgraph "SignalSource [Operating System]"
        SIGINT["SIGINT / Ctrl+C"]
        SIGTERM["SIGTERM"]
        EOF["stdin EOF"]
    end

    subgraph "Handlers [ida-mcp logic]"
        WaitSignal["wait_for_shutdown_signal()"]
        CloseDB["worker.close_for_shutdown()"]
        ShutdownWorker["worker.shutdown()"]
        CloseSvc["RunningService::close()"]
    end

    SIGINT --> WaitSignal
    SIGTERM --> WaitSignal
    EOF --> CloseSvc
    WaitSignal --> CloseDB
    CloseDB --> ShutdownWorker
    ShutdownWorker --> CloseSvc
```

Sources: [src/main.rs:189-211](), [src/main.rs:236-248](), [docs/TRANSPORTS.md:90-93]()

## Tool Filtering

Stdio mode supports global tool filtering via CLI arguments. These flags allow users to restrict the capabilities provided to the AI agent for security or performance reasons.

| Argument | Environment Variable | Description |
| :--- | :--- | :--- |
| `--toolsets` | `IDA_MCP_TOOLSETS` | Categories to include (e.g., `core,disassembly`). |
| `--tools` | `IDA_MCP_TOOLS` | Specific tool names to add to the allowlist. |
| `--exclude-tools` | `IDA_MCP_EXCLUDE_TOOLS` | Tools to explicitly disable. |
| `--read-only` | `IDA_MCP_READ_ONLY` | Disables all mutating tools (e.g., `patch`, `rename`). |

Sources: [src/main.rs:77-106](), [src/server/tool_filter.rs:1-20]()

## Comparison: Stdio vs. HTTP Mode

| Feature | Stdio Mode | Streamable HTTP Mode |
| :--- | :--- | :--- |
| **Connectivity** | Local process (Pipe) | Network (TCP/HTTP) |
| **Concurrency** | Single-client | Multi-client support |
| **Transport** | JSON-RPC over Stdin/Stdout | POST + Server-Sent Events (SSE) |
| **Worker Model** | Single In-process Worker | Optional Worker Pool (`--max-workers`) |
| **Security** | Process-level permissions | `Origin` and `Host` header validation |
| **Typical Use** | CLI agents (Claude Code) | Web IDEs / Shared IDA instances |

Sources: [docs/TRANSPORTS.md:3-32](), [src/main.rs:143-191]()

---

# Page: HTTP/SSE Mode

# HTTP/SSE Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRANSPORTS.md](docs/TRANSPORTS.md)
- [src/error.rs](src/error.rs)
- [src/ida/pool.rs](src/ida/pool.rs)
- [src/ida/remote.rs](src/ida/remote.rs)
- [src/server/http_config.rs](src/server/http_config.rs)
- [test/http_observability.sh](test/http_observability.sh)

</details>



HTTP/SSE mode enables `ida-mcp` to operate as a multi-client HTTP server using Server-Sent Events for real-time communication. This mode supports concurrent connections from multiple AI agents or clients, with session management, CORS protection, and an optional multi-process worker pool for concurrent IDB analysis.

## Purpose and Scope

This page documents the HTTP server implementation, focusing on session lifecycle management, the multi-process worker pool, and the coordination mechanisms required for multi-client access to IDA Pro. It covers how the server manages abandoned sessions via `PooledSessionManager` and how `close_token` ensures safe database ownership in a shared environment.

---

## Architecture and Multi-Process Pooling

When `ida-mcp` is started in HTTP mode with `--max-workers` greater than 1, it transitions from a single-process serialized model to a multi-process pooled model. Each HTTP session leases a dedicated `ida-mcp worker` child process.

### Component Stack: Multi-Process HTTP Mode

```mermaid
graph TB
    Client1["Client 1<br/>(Mcp-Session-Id: A)"]
    Client2["Client 2<br/>(Mcp-Session-Id: B)"]
    
    HttpServer["HTTP Server<br/>(Parent Process)"]
    
    SessionMgr["PooledSessionManager<br/>src/server/http_config.rs"]
    
    WorkerPool["WorkerPool<br/>src/ida/pool.rs"]
    
    Child1["ida-mcp worker 1<br/>(IDB: binary_a.i64)"]
    Child2["ida-mcp worker 2<br/>(IDB: binary_b.i64)"]
    
    Client1 -->|POST /| HttpServer
    Client2 -->|POST /| HttpServer
    HttpServer --> SessionMgr
    SessionMgr --> WorkerPool
    WorkerPool -->|Lease| Child1
    WorkerPool -->|Lease| Child2
    Child1 -->|idalib| IDA1["IDA Core 1"]
    Child2 -->|idalib| IDA2["IDA Core 2"]
```
**Sources:** [src/ida/pool.rs:56-82](), [docs/TRANSPORTS.md:23-42](), [docs/TRANSPORTS.md:75-84]()

---

## Session Management

The server uses `PooledSessionManager` to bridge HTTP session lifecycles with worker process lifecycles. This manager tracks both POST-based request-response cycles and standalone SSE streams.

### Session Lifecycle and Disconnect Grace

Unlike standard MCP servers, `ida-mcp` must handle cases where AI agents drop connections without sending a formal `close_idb`.

1.  **Creation**: A session is created during the `initialize` handshake, and a `Mcp-Session-Id` is issued.
2.  **Streaming**: Clients typically open a standalone SSE stream for notifications and long-running responses.
3.  **Tracking**: `TrackedSessionStream` wraps the SSE stream; when the stream is dropped (e.g., browser tab closed), a `SessionDisconnectRegistry` starts a grace period timer.
4.  **Reclamation**: If the client does not reconnect within `--worker-disconnect-grace-secs`, the session is closed and the pooled worker is retired.

**Sources:** [src/server/http_config.rs:55-61](), [src/server/http_config.rs:104-132](), [src/server/http_config.rs:178-212]()

### Session Disconnect Logic

```mermaid
sequenceDiagram
    participant Client
    participant PSM as PooledSessionManager
    participant Registry as SessionDisconnectRegistry
    participant Pool as WorkerPool
    
    Client->>PSM: create_standalone_stream()
    PSM->>Registry: stream_opened()
    Registry-->>PSM: SessionStreamGuard
    PSM-->>Client: SSE Stream
    
    Note over Client: Client Disconnects (e.g. SIGKILL)
    
    Client-xPSM: TCP Drop
    PSM->>Registry: Drop SessionStreamGuard
    Registry->>Registry: Start disconnect_grace timer
    
    alt Reconnect within grace
        Client->>PSM: resume(last_event_id)
        PSM->>Registry: stream_opened() (Cancels Timer)
    else Grace expires
        Registry->>PSM: close_session()
        PSM->>Pool: mark_dead(worker)
        Pool->>Pool: Kill child PID
    end
```
**Sources:** [src/server/http_config.rs:156-176](), [src/server/http_config.rs:214-235](), [src/ida/pool.rs:214-236]()

---

## Worker Pool Implementation

The `WorkerPool` manages a collection of `ChildSlot` structures. Each slot represents a potential or active `ida-mcp worker` process.

### Worker States
- **Idle**: Process is running and warm, but not assigned to a session.
- **Leased**: Process is assigned to a specific `session_id`.
- **Closing**: Process is performing a graceful `close_idb` before returning to the pool.
- **Dead**: Process has crashed or timed out and will be reaped.

**Sources:** [src/ida/pool.rs:91-97](), [src/ida/pool.rs:67-82]()

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--max-workers` | `1` | Max concurrent child processes. `1` disables pooling. |
| `--min-workers` | `0` | Warm workers kept idle for fast session startup. |
| `--worker-idle-timeout-secs` | `300` | Time before an idle worker is killed. |
| `--worker-op-timeout-secs` | `1800` | Watchdog for a single tool execution. |
| `--worker-disconnect-grace-secs` | `N/A` | Reconnect window before session reclamation. |

**Sources:** [docs/TRANSPORTS.md:55-73](), [src/ida/pool.rs:30-42]()

---

## The close_token Mechanism

To prevent "session hijacking" where one client accidentally or maliciously closes a database opened by another client, `ida-mcp` implements a `close_token` requirement in HTTP mode.

### Data Flow: Secure Closure

1.  **Open**: When `open_idb` is called, the worker generates a unique `close_token`.
2.  **Response**: This token is returned in the `structured_content` of the `CallToolResult`.
3.  **Validation**: Subsequent `close_idb` calls must include this token in their arguments.
4.  **Enforcement**: If the token is missing or incorrect, the server returns a `ToolError`.

**Sources:** [src/ida/remote.rs:26-40](), [test/http_observability.sh:129-136](), [docs/TRANSPORTS.md:75-84]()

### Code Entity Association: Remote Tool Calling

```mermaid
graph LR
    subgraph "Parent Process (HTTP Server)"
        RemoteCall["ida::remote::call_tool"]
        ParseJson["ida::remote::parse_json"]
        StripMeta["ida::remote::strip_worker_metadata"]
    end
    
    subgraph "Child Process (Worker)"
        ToolMux["ToolMux::handle_call"]
        OpenIdb["open_idb"]
    end
    
    RemoteCall -->|JSON-RPC| ToolMux
    ToolMux --> OpenIdb
    OpenIdb -->|Result + close_token| ParseJson
    ParseJson --> StripMeta
    StripMeta -->|Return to Client| User["End User"]
```
**Sources:** [src/ida/remote.rs:143-151](), [src/ida/remote.rs:102-124](), [src/ida/remote.rs:26-40]()

---

## CORS and Security

The HTTP server validates `Origin` and `Host` headers to prevent Cross-Site Request Forgery (CSRF) and DNS rebinding attacks.

- **Origin Check**: Validates the `Origin` header against an allowlist (default: `localhost`, `127.0.0.1`).
- **Host Check**: Validates the `Host` header. IP literals matching the bind address are automatically accepted. DNS names must be explicitly allowed via `--allow-host`.
- **Stateless Mode**: Using `--stateless` disables sessions entirely, forcing every request to be self-contained. This is useful for simple integrations but loses IDB context between calls unless the IDB is reopened.

**Sources:** [docs/TRANSPORTS.md:30-32](), [docs/TRANSPORTS.md:55-60](), [src/server/http_config.rs:18-26]()

---

## Observability in HTTP Mode

Because SSE notifications can be buffered or dropped by some HTTP clients (e.g., Node-based clients coalescing events), `ida-mcp` provides a `recent_operations` tool to poll for status.

- **Phase Progress**: Long-running operations like `analyze_funcs` report their internal phases (e.g., `opening`, `analyzing`, `completed`) which can be retrieved via `recent_operations`.
- **Task System**: For extremely long tasks, the `enqueue_task` and `task_status` pattern is recommended over waiting for a single HTTP response.

**Sources:** [docs/TRANSPORTS.md:14-21](), [test/http_observability.sh:97-118]()

---

# Page: Probe Mode

# Probe Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida/observability.rs](src/ida/observability.rs)
- [src/main.rs](src/main.rs)
- [src/server/task.rs](src/server/task.rs)

</details>



## Purpose and Scope

This page documents the probe operational mode of `ida-mcp`, a CLI-based testing interface that provides direct synchronous access to IDA Pro functionality without running an MCP server. Probe mode bypasses the async server architecture and worker channels, allowing developers to verify IDA connectivity, test database operations, and troubleshoot integration issues.

For information about the standard server modes, see [7.1 Stdio Mode]() and [7.2 HTTP/SSE Mode](). For details on how the worker architecture handles IDA operations in server modes, see [3.4 Concurrency and Threading Model]().

## Overview

Probe mode is one of three operational modes supported by `ida-mcp`, invoked via `Command::Probe` in the CLI parser [src/main.rs:52-67](). Unlike server modes, probe mode:

- Executes synchronously on the main thread [src/main.rs:402-411]().
- Calls `idalib::init_library()` directly without the worker channel [src/main.rs:408]().
- Operates in a single-shot manner (open → execute → exit).
- Outputs results to `stdout` as JSON or plain text.
- Requires no MCP client or protocol handling.

Sources: [src/main.rs:52-67](), [src/main.rs:402-507]()

## Architecture Comparison

The following diagram illustrates how probe mode differs from server modes by bypassing the entire async server and worker channel infrastructure:

**System Architecture Comparison**
```mermaid
graph TB
    subgraph "Server Modes (Stdio/HTTP)"
        CLI_Server["CLI Entrypoint<br/>main()"]
        BgThread["Background Thread<br/>tokio runtime"]
        McpServer["IdaMcpServer<br/>Tool routing"]
        Worker["IdaWorker<br/>sync_channel(64)"]
        MainThread["Main Thread<br/>ida::run_ida_loop()"]
        IdalibServer["idalib calls"]
    end
    
    subgraph "Probe Mode"
        CLI_Probe["CLI Entrypoint<br/>main()"]
        RunProbe["run_probe()<br/>Direct execution"]
        InitLib["idalib::init_library()"]
        DirectOps["Direct IDB operations<br/>open_db_for_probe()<br/>list_functions()<br/>disasm_at()<br/>decompile"]
        IdalibProbe["idalib calls"]
    end
    
    CLI_Server --> BgThread
    BgThread --> McpServer
    McpServer --> Worker
    Worker --> MainThread
    MainThread --> IdalibServer
    
    CLI_Probe --> RunProbe
    RunProbe --> InitLib
    InitLib --> DirectOps
    DirectOps --> IdalibProbe
    
    style RunProbe fill:#e1e1e1
    style MainThread fill:#e1e1e1
```

**Key Architectural Differences**

| Aspect | Server Modes | Probe Mode |
|--------|-------------|------------|
| Threading | Dual-threaded (main + background) [src/main.rs:7-8]() | Single-threaded (main only) [src/main.rs:402-411]() |
| IDA Initialization | Deferred to first worker request | Immediate via `init_library()` [src/main.rs:408]() |
| Request Handling | Async via `mpsc` channel [src/main.rs:42]() | Synchronous function calls |
| Protocol | MCP JSON-RPC | CLI arguments |
| Output | MCP responses | `stdout` (JSON/text) |
| Lifecycle | Long-running server | Single-shot execution |

Sources: [src/main.rs:7-42](), [src/main.rs:402-507]()

## Command Structure

### Invocation

Probe mode is invoked using the `probe` subcommand:

```bash
ida-mcp probe --path <DATABASE> [OPTIONS]
```

The CLI parser maps this to `Command::Probe(ProbeArgs)` which routes to `run_probe()` [src/main.rs:207-211]().

Sources: [src/main.rs:52-67](), [src/main.rs:197-205]()

### ProbeArgs Structure

The `ProbeArgs` struct defines all available probe operations [src/main.rs:197-217]():

**Probe Argument Model**
```mermaid
classDiagram
    class ProbeArgs {
        +String path
        +Option~String~ idb_out
        +bool auto_analyse
        +Option~usize~ list
        +Option~String~ resolve
        +Option~String~ disasm_by_name
        +Option~String~ disasm_addr
        +Option~String~ decompile_addr
        +usize count
        +bool ida_console
    }
    
    class Operations {
        <<enumeration>>
        LIST_FUNCTIONS
        RESOLVE_FUNCTION
        DISASM_BY_NAME
        DISASM_AT_ADDRESS
        DECOMPILE_AT_ADDRESS
    }
    
    ProbeArgs --> Operations : "enables"
```

**Argument Reference**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--path` | `String` | Required | Path to .i64/.idb database or raw binary [src/main.rs:199]() |
| `--idb_out` | `Option<String>` | `<path>.i64` | Output database path for raw binaries [src/main.rs:201]() |
| `--auto_analyse` | `bool` | `false` | Force auto-analysis on database open [src/main.rs:203]() |
| `--list` | `Option<usize>` | `None` | List first N functions [src/main.rs:205]() |
| `--resolve` | `Option<String>` | `None` | Resolve function by name (substring match) [src/main.rs:207]() |
| `--disasm_by_name` | `Option<String>` | `None` | Disassemble function by name [src/main.rs:209]() |
| `--disasm_addr` | `Option<String>` | `None` | Disassemble at address (hex/decimal) [src/main.rs:211]() |
| `--decompile_addr` | `Option<String>` | `None` | Decompile function at address [src/main.rs:213]() |
| `--count` | `usize` | `20` | Instruction count for disassembly [src/main.rs:215]() |
| `--ida_console` | `bool` | `false` | Enable IDA console messages [src/main.rs:217]() |

Sources: [src/main.rs:197-217]()

## Operational Flow

### Execution Sequence

The following diagram shows the complete execution flow from CLI invocation to shutdown:

**Probe Mode Execution Flow**
```mermaid
sequenceDiagram
    participant Main as main()
    participant RP as run_probe()
    participant IDA as idalib
    participant DB as IDB
    participant Ticker as Progress Thread
    
    Main->>RP: Command::Probe(args)
    RP->>IDA: init_library()
    IDA-->>RP: Success
    
    opt ida_console flag
        RP->>IDA: enable_console_messages(true)
    end
    
    RP->>RP: expand_path(&args.path)
    RP->>Ticker: spawn progress ticker thread
    
    RP->>RP: open_db_for_probe(&path, &args)
    activate RP
    
    alt is .i64/.idb
        RP->>DB: IDB::open_with(path, auto_analyse, save)
    else is raw binary
        RP->>DB: IDBOpenOptions::new()<br/>.auto_analyse(true)<br/>.idb(&out_path)<br/>.save(true)<br/>.open(path)
    end
    
    DB-->>RP: IDB instance
    deactivate RP
    
    RP->>Ticker: set done flag
    Ticker->>Ticker: exit
    
    RP->>DB: meta(), processor(), function_count()
    RP->>Main: print DbInfo JSON
    
    opt --list N
        RP->>RP: list_functions(&db, 0, N)
        loop for each function
            RP->>DB: db.functions().enumerate()
        end
        RP->>Main: print FunctionListResult JSON
    end
    
    opt --resolve name
        RP->>RP: resolve_function(&db, name)
        loop iterate functions
            RP->>DB: func.name()
            alt substring match
                RP->>Main: print FunctionInfo JSON
            end
        end
    end
    
    opt --disasm_by_name name
        RP->>RP: disasm_by_name(&db, name, count)
        RP->>RP: resolve_function(&db, name)
        RP->>RP: disasm_at(&db, addr, count)
        loop count times
            RP->>DB: db.insn_at(addr)
            RP->>RP: generate_disasm_line(db, addr)
        end
        RP->>Main: print disassembly text
    end
    
    opt --disasm_addr addr
        RP->>RP: parse_address(addr)
        RP->>RP: disasm_at(&db, addr, count)
        RP->>Main: print disassembly text
    end
    
    opt --decompile_addr addr
        RP->>RP: parse_address(addr)
        RP->>DB: db.function_at(addr)
        RP->>DB: db.decompiler_available()
        RP->>DB: db.decompile(&func)
        DB-->>RP: cfunc
        RP->>DB: cfunc.pseudocode()
        RP->>Main: print pseudocode text
    end
    
    RP-->>Main: Ok(())
    Main->>Main: exit
```

Sources: [src/main.rs:402-507](), [src/main.rs:509-538]()

### Database Opening Logic

The `open_db_for_probe()` function implements different strategies based on file extension [src/main.rs:509-538]():

**Database Selection Logic**
```mermaid
flowchart TD
    Start["open_db_for_probe(path, args)"]
    GetExt["Extract extension<br/>to_ascii_lowercase()"]
    CheckExt{"ext == 'i64' || 'idb'?"}
    
    CheckAutoAnalyse{"args.auto_analyse?"}
    OpenExistingAuto["IDB::open_with(path,<br/>auto_analyse=true,<br/>save=true)"]
    OpenExistingNoAuto["IDB::open_with(path,<br/>auto_analyse=false,<br/>save=true)"]
    
    CreateOpts["IDBOpenOptions::new()<br/>.auto_analyse(true)"]
    SetOutPath{"args.idb_out<br/>provided?"}
    UseProvided["out_path = args.idb_out"]
    UseDefault["out_path = path.with_extension('i64')"]
    OpenRaw["opts.idb(&out_path)<br/>.save(true)<br/>.open(path)"]
    
    Return["Return IDB"]
    
    Start --> GetExt
    GetExt --> CheckExt
    
    CheckExt -->|Yes| CheckAutoAnalyse
    CheckAutoAnalyse -->|Yes| OpenExistingAuto
    CheckAutoAnalyse -->|No| OpenExistingNoAuto
    
    CheckExt -->|No| CreateOpts
    CreateOpts --> SetOutPath
    SetOutPath -->|Yes| UseProvided
    SetOutPath -->|No| UseDefault
    UseProvided --> OpenRaw
    UseDefault --> OpenRaw
    
    OpenExistingAuto --> Return
    OpenExistingNoAuto --> Return
    OpenRaw --> Return
```

**Key Behaviors:**

- **Existing IDB (.i64/.idb)**: Opens directly with optional auto-analysis, always saves to pack on close [src/main.rs:520-525]().
- **Raw Binary**: Always enables auto-analysis, creates new .i64 database at specified or default location [src/main.rs:528-537]().
- **Progress Tracking**: Spawns background ticker thread that logs every 10 seconds during database open [src/main.rs:426-442]().

Sources: [src/main.rs:509-538](), [src/main.rs:426-447]()

## Core Operations

### Function Listing

The `list_functions()` operation retrieves paginated function metadata [src/main.rs:551-585]():

**Function Metadata Extraction**
```mermaid
graph LR
    subgraph "list_functions(db, offset, limit)"
        Input["Parameters<br/>offset: usize<br/>limit: usize"]
        Iterate["db.functions()<br/>.enumerate()"]
        Filter["Skip offset entries<br/>Take up to limit"]
        Extract["For each Function:<br/>start_address()<br/>name() or sub_ADDR<br/>len()"]
        Build["Build FunctionInfo<br/>address: hex string<br/>name: string<br/>size: u64"]
        Result["FunctionListResult<br/>functions: Vec<br/>total: usize<br/>next_offset: Option"]
    end
    
    Input --> Iterate
    Iterate --> Filter
    Filter --> Extract
    Extract --> Build
    Build --> Result
```

Output structure includes pagination support via `next_offset` field [src/main.rs:582]().

Sources: [src/main.rs:551-585]()

### Function Resolution

The `resolve_function()` operation performs substring matching [src/main.rs:587-603]():

**Search and Match Flow**
```mermaid
flowchart TD
    Start["resolve_function(db, name)"]
    Iterate["Iterate db.functions()"]
    GetName["func.name()"]
    
    CheckExact{"func_name == name?"}
    CheckContains{"func_name.contains(name)?"}
    
    Extract["address = func.start_address()<br/>size = func.len()"]
    Return["Return FunctionInfo"]
    
    NotFound["Err('Function not found')"]
    
    Start --> Iterate
    Iterate --> GetName
    GetName --> CheckExact
    CheckExact -->|Yes| Extract
    CheckExact -->|No| CheckContains
    CheckContains -->|Yes| Extract
    CheckContains -->|No| Iterate
    Iterate -->|No more| NotFound
    Extract --> Return
```

Supports both exact matches and substring containment for flexible name resolution [src/main.rs:592-595]().

Sources: [src/main.rs:587-603]()

### Disassembly Generation

The `disasm_at()` operation generates sequential disassembly [src/main.rs:611-639]():

**Sequential Disassembly Flow**
```mermaid
sequenceDiagram
    participant Caller
    participant DisasmAt as disasm_at(db, addr, count)
    participant DB as IDB
    participant Helper as generate_disasm_line()
    
    Caller->>DisasmAt: addr, count=20
    DisasmAt->>DisasmAt: current_addr = addr
    
    loop count times
        DisasmAt->>Helper: generate_disasm_line(db, current_addr)
        Helper-->>DisasmAt: disasm line or None
        
        alt line exists
            DisasmAt->>DisasmAt: lines.push("{:#x}:\t{line}")
        else no line
            DisasmAt->>DisasmAt: break
        end
        
        DisasmAt->>DB: db.insn_at(current_addr)
        
        alt instruction exists
            DB-->>DisasmAt: insn
            DisasmAt->>DisasmAt: current_addr += insn.len()
        else no instruction
            DisasmAt->>DB: db.next_head(current_addr)
            DB-->>DisasmAt: next_addr
            alt valid next
                DisasmAt->>DisasmAt: current_addr = next_addr
            else invalid
                DisasmAt->>DisasmAt: break
            end
        end
    end
    
    alt lines.is_empty()
        DisasmAt-->>Caller: Err("Address out of range")
    else
        DisasmAt->>DisasmAt: lines.join("\n")
        DisasmAt-->>Caller: Ok(text)
    end
```

The operation handles instruction length calculation and address advancement, with fallback to `next_head()` for non-instruction data [src/main.rs:627-632]().

Sources: [src/main.rs:611-639](), [src/main.rs:605-609]()

## Address Parsing

The `parse_address()` helper supports multiple formats [src/main.rs:540-549]():

| Input Format | Example | Parsing Logic |
|--------------|---------|---------------|
| Hexadecimal with `0x` prefix | `0x400000` | Strip prefix, parse radix 16 |
| Hexadecimal with `0X` prefix | `0X400000` | Strip prefix, parse radix 16 |
| Decimal | `4194304` | Parse as base 10 `u64` |

All addresses are returned as `u64` values for use with IDA's address types.

Sources: [src/main.rs:540-549]()

## Error Handling

Probe mode uses `anyhow::Result` for error propagation and logs errors to `stderr` via `tracing`:

**Common Error Scenarios:**

| Error | Cause | Resolution |
|-------|-------|-----------|
| `Failed to open database` | Invalid path, corrupted IDB, or IDA license issue [src/main.rs:449]() | Check path, verify IDA installation |
| `Function not found` | Name doesn't match any function [src/main.rs:476]() | Use substring or check spelling |
| `Address out of range` | Invalid address for disassembly [src/main.rs:634]() | Verify address is in loaded segments |
| `Decompiler not available` | Architecture lacks decompiler support [src/main.rs:497]() | Use `--disasm_addr` instead |
| `Invalid address format` | Malformed address string [src/main.rs:544]() | Use `0x` prefix for hex or decimal only |

All errors are printed to `stderr` and cause non-zero exit codes.

Sources: [src/main.rs:449](), [src/main.rs:476](), [src/main.rs:497](), [src/main.rs:544](), [src/main.rs:634]()

## Implementation Notes

### IDA Initialization Timing

Unlike server modes which defer initialization, probe mode calls `idalib::init_library()` immediately [src/main.rs:408]():

```rust
info!("Initializing IDA library on main thread");
idalib::init_library();
info!("IDA library initialized successfully");
```

This ensures the IDA library is ready before any database operations occur.

Sources: [src/main.rs:407-409]()

### Progress Monitoring

Long-running database opens spawn a background ticker thread for progress logging [src/main.rs:426-442]():

```rust
let ticker = thread::spawn(move || {
    let start = Instant::now();
    loop {
        thread::sleep(Duration::from_secs(10));
        if done_clone.load(Ordering::Relaxed) {
            break;
        }
        info!("Still opening database... elapsed={}s", start.elapsed().as_secs());
    }
});
```

The ticker runs until the `done` atomic flag is set, providing feedback during potentially lengthy auto-analysis operations.

Sources: [src/main.rs:426-442]()

### Console Message Control

The `--ida_console` flag directly controls IDA's internal logging [src/main.rs:418-421]():

```rust
if args.ida_console {
    idalib::enable_console_messages(true);
    info!("IDA console messages enabled");
}
```

This is useful for debugging but generates substantial output during auto-analysis.

Sources: [src/main.rs:418-421]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/dsc.rs](src/dsc.rs)
- [src/ida/lock.rs](src/ida/lock.rs)
- [src/ida/loop_impl.rs](src/ida/loop_impl.rs)
- [src/main.rs](src/main.rs)
- [src/server/mod.rs](src/server/mod.rs)
- [src/server/task.rs](src/server/task.rs)

</details>



This page defines codebase-specific terms, jargon, and abbreviations used throughout the `ida-mcp` project. It is intended to help onboarding engineers navigate the integration between the Model Context Protocol (MCP) and the IDA Pro headless environment.

## Core System Terms

### MCP (Model Context Protocol)
The open standard that allows AI assistants to access tools and data. In this codebase, the server implements the MCP specification using the `rmcp` crate [Cargo.toml:16-16](). It translates LLM tool calls into IDA Pro API operations.

### idalib
The Rust bindings for the IDA Pro SDK. This is the primary interface used by `ida-mcp` to interact with IDA's disassembly and decompilation engines [Cargo.toml:15-15](). It provides the `IDB` handle and `Address` types used throughout the handlers [src/main.rs:26-26]().

### IDB
Refers to the IDA Database. In the code, this is represented by the `idalib::idb::IDB` struct [src/main.rs:26-26](). It is the stateful object representing an open binary analysis session.

### IDADIR
An environment variable used to locate the IDA Pro installation directory. The codebase uses this to find libraries and the `idat` binary for autonomous operations [src/dsc.rs:55-60]().

### idat
The "IDA Text" or command-line version of IDA. Used by `ida-mcp` for "autonomous" background tasks that require a separate process, such as initial `dyld_shared_cache` loading [src/dsc.rs:7-11]().

---

## Architectural Components

### IdaWorker
The component responsible for managing the IDA Pro lifecycle. Because IDA Pro is single-threaded and requires certain operations to happen on the "main" thread, the `IdaWorker` runs a loop that receives requests via a channel [src/main.rs:7-8]().

### ToolMux
The tool multiplexer that routes incoming MCP `callTool` requests to the appropriate IDA handler. It maintains a mapping of tool names to implementation functions [src/server/mod.rs:86-118]().

### TaskRegistry
An in-process registry for tracking background operations (e.g., long-running analysis). It allows clients to poll for status using a `task_id` [src/server/task.rs:131-135]().

### McpLock
A custom locking mechanism using `.imcp` files to prevent multiple `ida-mcp` instances (or multiple workers) from corrupting the same `.i64` database simultaneously [src/ida/lock.rs:11-16]().

### System Data Flow: Request to IDA
The following diagram illustrates how a Natural Language request from an AI agent travels through the code entities to reach the IDA SDK.

**Diagram: Request Flow Path**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Analyze main function'"]
    end

    subgraph "Code Entity Space"
        Client["AI Agent (Claude/Cursor)"]
        Server["IdaMcpServer [src/server/mod.rs]"]
        Mux["ToolMux [src/server/mod.rs]"]
        Worker["IdaWorker [src/main.rs]"]
        Handler["analysis::analyze_range [src/ida/handlers/analysis.rs]"]
        SDK["idalib::IDB [src/main.rs]"]
    end

    User --> Client
    Client -- "JSON-RPC (MCP)" --> Server
    Server --> Mux
    Mux -- "IdaRequest [src/ida/request.rs]" --> Worker
    Worker --> Handler
    Handler --> SDK
```
Sources: [src/server/mod.rs:62-76](), [src/main.rs:22-25](), [src/server/mod.rs:86-96]()

---

## Specialized Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSC** | `dyld_shared_cache`. A combined library format used in Apple operating systems. | [src/dsc.rs:1-6]() |
| **Xref** | Cross-reference. A link between code/data locations (e.g., "who calls this function?"). | [src/ida/loop_impl.rs:16-16]() |
| **Headless** | Running IDA without a Graphical User Interface (GUI). | [src/main.rs:1-4]() |
| **Lumina** | IDA's server-side function identification service. | [src/main.rs:123-130]() |
| **Isolated IDAUSR** | A temporary directory created to prevent `ida-mcp` from polluting the user's global IDA configuration. | [src/ida/loop_impl.rs:65-68]() |
| **SSE** | Server-Sent Events. The transport protocol used for the HTTP mode of the MCP server. | [src/main.rs:60-61]() |

---

## Operational Concepts

### Stale Lock
An `.imcp` file left behind if a process crashes. The server includes logic to detect if the PID stored in the lock is still active and clean it up if not [src/ida/lock.rs:145-174]().

### Worker Pool
When running in HTTP mode with `max-workers > 1`, the server manages a pool of child processes to handle multiple concurrent user sessions [src/main.rs:175-181]().

### Interaction Mapping: Multi-Process Architecture
This diagram bridges the gap between the high-level concept of "Worker Pooling" and the specific code structures that implement it.

**Diagram: Process and Thread Boundaries**
```mermaid
graph TB
    subgraph "Parent Process (HTTP Router)"
        Manager["WorkerPool [src/ida/pool.rs]"]
        HttpSvc["StreamableHttpService [src/main.rs]"]
    end

    subgraph "Child Process (Worker Mode)"
        Backend["WorkerBackend [src/ida/worker.rs]"]
        IdaLoop["IdaWorker Loop [src/ida/loop_impl.rs]"]
        SDK["libida.so / libida.dylib"]
    end

    HttpSvc -- "Session Request" --> Manager
    Manager -- "Spawn --worker" --> Backend
    Backend -- "MPSC Channel" --> IdaLoop
    IdaLoop -- "FFI Call" --> SDK
```
Sources: [src/main.rs:193-195](), [src/ida/pool.rs:22-22](), [src/ida/worker.rs:15-17](), [src/ida/loop_impl.rs:1-10]()

---

## Abbreviation Glossary

*   **ABI**: Application Binary Interface (Strictly checked during IDA version matching) [src/ida/loop_impl.rs:115-120]()
*   **EA**: Effective Address (Used as the standard variable name for memory addresses) [src/dsc.rs:177-182]()
*   **FFI**: Foreign Function Interface (The boundary between Rust and IDA's C++ SDK).
*   **JSONL**: JSON Lines (The format used for the `stdio` transport).
*   **TTL**: Time To Live (Used in task retention logic) [src/server/task.rs:18-18]()

Sources: [src/main.rs:1-41](), [src/server/mod.rs:1-118](), [src/server/task.rs:1-182](), [src/dsc.rs:1-128](), [src/ida/lock.rs:1-205](), [src/ida/loop_impl.rs:1-212]()