<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [src/r2mcp.h](src/r2mcp.h)

</details>



This document provides a high-level introduction to r2mcp, its architecture, and core capabilities. r2mcp is an MCP (Model Context Protocol) server implementation that exposes radare2's binary analysis capabilities to AI agents and language models through a standardized JSON-RPC 2.0 interface.

**Scope**: This overview introduces the system's purpose, major components, and how they interact. For detailed feature descriptions, see [Purpose and Features](#1.1). For architectural deep-dives, see [System Architecture](#1.2). For operational configurations, see [Deployment Modes](#1.3).

## What is r2mcp

r2mcp is a bridge between AI agents (Claude Desktop, VS Code Copilot, Zed Editor, etc.) and the radare2 binary analysis framework. It implements the Model Context Protocol, allowing language models to perform reverse engineering tasks by invoking radare2 tools through structured JSON-RPC requests over stdin/stdout.

**Key characteristics**:

| Characteristic | Description | Implementation |
|---------------|-------------|----------------|
| Language | Pure C implementation | All source files in [src/]() directory |
| Protocol | MCP via JSON-RPC 2.0 | [src/r2mcp.c:1-500]() and `jsonrpc.c` |
| Communication | stdin/stdout stream processing | [src/readbuffer.h:1-20]() for message extraction |
| Backend | Local `RCore` or remote r2pipe HTTP | [src/r2mcp.h:29-33]() and `r2api.inc.c` |
| Deployment | Standalone binary, r2 plugin, or HTTP client | [src/r2mcp.h:86-88]() entry points |

The system exposes three primary capabilities to clients:
- **Tools**: Executable operations like file opening, disassembly, analysis, decompilation, and searching.
- **Prompts**: Pre-configured analysis templates loaded from `.r2ai.md` files.
- **Resources**: Access to strings, symbols, comments, and project data.

Sources: [README.md:1-22](), [src/r2mcp.h:23-28](), [src/r2mcp.h:59-62]()

## System Architecture

The following diagram bridges the natural language concepts of the system to the specific code entities that implement them.

**Code Entity Map: Request Flow**
```mermaid
graph TB
    subgraph "Entry & Configuration"
        MAIN["main.c<br/>main()<br/>CLI parsing & ServerState init"]
    end
    
    subgraph "Core Event Loop"
        LOOP["r2mcp.c<br/>r2mcp_eventloop()<br/>JSON-RPC message dispatch"]
        READBUF["readbuffer.c<br/>ReadBuffer struct<br/>stdin stream accumulation"]
        HANDLER["r2mcp.c<br/>handle_mcp_request()<br/>method routing"]
    end
    
    subgraph "Request Handlers"
        TOOLS["tools.c<br/>tools_call()<br/>tool execution pipeline"]
        PROMPTS["prompts.c<br/>prompts_list/get()<br/>template rendering"]
    end
    
    subgraph "Radare2 Backend"
        R2API["r2api.inc.c<br/>r2mcp_cmd()<br/>r2_open_file()<br/>r2_analyze()"]
        RSTATE["ServerState.rstate<br/>RadareState struct<br/>RCore* core"]
    end
    
    subgraph "Response Formatting"
        JSONRPC["jsonrpc.c<br/>jsonrpc_success_response()<br/>jsonrpc_error_response()"]
        UTILS["utils.inc.c<br/>paginate_output()"]
    end
    
    MAIN --> LOOP
    LOOP --> READBUF
    READBUF --> HANDLER
    
    HANDLER --> TOOLS
    HANDLER --> PROMPTS
    
    TOOLS --> R2API
    PROMPTS --> R2API
    
    R2API --> RSTATE
    
    TOOLS --> JSONRPC
    PROMPTS --> JSONRPC
    
    JSONRPC --> UTILS
    
    LOOP --> JSONRPC
```

**Architecture layers**:

1. **Entry layer** ([src/r2mcp.h:86-88]()): Parses command-line arguments, initializes the `ServerState` structure ([src/r2mcp.h:35-84]()), and configures operational modes (readonly, http, frida).
2. **Event loop layer** ([src/r2mcp.c:91-91]()): The `r2mcp_eventloop()` function reads stdin via `ReadBuffer`, extracts complete JSON messages, and dispatches to handlers based on the JSON-RPC method.
3. **Handler layer**: Request routers invoke tools (`tools_call()` in `tools.c`) or prompts based on method names like `tools/call` or `prompts/list`.
4. **Backend layer** ([src/r2mcp.h:99-109]()): Wrapper functions (`r2mcp_cmd()`, `r2_open_file()`, `r2_analyze()`) abstract whether radare2 commands execute locally via `RCore` APIs or remotely via HTTP r2pipe.
5. **Response layer**: Formatters construct JSON-RPC 2.0 responses and handle pagination ([src/r2mcp.h:13-15]()) for large outputs.

Sources: [src/r2mcp.h:35-84](), [src/r2mcp.h:96-109](), [AGENTS.md:57-70]()

## Communication Model

r2mcp implements a synchronous request-response model over stdin/stdout:

```mermaid
sequenceDiagram
    participant Client as "AI Client (Claude/VSCode)"
    participant stdin as "stdin"
    participant RB as "ReadBuffer (readbuffer.c)"
    participant EL as "r2mcp_eventloop (r2mcp.c)"
    participant TS as "tools_call (tools.c)"
    participant R2 as "RCore / r2pipe"
    participant stdout as "stdout"
    
    Client->>stdin: "JSON-RPC request"
    stdin->>RB: "bytes accumulate"
    RB->>RB: "readbuffer_extract()"
    RB->>EL: "complete JSON message"
    
    EL->>TS: "dispatch tools/call"
    TS->>R2: "r2mcp_cmd(ss, cmd)"
    R2-->>TS: "command output"
    TS-->>EL: "JSON-RPC response"
    
    EL-->>stdout: "JSON output"
    stdout-->>Client: "Result"
```

**Message processing flow**:

1. **Accumulation**: The `ReadBuffer` accumulates bytes from stdin until a complete JSON message is available.
2. **Extraction**: The system scans for complete JSON objects by counting braces, handling nested structures.
3. **Dispatch**: `r2mcp_eventloop` parses the `method` field and routes to specific handlers.
4. **Execution**: Tool handlers invoke radare2 via `r2mcp_cmd()` ([src/r2mcp.h:99-99]()), which either calls `RCore` APIs or POSTs to a remote r2 webserver if `http_mode` ([src/r2mcp.h:47-50]()) is enabled.
5. **Response**: Results are wrapped in JSON-RPC 2.0 format with an `id` and `result`.

Sources: [src/r2mcp.h:91-91](), [src/r2mcp.h:47-50](), [AGENTS.md:80-84]()

## ServerState: Central Configuration

All runtime configuration and state is consolidated in the `ServerState` structure:

**Code Entity Map: ServerState Relationships**
```mermaid
graph LR
    subgraph "ServerState (src/r2mcp.h:35-84)"
        INFO["info (ServerInfo)"]
        CAPS["capabilities (ServerCapabilities)"]
        MODES["Operational Flags:<br/>minimode<br/>readonly_mode<br/>http_mode<br/>frida_mode"]
        URLS["Service URLs:<br/>baseurl (r2 HTTP)<br/>svc_baseurl (supervisor)"]
        SECURITY["Security:<br/>sandbox (path)<br/>enabled_tools (RList*)"]
        RSTATE["rstate (RadareState):<br/>RCore* core<br/>file_opened"]
    end
    
    CLI["CLI Arguments"] --> MODES
    CLI --> SECURITY
    CLI --> URLS
    
    MODES --> TOOLS["Tool Logic (tools.c)"]
    SECURITY --> TOOLS
    RSTATE --> R2API["r2mcp_cmd()"]
    URLS --> R2API
```

**Key configuration fields**:

| Field | Type | Purpose |
|-------|------|---------|
| `minimode` | `bool` | Expose only essential tools for limited contexts. |
| `readonly_mode` | `bool` | Exclude mutating operations (e.g., write). |
| `http_mode` | `bool` | Use r2pipe HTTP instead of local `RCore`. |
| `sandbox` | `char*` | Restrict file opens to a specific directory. |
| `enabled_tools` | `RList*` | Whitelist of allowed tool names. |
| `svc_baseurl` | `char*` | Optional supervisor service for tool call mediation. |

The `ServerState` instance is passed to all subsystems, providing centralized access to configuration and radare2 state.

Sources: [src/r2mcp.h:35-84](), [src/r2mcp.h:116-117]()

## Deployment Artifacts

The build system produces three distinct artifacts for different use cases:

| Artifact | Description | Use Case |
|----------|-------------|----------|
| `r2mcp` | Standalone executable | Standard MCP server launched by AI clients via stdio. |
| `core_r2mcp` | Radare2 plugin | Loaded directly into an active radare2 session. |
| `r2mcp-svc` | Supervisor service | Optional mediator for intercepting and approving tool calls. |

**Operational modes**:
1. **Standalone mode**: AI client launches `r2mcp` directly, creating a local radare2 instance.
2. **Plugin mode**: Loaded into an existing radare2 session, sharing the session's state.
3. **HTTP client mode**: `r2mcp` connects to a remote radare2 instance via `baseurl` ([src/r2mcp.h:47-50]()).

Sources: [README.md:10-22](), [README.md:133-155](), [src/r2mcp.h:47-52]()

## Next Steps

- **[Purpose and Features](#1.1)**: Detailed feature descriptions including tool categories and security.
- **[System Architecture](#1.2)**: Deep dive into the relationship between components and the event loop.
- **[Deployment Modes](#1.3)**: Explanation of standalone, plugin, and HTTP modes.

---

