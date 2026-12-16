<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ida-mcp-rs · page 7 Operational Modes · fetched 2026-11-16 -->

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

