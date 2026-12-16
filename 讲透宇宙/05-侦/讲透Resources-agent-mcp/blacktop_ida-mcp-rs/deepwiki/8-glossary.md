<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ida-mcp-rs · page 8 Glossary · fetched 2026-11-16 -->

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