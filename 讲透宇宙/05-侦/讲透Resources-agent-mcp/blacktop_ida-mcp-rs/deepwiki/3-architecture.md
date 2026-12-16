<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ida-mcp-rs · page 3 Architecture · fetched 2026-11-16 -->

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

