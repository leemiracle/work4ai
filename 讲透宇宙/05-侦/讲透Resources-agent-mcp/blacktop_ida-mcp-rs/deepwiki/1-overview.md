<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ida-mcp-rs · page 1 Overview · fetched 2026-11-16 -->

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

