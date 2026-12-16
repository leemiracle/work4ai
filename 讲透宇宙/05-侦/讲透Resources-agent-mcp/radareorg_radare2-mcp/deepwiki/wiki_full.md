# Page: Overview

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

# Page: Purpose and Features

# Purpose and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/r2mcp.h](src/r2mcp.h)

</details>



## Overview

`r2mcp` is an MCP (Model Context Protocol) server that bridges AI assistants and the radare2 reverse engineering framework. It exposes radare2's binary analysis capabilities through a standardized JSON-RPC 2.0 protocol, enabling AI assistants to perform sophisticated reverse engineering tasks without requiring direct knowledge of radare2's command syntax.

The server translates structured requests from AI clients into radare2 commands, executes them through either local `RCore` instances or remote `r2pipe` connections, and returns results in JSON format optimized for AI consumption.

Sources: [README.md:1-21](), [src/r2mcp.h:18-84]()

## Key Capabilities

r2mcp provides four major capability areas:

1.  **Tool System** - 45+ binary analysis tools with mode-based filtering and security controls.
2.  **Prompt System** - Template-based prompts loaded from `.r2ai.md` files for guided analysis workflows.
3.  **Multiple Operational Modes** - Flexible deployment as a standalone server, radare2 plugin, or HTTP client via `http_mode`.
4.  **Defense-in-Depth Security** - Multi-layer access control including mode restrictions, whitelists, supervisor service, and filesystem sandboxing.

### Natural Language to Code Entity Bridge

The following diagram maps the conceptual flow from a user's natural language request through the specific code entities that handle the transition into the "Code Space".

**Diagram: Request Dispatch and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        USER["User Prompt"]
        CLIENT["MCP Client (Claude/VSCode)"]
    end

    subgraph "Bridge Layer (r2mcp Protocol)"
        RB["ReadBuffer (readbuffer.c)"]
        LOOP["r2mcp_eventloop (r2mcp.c)"]
        ROUTER["handle_request (r2mcp.c)"]
    end

    subgraph "Code Entity Space (radare2 Integration)"
        STATE["ServerState (r2mcp.h)"]
        TOOLS["tools_call (tools.c)"]
        SPECS["tool_specs (tools.c)"]
        R2CMD["r2mcp_cmd (r2mcp.c)"]
        RCORE["RCore (radare2)"]
    end

    USER --> CLIENT
    CLIENT -- "JSON-RPC" --> RB
    RB --> LOOP
    LOOP --> ROUTER
    ROUTER -- "Lookup" --> SPECS
    ROUTER -- "State Check" --> STATE
    ROUTER --> TOOLS
    TOOLS --> R2CMD
    R2CMD --> RCORE
```
Sources: [src/r2mcp.h:29-84](), [src/r2mcp.c:519-584](), [src/readbuffer.h:1-20]()

## Feature Details

### 1. Tool System Implementation

The tool system is the primary interface for AI agents. It is centered around the `ToolSpec` structure and the `tool_specs` array.

*   **Mode Filtering**: Tools are assigned a `ToolMode` (e.g., `TOOL_MODE_READONLY`, `TOOL_MODE_FRIDA`). The `ServerState` flags like `readonly_mode` [src/r2mcp.h:45-45]() and `frida_mode` [src/r2mcp.h:66-66]() determine which tools are registered during `tools_get_json`.
*   **Whitelisting/Blacklisting**: The `ServerState` contains `RList *enabled_tools` [src/r2mcp.h:76-76]() and `RList *disabled_tools` [src/r2mcp.h:82-82]() to provide fine-grained control over available functionality.
*   **Tool Descriptions**: Many tools include natural language hints (e.g., `<thought>` tags) in their descriptions to guide the LLM's reasoning process.

Sources: [src/r2mcp.h:71-82](), [src/tools.c:12-40]()

### 2. Operational Modes

`r2mcp` supports diverse execution environments:

| Mode | Implementation Detail | Description |
| :--- | :--- | :--- |
| **Standard** | `http_mode = false` | Uses native C APIs and a local `RCore` instance [src/r2mcp.h:30-30](). |
| **HTTP/Remote** | `http_mode = true` | Communicates with a remote radare2 instance via `baseurl` [src/r2mcp.h:48-50](). |
| **Frida** | `frida_mode = true` | Tailors toolset for dynamic instrumentation via `r2frida` [src/r2mcp.h:66-66](). |
| **Plugin** | `core_r2mcp.c` | Integrates directly into the radare2 shell as a command. |

Sources: [src/r2mcp.h:41-66]()

### 3. Security and Sandboxing

Security is enforced at multiple levels to ensure the AI agent cannot perform unauthorized actions:

*   **Filesystem Sandbox**: If `sandbox` path is set in `ServerState` [src/r2mcp.h:54-54](), `r2_open_file` validates that all file access stays within that directory [src/r2mcp.c:239-285]().
*   **Command Sanitization**: The `r2mcp_cmd` function filters dangerous shell characters (pipes, redirections) to prevent command injection [src/r2mcp.c:135-157]().
*   **Supervisor Service**: An optional `svc_baseurl` [src/r2mcp.h:52-52]() allows tool calls to be proxied to an external supervisor (`r2mcp-svc`) for manual or automated approval.

**Diagram: Security Validation Pipeline**
```mermaid
flowchart LR
    REQ["tools/call Request"]
    
    subgraph "Validation Logic (r2mcp.c / tools.c)"
        WH["Whitelist Check<br/>enabled_tools"]
        SAN["Command Sanitizer<br/>r2mcp_cmd"]
        SB["Sandbox Validation<br/>r2_open_file"]
    end
    
    SVC["Supervisor<br/>r2mcp-svc"]
    R2["radare2 Engine"]

    REQ --> WH
    WH --> SAN
    SAN --> SVC
    SVC --> SB
    SB --> R2
```
Sources: [src/r2mcp.h:52-56](), [src/r2mcp.c:135-157](), [src/r2mcp.c:239-285]()

### 4. Prompt System

The prompt system allows r2mcp to serve pre-defined analysis workflows. 
*   **Registry**: Prompts are stored in an `RList` within `ServerState->prompts` [src/r2mcp.h:83-83]().
*   **Discovery**: The server loads `.r2ai.md` files from a default directory or a custom `prompts_dir` [src/r2mcp.h:59-60]().
*   **Rendering**: Prompts support dynamic arguments, which are substituted before being sent to the client.

Sources: [src/prompts.c:1-14](), [src/r2mcp.h:59-62]()

## Tool Categories and Data Flow

r2mcp organizes its 45+ tools into logical categories that map to radare2 internal commands:

| Category | Key Tools | Internal r2 Command |
| :--- | :--- | :--- |
| **File Ops** | `openFile`, `closeFile` | `o`, `o-` |
| **Analysis** | `analyze`, `listFunctions` | `aa`, `afl` |
| **Inspection** | `disassemble`, `decompileFunction` | `pd`, `pdd` |
| **Metadata** | `listImports`, `listStrings` | `ii`, `iz` |
| **Modification** | `renameFunction`, `setComment` | `afn`, `CC` |

Sources: [src/tools.c:1014-1290]() (Note: Specific tool mappings are implemented via `r2mcp_cmd` calls within the tool handlers).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.c](src/main.c)
- [src/r2mcp.c](src/r2mcp.c)
- [src/r2mcp.h](src/r2mcp.h)

</details>



## Overview

The `r2mcp` system implements a three-layer architecture that bridges AI clients with the radare2 binary analysis framework. The system operates as a JSON-RPC 2.0 server over stdin/stdout, dispatching tool calls to either a local `RCore` instance or remote radare2 sessions via HTTP r2pipe.

## Three-Layer Architecture

The system is organized into three primary layers: client communication, core request processing, and radare2 integration.

### Overall System Architecture

```mermaid
graph TB
    subgraph "AI Clients"
        CLAUDE["Claude Desktop"]
        VSCODE["VS Code Copilot"]
        ZED["Zed Editor"]
        OTHER["Other MCP Clients"]
    end
    
    subgraph "r2mcp Core System"
        MAIN["main.c<br/>main()"]
        R2MCP_MAIN["r2mcp.c<br/>r2mcp_main()"]
        EVENTLOOP["r2mcp.c<br/>r2mcp_eventloop()"]
        TOOLS["tools.c<br/>tools_call()"]
        PROMPTS["prompts.c<br/>prompts_registry_init()"]
        
        MAIN --> R2MCP_MAIN
        R2MCP_MAIN --> EVENTLOOP
        EVENTLOOP --> TOOLS
        EVENTLOOP --> PROMPTS
    end
    
    subgraph "Radare2 Integration"
        R2API["r2api.inc.c<br/>r2mcp_cmd()"]
        R2STATE["ServerState<br/>Configuration"]
        R2CORE["RCore Instance"]
        
        TOOLS --> R2API
        PROMPTS --> R2API
        R2API --> R2STATE
        R2STATE --> R2CORE
    end
    
    subgraph "External Services"
        SUPERVISOR["r2mcp-svc<br/>Supervisor Service"]
        REMOTE_R2["Remote r2/iaito<br/>HTTP r2pipe"]
    end
    
    subgraph "Communication Layer"
        READBUF["readbuffer.c<br/>ReadBuffer"]
        JSONRPC["jsonrpc.c<br/>Response Formatting"]
        UTILS["utils.inc.c<br/>JSON Utilities"]
    end
    
    CLAUDE --> EVENTLOOP
    VSCODE --> EVENTLOOP
    ZED --> EVENTLOOP
    OTHER --> EVENTLOOP
    
    EVENTLOOP --> READBUF
    EVENTLOOP --> JSONRPC
    TOOLS --> JSONRPC
    TOOLS --> UTILS
    JSONRPC --> UTILS
    
    TOOLS -.check_supervisor_permission.-> SUPERVISOR
    R2API -.r2cmd_over_http.-> REMOTE_R2
```

**Sources:** [src/main.c:67-71](), [src/r2mcp.c:472-516](), [src/r2mcp.h:35-84](), [src/r2api.inc.c:1-50]()

## Core Components

The system is composed of distinct modules with well-defined responsibilities:

### Component Responsibilities

| Component | File | Primary Functions | Responsibility |
|-----------|------|-------------------|----------------|
| **Entry Point** | `main.c` | `main()`, `setup_signals()` | Command-line parsing, initialization, signal handling |
| **Event Loop** | `r2mcp.c` | `r2mcp_eventloop()`, `process_mcp_message()` | JSON-RPC message processing over stdin/stdout |
| **Request Router** | `r2mcp.c` | `handle_mcp_request()`, `handle_initialize()` | Method dispatch and capability negotiation |
| **Tool System** | `tools.c` | `tools_call()`, `tools_is_tool_allowed()` | Tool execution and permission enforcement |
| **Prompt System** | `prompts.c` | `prompts_get_json()`, `prompts_registry_init()` | Prompt loading and template rendering |
| **R2 Wrapper** | `r2api.inc.c` | `r2mcp_cmd()`, `r2_open_file()` | Radare2 command execution and state management |
| **JSON-RPC** | `jsonrpc.c` | `jsonrpc_success_response()`, `jsonrpc_error_response()` | Protocol message formatting |
| **Message Buffer** | `readbuffer.c` | `read_buffer_new()`, `read_buffer_get_message()` | Stdin stream buffering and message extraction |

**Sources:** [src/main.c:1-69](), [src/r2mcp.c:1-159](), [src/r2mcp.h:86-118]()

### Request Processing Pipeline

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Loop as "r2mcp_eventloop()"
    participant Buffer as "ReadBuffer"
    participant Handler as "handle_mcp_request()"
    participant Tools as "tools_call()"
    participant R2API as "r2mcp_cmd()"
    participant RCore as "RCore Instance"
    
    Client->>Loop: JSON-RPC via stdin
    Loop->>Buffer: read_buffer_append()
    Buffer->>Buffer: Extract complete message
    Buffer->>Loop: read_buffer_get_message()
    
    Loop->>Loop: process_mcp_message()
    Loop->>Handler: handle_mcp_request()
    
    alt Tool Call
        Handler->>Tools: tools_call()
        Tools->>Tools: tools_is_tool_allowed()
        Tools->>R2API: r2mcp_cmd()
        R2API->>RCore: r_core_cmd_str()
        RCore-->>R2API: Command output
        R2API-->>Tools: Filtered result
        Tools->>Tools: jsonrpc_tooltext_response()
    else Initialize
        Handler->>Handler: handle_initialize()
    else Prompts
        Handler->>Handler: handle_list_prompts()
    end
    
    Handler-->>Loop: JSON-RPC response
    Loop->>Client: Write to stdout
```

**Sources:** [src/r2mcp.c:472-516](), [src/r2mcp.c:394-456](), [src/r2mcp.c:131-159]()

## Central State Management

The `ServerState` structure serves as the central coordination point for all system configuration and operational state.

### ServerState Structure

The `ServerState` structure defined in [src/r2mcp.h:35-84]() contains:

**Server Identity and Capabilities:**
- `ServerInfo info` - Server name and version string [src/r2mcp.h:18-21]()
- `ServerCapabilities capabilities` - Supported features (tools, prompts, resources) [src/r2mcp.h:23-27]()
- `const char *instructions` - Usage instructions sent to clients

**Operational Modes:**
- `bool minimode` - Minimal tool set (minimal attack surface) [src/r2mcp.h:40]()
- `bool readonly_mode` - Only expose non-mutating tools [src/r2mcp.h:46]()
- `bool http_mode` - Connect to remote r2 via HTTP r2pipe instead of local RCore [src/r2mcp.h:48]()
- `bool permissive_tools` - Allow calling tools not explicitly enabled for current mode [src/r2mcp.h:41]()

**Security Configuration:**
- `char *sandbox` - Optional directory constraint for file operations [src/r2mcp.h:54]()
- `RList *enabled_tools` - Whitelist of allowed tool names (command-line `-e` flags) [src/r2mcp.h:76]()
- `RList *disabled_tools` - Blacklist of tool names (command-line `-D` flags) [src/r2mcp.h:82]()

**Service URLs:**
- `char *baseurl` - Remote r2pipe HTTP endpoint (when `http_mode` is true) [src/r2mcp.h:50]()
- `char *svc_baseurl` - Optional supervisor service URL for tool call mediation [src/r2mcp.h:52]()

**Radare2 Backend:**
- `RadareState rstate` - Contains `RCore *core`, `bool file_opened`, `char *current_file` [src/r2mcp.h:29-33]()

**Sources:** [src/r2mcp.h:18-84]()

## Operational Modes

The system supports multiple operational modes that determine which tools are available and how radare2 is accessed.

### Mode-Based Tool Filtering

```mermaid
graph TD
    REQUEST["Tool Request"] --> MODE_CHECK{"Check ServerState"}
    
    MODE_CHECK -->|"minimode=true"| MINI["TOOL_MODE_MINI"]
    MODE_CHECK -->|"readonly_mode=true"| RO["TOOL_MODE_RO"]
    MODE_CHECK -->|"http_mode=true"| HTTP["TOOL_MODE_HTTP"]
    MODE_CHECK -->|"normal"| NORMAL["TOOL_MODE_NORMAL"]
    
    MINI --> FILTER["tools_is_tool_allowed()"]
    RO --> FILTER
    HTTP --> FILTER
    NORMAL --> FILTER
    
    FILTER --> WHITELIST{"enabled_tools list?"}
    WHITELIST -->|Yes| CHECK_LIST["Check enabled_tools RList"]
    WHITELIST -->|No| PERMISSIVE{"permissive_tools?"}
    
    CHECK_LIST --> PERMISSIVE
    PERMISSIVE -->|Yes| ALLOW["Tool Allowed"]
    PERMISSIVE -->|No| STRICT["Strict Mode"]
    
    STRICT --> DENY["Tool Denied"]
    ALLOW --> EXECUTE["Execute Tool"]
```

**Mode Definitions:**
- **TOOL_MODE_MINI**: Minimal set of essential tools (security-focused deployments).
- **TOOL_MODE_RO**: Read-only tools that don't modify files or state.
- **TOOL_MODE_HTTP**: Tools compatible with remote r2pipe (no local file access).
- **TOOL_MODE_NORMAL**: Full tool set with all capabilities.

**Sources:** [src/r2mcp.h:40-48](), [src/main.c:206-212]()

### Backend Selection: Local vs HTTP

When `http_mode` is enabled, all radare2 commands are executed via HTTP POST requests to a remote r2pipe endpoint rather than direct `RCore` API calls.

```mermaid
graph LR
    CMD["r2mcp_cmd()"] --> CHECK{"ss->http_mode?"}
    
    CHECK -->|Yes| HTTP["r2cmd_over_http()"]
    CHECK -->|No| LOCAL["Local RCore"]
    
    HTTP --> POST["HTTP POST to baseurl"]
    
    LOCAL --> FILTER["r2_cmd_filter()"]
    FILTER --> EXEC["r_core_cmd_str()"]
```

**Sources:** [src/r2mcp.c:131-159](), [src/r2mcp.h:48-50]()

## Tool System Architecture

The tool system implements a registry-based architecture with multi-layer security controls.

### Tool Registry and Dispatch

The tool system is defined by the `tool_specs[]` array, where each entry is a `ToolSpec` structure. The `tools_call()` function implements the dispatch logic:

1. **Permission Check**: `tools_is_tool_allowed()` checks mode compatibility and whitelist.
2. **Supervisor Check**: Optional HTTP POST to `ss->svc_baseurl` for approval via `check_supervisor_permission()`.
3. **Execution**: Call registered implementation with `ServerState` and parsed arguments.
4. **Response Formatting**: Wrap result in JSON-RPC response envelope.

**Sources:** [src/r2mcp.h:71-82](), [src/r2mcp.c:131-159]()

## Radare2 Integration Layer

The `r2api.inc.c` file (included in `r2mcp.c`) provides wrapper functions that abstract radare2 interactions.

### Radare2 API Wrappers

```mermaid
graph TB
    subgraph "Public Wrappers (r2mcp.c)"
        INIT["r2mcp_state_init()"]
        FINI["r2mcp_state_fini()"]
        CMD["r2mcp_cmd()"]
        OPEN["r2_open_file()"]
        ANALYZE["r2_analyze()"]
    end
    
    subgraph "Internal Functions (r2api.inc.c)"
        R2STATE_SETTINGS["r2state_settings()"]
        R2_CMD_FILTER["r2_cmd_filter()"]
        R2CMD_OVER_HTTP["r2cmd_over_http()"]
        LOGCB["logcb()"]
    end
    
    subgraph "Radare2 Core API"
        R_CORE_NEW["r_core_new()"]
        R_CORE_CMD_STR["r_core_cmd_str()"]
        R_LOG_ADD_CALLBACK["r_log_add_callback()"]
    end
    
    INIT --> R_CORE_NEW
    INIT --> R2STATE_SETTINGS
    INIT --> R_LOG_ADD_CALLBACK
    
    CMD --> R2CMD_OVER_HTTP
    CMD --> R2_CMD_FILTER
    CMD --> R_CORE_CMD_STR
```

**Key Functions:**
- `r2mcp_state_init()`: Initializes `RCore`, configures settings, and registers `logcb` callback [src/r2mcp.c:106-117]().
- `r2mcp_cmd()`: Routes to HTTP or local execution with command filtering [src/r2mcp.c:131-159]().
- `r2mcp_state_fini()`: Cleans up `RCore` and state buffers [src/r2mcp.c:119-129]().

**Sources:** [src/r2mcp.c:106-159](), [src/r2mcp.h:97-108]()

## Summary

The `r2mcp` system architecture provides a clean, focused implementation of an MCP server that bridges AI assistants with the radare2 framework. The architecture prioritizes security via `r2_cmd_filter` and sandbox grains, while supporting flexible deployment through local `RCore` or remote `http_mode`.

**Sources:** [src/r2mcp.c:28-33](), [src/r2mcp.c:144-147]()

---

# Page: Deployment Modes

# Deployment Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/dsltest.c](src/dsltest.c)
- [src/main.c](src/main.c)
- [src/plugin.c](src/plugin.c)

</details>



## Purpose and Scope

This document describes the three distinct deployment modes supported by `r2mcp`, explaining how each mode is built, initialized, and operated. The deployment mode determines how `r2mcp` interacts with radare2's analysis engine and how it communicates with AI clients.

## Overview

`r2mcp` can be deployed in three fundamental modes, each producing different build artifacts and serving different use cases:

| Mode | Artifact | Communication | Radare2 Integration | Primary Use Case |
|------|----------|---------------|---------------------|------------------|
| **Standalone Executable** | `r2mcp` binary | stdin/stdout JSON-RPC | Local `RCore` instance | MCP server launched by AI clients |
| **HTTP Client** | `r2mcp` binary with `-u` flag | stdin/stdout JSON-RPC to client, HTTP to remote r2 | Remote r2pipe HTTP connection | Connect to existing r2/iaito sessions |
| **Plugin** | `core_r2mcp.so` shared library | Embedded in r2 session | Uses host r2 session's `RCore` | Testing and direct r2 integration |

Sources: [README.md:10-22](), [src/main.c:71-244](), [src/plugin.c:64-83]()

## Build Artifacts and Sources

The build system generates three distinct outputs from a shared codebase.

**Build Logic to Artifact Mapping**
```mermaid
graph TB
    subgraph "Source Files"
        MAIN["src/main.c"]
        R2MCP["src/r2mcp.c"]
        PLUGIN["src/plugin.c"]
        TOOLS["src/tools.c"]
        PROMPTS["src/prompts.c"]
        READBUF["src/readbuffer.c"]
        JSONRPC["src/jsonrpc.c"]
        DSL["src/dsltest.c"]
    end
    
    subgraph "Build Artifacts"
        EXEC["r2mcp<br/>(Executable)"]
        PLUGINSO["core_r2mcp.so<br/>(Shared Library)"]
    end
    
    MAIN --> EXEC
    R2MCP --> EXEC
    TOOLS --> EXEC
    PROMPTS --> EXEC
    READBUF --> EXEC
    JSONRPC --> EXEC
    DSL --> EXEC
    
    PLUGIN --> PLUGINSO
    R2MCP --> PLUGINSO
    TOOLS --> PLUGINSO
    PROMPTS --> PLUGINSO
    READBUF --> PLUGINSO
    JSONRPC --> PLUGINSO
    DSL --> PLUGINSO
```

- **`r2mcp` executable**: Uses `src/main.c` as the entry point [src/main.c:67-69]().
- **`core_r2mcp.so` plugin**: Uses `src/plugin.c` which defines `radare_plugin` [src/plugin.c:77-82]().

Sources: [src/main.c:1-71](), [src/plugin.c:1-84]()

## Standalone Executable Mode

### Architecture

The standalone mode is the primary deployment method for MCP integration. The `r2mcp` executable is launched by an AI client (Claude Desktop, VS Code Copilot, Zed) and manages its own radare2 core instance.

**Initialization Flow**
```mermaid
graph TB
    CLIENT["AI Client<br/>(Claude/VSCode/Zed)"]
    
    subgraph "r2mcp Process"
        MAIN["main()<br/>src/main.c:67"]
        R2MCP_MAIN["r2mcp_main()<br/>src/main.c:71"]
        ARGPARSE["r_getopt_next()<br/>src/main.c:98"]
        SS["ServerState ss<br/>src/main.c:199"]
        INIT["r2mcp_state_init()<br/>src/main.c:245"]
        LOOP["r2mcp_eventloop()<br/>src/main.c:288"]
    end
    
    subgraph "Radare2 Core"
        RCORE["RCore Instance<br/>ss.rstate.core"]
        LOADLIBS["r_core_loadlibs()<br/>src/main.c:251"]
    end
    
    CLIENT -->|"stdin/stdout"| LOOP
    MAIN --> R2MCP_MAIN
    R2MCP_MAIN --> ARGPARSE
    ARGPARSE --> SS
    SS --> INIT
    INIT --> RCORE
    RCORE --> LOADLIBS
    LOADLIBS --> LOOP
```

The standalone mode follows this sequence in `r2mcp_main`:
1. **Command-line parsing**: Processes flags like `-R` (readonly), `-m` (minimode), and `-s` (sandbox) [src/main.c:98-189]().
2. **ServerState construction**: Initializes the `ServerState` structure with operational flags [src/main.c:199-225]().
3. **r2 initialization**: Creates a local `RCore` instance via `r2mcp_state_init()` [src/main.c:245]().
4. **Plugin loading**: Loads r2 plugins and radare2rc unless the `-n` flag is set [src/main.c:250-254]().
5. **Event loop**: Enters `r2mcp_eventloop()` to process JSON-RPC requests [src/main.c:288]().

Sources: [src/main.c:67-288]()

### Configuration

The standalone executable accepts numerous flags documented in `r2mcp_help` [src/main.c:34-60]().

| Flag | Purpose | ServerState Field |
|------|---------|-------------------|
| `-m` | Minimode: expose minimal tool set | `ss.minimode` [src/main.c:206]() |
| `-R` | Read-only mode: only non-mutating tools | `ss.readonly_mode` [src/main.c:207]() |
| `-p` | Permissive tools: allow non-listed tools | `ss.permissive_tools` [src/main.c:208]() |
| `-r` | Enable `run_command` and `run_javascript` | `ss.enable_run_command_tool` [src/main.c:209]() |
| `-s [dir]` | Sandbox mode: restrict file access | `ss.sandbox` [src/main.c:214]() |
| `-e [tool]` | Tool whitelist (repeatable) | `ss.enabled_tools` [src/main.c:222]() |

Sources: [src/main.c:34-225]()

## HTTP Client Mode

### Architecture

HTTP client mode is activated with the `-u [url]` flag [src/main.c:112-116](). In this mode, `r2mcp` does not create a local `RCore` instance; instead, it connects to a remote radare2 or iaito instance via HTTP r2pipe.

**Key Differences from Standalone Mode**
The HTTP mode diverges at initialization [src/main.c:244-257]():
```c
if (!ss.http_mode) {
    if (!r2mcp_state_init (&ss)) {
        // ...
    }
    // ...
} else {
    r2mcp_log_pub (&ss, "HTTP r2pipe client mode active - skipping local r2 initialization");
}
```

When `http_mode` is true:
- No local `RCore` is created.
- `ss.rstate.core` remains `NULL`.
- `ss.baseurl` stores the remote endpoint [src/main.c:212]().
- Tool execution routes through HTTP r2pipe.

Sources: [src/main.c:112-212](), [src/main.c:244-257]()

## Plugin Mode

### Architecture

Plugin mode embeds `r2mcp` functionality directly into a radare2 session as a loadable core plugin. The plugin uses the host session's existing `RCore` instance.

**Plugin Registration**
The plugin is defined in `src/plugin.c` [src/plugin.c:64-83]():
- `r_core_plugin_r2mcp`: The core plugin definition [src/plugin.c:64-74]().
- `radare_plugin`: The library entry point for dynamic loading [src/plugin.c:77-82]().

**Lazy Initialization**
The plugin initializes `ServerState` lazily upon the first call to the `r2mcp` command [src/plugin.c:27-33]():
```c
if (!data->ss) {
    data->ss = R_NEW0 (ServerState);
    data->ss->rstate.core = core;
    data->ss->rstate.file_opened = true; 
}
```

### Command Interface

The plugin exposes a `r2mcp` command within radare2 sessions [src/plugin.c:15-24]().
- Running `r2mcp` without arguments calls `tools_print_table()` [src/plugin.c:36]().
- Running `r2mcp [args]` executes DSL tests via `r2mcp_run_dsl_tests()` [src/plugin.c:38]().

Sources: [src/plugin.c:1-84]()

## DSL Testing Mode

The `r2mcp` executable and plugin both support a Domain-Specific Language (DSL) for testing tools without a full MCP client.

**DSL Execution Logic**
```mermaid
graph LR
    INPUT["DSL String"]
    PARSE["run_statement()<br/>src/dsltest.c:14"]
    JSON["RJson args<br/>src/dsltest.c:112"]
    CALL["tools_call()<br/>src/dsltest.c:120"]
    OUTPUT["r_cons_printf()<br/>src/dsltest.c:134"]
    
    INPUT --> PARSE
    PARSE --> JSON
    JSON --> CALL
    CALL --> OUTPUT
```

- **Standalone**: Triggered by `-T [tests]` flag [src/main.c:148-150]().
- **Plugin**: Triggered by `r2mcp [tests]` command [src/plugin.c:38]().
- **Implementation**: `r2mcp_run_dsl_tests` iterates through semicolon-separated statements [src/dsltest.c:157-177]().

Sources: [src/dsltest.c:14-177](), [src/main.c:148-150](), [src/plugin.c:38]()

## Mode Comparison Matrix

| Feature | Standalone | HTTP Client | Plugin |
|---------|-----------|-------------|---------|
| **RCore Creation** | New instance | None (Remote) | Existing host core |
| **Communication** | JSON-RPC (stdio) | JSON-RPC (stdio) | r2 commands |
| **Prompt System** | Supported [src/main.c:241]() | Supported | Not supported |
| **Initialization** | `r2mcp_state_init` | Skipped | Lazy `R_NEW0` |
| **Primary Entry** | `main.c` | `main.c` | `plugin.c` |

Sources: [src/main.c:1-288](), [src/plugin.c:1-84](), [src/dsltest.c:1-177]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [meson.build](meson.build)
- [test2.sh](test2.sh)

</details>



## Purpose and Scope

This page provides an overview of the installation, build, and configuration options for `r2mcp`. It covers the prerequisites, available installation methods, build artifacts produced, and initial configuration for integrating with MCP clients. For detailed instructions on specific installation methods, see:
- [Installation via r2pm](#2.1) — Document the recommended installation method using radare2's package manager
- [Building from Source](#2.2) — Provide detailed instructions for building r2mcp from source using Meson or Autotools
- [Docker Installation](#2.3) — Explain how to build and run r2mcp in a Docker container
- [Integration with AI Clients](#2.4) — Document configuration for Claude Desktop, VS Code, Zed, and other MCP clients
- [Supervisor Service Setup](#2.5) — Explain how to configure and run the r2mcp-svc supervisor service for tool call mediation

The `r2mcp` system produces three distinct executables and supports multiple deployment modes. Understanding which artifacts you need and which installation method suits your use case is essential before proceeding.

## Installation Methods Overview

The following diagram illustrates the three primary installation approaches and the artifacts they produce:

```mermaid
graph TB
    subgraph "Installation_Methods"
        R2PM["r2pm -Uci r2mcp<br/>(Package Manager)"]
        MAKE["make install<br/>(Source Build)"]
        MESON["meson b && ninja -C b<br/>(Direct Build)"]
        DOCKER["docker build -t r2mcp<br/>(Container)"]
    end
    
    subgraph "Build_System"
        MESON_BUILD["meson.build"]
        MAKEFILE["Makefile"]
        
        R2PM --> MAKEFILE
        MAKE --> MAKEFILE
        MAKEFILE --> MESON_BUILD
        MESON --> MESON_BUILD
        DOCKER --> MESON_BUILD
    end
    
    subgraph "Build_Artifacts"
        EXEC["r2mcp executable<br/>MCP server binary"]
        PLUGIN["core_r2mcp.so<br/>radare2 plugin"]
        SVC["r2mcp-svc<br/>supervisor service"]
        
        MESON_BUILD --> EXEC
        MESON_BUILD --> PLUGIN
        MESON_BUILD --> SVC
    end
    
    subgraph "Installation_Locations"
        R2PM_BIN["~/.local/share/radare2/prefix/bin"]
        SYSTEM_BIN["/usr/local/bin"]
        BUILD_DIR["build directory"]
        CONTAINER["Docker container"]
        
        R2PM --> R2PM_BIN
        MAKE --> SYSTEM_BIN
        MESON --> BUILD_DIR
        DOCKER --> CONTAINER
    end
    
    subgraph "Usage_Contexts"
        MCP_CLIENT["MCP Clients<br/>Claude, VS Code, Zed"]
        R2_SESSION["radare2 session<br/>as plugin"]
        HTTP_SERVER["HTTP supervisor<br/>external service"]
        
        EXEC --> MCP_CLIENT
        PLUGIN --> R2_SESSION
        SVC --> HTTP_SERVER
    end
    
    R2PM_BIN --> MCP_CLIENT
    SYSTEM_BIN --> MCP_CLIENT
    BUILD_DIR --> MCP_CLIENT
    CONTAINER --> MCP_CLIENT
```

Sources: [README.md:23-154](), [meson.build:1-184]()

## Build Artifacts and Dependencies

The `r2mcp` build system produces three separate executables, each serving a distinct purpose:

| Artifact | Source Files | Purpose | Installation Required |
|----------|--------------|---------|----------------------|
| `r2mcp` | [meson.build:114-123]() | Main MCP server executable | Yes |
| `core_r2mcp` | [meson.build:125-134]() | radare2 loadable plugin | Optional |
| `r2mcp-svc` | [meson.build:178-185]() | HTTP supervisor service | Optional |

**Dependency Resolution Flow:**

```mermaid
graph TD
    subgraph "Dependency_Detection"
        PKG_CONFIG["pkg-config check<br/>r_core dependency"]
        FALLBACK["Manual library search"]
        
        PKG_CONFIG -->|found| R_CORE_DEP["r_core_dep"]
        PKG_CONFIG -->|not found| FALLBACK
    end
    
    subgraph "Platform_Specific_Search"
        WINDOWS["Windows/MSVC<br/>r2libdirs search"]
        UNIX["Unix-like<br/>r2_prefixes search"]
        
        FALLBACK --> WINDOWS
        FALLBACK --> UNIX
    end
    
    subgraph "Library_Search_Paths"
        USER_PREFIX["-Dr2_prefix option"]
        DEFAULT_PATHS["Default paths:<br/>C:/radare2/lib<br/>/usr/local/lib<br/>/opt/radare2/lib"]
        
        USER_PREFIX --> WINDOWS
        USER_PREFIX --> UNIX
        DEFAULT_PATHS --> WINDOWS
        DEFAULT_PATHS --> UNIX
    end
    
    subgraph "Required_Dependencies"
        R_CORE["r_core"]
        R_UTIL["r_util"]
        R_CONS["r_cons"]
        R_CONFIG["r_config"]
        R_SOCKET["r_socket (for r2mcp-svc)"]
    end
    
    WINDOWS --> R_CORE_DEP
    UNIX --> R_CORE_DEP
    
    R_CORE_DEP --> R_CORE
    R_CORE_DEP --> R_UTIL
    R_CORE_DEP --> R_CONS
    R_CORE_DEP --> R_CONFIG
    R_CORE_DEP --> R_SOCKET
    
    subgraph "Build_Outputs"
        R_CORE --> EXEC["r2mcp"]
        R_UTIL --> EXEC
        R_CONS --> EXEC
        R_CONFIG --> EXEC
        
        R_CORE --> PLUGIN["core_r2mcp.so"]
        R_UTIL --> PLUGIN
        
        R_SOCKET --> SVC_OUT["r2mcp-svc"]
        R_UTIL --> SVC_OUT
    end
```

Sources: [meson.build:10-111](), [meson.build:158-183]()

The dependency resolution process follows this logic:
1. Attempts `pkg-config` lookup for `r_core` [meson.build:10]()
2. Falls back to manual library search using platform-specific paths [meson.build:15-86]()
3. Searches candidate library names: `r_core`, `r_core-6`, `r_core6`, `r_core64`, `libr_core` [meson.build:65-66]()
4. Supports user-specified prefix via `-Dr2_prefix` option [meson.build:20-21, 46-47]()
5. Resolves additional dependencies: `r_util`, `r_cons`, `r_config`, `r_socket` [meson.build:88-111]()

## Prerequisites

Before installing `r2mcp`, ensure the following dependencies are met:

**Required:**
- **radare2 >= 6.1.2**: The reverse engineering framework that `r2mcp` wraps [README.md:4]()
- **radare2 development files**: Header files and libraries (`libr_core`, `libr_util`, etc.) [meson.build:10-111]()
- **C compiler**: gcc, clang, or MSVC with C11 support [meson.build:5]()
- **Build system**: Either Meson/Ninja or Make [README.md:135-154]()

**Optional:**
- **r2pm**: radare2 package manager (simplifies installation) [README.md:28-34]()
- **Docker**: For containerized deployment [README.md:55-61]()

**Platform-Specific Notes:**

| Platform | Notes |
|----------|-------|
| Linux | Install radare2-dev package or build from source |
| macOS | Install via homebrew or build from source |
| Windows | Use Meson and Ninja as defined in CI [README.md:149-154]() |

Sources: [README.md:1-8](), [meson.build:1-6]()

## Configuration Architecture

The following diagram shows how configuration flows from various sources into the `r2mcp` runtime:

```mermaid
graph TB
    subgraph "Configuration_Sources"
        CLI_ARGS["Command-line Arguments<br/>main.c parse_args"]
        ENV_VARS["Environment Variables<br/>R2MCP_*"]
        CLIENT_CONFIG["MCP Client Config<br/>claude_desktop_config.json<br/>mcp.json"]
        RUNTIME["Runtime Arguments<br/>passed via args array"]
    end
    
    subgraph "Configuration_File_Locations"
        CLAUDE_MAC["~/Library/Application Support/Claude/<br/>claude_desktop_config.json"]
        CLAUDE_WIN["%APPDATA%/Claude/<br/>claude_desktop_config.json"]
        VSCODE["~/Library/Application Support/Code/User/<br/>mcp.json"]
        ZED["~/.config/zed/<br/>settings.json"]
        
        CLIENT_CONFIG --> CLAUDE_MAC
        CLIENT_CONFIG --> CLAUDE_WIN
        CLIENT_CONFIG --> VSCODE
        CLIENT_CONFIG --> ZED
    end
    
    subgraph "Launch_Methods"
        R2PM_LAUNCH["r2pm -r r2mcp"]
        DIRECT_LAUNCH["r2mcp [args]"]
        DOCKER_LAUNCH["docker run r2mcp [args]"]
        
        CLIENT_CONFIG --> R2PM_LAUNCH
        CLIENT_CONFIG --> DIRECT_LAUNCH
        CLIENT_CONFIG --> DOCKER_LAUNCH
    end
    
    subgraph "r2mcp_Runtime"
        MAIN["main function"]
        STATE["ServerState initialization"]
        
        R2PM_LAUNCH --> MAIN
        DIRECT_LAUNCH --> MAIN
        DOCKER_LAUNCH --> MAIN
        CLI_ARGS --> MAIN
        ENV_VARS --> MAIN
        RUNTIME --> MAIN
        
        MAIN --> STATE
    end
    
    subgraph "Operational_Modes"
        MODE_NORMAL["Normal mode:<br/>full tool access"]
        MODE_READONLY["Readonly mode:<br/>-R flag"]
        MODE_MINI["Mini mode:<br/>-m flag"]
        MODE_HTTP["HTTP mode:<br/>-u <url>"]
        
        STATE --> MODE_NORMAL
        STATE --> MODE_READONLY
        STATE --> MODE_MINI
        STATE --> MODE_HTTP
    end
```

Sources: [README.md:68-131](), [meson.build:114-123]()

## Quick Start Guide

**Recommended Installation (via r2pm):**

```bash
# Install r2mcp
r2pm -Uci r2mcp

# Verify installation
r2pm -r r2mcp --version
```

**Basic Configuration for Claude Desktop:**

1. Open Claude Desktop configuration:
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`

2. Add `r2mcp` server:
```json
{
  "mcpServers": {
    "radare2": {
      "command": "r2pm",
      "args": ["-r", "r2mcp"]
    }
  }
}
```

3. Restart Claude Desktop

Sources: [README.md:28-90]()

## Common Configuration Patterns

The following table shows typical configuration patterns for different use cases:

| Use Case | Command Configuration | Args Configuration | Notes |
|----------|----------------------|-------------------|--------|
| Standard MCP | `"r2pm"` | `["-r", "r2mcp"]` | Recommended default [README.md:44-53]() |
| Direct executable | `"/usr/local/bin/r2mcp"` | `[]` | After `make install` [README.md:142-145]() |
| Docker | `"docker"` | `["run", "--rm", "-i", "-v", "/tmp/data:/data", "r2mcp"]` | Requires volume mount [README.md:63-67]() |
| Readonly mode | `"r2pm"` | `["-r", "r2mcp", "-R"]` | Prevents file modifications |
| HTTP mode | `"r2pm"` | `["-r", "r2mcp", "-u", "http://localhost:9080"]` | Connect to remote r2 |

Sources: [README.md:44-66]()

## Installation Method Comparison

| Method | Pros | Cons | Best For |
|--------|------|------|----------|
| **r2pm** | Simplest, automatic updates, no build required | Requires working r2pm | Production use, end users |
| **make install** | System-wide installation, familiar workflow | Requires build tools | System administrators |
| **meson/ninja** | Full control, fastest builds | Manual dependency setup | Development, debugging |
| **Docker** | Isolated environment, reproducible | Larger overhead, volume mounts needed | CI/CD, sandboxed execution |

## File System Layout

After installation, `r2mcp` files are organized as follows:

**r2pm Installation:**
```
~/.local/share/radare2/prefix/
├── bin/
│   └── r2mcp                    # Main executable
│   └── r2mcp-svc                # Supervisor service
└── lib/radare2/plugins/
    └── core_r2mcp.so            # radare2 plugin
```

**System Installation (make install):**
```
/usr/local/
├── bin/
│   └── r2mcp
│   └── r2mcp-svc
└── lib/radare2/<version>/
    └── core_r2mcp.so
```

Sources: [README.md:28-40](), [Makefile:1-5]()

## Integration with MCP Clients

`r2mcp` communicates with MCP clients using JSON-RPC 2.0 over stdin/stdout [README.md:20](). The client launches `r2mcp` as a subprocess and manages the communication channel. The following diagram illustrates the launch and initialization sequence:

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude/VS Code/Zed)"
    participant Config as "Client Config File"
    participant Launcher as "Launch Process<br/>(r2pm/docker/shell)"
    participant R2MCP as "r2mcp process<br/>main.c"
    
    Client->>Config: Read configuration
    Config-->>Client: command + args
    
    Client->>Launcher: spawn(command, args)
    Launcher->>R2MCP: execute with args
    
    R2MCP->>R2MCP: parse_args()
    R2MCP->>R2MCP: init ServerState
    
    Note over R2MCP: Listening on stdin
    
    Client->>R2MCP: initialize JSON-RPC request
    R2MCP->>R2MCP: Capability negotiation
    R2MCP-->>Client: initialize response
    
    Note over Client,R2MCP: Ready for tool/prompt requests
```

Sources: [README.md:68-131](), [meson.build:114-123]()

## Next Steps

After completing installation and basic configuration:
- See [Integration with AI Clients](#2.4) for client-specific setup details
- See [Supervisor Service Setup](#2.5) to enable tool call mediation
- See [Building from Source](#2.2) for advanced build configurations and troubleshooting

---

# Page: Installation via r2pm

# Installation via r2pm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the recommended installation method for `r2mcp` using `r2pm`, the radare2 package manager. `r2pm` provides automated dependency resolution, simplified updates, and proper integration with the radare2 ecosystem. This method is suitable for end users who want a straightforward installation process that aligns with standard radare2 plugin management.

For alternative installation methods, see **2.2 Building from Source** or **2.3 Docker Installation**. For post-installation configuration with AI clients, see **2.4 Integration with AI Clients**.

## What is r2pm

`r2pm` is radare2's official package manager that handles the installation of plugins, tools, and extensions. It manages:

- Package downloading and building from remote repositories. [README.md:30-34]()
- Binary installation to user-specific directories. [README.md:36-36]()
- Environment configuration for proper execution via the `-r` runner. [README.md:39-40]()
- Dependency resolution for radare2-related packages.

When installing `r2mcp` via `r2pm`, the package manager clones the repository, builds the binaries using the project's build system, and installs them into the `r2pm` prefix directory (typically `~/.local/share/radare2/prefix/bin` on Unix-like systems). [README.md:36-36]()

**r2pm Package Resolution and Code Entities**

```mermaid
graph TB
    USER["User Command:<br/>r2pm -Uci r2mcp"]
    
    UPDATE["r2pm -U<br/>Update Package Database"]
    CLONE["Clone radare2-mcp<br/>Repository"]
    BUILD["Build Process<br/>(Makefile / meson.build)"]
    
    subgraph "Code Entities / Artifacts"
        R2MCP["r2mcp<br/>(Main Executable)"]
        PLUGIN["core_r2mcp.so<br/>(RCorePlugin)"]
        SVC["r2mcp-svc<br/>(Supervisor Service)"]
    end
    
    subgraph "Installation Targets"
        BINDIR["r2pm bindir<br/>(prefix/bin/)"]
        PLUGDIR["r2 plugins dir<br/>(prefix/lib/radare2/...)"]
    end
    
    USER --> UPDATE
    UPDATE --> CLONE
    CLONE --> BUILD
    BUILD --> R2MCP
    BUILD --> PLUGIN
    BUILD --> SVC
    
    R2MCP --> BINDIR
    SVC --> BINDIR
    PLUGIN --> PLUGDIR
```
Sources: [README.md:30-40]()

## Installation Command

The standard installation command performs three operations in sequence:

```bash
r2pm -Uci r2mcp
```
[README.md:33-33]()

**Command Flag Breakdown:**

| Flag | Operation | Description |
|------|-----------|-------------|
| `-U` | Update | Refresh the `r2pm` package database from remote repositories. |
| `-c` | Clean | Remove any existing `r2mcp` build artifacts before reinstalling. |
| `-i` | Install | Clone, build, and install the `r2mcp` package. |

This command installs three primary components:
1. **r2mcp executable**: The standalone MCP server. [README.md:36-36]()
2. **core_r2mcp plugin**: The radare2 core plugin allowing `r2mcp` to run inside an `r2` session. [README.md:15-15]()
3. **r2mcp-svc**: The optional supervisor service for tool call mediation.

**Installation Sequence**

```mermaid
sequenceDiagram
    participant User
    participant r2pm
    participant GitHub as "radareorg/radare2-mcp"
    participant Build as "Makefile / Meson"
    participant FS as "Local Filesystem"
    
    User->>r2pm: r2pm -Uci r2mcp
    r2pm->>r2pm: Update database (-U)
    r2pm->>GitHub: Fetch r2mcp metadata/source
    GitHub-->>r2pm: Source Code
    r2pm->>Build: Run build (make/meson)
    Build-->>r2pm: Compiled Binaries
    r2pm->>FS: Copy r2mcp to r2pm bindir
    r2pm->>FS: Install core_r2mcp plugin
    r2pm-->>User: Installation Complete
```
Sources: [README.md:30-40]()

## Installation Verification

After installation, verify that `r2mcp` is properly installed and accessible through `r2pm`.

### Testing Execution

The `r2mcp` binary is not intended to be executed directly from a standard shell for interactive use; it expects JSON-RPC input on `stdin`. [README.md:20-20](), [README.md:36-36]()

To verify the installation via the `r2pm` runner:

```bash
r2pm -r r2mcp
```
[README.md:39-40]()

If successful, the process will start and wait for input. You can terminate it with `Ctrl+C`.

**r2pm Execution and Entry Point Association**

```mermaid
graph LR
    subgraph "Execution Layer"
        R2PM_R["r2pm -r r2mcp"]
        ENV["Environment Setup<br/>(R2_LIBR_PLUGINS, PATH)"]
    end
    
    subgraph "Code Entity Space (r2mcp)"
        MAIN["main()<br/>(Entry Point)"]
        STATE["ServerState<br/>(State Initialization)"]
        LOOP["r2mcp_eventloop()<br/>(JSON-RPC Loop)"]
        READ["ReadBuffer<br/>(Stdin Processing)"]
    end
    
    R2PM_R --> ENV
    ENV --> MAIN
    MAIN --> STATE
    STATE --> LOOP
    LOOP --> READ
```
Sources: [README.md:36-40](), [README.md:20-20]()

## MCP Client Configuration

Once installed via `r2pm`, configure your MCP client (Claude Desktop, VS Code, Zed, etc.) to launch `r2mcp` through the `r2pm` runner. This ensures that the server has access to the correct radare2 environment and libraries. [README.md:36-36]()

The standard configuration pattern is:

```json
{
  "mcpServers": {
    "radare2": {
      "command": "r2pm",
      "args": ["-r", "r2mcp"]
    }
  }
}
```
[README.md:44-53]()

### Client-Specific Paths

| Client | Configuration File Location |
|--------|----------------------------|
| **Claude Desktop (macOS)** | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| **Claude Desktop (Windows)** | `%APPDATA%\Claude\claude_desktop_config.json` |
| **VS Code (Copilot)** | `~/Library/Application Support/Code/User/mcp.json` (macOS) |
| **Zed Editor** | `~/.config/zed/settings.json` (Add to `context_servers`) |

Sources: [README.md:74-77](), [README.md:97-98](), [README.md:122-130]()

## Updating and Uninstallation

### Updating
To update to the latest version, simply re-run the installation command. The `-U` flag fetches the latest package definitions, and `-c` ensures a clean build. [README.md:33-33]()

```bash
r2pm -Uci r2mcp
```

### Uninstallation
To remove the package and its associated binaries from the `r2pm` prefix:

```bash
r2pm -u r2mcp
```

## Troubleshooting

1. **`r2pm` command not found**: Ensure `radare2` is installed on your system. [README.md:4-4]()
2. **Build failures**: Ensure you have a C compiler, `make`, and `pkg-config` installed. For Windows, `meson` and `ninja` are required. [README.md:149-154]()
3. **Client connection issues**: Verify that `r2pm -r r2mcp` runs without errors in your terminal. If it fails to start, check if `radare2` is in your `PATH`. [README.md:36-40]()

Sources: [README.md:30-40](), [README.md:149-154]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [autogen.sh](autogen.sh)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)
- [test2.sh](test2.sh)

</details>



This page provides detailed instructions for building r2mcp from source code using either the Meson build system or the legacy Autotools-based configuration script. Building from source gives you control over build options, enables development workflows, and allows installation on platforms without pre-built packages.

For installation via package manager, see [Installation via r2pm](#2.1). For Docker-based deployment, see [Docker Installation](#2.3).

## Prerequisites

Before building r2mcp, ensure the following dependencies are installed on your system:

| Dependency | Purpose | Detection Method |
|------------|---------|------------------|
| **radare2** | Core reverse engineering framework | `r2 -v` or `pkg-config r_core` |
| **C compiler** | gcc, clang, or MSVC | `gcc --version` or `cl.exe` |
| **pkg-config** | Dependency metadata lookup | `pkg-config --version` or `pkgconf --version` |
| **Meson** (recommended) | Modern build system | `meson --version` |
| **Ninja** (for Meson) | Fast build executor | `ninja --version` |
| **Make** (for Autotools) | Traditional build executor | `make --version` |

**Critical Requirement**: The radare2 development files must be installed. This typically means installing radare2 from source or via a package that includes headers (e.g., `radare2-dev` on Debian/Ubuntu).

Sources: [meson.build:1-11](), [configure:332-344](), [configure.acr:5-13]()

## Build System Architecture

r2mcp supports two build systems with different characteristics:

```mermaid
graph TB
    subgraph "Build System Options"
        MESON["Meson Build System<br/>(meson.build)<br/>Recommended"]
        AUTO["Autotools Build System<br/>(configure + Makefile)<br/>Legacy"]
    end
    
    subgraph "Configuration Phase"
        MESON --> MESON_SETUP["meson setup build<br/>- Detect dependencies<br/>- Validate environment<br/>- Generate ninja files"]
        AUTO --> CONFIGURE["./configure<br/>- Parse options<br/>- Run ACR checks<br/>- Generate Makefiles"]
    end
    
    subgraph "Compilation Phase"
        MESON_SETUP --> NINJA["ninja -C build<br/>- Parallel compilation<br/>- Fast incremental builds"]
        CONFIGURE --> MAKE["make -C src<br/>- Sequential compilation<br/>- Traditional workflow"]
    end
    
    subgraph "Build Artifacts"
        NINJA --> ARTIFACTS
        MAKE --> ARTIFACTS
        ARTIFACTS["r2mcp (executable)<br/>core_r2mcp.so (plugin)<br/>r2mcp-svc (service)"]
    end
```

**Sources:** [meson.build:1-184](), [Makefile:1-18](), [configure:1-507]()

### Meson (Recommended)

The Meson build system offers:
- **Fast parallel builds** with Ninja backend
- **Robust dependency detection** with fallback mechanisms
- **Cross-platform support** with unified configuration
- **Better error messages** and build diagnostics

### Autotools (Legacy)

The Autotools-based system uses ACR (AutoConf Replacement) and provides:
- **Traditional UNIX workflow** familiar to many developers
- **Shell-based configuration** with no Python dependency
- **Simpler debugging** of configuration logic
- **Compatibility** with older build environments

Sources: [meson.build:1-6](), [configure.acr:1-19]()

## Building with Meson

### Basic Build

```bash
# Clone the repository
git clone https://github.com/radareorg/radare2-mcp
cd radare2-mcp

# Configure the build
meson setup build

# Compile
ninja -C build

# Install system-wide (requires root)
sudo ninja -C build install
```

### Dependency Resolution Logic

The Meson build implements sophisticated dependency detection with multiple fallback strategies:

```mermaid
graph TD
    START["Dependency: r_core"]
    PKG_CHECK{"pkg-config<br/>available?"}
    PKG_FOUND{"r_core.pc<br/>found?"}
    PLATFORM{"Platform<br/>type?"}
    
    START --> PKG_CHECK
    PKG_CHECK -->|yes| PKG_FOUND
    PKG_CHECK -->|no| PLATFORM
    
    PKG_FOUND -->|yes| SUCCESS_PKG["Use pkg-config metadata<br/>CFLAGS and LDFLAGS"]
    PKG_FOUND -->|no| PLATFORM
    
    PLATFORM -->|Windows| WIN_SEARCH["Search Library Directories<br/>- r2_prefix/lib<br/>- r2_prefix/radare2/lib<br/>- ./radare2/lib<br/>- C:/radare2/lib"]
    PLATFORM -->|Unix-like| UNIX_SEARCH["Search Library Directories<br/>- r2_prefix/lib<br/>- r2_prefix/lib64<br/>- r2_prefix/radare2/lib"]
    
    WIN_SEARCH --> LIB_NAMES_WIN["Try Library Names<br/>r_core, libr_core"]
    UNIX_SEARCH --> LIB_NAMES_UNIX["Try Library Names<br/>r_core, r_core-6<br/>r_core6, r_core64<br/>libr_core"]
    
    LIB_NAMES_WIN --> FOUND{"Library<br/>found?"}
    LIB_NAMES_UNIX --> FOUND
    
    FOUND -->|yes| SUCCESS_MANUAL["Build dependency object<br/>with manual paths"]
    FOUND -->|no| ERROR["error: Cannot find r_core"]
    
    SUCCESS_PKG --> BUILD["Continue to Build"]
    SUCCESS_MANUAL --> BUILD
    ERROR --> HALT["Build halts"]
```

**Sources:** [meson.build:10-86](), [meson.build:88-111]()

### Key Configuration Options

The `-D` flag passes options to Meson:

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `r2_prefix` | string | (empty) | Manual radare2 installation path |
| `warning_level` | 0-3 | 2 | Compiler warning verbosity |
| `c_std` | string | c11 | C standard version |
| `prefix` | path | `/usr/local` | Installation prefix |

**Example with custom r2 installation:**

```bash
meson setup build -Dr2_prefix=/opt/radare2
```

Sources: [meson.build:1-6](), [meson.build:20-43]()

### Platform-Specific Configuration

#### Windows Build

The build system automatically configures for Windows using MSVC or MinGW:

```bash
# Using MSVC
meson setup build --backend=vs

# Using MinGW
meson setup build -Dr2_prefix=C:/radare2
```

The system:
1. Copies `config.h.w64` to `config.h` ([meson.build:134-141]())
2. Adds `/SUBSYSTEM:CONSOLE` and `/DEFAULTLIB:setupapi.lib` linker flags for MSVC ([meson.build:143-147]())
3. Searches Windows-specific library paths ([meson.build:18-29]())

#### Linux/macOS Build

For Unix-like systems:

```bash
meson setup build
```

The system:
1. Generates `config.h` from `src/config.h.acr` with version substitution ([meson.build:149-155]())
2. Adds `-D_GNU_SOURCE` and `-D_POSIX_C_SOURCE=200809L` defines ([meson.build:157]())
3. Uses standard library search paths ([meson.build:45-80]())

Sources: [meson.build:134-158]()

## Building with Autotools

### Basic Build

```bash
# Clone the repository
git clone https://github.com/radareorg/radare2-mcp
cd radare2-mcp

# Run configuration script
./configure

# Compile
make

# Install system-wide (requires root)
sudo make install

# Or install to user directory
make user-install
```

### Configuration Script Operation

The `configure` script performs the following checks:

```mermaid
sequenceDiagram
    participant User
    participant configure
    participant System
    participant pkgconfig as pkg-config
    participant r2 as radare2
    
    User->>configure: ./configure [options]
    
    configure->>System: Detect build/host/target
    System-->>configure: x86_64-unknown-linux-gnu
    
    configure->>System: Check for C compiler
    System-->>configure: gcc found
    
    configure->>configure: Test compile test.c
    
    configure->>System: Find pkg-config or pkgconf
    System-->>configure: /usr/bin/pkg-config
    
    configure->>pkgconfig: pkg-config --cflags r_core
    pkgconfig-->>configure: -I/usr/include/libr
    
    configure->>pkgconfig: pkg-config --libs r_core
    pkgconfig-->>configure: -lr_core -lr_util ...
    
    configure->>System: Find r2 executable
    System-->>configure: /usr/bin/r2
    
    configure->>r2: r2 -H R2_PREFIX
    r2-->>configure: /usr
    
    configure->>r2: r2 -H R2_USER_PLUGINS
    r2-->>configure: /home/user/.local/share/radare2/plugins
    
    configure->>r2: r2 -H R2_LIBR_PLUGINS
    r2-->>configure: /usr/lib/radare2/plugins
    
    configure->>configure: Generate src/config.h from template
    configure->>configure: Generate src/Makefile from template
    
    configure-->>User: Configuration complete
```

**Sources:** [configure:305-507](), [configure.acr:1-19]()

### Configuration Options

The configure script accepts standard Autotools options:

```bash
# Custom installation prefix
./configure --prefix=/opt/r2mcp

# Custom radare2 location (via environment)
R2_PREFIX=/opt/radare2 ./configure

# Custom compiler flags
./configure CFLAGS="-O3 -march=native"

# Help and available options
./configure --help
```

Common configure flags:

| Flag | Purpose |
|------|---------|
| `--prefix=PREFIX` | Installation prefix (default: `/usr/local`) |
| `--bindir=DIR` | Binary installation directory |
| `--libdir=DIR` | Library installation directory |
| `--help` | Display all available options |
| `--version` | Show configure script version |
| `--quiet` | Suppress verbose output |

Sources: [configure:132-189](), [configure:220-302]()

### Environment Variables

Key environment variables affecting the build:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CC` | C compiler command | `CC=clang ./configure` |
| `CFLAGS` | Compiler flags | `CFLAGS="-O2 -g"` |
| `LDFLAGS` | Linker flags | `LDFLAGS="-L/opt/lib"` |
| `PKGCONFIG` | pkg-config executable | `PKGCONFIG=pkgconf` |
| `R2` | radare2 executable path | `R2=/opt/bin/r2` |

Sources: [configure:177-185](), [configure:192-197]()

## Build Artifacts

Both build systems produce three primary artifacts:

```mermaid
graph LR
    subgraph "Build Process"
        SRC_MAIN["src/main.c<br/>src/r2mcp.c<br/>src/tools.c<br/>src/prompts.c<br/>src/readbuffer.c<br/>src/jsonrpc.c<br/>src/dsltest.c"]
        
        SRC_PLUGIN["src/plugin.c<br/>src/r2mcp.c<br/>src/tools.c<br/>src/prompts.c<br/>src/readbuffer.c<br/>src/jsonrpc.c<br/>src/dsltest.c"]
        
        SRC_SVC["svc/r2mcp-svc.c"]
    end
    
    SRC_MAIN --> EXE["r2mcp<br/>(executable)<br/>Standalone MCP server"]
    SRC_PLUGIN --> PLUGIN["core_r2mcp.so<br/>(shared library)<br/>Radare2 plugin"]
    SRC_SVC --> SVC["r2mcp-svc<br/>(executable)<br/>Supervisor service"]
    
    subgraph "Installation Paths"
        EXE --> BIN_PATH["/usr/local/bin/r2mcp<br/>or PREFIX/bin/r2mcp"]
        PLUGIN --> PLUGIN_PATH["R2_USER_PLUGINS or<br/>R2_LIBR_PLUGINS"]
        SVC --> SVC_PATH["/usr/local/bin/r2mcp-svc<br/>or PREFIX/bin/r2mcp-svc"]
    end
```

### 1. r2mcp Executable

- **Source files:** [meson.build:114-123]()
- **Purpose:** Standalone MCP server that can operate independently or connect to remote radare2 instances
- **Dependencies:** `r_core`, `r_util`, `r_cons`, `r_config`
- **Install target:** Enabled by default ([meson.build:166]())

### 2. core_r2mcp Plugin

- **Source files:** [meson.build:125-134]()
- **Purpose:** Loadable radare2 plugin that embeds MCP server functionality into r2 sessions
- **Format:** Shared library (`.so`, `.dylib`, or `.dll`)
- **Install target:** Disabled by default in Meson ([meson.build:175]()), must be manually installed
- **Dependencies:** Same as r2mcp executable

### 3. r2mcp-svc Service

- **Source file:** [meson.build:178-185]()
- **Purpose:** HTTP-based supervisor service for tool call mediation
- **Dependencies:** `r_socket`, `r_util`, `r_cons`
- **Install target:** Enabled by default ([meson.build:184]())

**Sources:** [meson.build:114-185]()

## Advanced Configuration

### Cross-Compilation

For cross-compilation, use Meson's built-in cross-file support:

```bash
# Create a cross-file (e.g., cross-arm.txt)
[binaries]
c = 'arm-linux-gnueabihf-gcc'
ar = 'arm-linux-gnueabihf-ar'
strip = 'arm-linux-gnueabihf-strip'

[host_machine]
system = 'linux'
cpu_family = 'arm'
cpu = 'armv7l'
endian = 'little'

# Configure with cross-file
meson setup build --cross-file cross-arm.txt -Dr2_prefix=/opt/arm-radare2
```

For Autotools:

```bash
./configure --host=arm-linux-gnueabihf --build=x86_64-linux-gnu
```

The configure script automatically detects cross-compilation and adjusts compiler selection ([configure:94-98]()).

Sources: [configure:94-98](), [configure:254-259]()

### Dependency Path Resolution

When radare2 is installed in a non-standard location:

**Meson approach:**

```bash
meson setup build -Dr2_prefix=/custom/path/to/radare2
```

This option:
1. Adds `/custom/path/to/radare2/lib` to library search paths ([meson.build:22]())
2. Adds `/custom/path/to/radare2/include/libr` to include paths ([meson.build:35]())
3. Searches both `lib` and `radare2/lib` subdirectories ([meson.build:52-56]())

**Autotools approach:**

```bash
PKG_CONFIG_PATH=/custom/path/to/radare2/lib/pkgconfig ./configure
```

Or rely on automatic r2 binary detection:

```bash
PATH=/custom/path/to/radare2/bin:$PATH ./configure
```

The configure script queries the `r2` binary for installation paths ([configure:419-445]()).

Sources: [meson.build:20-40](), [configure:391-445]()

## Installation Targets

### System-Wide Installation

```bash
# Meson
sudo ninja -C build install

# Autotools
sudo make install
```

Installs to `$PREFIX/bin` (default: `/usr/local/bin`).

### User Installation

For installation without root privileges:

```bash
# Autotools
make user-install
```

This installs:
- Executable to `$HOME/.local/bin/r2mcp`
- Plugin to user plugin directory (queried from `r2 -H R2_USER_PLUGINS`)

The user-install target is only available in the Autotools build system via the Makefile ([Makefile:1-5]()).

### Plugin Installation

The plugin must be manually installed to the radare2 plugin directory:

```bash
# Meson
cp build/core_r2mcp.so $(r2 -H R2_USER_PLUGINS)/

# Or to system plugin directory
sudo cp build/core_r2mcp.so $(r2 -H R2_LIBR_PLUGINS)/
```

Sources: [Makefile:1-5](), [configure.acr:11-13]()

## Troubleshooting

### Common Build Issues

#### Issue: "Cannot find r_core"

**Symptoms:** Configuration fails with missing dependency error.

**Diagnosis:**
- Check if radare2 development files are installed: `pkg-config --exists r_core`
- Verify r2 is in PATH: `which r2`
- Check library paths: `pkg-config --libs r_core`

**Solutions:**

1. Install radare2 development package:
```bash
# Debian/Ubuntu
sudo apt install radare2-dev

# Arch Linux
sudo pacman -S radare2
```

2. Build radare2 from source:
```bash
git clone https://github.com/radareorg/radare2
cd radare2
sys/install.sh
```

3. Specify radare2 location manually:
```bash
# Meson
meson setup build -Dr2_prefix=/path/to/radare2

# Autotools
PKG_CONFIG_PATH=/path/to/radare2/lib/pkgconfig ./configure
```

**Sources:** [meson.build:10-86](), [configure:379-390]()

#### Issue: "error: Cannot find valid PKGCONFIG"

**Symptoms:** Configure script fails to find pkg-config.

**Solution:**
```bash
# Install pkg-config or pkgconf
sudo apt install pkg-config

# Or specify path
PKGCONFIG=/usr/local/bin/pkg-config ./configure
```

**Sources:** [configure:345-377]()

#### Issue: Windows Library Search Failures

**Symptoms:** On Windows, Meson cannot find radare2 libraries even though r2 is installed.

**Solution:**
Explicitly set the radare2 prefix:
```cmd
meson setup build -Dr2_prefix=C:\radare2
```

Or ensure radare2 libraries are in one of the default search paths:
- `C:\radare2\lib`
- Current directory `\radare2\lib`

**Sources:** [meson.build:18-43]()

#### Issue: Plugin Loading Failure

**Symptoms:** `r2 -i core_r2mcp.so` fails or plugin not recognized.

**Diagnosis:**
- Verify plugin format matches system (`.so` on Linux, `.dylib` on macOS, `.dll` on Windows)
- Check radare2 version compatibility
- Ensure plugin is in correct directory

**Solution:**
```bash
# Check radare2 plugin paths
r2 -H R2_USER_PLUGINS
r2 -H R2_LIBR_PLUGINS

# Copy plugin to user directory
cp core_r2mcp.so $(r2 -H R2_USER_PLUGINS)/

# Test plugin loading
r2 -i core_r2mcp.so /bin/ls
```

**Sources:** [configure.acr:12-13]()

### Build Configuration Diagnostics

To diagnose build configuration issues:

**Meson:**
```bash
# Show configuration details
meson configure build

# Reconfigure with verbose output
meson setup build --wipe -v
```

**Autotools:**
```bash
# Show what dependencies are required
./configure --report

# Quiet mode showing only errors
./configure -q

# Show version
./configure --version
```

**Sources:** [configure:241-248](), [configure:232-240]()

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/docker/Dockerfile](dist/docker/Dockerfile)

</details>



This document describes how to build and deploy `r2mcp` using Docker containers. Docker provides an isolated, reproducible environment for running `r2mcp` without installing radare2 and dependencies directly on the host system.

## Purpose and Scope

Docker deployment packages `r2mcp` and its **radare2** dependencies into a container image based on Alpine Linux [dist/docker/Dockerfile:1](). This approach is useful for:

- **Isolated environments**: Running `r2mcp` without modifying the host system.
- **Reproducible builds**: Ensuring consistent behavior across different machines using a multi-stage build [dist/docker/Dockerfile:1-29]().
- **Simplified dependency management**: All radare2 dependencies (build-base, git, pkgconfig, meson, ninja, etc.) are bundled in the image [dist/docker/Dockerfile:4-15]().
- **Multi-platform deployment**: Using a consistent environment regardless of host OS.

The Docker container runs the standalone `r2mcp` executable in the same stdin/stdout communication model as native installations [README.md:20](), making it transparent to MCP clients.

## Building the Docker Image

The repository includes a `Dockerfile` located in `dist/docker/Dockerfile` (and typically symlinked or copied to the root for convenience) that defines the container image build process.

### Build Command

Build the Docker image using the standard Docker build command:

```bash
docker build -t r2mcp .
```

This command:
1.  Starts from an `alpine:latest` base [dist/docker/Dockerfile:1]().
2.  Installs necessary build tools including `meson`, `ninja`, and `python3` [dist/docker/Dockerfile:4-15]().
3.  Clones and installs **radare2** from source using `./sys/install.sh` [dist/docker/Dockerfile:19-22]().
4.  Clones **radare2-mcp**, runs `./configure`, and compiles the project with `make` [dist/docker/Dockerfile:24-27]().
5.  Copies the resulting `r2mcp` binary to `/usr/local/bin/` [dist/docker/Dockerfile:28]().
6.  Sets the `ENTRYPOINT` to the `r2mcp` binary [dist/docker/Dockerfile:38]().

### Docker Build Logic

```mermaid
graph TB
    subgraph "Build Stage (Alpine)"
        A["apk add deps"] --> B["git clone radare2"]
        B --> C["./sys/install.sh"]
        C --> D["git clone radare2-mcp"]
        D --> E["make"]
        E --> F["cp src/r2mcp /usr/local/bin/"]
    end
    
    subgraph "Runtime Configuration"
        F --> G["WORKDIR /data"]
        G --> H["VOLUME /data"]
        H --> I["ENV R2MCP_DEBUG=0"]
        I --> J["ENTRYPOINT /usr/local/bin/r2mcp"]
    end

    style J stroke-width:4px
```
**Diagram: Docker Image Build Pipeline**

Sources: [dist/docker/Dockerfile:1-42](), [README.md:55-61]()

## MCP Client Configuration

### Standard Docker Configuration

To use the Docker image, update your MCP client configuration to call the `docker` command instead of the `r2mcp` binary directly.

#### Claude Desktop Configuration
**Path**: `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows).

```json
{
  "mcpServers": {
    "radare2": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "-v", "/tmp/data:/data", "r2mcp"]
    }
  }
}
```

#### VS Code Configuration
**Path**: `~/Library/Application Support/Code/User/mcp.json` (macOS).

```json
{
  "servers": {
    "radare2": {
      "type": "stdio",
      "command": "docker",
      "args": ["run", "--rm", "-i", "-v", "/tmp/data:/data", "r2mcp"]
    }
  }
}
```

Sources: [README.md:63-67](), [README.md:70-109]()

### Docker Command Arguments

| Flag | Purpose |
|------|---------|
| `run` | Create and start a new container. |
| `--rm` | Automatically remove the container when it exits to save space. |
| `-i` | **Critical**: Keep stdin open for JSON-RPC communication [dist/docker/Dockerfile:41-42](). |
| `-v /tmp/data:/data` | Mount host directory for binary analysis [README.md:66](). |
| `r2mcp` | The name of the tagged image. |

## Volume Mounting for Binary Analysis

Since `r2mcp` runs inside a container, it cannot directly access files on your host machine. You must mount a volume to bridge the host filesystem and the container's `/data` directory [dist/docker/Dockerfile:31-32]().

```mermaid
graph LR
    subgraph "Host_OS"
        [host_path]("/tmp/data/binary.elf")
    end
    
    subgraph "Docker_Container"
        [r2mcp_process]("r2mcp")
        [container_path]("/data/binary.elf")
    end
    
    [host_path] -. "-v /tmp/data:/data" .-> [container_path]
    [container_path] --> [r2mcp_process]
    [MCP_Client] -- "JSON-RPC (stdin)" --> [r2mcp_process]
```
**Diagram: Docker Volume Mapping for Binary Analysis**

### File Path Translation
When instructing an AI agent to analyze a file, use the path as it appears **inside** the container.
- **Host path**: `/home/user/bins/crackme`
- **Mount command**: `-v /home/user/bins:/data`
- **AI Command**: "Open /data/crackme"

Sources: [dist/docker/Dockerfile:30-32](), [README.md:63-67]()

## Container Communication Model

The Docker container maintains the same stdin/stdout JSON-RPC communication model as native installations. The `-i` flag is mandatory because `r2mcp` relies on a persistent stdin stream to receive tool calls and prompt requests [dist/docker/Dockerfile:41-42]().

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude/Zed)"
    participant Docker as "Docker Engine"
    participant R2MCP as "r2mcp (Inside Container)"
    
    Client->>Docker: docker run -i --rm r2mcp
    Docker->>R2MCP: Start Process
    R2MCP-->>Client: JSON-RPC "initialize" response
    Client->>R2MCP: tools/call (list_files)
    R2MCP->>R2MCP: Check /data directory
    R2MCP-->>Client: tool response (JSON)
```
**Diagram: Container Communication Flow**

Sources: [dist/docker/Dockerfile:38-42](), [README.md:20]()

## Security and Environment

### Environment Variables
The Dockerfile sets `R2MCP_DEBUG=0` by default [dist/docker/Dockerfile:35](). You can override this to enable debug logging:
```bash
docker run -i --rm -e R2MCP_DEBUG=1 r2mcp
```

### Sandbox and Read-Only
Because the container is already isolated, it provides a natural sandbox. However, you can still use `r2mcp` internal security features:
- **Read-only**: Use the `-R` flag (if supported by your entrypoint override) to prevent modifications to the binary.
- **Restricted tools**: Limit the AI to specific radare2 commands [README.md:18-19]().

Sources: [dist/docker/Dockerfile:34-35](), [README.md:18]()

---

# Page: Integration with AI Clients

# Integration with AI Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how to configure various AI clients to use `r2mcp` as an MCP (Model Context Protocol) server. It covers the client-side configuration required after `r2mcp` has been installed via one of the methods described in [Installation via r2pm](#2.1), [Building from Source](#2.2), or [Docker Installation](#2.3). 

The focus is on configuring the AI client to launch `r2mcp` with the correct command and arguments, establish stdin/stdout communication, and properly format configuration files for different platforms and editors. For information about the MCP protocol implementation itself, see [MCP Protocol Implementation](#6). For server-side configuration and operational modes, see [Entry Point and Initialization](#3.1).

---

## Communication Model Overview

All AI clients communicate with `r2mcp` using the same underlying mechanism: they launch `r2mcp` as a subprocess and exchange JSON-RPC 2.0 messages over stdin/stdout. The configuration for each client specifies how to invoke the `r2mcp` executable and what arguments to pass.

### Client-Server Launch Sequence

```mermaid
sequenceDiagram
    participant User
    participant AIClient["AI Client<br/>(Claude/VSCode/Zed)"]
    participant Shell["Shell Process<br/>(r2pm/docker/direct)"]
    participant r2mcp["r2mcp executable"]
    
    User->>AIClient: "Start AI session"
    AIClient->>AIClient: "Read config file<br/>(claude_desktop_config.json/<br/>mcp.json/settings.json)"
    AIClient->>Shell: "Launch command + args<br/>e.g., r2pm -r r2mcp"
    Shell->>r2mcp: "Execute r2mcp binary"
    r2mcp->>r2mcp: "Initialize ServerState<br/>Parse CLI args<br/>main.c"
    r2mcp->>AIClient: "Write to stdout<br/>(JSON-RPC ready)"
    
    loop "Active Session"
        AIClient->>r2mcp: "JSON-RPC request<br/>(stdin)"
        r2mcp->>r2mcp: "Process in event loop<br/>r2mcp_eventloop()"
        r2mcp->>AIClient: "JSON-RPC response<br/>(stdout)"
    end
    
    User->>AIClient: "End AI session"
    AIClient->>r2mcp: "Close stdin"
    r2mcp->>r2mcp: "Cleanup and exit"
```

**Sources:** [README.md:36-41](), [README.md:8-9](), [README.md:20]()

---

## Configuration File Formats

Each AI client uses a different JSON schema for its MCP server configuration. However, all configurations share common elements: a command to execute and an array of arguments.

### Common Configuration Structure

| Element | Description | Example Values |
|---------|-------------|----------------|
| **command** | Executable to launch r2mcp | `"r2pm"`, `"docker"`, `"/usr/local/bin/r2mcp"` |
| **args** | Arguments passed to command | `["-r", "r2mcp"]`, `["run", "--rm", "-i", "r2mcp"]` |
| **env** | Optional environment variables | `{"R2MCP_READONLY": "1"}` |

```mermaid
graph TB
    subgraph "Configuration File Structure"
        CONFIG["AI Client Config File<br/>(JSON)"]
        
        CONFIG --> COMMAND["command: string<br/>Executable path or alias"]
        CONFIG --> ARGS["args: string[]<br/>Command-line arguments"]
        CONFIG --> ENV["env: object<br/>(optional)<br/>Environment variables"]
    end
    
    subgraph "Invocation Methods"
        COMMAND --> R2PM["r2pm wrapper<br/>Resolves to installed binary"]
        COMMAND --> DOCKER["docker<br/>Containerized execution"]
        COMMAND --> DIRECT["Direct path<br/>/usr/local/bin/r2mcp"]
        
        R2PM --> R2MCP_BIN["r2mcp executable"]
        DOCKER --> R2MCP_CONTAINER["r2mcp in container"]
        DIRECT --> R2MCP_BIN
    end
    
    subgraph "Runtime Process"
        R2MCP_BIN --> MAIN["main() function<br/>main.c"]
        R2MCP_CONTAINER --> MAIN
        
        MAIN --> ARGPARSE["Parse CLI arguments<br/>ServerState initialization"]
        MAIN --> EVENTLOOP["r2mcp_eventloop()<br/>stdin/stdout communication"]
    end
```

**Sources:** [README.md:44-53](), [README.md:64-66]()

---

## Claude Desktop Integration

Claude Desktop is one of the most common clients for `r2mcp`. Configuration involves editing a platform-specific JSON file.

### Configuration File Locations

| Platform | Configuration Path |
|----------|-------------------|
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| **Windows** | `%APPDATA%\Claude\claude_desktop_config.json` |

### Configuration Steps

1. Open Claude Desktop
2. Press `CMD + ,` (macOS) to access Developer settings
3. Locate and edit the configuration file using the paths above [README.md:74-77]()
4. Add the `r2mcp` server configuration [README.md:81-90]()
5. Restart Claude Desktop

### Recommended Configuration

Using `r2pm` (recommended):

```json
{
  "mcpServers": {
    "radare2": {
      "command": "r2pm",
      "args": ["-r", "r2mcp"]
    }
  }
}
```

Using Docker:

```json
{
  "mcpServers": {
    "radare2": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "-v", "/tmp/data:/data", "r2mcp"]
    }
  }
}
```

### Claude Configuration Schema

```mermaid
graph LR
    ROOT["claude_desktop_config.json"]
    
    ROOT --> MCPSERVERS["mcpServers: object<br/>Container for all MCP servers"]
    
    MCPSERVERS --> SERVER1["radare2: object<br/>Server identifier"]
    MCPSERVERS --> SERVERN["...<br/>Other servers"]
    
    SERVER1 --> CMD1["command: string<br/>Launch command"]
    SERVER1 --> ARGS1["args: string[]<br/>Command arguments"]
    SERVER1 --> ENV1["env: object<br/>(optional)"]
    
    CMD1 --> EXEC["Executed by Claude<br/>subprocess.spawn()"]
```

**Sources:** [README.md:70-90](), [README.md:63-67]()

---

## VS Code Integration

Visual Studio Code with GitHub Copilot supports MCP servers through its Copilot Chat extension. Configuration uses a different JSON schema than Claude Desktop.

### Configuration File Location

The MCP configuration for VS Code is typically stored at:

- **macOS**: `~/Library/Application Support/Code/User/mcp.json` [README.md:97]()

### Configuration Steps

1. Open Command Palette: `CMD + Shift + P` (macOS) or `Ctrl + Shift + P` (Windows/Linux)
2. Search for and select: `Copilot: Open User Configuration` [README.md:97]()
3. Add the `r2mcp` server configuration [README.md:101-111]()
4. Save and restart VS Code if necessary

### Recommended Configuration

```json
{
  "servers": {
    "radare2": {
      "type": "stdio",
      "command": "r2pm",
      "args": ["-r", "r2mcp"]
    }
  },
  "inputs": []
}
```

### VS Code Configuration Schema

The VS Code configuration differs from Claude's by requiring an explicit `type` field set to `"stdio"` and using `servers` instead of `mcpServers`.

| Field | Required | Description |
|-------|----------|-------------|
| `type` | Yes | Must be `"stdio"` for stdin/stdout communication |
| `command` | Yes | Executable to launch |
| `args` | Yes | Array of command arguments |
| `inputs` | Yes | Array of input configurations (can be empty) |

```mermaid
graph TB
    VSCODE_CONFIG["mcp.json<br/>(VS Code User Config)"]
    
    VSCODE_CONFIG --> SERVERS["servers: object"]
    VSCODE_CONFIG --> INPUTS["inputs: array<br/>(required, can be empty)"]
    
    SERVERS --> R2["radare2: object"]
    
    R2 --> TYPE["type: 'stdio'<br/>(Required for VS Code)"]
    R2 --> COMMAND["command: string"]
    R2 --> ARGS["args: string[]"]
    
    TYPE --> COPILOT["Copilot Chat Extension"]
    COMMAND --> COPILOT
    ARGS --> COPILOT
    
    COPILOT --> SPAWN["Launch r2mcp via<br/>child_process.spawn()"]
    SPAWN --> R2MCP["r2mcp process<br/>stdin/stdout pipes"]
```

**Sources:** [README.md:92-111]()

---

## Zed Integration

Zed editor supports MCP servers through its context server mechanism. Configuration is added to Zed's settings.

### Configuration Steps

1. Open Command Palette: `CMD + Shift + P` (macOS) or `Ctrl + Shift + P` (Windows/Linux)
2. Search for: `agent: open configuration` or simply `settings` [README.md:118]()
3. Add the `r2mcp` server to the `context_servers` section [README.md:121-130]()

### Recommended Configuration

```json
{
  "context_servers": {
    "r2-mcp-server": {
      "source": "custom",
      "command": "r2pm",
      "args": ["-r", "r2mcp"],
      "env": {}
    }
  }
}
```

### Zed Configuration Schema

Zed uses `context_servers` terminology and requires a `source` field set to `"custom"`.

| Field | Required | Description |
|-------|----------|-------------|
| `source` | Yes | Must be `"custom"` for user-provided servers |
| `command` | Yes | Executable to launch |
| `args` | Yes | Array of command arguments |
| `env` | Optional | Object containing environment variables |

**Note:** Zed requires a separate LLM agent (Claude, Gemini, etc.) to be configured to use the context server. [README.md:131]()

**Sources:** [README.md:113-132]()

---

## Other MCP Clients

### OpenWebUI and Local Models

For OpenWebUI and local language models, users often utilize proxies or bridges. The `r2mcp` server provides a direct stdin/stdout communication model [README.md:20]() which is the standard for MCP.

### Generic MCP Client Configuration

Any MCP-compatible client can use `r2mcp` by launching it as a subprocess with JSON-RPC 2.0 communication over stdin/stdout. The minimal requirements are:

1. **Launch mechanism**: Ability to spawn a subprocess with custom command and arguments
2. **IPC protocol**: JSON-RPC 2.0 over stdin/stdout
3. **Initialization**: Send `initialize` method per MCP protocol
4. **Message framing**: JSON-RPC messages processed via an internal event loop.

```mermaid
graph TB
    subgraph "Generic MCP Client Requirements"
        CLIENT["Any MCP Client"]
        
        CLIENT --> REQ1["Subprocess spawning<br/>process.spawn/exec"]
        CLIENT --> REQ2["stdin/stdout pipes<br/>bidirectional communication"]
        CLIENT --> REQ3["JSON-RPC 2.0 support<br/>request/response pairing"]
        CLIENT --> REQ4["MCP protocol<br/>initialize handshake"]
    end
    
    subgraph "r2mcp Expectations"
        R2MCP_PROC["r2mcp process"]
        
        R2MCP_PROC --> STDIN["Read from stdin"]
        R2MCP_PROC --> STDOUT["Write to stdout"]
        R2MCP_PROC --> EVENTLOOP["r2mcp_eventloop()<br/>Message processing"]
    end
    
    REQ1 --> R2MCP_PROC
    REQ2 --> STDIN
    REQ2 --> STDOUT
    REQ3 --> EVENTLOOP
    REQ4 --> EVENTLOOP
```

**Sources:** [README.md:20](), [README.md:36-41]()

---

## Configuration Options and Command-Line Arguments

While AI clients typically launch `r2mcp` without additional arguments, the server supports various options that can be passed through the `args` array.

### Common Command-Line Options

| Argument | Description | Example Configuration |
|----------|-------------|----------------------|
| `-r` | Read-only mode (via r2pm wrapper) | `"args": ["-r", "r2mcp"]` [README.md:49]() |
| `-u <url>` | Connect to remote r2 via r2pipe | `"args": ["-r", "r2mcp", "-u", "http://localhost:9080"]` [README.md:17]() |

### Security Features

Environment variables or arguments can be used to enforce security [README.md:18]():

- **Readonly mode**: Prevents modifications to the binary.
- **Sandbox lock**: Restricts file system access.
- **Restrict tools**: Fine-grained control over which radare2 tools are exposed.

**Sources:** [README.md:10-21](), [README.md:49]()

---

## Configuration Verification

After configuring an AI client, verify that `r2mcp` is properly integrated.

### Verification Steps

1. **Restart the AI client** after modifying configuration files.
2. **Check for r2mcp in available tools**: Ask the AI "what tools do you have?" or look for MCP server indicators.
3. **Test basic functionality**: Request a simple operation like "list the available r2mcp tools".

### Testing Configuration Manually

To test if `r2mcp` launches correctly, run the configured command manually:

```bash
# Using r2pm wrapper
$ r2pm -r r2mcp
```

The binary should wait for JSON-RPC input and not exit immediately if it is waiting for an MCP client handshake. [README.md:36-41]()

**Sources:** [README.md:36-41](), [README.md:12-21]()

---

## Platform-Specific Considerations

### macOS

- Configuration files are typically in `~/Library/Application Support/` [README.md:76]()
- Standard install via `make install` places binary in `/usr/local/bin` [README.md:145]()

### Windows

- Configuration files use `%APPDATA%` environment variable [README.md:77]()
- Building is done via `meson` and `ninja` [README.md:149-154]()

```mermaid
graph TB
    subgraph "Platform Configuration Mapping"
        MACOS["macOS"]
        WINDOWS["Windows"]
        
        MACOS --> MAC_CONFIG["~/Library/Application Support/<br/>Claude/claude_desktop_config.json<br/>Code/User/mcp.json"]
        MACOS --> MAC_BIN["/usr/local/bin/r2mcp"]
        
        WINDOWS --> WIN_CONFIG["%APPDATA%/<br/>Claude/claude_desktop_config.json"]
        WINDOWS --> WIN_BUILD["meson b && ninja -C b"]
    end
    
    MAC_BIN --> R2MCP["r2mcp executable"]
    WIN_BUILD --> R2MCP
    
    R2MCP --> STDIO["stdin/stdout<br/>JSON-RPC 2.0 communication"]
```

**Sources:** [README.md:74-77](), [README.md:145](), [README.md:149-154]()

---

# Page: Supervisor Service Setup

# Supervisor Service Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [svc/Makefile](svc/Makefile)
- [svc/README.md](svc/README.md)
- [svc/r2mcp-svc.c](svc/r2mcp-svc.c)

</details>



This document covers the configuration and operation of the `r2mcp-svc` supervisor service, an optional HTTP server that provides human-in-the-loop control over tool execution. The supervisor intercepts tool calls before execution, allowing inspection, modification, or rejection of requests from AI clients.

For information about configuring AI clients to use r2mcp, see [2.4 Integration with AI Clients](). For information about the tool system architecture and security model, see [4 Tool System]() and [4.4 Supervisor Integration]().

---

## Purpose and Architecture

The supervisor service (`r2mcp-svc`) acts as a mediation layer between AI clients and the radare2 backend. When enabled, all tool calls are first sent to the supervisor for approval, allowing manual oversight of automated operations.

### Supervisor in System Architecture

```mermaid
sequenceDiagram
    participant AI as "AI Client"
    participant RMCP as "r2mcp Process"
    participant SVC as "r2mcp-svc<br/>(Supervisor)"
    participant R2 as "RCore/r2pipe"
    
    AI->>RMCP: "tools/call: analyze"
    RMCP->>RMCP: "tools_is_tool_allowed()"
    RMCP->>SVC: "POST /: {tool, arguments, available_tools}"
    
    SVC->>SVC: "show_menu_and_get_response()"
    Note over SVC: User chooses action:<br/>Accept, Reject, Modify,<br/>Run r2cmd, YOLO, Quit
    
    alt Accept
        SVC-->>RMCP: "200 OK: {tool, arguments}"
        RMCP->>R2: "Execute tool"
        R2-->>RMCP: "Command output"
    else Reject
        SVC-->>RMCP: "200 OK: {error: 'rejected by user'}"
        RMCP-->>AI: "Error response"
    else Modify
        SVC-->>RMCP: "200 OK: {tool: 'new_tool', arguments}"
        RMCP->>R2: "Execute modified tool"
    else Run r2cmd
        SVC-->>RMCP: "200 OK: {r2cmd: 'command'}"
        RMCP->>R2: "Execute direct command"
    end
    
    RMCP-->>AI: "JSON-RPC response"
```

**Sources:** [svc/r2mcp-svc.c:111-145](), [svc/r2mcp-svc.c:147-213]()

---

## Building the Supervisor

### Prerequisites

The supervisor requires radare2 development libraries:
- `r_util` - Core utilities and JSON parsing [svc/Makefile:3-3]()
- `r_socket` - HTTP server functionality [svc/Makefile:4-4]()
- `r_cons` - Terminal I/O for interactive prompts [svc/Makefile:4-4]()

### Build Methods

#### Using Meson (Recommended)

The supervisor is automatically built when building r2mcp with Meson. The binary is typically located at `build/r2mcp-svc`.

#### Using Standalone Makefile

Build the supervisor independently:

```bash
cd svc
make
```

This invokes `pkg-config` to resolve radare2 libraries and produces the `r2mcp-svc` binary in the `svc/` directory [svc/Makefile:12-15]().

**Sources:** [svc/Makefile:1-18]()

---

## Installation

### System-Wide Installation

```bash
cd svc
make install PREFIX=/usr/local
```

Installs `r2mcp-svc` to `/usr/local/bin/r2mcp-svc` [svc/Makefile:20-22]().

### User Installation

```bash
cd svc
make user-install
```

Installs to the r2pm binary directory (typically `~/.local/share/radare2/prefix/bin`) [svc/Makefile:27-29]().

**Sources:** [svc/Makefile:20-33]()

---

## Running the Supervisor

### Basic Usage

```bash
r2mcp-svc <port>
```

Starts the HTTP server on the specified port and waits for tool call requests [svc/r2mcp-svc.c:215-229]().

### Command-Line Options

| Flag | Description | Code Reference |
|------|-------------|----------------|
| `-y` | YOLO mode: automatically approve all tool calls | [svc/r2mcp-svc.c:24-25]() |
| `-q` | Single-request mode: quit after handling one request | [svc/r2mcp-svc.c:26-27]() |
| `<port>` | Port number to listen on (required) | [svc/r2mcp-svc.c:38-42]() |

### Server Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ParseArgs: "main(argc, argv)"
    ParseArgs --> SetupServer: "setup_server(port)"
    SetupServer --> [*]: "Failed to bind"
    
    SetupServer --> WaitingForRequest: "r_socket_listen()"
    
    WaitingForRequest --> HandleRequest: "r_socket_http_accept()"
    HandleRequest --> CheckMode: "handle_request()"
    
    CheckMode --> AutoApprove: "ctx->yolo_mode == true"
    CheckMode --> ShowMenu: "ctx->yolo_mode == false"
    
    ShowMenu --> MenuChoice: "show_menu_and_get_response()"
    MenuChoice --> Accept: "Choice 1: Accept"
    MenuChoice --> Reject: "Choice 2: Reject"
    MenuChoice --> EnableYOLO: "Choice 3: YOLO"
    MenuChoice --> Modify: "Choice 4: Modify tool"
    MenuChoice --> R2Command: "Choice 5: Run r2 command"
    MenuChoice --> Quit: "Choice 6: Quit server"
    
    Accept --> SendResponse
    Reject --> SendResponse
    AutoApprove --> SendResponse
    EnableYOLO --> SendResponse
    Modify --> SendResponse: "handle_modify()"
    R2Command --> SendResponse: "handle_r2cmd()"
    
    SendResponse --> CheckQuit: "r_socket_http_response()"
    CheckQuit --> WaitingForRequest: "!ctx->quit"
    CheckQuit --> [*]: "ctx->quit == true"
    
    Quit --> [*]
```

**Sources:** [svc/r2mcp-svc.c:20-44](), [svc/r2mcp-svc.c:46-61](), [svc/r2mcp-svc.c:147-213](), [svc/r2mcp-svc.c:215-229]()

---

## HTTP Protocol

### Request Format

The supervisor expects an HTTP POST request containing the tool call data [svc/r2mcp-svc.c:157-163]().

**Body Structure (JSON):**
```json
{
  "tool": "function_name",
  "arguments": {
    "param1": "value1"
  }
}
```

### Response Format

The supervisor responds with one of several JSON structures:

#### 1. Approve (Pass-Through)
Returns the original request data [svc/r2mcp-svc.c:128-129]().

#### 2. Reject
```json
{
  "error": "rejected by user"
}
```
[svc/r2mcp-svc.c:130-131]()

#### 3. Modify Tool
```json
{
  "tool": "new_tool_name",
  "arguments": { ... }
}
```
Implemented via `handle_modify` [svc/r2mcp-svc.c:63-93]().

#### 4. Direct r2 Command
```json
{
  "r2cmd": "raw_command"
}
```
Implemented via `handle_r2cmd` [svc/r2mcp-svc.c:95-109]().

---

## Interactive Menu

When running in interactive mode (without `-y`), the supervisor displays a menu using `r_cons` [svc/r2mcp-svc.c:112-118]().

### Menu Implementation

```mermaid
graph TD
    SHOW["show_menu_and_get_response()"]
    PRINT["r_cons_printf() menu"]
    READ["r_line_readline() user input"]
    PARSE["atoi() choice"]
    
    SHOW --> PRINT
    PRINT --> READ
    READ --> PARSE
    
    PARSE --> SWITCH{"switch(choice)"}
    
    SWITCH -->|1| ACCEPT["return strdup(data)"]
    SWITCH -->|2| REJECT["return error: rejected"]
    SWITCH -->|3| YOLO["ctx->yolo_mode = true"]
    SWITCH -->|4| MODIFY["handle_modify()"]
    SWITCH -->|5| R2CMD["handle_r2cmd()"]
    SWITCH -->|6| QUIT["ctx->quit = true"]
    
    MODIFY --> NEWNAME["Prompt for new tool name"]
    NEWNAME --> REPLACE["r_str_replace() tool field"]
    
    R2CMD --> PROMPT["Prompt for r2 command"]
    PROMPT --> JSONIFY["Format as {r2cmd: ...}"]
```

**Sources:** [svc/r2mcp-svc.c:63-93](), [svc/r2mcp-svc.c:95-109](), [svc/r2mcp-svc.c:111-145]()

---

## Operational Modes

### Standard Interactive Mode
Default behavior. Each tool call displays the interactive menu [svc/r2mcp-svc.c:198-200]().

### YOLO Mode (`-y`)
Auto-approves all tool calls without user interaction. It logs the incoming request and the tool name to the console [svc/r2mcp-svc.c:188-197]().

### Single-Request Mode (`-q`)
The server handles exactly one request and then sets `ctx->quit = true` to terminate the loop [svc/r2mcp-svc.c:210-212]().

---

## Troubleshooting

### Connection Errors
If the supervisor is unreachable, r2mcp will typically fall back to normal operation or log an error depending on the client configuration [svc/README.md:39-43]().

### Port Conflicts
The supervisor uses `r_socket_listen` to bind to the user-provided port [svc/r2mcp-svc.c:54-58](). If the port is already in use, it will log "Cannot listen on port" and exit.

**Sources:** [svc/r2mcp-svc.c:46-61](), [svc/README.md:39-45]()

---

# Page: Core Server Implementation

# Core Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.c](src/main.c)
- [src/r2mcp.c](src/r2mcp.c)
- [src/r2mcp.h](src/r2mcp.h)

</details>



This section provides a deep dive into the r2mcp server's internal architecture and operation. The server is implemented in C and provides a JSON-RPC 2.0 interface over stdin/stdout for communication with MCP clients. For an overview of the entire system architecture, see page [1.2]().

The core server implementation spans several source files with clear separation of concerns:

| File | Purpose |
|------|---------|
| [src/main.c]() | Entry point, command-line parsing, signal handling |
| [src/r2mcp.c]() | Event loop, message processing, request routing |
| [src/r2mcp.h]() | `ServerState` structure and public API definitions |
| [src/readbuffer.c]() | `ReadBuffer` implementation for JSON message extraction |

## Entry Point and Initialization

The server entry point is `main()` in [src/main.c:67-69](), which immediately delegates to `r2mcp_main()` at [src/main.c:71-285](). This function handles command-line argument parsing, initializes the `ServerState` structure, and starts the event loop.

### Command-Line Argument Parsing

Title: Command-Line Arguments and ServerState Initialization Flow

```mermaid
flowchart TD
    main["main()"] --> r2mcp_main["r2mcp_main()"]
    r2mcp_main --> parse["r_getopt_next() loop"]
    
    parse --> flags{Parse flags}
    flags -->|"-u url"| http["http_mode = true<br/>baseurl = url"]
    flags -->|"-m"| mini["minimode = true"]
    flags -->|"-R"| ro["readonly_mode = true"]
    flags -->|"-p"| perm["permissive_tools = true"]
    flags -->|"-s dir"| sand["sandbox = dir"]
    flags -->|"-e tool"| enable["enabled_tools list"]
    flags -->|"-S url"| svc["svc_baseurl = url"]
    flags -->|"-l file"| log["logfile = file"]
    flags -->|"-i"| ignore["ignore_analysis_level = true"]
    flags -->|"-r"| run["enable_run_command_tool = true"]
    flags -->|"-n"| noplug["loadplugins = false"]
    flags -->|"-t"| list["list_tools = true"]
    flags -->|"-T dsl"| test["dsl_tests = dsl"]
    
    parse --> init_ss["Initialize ServerState struct"]
    init_ss --> check_mode{http_mode?}
    check_mode -->|No| init_r2["r2mcp_state_init()"]
    check_mode -->|Yes| skip_r2["Skip local r2 init"]
    
    init_r2 --> load{loadplugins?}
    load -->|Yes| plugins["r_core_loadlibs()<br/>r_core_parse_radare2rc()"]
    load -->|No| cont
    plugins --> cont["Continue"]
    skip_r2 --> cont
    
    cont --> check_test{dsl_tests?}
    check_test -->|Yes| run_tests["r2mcp_run_dsl_tests()"]
    check_test -->|No| eventloop["r2mcp_eventloop()"]
    
    run_tests --> cleanup["Cleanup and exit"]
    eventloop --> cleanup
```

Sources: [src/main.c:71-285](), [src/main.c:98-189]()

The command-line parser uses `r_getopt_next()` to process flags defined at [src/main.c:96](). Key flags and their effects:

| Flag | Variable Set | Purpose |
|------|--------------|---------|
| `-u <url>` | `http_mode`, `baseurl` | Enable HTTP r2pipe client mode |
| `-m` | `minimode` | Expose minimal tool set |
| `-R` | `readonly_mode` | Expose only non-mutating tools |
| `-p` | `permissive_tools` | Allow calling non-listed tools |
| `-s <dir>` | `sandbox` | Restrict file operations to directory |
| `-e <tool>` | `enabled_tools` list | Whitelist specific tools (repeatable) |
| `-S <url>` | `svc_baseurl` | Enable supervisor service integration |
| `-l <file>` | `logfile` | Append debug logs to file |
| `-n` | `loadplugins` | Do not load radare2 plugins or rc files |
| `-r` | `enable_run_command_tool` | Enable dangerous `runCommand` tool |
| `-i` | `ignore_analysis_level` | Ignore analysis levels in tool calls |
| `-t` | `list_tools` | Print tool table and exit |
| `-T <dsl>` | `dsl_tests` | Run DSL tests and exit |

### ServerState Initialization

The `ServerState` structure is initialized at [src/main.c:199-225]() with configuration derived from command-line arguments:

```c
ServerState ss = {
    .info = {
        .name = "Radare2 MCP Connector",
        .version = R2MCP_VERSION
    },
    .capabilities = {
        .tools = true,
        .prompts = load_prompts,
        .resources = true
    },
    .instructions = "Use this server to analyze binaries with radare2",
    .initialized = false,
    .minimode = minimode,
    .readonly_mode = readonly_mode,
    // ... additional fields from command-line
};
```

Sources: [src/main.c:199-225]()

### Radare2 Core Initialization

If not running in HTTP mode, the server initializes a local `RCore` instance via `r2mcp_state_init()` at [src/r2mcp.c:106-117]():

Title: radare2 Core Initialization Flow

```mermaid
flowchart TD
    r2mcp_state_init["r2mcp_state_init(ServerState*)"] --> r_core_new["r_core_new()"]
    r_core_new --> check{core != NULL?}
    check -->|No| fail["Return false"]
    check -->|Yes| settings["r2state_settings(core)"]
    settings --> store["ss->rstate.core = core"]
    store --> logcb["r_log_add_callback(logcb, ss)"]
    logcb --> success["Return true"]
```

Sources: [src/r2mcp.c:106-117]()

The `r2state_settings()` function configures radare2 with optimal settings for MCP operation.

### Signal Handling (Unix)

On Unix systems, signal handlers are registered at [src/main.c:21-30]() to handle graceful shutdown:

```c
static void signal_handler(int signum) {
    const char msg[] = "\nInterrupt received, shutting down...\n";
    (void)write (STDERR_FILENO, msg, sizeof (msg) - 1);
    r2mcp_running_set (0);
    signal (signum, SIG_DFL);
}
```

The `setup_signals()` function at [src/main.c:21-30]() registers handlers for `SIGINT`, `SIGTERM`, `SIGHUP`, and ignores `SIGPIPE`.

Sources: [src/main.c:15-30]()

## Event Loop and Message Processing

The main event loop is implemented in `r2mcp_eventloop()` in `src/r2mcp.c`. This function runs until the global `running` flag is set to 0 (typically by a signal handler).

### Event Loop Structure

Title: r2mcp_eventloop Main Loop

```mermaid
flowchart TD
    start["r2mcp_eventloop(ServerState*)"] --> init_io["setvbuf(stdout, NULL, _IOLBF, 0)<br/>set_nonblocking_io(false)"]
    init_io --> create_buf["ReadBuffer* buffer = read_buffer_new()"]
    create_buf --> loop{running?}
    
    loop -->|Yes| read["read(STDIN_FILENO, chunk, 32768)"]
    read --> check_bytes{bytes_read}
    
    check_bytes -->|"> 0"| append["read_buffer_append(buffer, chunk, bytes_read)"]
    check_bytes -->|"== 0"| eof["EOF - stdin closed"]
    check_bytes -->|"< 0"| error["Check errno"]
    
    append --> extract_loop{Loop: extract messages}
    extract_loop --> get_msg["msg = read_buffer_get_message(buffer)"]
    get_msg --> has_msg{msg != NULL?}
    
    has_msg -->|Yes| process["process_mcp_message(ss, msg)"]
    has_msg -->|No| loop
    process --> free_msg["free(msg)"]
    free_msg --> extract_loop
    
    error --> check_errno{errno?}
    check_errno -->|"EAGAIN/EWOULDBLOCK/EINTR"| loop
    check_errno -->|Other| break["Break loop"]
    
    eof --> break
    break --> cleanup["read_buffer_free(buffer)"]
    loop -->|No| cleanup
    cleanup --> end["Return"]
```

Sources: [src/r2mcp.c:23-26](), [src/r2mcp.c:80-103]()

Key aspects of the event loop:

1. **Line-Buffered Output**: Sets stdout to line-buffered mode (`_IOLBF`) to ensure responses are visible to the client.
2. **Blocking I/O**: Uses `read()` calls on stdin, with `set_nonblocking_io(false)` ensuring synchronous processing.
3. **Message Extraction**: Attempts to extract multiple complete JSON messages from the buffer after each read.

### ReadBuffer Implementation

The `ReadBuffer` type (defined in [src/readbuffer.h]()) provides buffered reading with JSON message boundary detection. It uses brace counting to identify complete JSON objects.

Title: ReadBuffer Message Extraction

```mermaid
flowchart TD
    buffer["ReadBuffer with accumulated data"] --> get_msg["read_buffer_get_message()"]
    get_msg --> scan["Scan buffer from start"]
    scan --> count_braces["Count '{' and '}' characters"]
    count_braces --> check_balance{Braces balanced?}
    
    check_balance -->|No| no_msg["Return NULL"]
    check_balance -->|Yes| extract["Extract substring from 0 to balance point"]
    extract --> alloc["Allocate and copy message string"]
    alloc --> shift["Shift remaining data to buffer start"]
    shift --> return["Return message string"]
```

Sources: [src/r2mcp.h:6]()

### Message Processing

When a complete JSON message is extracted, it's passed to `process_mcp_message()`. The function distinguishes between:
- **Requests**: Have an `id` field, require a response.
- **Notifications**: No `id` field, do not require a response.

Title: process_mcp_message Flow

```mermaid
flowchart TD
    process["process_mcp_message(ServerState*, msg)"] --> log_in["r2mcp_log(ss, msg)"]
    log_in --> parse["request = r_json_parse(msg)"]
    parse --> check_parse{request != NULL?}
    
    check_parse -->|No| parse_err["jsonrpc_error_response(-32700, 'Parse error')"]
    parse_err --> send_err["send_response(ss, err)"]
    send_err --> end_err["return"]
    
    check_parse -->|Yes| extract["Extract id_json, method, params"]
    extract --> check_method{method != NULL?}
    
    check_method -->|No| invalid["jsonrpc_error_response(-32600, 'Invalid Request')"]
    invalid --> send_invalid["send_response(ss, err)"]
    send_invalid --> free_req["r_json_free(request)"]
    
    check_method -->|Yes| check_id{id_json exists?}
    check_id -->|Yes| is_request["Request: needs response"]
    check_id -->|No| is_notif["Notification: no response"]
    
    is_request --> handle["response = handle_mcp_request(ss, method, params, id)"]
    handle --> send_resp["send_response(ss, response)"]
    send_resp --> free_resp["free(response)"]
    free_resp --> free_req
    
    is_notif --> log_notif["Log notification type"]
    log_notif --> free_req
    
    free_req --> end["return"]
```

Sources: [src/r2mcp.c:35-48]()

## Request Routing and Dispatch

The `handle_mcp_request()` function is the central dispatcher that routes JSON-RPC methods to their appropriate handler functions.

### Method Dispatch

Title: handle_mcp_request Routing Logic

```mermaid
flowchart TD
    handle["handle_mcp_request(ss, method, params, id)"] --> cap_check["check_capabilities()"]
    cap_check --> cap_ok{Capabilities OK?}
    
    cap_ok -->|No| cap_err["jsonrpc_error_response(-32601, error, id)"]
    cap_ok -->|Yes| route{Route by method}
    
    route -->|"initialize"| init["handle_initialize(ss, params)"]
    route -->|"notifications/initialized"| notif["return NULL"]
    route -->|"ping"| ping["result = strdup('{}')"]
    route -->|"tools/list"| list_tools["handle_list_tools(ss, params)"]
    route -->|"tools/call"| call_tool["Extract tool_name, tool_args"]
    route -->|"prompts/list"| list_prompts["handle_list_prompts(ss, params)"]
    route -->|"prompts/get"| get_prompt["handle_get_prompt(ss, params)"]
    route -->|"resources/list"| res_list["result = strdup('{\"resources\":[]}')"]
    route -->|Other| unknown["jsonrpc_error_response(-32601, 'Unknown method')"]
    
    call_tool --> svc_check{svc_baseurl set?}
    svc_check -->|Yes| supervisor["Build JSON request<br/>curl_post_capture(svc_baseurl, req)"]
    svc_check -->|No| direct_call["handle_call_tool(ss, tool_name, tool_args)"]
    
    supervisor --> parse_svc["Parse supervisor response"]
    parse_svc --> svc_action{Response type?}
    svc_action -->|"error"| svc_err["jsonrpc_error_response(-32000, err)"]
    svc_action -->|"r2cmd"| r2cmd_exec["r2mcp_cmd(ss, r2cmd)<br/>jsonrpc_tooltext_response()"]
    svc_action -->|"tool/arguments"| modified_call["handle_call_tool() with modified params"]
    svc_action -->|No response| direct_call
    
    init --> wrap["result obtained"]
    ping --> wrap
    list_tools --> wrap
    direct_call --> wrap
    modified_call --> wrap
    r2cmd_exec --> wrap
    list_prompts --> wrap
    get_prompt --> wrap
    res_list --> wrap
    
    wrap --> success["jsonrpc_success_response(ss, result, id)"]
    success --> return["return response"]
    cap_err --> return
    unknown --> return
    svc_err --> return
    notif --> return
```

Sources: [src/r2mcp.c:173-226](), [src/r2mcp.c:232-263]()

### Supported Methods

The server implements the following JSON-RPC methods:

| Method | Handler Function | Purpose |
|--------|------------------|---------|
| `initialize` | `handle_initialize()` | Capability negotiation and session setup |
| `ping` | (inline) | Health check |
| `tools/list` | `handle_list_tools()` | Return available tool catalog |
| `tools/call` | `handle_call_tool()` | Execute a specific tool |
| `prompts/list` | `handle_list_prompts()` | Return available prompts |
| `prompts/get` | `handle_get_prompt()` | Get specific prompt with arguments |
| `resources/list` | (inline) | Return empty resources list |

### Capability Checks

Before dispatching, `check_capabilities()` at [src/r2mcp.c:221-226]() performs two checks:

1. **`check_cap` (Client)**: Checks if the **client** supports capabilities required by the method using `client_caps` map at [src/r2mcp.c:181-185]().
2. **`check_cap` (Server)**: Checks if the **server** exposes capabilities for the requested method prefix using `server_caps` map at [src/r2mcp.c:173-179]().

### Initialize Handler

The `handle_initialize()` function at [src/r2mcp.c:232-263]() processes the `initialize` method. It stores `client_capabilities` and `client_info` and builds a response containing `protocolVersion` (defined as `2025-06-18` at [src/r2mcp.c:16]()) and server capabilities.

Sources: [src/r2mcp.c:16](), [src/r2mcp.c:232-263]()

### Supervisor Integration

When `ss->svc_baseurl` is set (via `-S` flag), tool calls can be intercepted and sent to the supervisor service for approval via `curl_post_capture()` at [src/r2mcp.h:117](). This allows for external mediation of dangerous or sensitive tool calls.

For details on initialization, see [Entry Point and Initialization](#3.1).
For details on the event loop, see [Event Loop and Message Processing](#3.2).
For details on routing, see [Request Routing and Dispatch](#3.3).
For details on state, see [State Management (ServerState)](#3.4).
For details on logs, see [Logging and Error Handling](#3.5).

---

# Page: Entry Point and Initialization

# Entry Point and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.c](src/main.c)

</details>



This page documents the program entry point, command-line argument parsing, and initialization sequence that occurs before r2mcp enters its main event loop. It covers the `main()` function, `r2mcp_main()` implementation, `ServerState` construction, and all initialization steps including radare2 core setup, plugin loading, and registry initialization.

For information about the event loop operation after initialization, see [Event Loop and Message Processing](#3.2). For details on how ServerState is used during runtime, see [State Management (ServerState)](#3.4).

---

## Program Entry Points

The r2mcp executable has two entry points: `main()` which serves as a thin wrapper, and `r2mcp_main()` which contains the actual implementation. This separation allows r2mcp to be embedded in other contexts (such as the radare2 plugin) while reusing the same initialization logic.

```mermaid
graph TD
    EXEC["Executable Launch"]
    MAIN["main(argc, argv)<br/>[src/main.c:67-69]"]
    R2MCP_MAIN["r2mcp_main(argc, argv)<br/>[src/main.c:71-246]"]
    PARSE["Command-Line Parsing<br/>r_getopt_init/r_getopt_next<br/>[src/main.c:95-189]"]
    CONSTRUCT["ServerState Construction<br/>[src/main.c:199-225]"]
    SIGNAL["setup_signals()<br/>[src/main.c:21-30]"]
    REGISTRY["prompts_registry_init()<br/>[src/main.c:241]"]
    R2INIT["r2mcp_state_init()<br/>[src/main.c:245]"]
    PLUGINS["r_core_loadlibs()<br/>r_core_parse_radare2rc()<br/>[src/main.c:252-253]"]
    CMDS["Execute -c Commands<br/>[src/main.c:282-284]"]
    LOOP["r2mcp_eventloop()<br/>[src/main.c:287]"]
    
    EXEC --> MAIN
    MAIN --> R2MCP_MAIN
    R2MCP_MAIN --> PARSE
    PARSE --> CONSTRUCT
    CONSTRUCT --> SIGNAL
    SIGNAL --> REGISTRY
    REGISTRY --> R2INIT
    R2INIT --> PLUGINS
    PLUGINS --> CMDS
    CMDS --> LOOP
```

**Program Entry Flow**

The `main()` function [src/main.c:67-69]() immediately delegates to `r2mcp_main()` [src/main.c:71-246](), which orchestrates the full initialization sequence before entering the event loop.

Sources: [src/main.c:67-69](), [src/main.c:71-246]()

---

## Command-Line Argument Processing

Command-line arguments are parsed using radare2's `RGetopt` utility. The parsing loop extracts configuration values and operational flags that populate the `ServerState` structure.

### Argument Parsing Implementation

```mermaid
graph TB
    GETOPT["r_getopt_init(&opt, argc, argv, 'hmvpd:nc:u:g:l:s:rite:D:RT:S:P:NL')<br/>[src/main.c:96]"]
    LOOP["while r_getopt_next(&opt)"]
    SWITCH["switch on option character"]
    
    H["-h: r2mcp_help(), exit"]
    V["-v: r2mcp_version(), exit"]
    C["-c: Append command to cmds list"]
    D["-d: Set decompiler"]
    U["-u: Enable http_mode, set baseurl"]
    G["-g: Set sandbox_grain"]
    L["-l: Set logfile path"]
    S["-s: Set sandbox directory"]
    N["-n: Disable plugin loading"]
    M["-m: Enable minimode"]
    P["-p: Enable permissive_tools"]
    R["-r: Enable run_command_tool"]
    RO["-R: Enable readonly_mode"]
    I["-i: Set ignore_analysis_level"]
    T["-t: Set list_tools flag"]
    TDSL["-T: Set dsl_tests, run and exit"]
    SVC["-S: Set svc_baseurl (supervisor)"]
    E["-e: Append tool to enabled_tools (whitelist)"]
    DW["-D: Append tool to disabled_tools (blacklist)"]
    PR["-P: Set prompts_dir"]
    NP["-N: Disable prompt loading"]
    SES["-L: Enable session management"]
    
    GETOPT --> LOOP
    LOOP --> SWITCH
    SWITCH --> H
    SWITCH --> V
    SWITCH --> C
    SWITCH --> D
    SWITCH --> U
    SWITCH --> G
    SWITCH --> L
    SWITCH --> S
    SWITCH --> N
    SWITCH --> M
    SWITCH --> P
    SWITCH --> R
    SWITCH --> RO
    SWITCH --> I
    SWITCH --> T
    SWITCH --> TDSL
    SWITCH --> SVC
    SWITCH --> E
    SWITCH --> DW
    SWITCH --> PR
    SWITCH --> NP
    SWITCH --> SES
```

**Command-Line Flag Processing**

Each flag modifies local variables that are later used to construct the `ServerState` structure. Some flags trigger immediate actions (help, version, tool listing) that bypass normal initialization.

Sources: [src/main.c:96-189]()

### Command-Line Flags Reference

| Flag | Argument | Effect | ServerState Field |
|------|----------|--------|-------------------|
| `-h` | none | Display help and exit [src/main.c:100-102]() | N/A |
| `-v` | none | Display version and exit [src/main.c:106-108]() | N/A |
| `-c` | command | Execute r2 command before event loop [src/main.c:103-105]() | (cmds list) |
| `-d` | decompiler | Set decompiler (e.g., "pdc", "decai") [src/main.c:109-111]() | (via r2 command) |
| `-u` | URL | Enable HTTP r2pipe client mode [src/main.c:112-116]() | `http_mode`, `baseurl` |
| `-g` | grain | Set sandbox capabilities (exec, socket, etc) [src/main.c:117-120]() | `sandbox_grain` |
| `-l` | filepath | Enable logging to file [src/main.c:121-123]() | `logfile` |
| `-s` | directory | Enable sandbox mode; restrict file access [src/main.c:124-126]() | `sandbox` |
| `-n` | none | Skip plugin/rc loading [src/main.c:127-129]() | (local variable) |
| `-m` | none | Enable minimal tool set [src/main.c:130-132]() | `minimode` |
| `-p` | none | Permissive mode (allow unlisted tools) [src/main.c:133-135]() | `permissive_tools` |
| `-r` | none | Enable dangerous run_command tools [src/main.c:136-138]() | `enable_run_command_tool` |
| `-R` | none | Read-only mode (non-mutating tools only) [src/main.c:139-141]() | `readonly_mode` |
| `-i` | none | Ignore analysis level in analyze calls [src/main.c:142-144]() | `ignore_analysis_level` |
| `-t` | none | List available tools and exit [src/main.c:145-147]() | N/A |
| `-T` | DSL | Run DSL tests and exit [src/main.c:148-150]() | (local variable) |
| `-S` | URL/Port | Enable supervisor service connection [src/main.c:151-159]() | `svc_baseurl` |
| `-e` | tool_name | Whitelist specific tool (repeatable) [src/main.c:160-167]() | `enabled_tools` |
| `-D` | tool_name | Blacklist specific tool (repeatable) [src/main.c:168-175]() | `disabled_tools` |
| `-P` | directory | Set directory for prompt loading [src/main.c:176-178]() | `prompts_dir` |
| `-N` | none | Do not load any prompts [src/main.c:179-181]() | `load_prompts` |
| `-L` | none | Enable session management tools [src/main.c:182-184]() | `use_sessions` |

Sources: [src/main.c:34-58](), [src/main.c:98-189]()

---

## ServerState Structure Initialization

After parsing command-line arguments, the `ServerState` structure is constructed with configuration values. This structure serves as the central state container for the entire application lifecycle.

```mermaid
graph TD
    subgraph "ServerState Construction [src/main.c:199-225]"
        INFO["ServerInfo<br/>name: 'Radare2 MCP Connector'<br/>version: R2MCP_VERSION"]
        CAPS["ServerCapabilities<br/>tools: true<br/>prompts: load_prompts<br/>resources: true"]
        INST["instructions: string"]
        FLAGS["Operational Flags<br/>minimode, readonly_mode<br/>permissive_tools, http_mode, use_sessions"]
        URLS["Service URLs<br/>baseurl, svc_baseurl"]
        SECURITY["Security Config<br/>sandbox, sandbox_grain, enabled_tools, disabled_tools"]
        LOGGING["Logging Config<br/>logfile, ignore_analysis_level, prompts_dir"]
        STATE["Runtime State<br/>initialized: false<br/>client_capabilities: NULL<br/>client_info: NULL"]
    end
    
    INFO --> SS["ServerState ss"]
    CAPS --> SS
    INST --> SS
    FLAGS --> SS
    URLS --> SS
    SECURITY --> SS
    LOGGING --> SS
    STATE --> SS
```

**ServerState Field Groups**

The `ServerState` structure [src/r2mcp.h:34-67]() organizes configuration and runtime state into logical groups:

- **Server Identity**: `info` (name, version), `instructions` [src/main.c:200-204]()
- **Protocol State**: `initialized`, `client_capabilities`, `client_info` [src/main.c:205, 220-221]()
- **Capabilities**: `capabilities` (tools, prompts, resources) [src/main.c:203]()
- **Operational Modes**: `minimode`, `readonly_mode`, `http_mode`, `permissive_tools`, `use_sessions` [src/main.c:206-211]()
- **Security**: `sandbox`, `sandbox_grain`, `enabled_tools`, `disabled_tools`, `enable_run_command_tool` [src/main.c:209, 214-215, 222-223]()
- **External Services**: `baseurl` (remote r2), `svc_baseurl` (supervisor) [src/main.c:212-213]()
- **Runtime Config**: `logfile`, `prompts_dir`, `load_prompts`, `ignore_analysis_level` [src/main.c:216-219]()

Sources: [src/main.c:199-225]()

---

## Initialization Sequence

After constructing `ServerState`, `r2mcp_main()` executes a series of initialization steps in a specific order.

```mermaid
sequenceDiagram
    participant main as r2mcp_main
    participant log as Logging
    participant sig as Signal Handler
    participant tools as Tool Registry
    participant prompts as Prompt Registry
    participant r2 as Radare2 Core
    participant loop as Event Loop
    
    main->>log: r2mcp_log_pub("r2mcp starting")
    
    alt Unix Platform
        main->>sig: setup_signals()
        sig-->>main: SIGINT/SIGTERM/SIGHUP handlers installed
    end
    
    alt -t flag (list tools)
        main->>tools: tools_print_table()
        tools-->>main: Print and exit(0)
    end
    
    alt load_prompts == true
        main->>prompts: prompts_registry_init(&ss)
        prompts-->>main: Prompts loaded from filesystem
    end
    
    alt NOT http_mode
        main->>r2: r2mcp_state_init(&ss)
        r2->>r2: r_core_new()
        r2->>r2: r2state_settings(core)
        r2->>r2: r_log_add_callback(logcb, ss)
        r2-->>main: RCore initialized
        
        alt loadplugins == true
            main->>r2: r_core_loadlibs(core, ALL, NULL)
            main->>r2: r_core_parse_radare2rc(core)
        end
        
        alt decompiler specified (-d)
            main->>r2: r2mcp_cmd("e cmd.pdc=...")
        end
    else http_mode
        main->>log: "HTTP r2pipe client mode - skipping local r2 init"
    end
    
    alt dsl_tests specified (-T)
        main->>main: r2mcp_run_dsl_tests(&ss, dsl_tests, NULL)
        main->>main: Cleanup and exit
    end
    
    loop For each -c command
        main->>r2: r2mcp_cmd(&ss, cmd)
    end
    
    main->>main: r2mcp_running_set(1)
    main->>loop: r2mcp_eventloop(&ss)
```

**Initialization Step Details**

Sources: [src/main.c:227-287]()

### 1. Logging and Signal Setup

The first action is to log the startup message and effective sandbox grain [src/main.c:227-230](). On Unix platforms, signal handlers are installed to gracefully handle interrupts.

```c
#if R2__UNIX__
setup_signals();
#endif
```

The `setup_signals()` function [src/main.c:21-30]() installs handlers for `SIGINT`, `SIGTERM`, and `SIGHUP` which set the running flag to 0 via `r2mcp_running_set(0)` [src/main.c:18]().

Sources: [src/main.c:15-30](), [src/main.c:227-233]()

### 2. Early Exit: List Tools Mode

If `-t` was specified, the tool registry is printed as a table and the program exits without further initialization.

```c
if (list_tools) {
    tools_print_table (&ss);
    return 0;
}
```

Sources: [src/main.c:235-239]()

### 3. Registry and Radare2 Initialization

1. **Prompts**: If `ss.load_prompts` is true, `prompts_registry_init(&ss)` [src/main.c:241]() scans the filesystem for `.r2ai.md` files.
2. **Local Core**: If not in HTTP mode, `r2mcp_state_init(&ss)` [src/main.c:245]() creates a new `RCore` instance.
3. **Plugins/RC**: If `loadplugins` is true, libraries are loaded via `r_core_loadlibs` and the `radare2rc` is parsed [src/main.c:252-253]().
4. **Decompiler**: If `-d` was used, the `cmd.pdc` eval variable is set via `r2mcp_cmd` [src/main.c:255-263]().

Sources: [src/main.c:240-264]()

### 4. Early Exit: DSL Test Mode

If `-T` was specified, the DSL testing framework runs the provided tests and the program exits.

```c
if (dsl_tests) {
    int r = r2mcp_run_dsl_tests (&ss, dsl_tests, NULL);
    // ... cleanup ...
    return r == 0 ? 0 : 2;
}
```

Sources: [src/main.c:268-281]()

### 5. Startup Commands and Event Loop

Commands specified with `-c` flags are executed in order via `r2mcp_cmd` [src/main.c:282-285](). Finally, the running flag is set and the main event loop is entered:

```c
r2mcp_running_set (1);
r2mcp_eventloop (&ss);
```

Sources: [src/main.c:282-287]()

---

## Radare2 Core Initialization Details

The `r2mcp_state_init()` function (called at [src/main.c:245]()) manages the creation and configuration of the local radare2 core instance.

### r2mcp_state_init() Implementation

This function performs the following critical steps:
1. Creates a new `RCore` instance via `r_core_new()`.
2. Applies default settings suitable for an MCP server (e.g., disabling interactive prompts or colors) via `r2state_settings(core)`.
3. Stores the core pointer in `ss->rstate.core`.
4. Registers the `logcb` callback via `r_log_add_callback()` to capture radare2 log messages into the `ServerState` buffer for later draining.

Sources: [src/r2mcp.c:80-93]()

---

## Cleanup and Shutdown

At program exit, `r2mcp_main()` performs cleanup to prevent memory leaks and ensure radare2 state is properly discarded.

```c
prompts_registry_fini (&ss);
r2mcp_state_fini (&ss);
free (baseurl);
free (svc_baseurl);
free (sandbox);
free (sandbox_grain);
free (logfile);
free (prompts_dir);
if (enabled_tools) {
    r_list_free (enabled_tools);
}
if (disabled_tools) {
    r_list_free (disabled_tools);
}
r_list_free (cmds);
```

The `r2mcp_state_fini()` function [src/r2mcp.c:95-105]() specifically frees the `RCore` instance and the log string buffer (`ss->sb`).

Sources: [src/main.c:289-307](), [src/r2mcp.c:95-105]()

---

## HTTP Client Mode Initialization

When the `-u` flag is specified, r2mcp operates as an HTTP client to a remote radare2 instance instead of initializing a local core.

```mermaid
graph TD
    FLAG["-u URL flag specified"]
    SET_MODE["http_mode = true<br/>baseurl = strdup(URL)"]
    LOG["Log: HTTP r2pipe client mode enabled"]
    SKIP_INIT["Skip r2mcp_state_init() [src/main.c:244]"]
    SKIP_PLUGINS["Skip plugin loading"]
    SKIP_RC["Skip .radare2rc parsing"]
    EVENTLOOP["Enter event loop<br/>Use r2cmd_over_http() for commands"]
    
    FLAG --> SET_MODE
    SET_MODE --> LOG
    LOG --> SKIP_INIT
    SKIP_INIT --> SKIP_PLUGINS
    SKIP_PLUGINS --> SKIP_RC
    SKIP_RC --> EVENTLOOP
```

In this mode, the local `RCore` is never created. Instead, all commands issued via `r2mcp_cmd()` are routed through `r2cmd_over_http()` [src/r2mcp.c:108-114](), which uses `r_socket_http_get()` to communicate with the remote server.

Sources: [src/main.c:112-116](), [src/main.c:244](), [src/r2mcp.c:107-135]()

---

# Page: Event Loop and Message Processing

# Event Loop and Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r2mcp.c](src/r2mcp.c)
- [src/readbuffer.c](src/readbuffer.c)
- [src/utils.inc.c](src/utils.inc.c)

</details>



This page documents the core event loop and message processing system in `r2mcp`. The server operates on a single-threaded event loop that reads JSON-RPC 2.0 messages from `stdin`, processes them through a buffering layer, and writes responses to `stdout`. This architecture enables `r2mcp` to integrate seamlessly with MCP clients using standard input/output streams.

## Event Loop Architecture

The `r2mcp` event loop is implemented in `r2mcp_eventloop()` and follows a read-parse-process-respond pattern. The event loop reads data from `stdin` in chunks, accumulates it in a `ReadBuffer`, extracts complete JSON messages, processes each message via `process_mcp_message()`, and writes JSON-RPC responses to `stdout`.

### Event Loop Flow

```mermaid
flowchart TD
    start["r2mcp_eventloop()"] --> init["Initialize ReadBuffer"]
    init --> loop["while (running)"]
    
    loop --> read["read() from stdin"]
    read --> checkBytes{"bytes_read > 0?"}
    
    checkBytes -->|"Yes"| append["read_buffer_append()"]
    checkBytes -->|"0 (EOF)"| cleanup["Break - client disconnected"]
    checkBytes -->|"< 0"| checkErr{"Error type"}
    
    checkErr -->|"EAGAIN/EINTR"| loop
    checkErr -->|"Other"| cleanup
    
    append --> extract["read_buffer_get_message()"]
    extract --> hasMsg{"Complete message?"}
    
    hasMsg -->|"Yes"| process["process_mcp_message()"]
    hasMsg -->|"No"| loop
    
    process --> response["send_response()"]
    response --> extract
    
    cleanup --> free["read_buffer_free()"]
    free --> exit["Exit event loop"]
```

The event loop continues indefinitely until EOF is detected on `stdin`, a fatal read error occurs, or the global `running` flag is set to 0.

Sources: [src/r2mcp.c:23-26](), [src/r2mcp.c:472-515]()

## Communication Model

The `r2mcp` server uses unbuffered `stdout` and blocking `stdin` for communication:

| Stream | Configuration | Purpose |
|--------|---------------|---------|
| `stdin` | Blocking mode | Receive JSON-RPC requests from client |
| `stdout` | Line-buffered (`_IOLBF`) | Send JSON-RPC responses to client |

The `set_nonblocking_io()` helper configures I/O behavior at startup. On Unix systems, it uses `fcntl()` to control blocking behavior and `setvbuf()` to configure buffering. On Windows, it uses `_setmode()` for binary/text mode switching.

| Function | File | Line Range |
|----------|------|------------|
| `set_nonblocking_io` | [src/r2mcp.c]() | [80-103]() |
| `r2mcp_eventloop` | [src/r2mcp.c]() | [472-515]() |

Sources: [src/r2mcp.c:80-103](), [src/r2mcp.c:476-479]()

## ReadBuffer: Streaming JSON Extraction

The `ReadBuffer` component handles the challenge of extracting complete JSON messages from a streaming input source. Since JSON-RPC messages may arrive in partial chunks, the buffer accumulates data until complete messages can be identified via brace counting.

### ReadBuffer Structure

```mermaid
classDiagram
    class ReadBuffer {
        +char* "data"
        +size_t "size"
        +size_t "capacity"
    }
    
    class ReadBufferOps {
        +read_buffer_new() "ReadBuffer*"
        +read_buffer_append(buf, data, len)
        +read_buffer_get_message(buf) "char*"
        +read_buffer_free(buf)
    }
    
    ReadBuffer --> ReadBufferOps : "Managed by"
```

| Field | Type | Description |
|-------|------|-------------|
| `data` | `char*` | Dynamically allocated buffer for accumulated data |
| `size` | `size_t` | Current number of bytes in buffer |
| `capacity` | `size_t` | Total allocated capacity of buffer |

Sources: [src/readbuffer.c:7-13]()

### Buffer Operations

| Function | Implementation | Purpose |
|----------|----------------|---------|
| `read_buffer_new()` | [src/readbuffer.c:7-13]() | Allocates buffer with `BUFFER_SIZE` initial capacity |
| `read_buffer_append()` | [src/readbuffer.c:22-38]() | Adds data to buffer, reallocating (doubling capacity) as needed |
| `read_buffer_get_message()` | [src/readbuffer.c:42-119]() | Extracts complete JSON message using brace counting |
| `read_buffer_free()` | [src/readbuffer.c:15-20]() | Deallocates buffer memory |

### Message Extraction Algorithm

The `read_buffer_get_message()` function implements a stateful JSON message extractor that handles string literals, escape sequences, and brace balancing.

```mermaid
stateDiagram-v2
    [*] --> Scanning
    Scanning --> FoundOpen: Found "{"
    FoundOpen --> InString: Found "\""
    FoundOpen --> Counting: Found "{" or "}"
    InString --> InString: Any char (except "\"")
    InString --> Escape: Found "\\"
    Escape --> InString: Next char
    InString --> FoundOpen: Found "\""
    Counting --> Complete: "brace_count == 0"
    Counting --> FoundOpen: "brace_count > 0"
    Complete --> [*]: Return message
```

When a complete message is extracted, remaining bytes in the buffer are shifted to position 0 via `memmove()`.

Sources: [src/readbuffer.c:42-119]()

## Message Processing Pipeline

The `process_mcp_message()` function receives a complete JSON string, parses it using `r_json_parse()`, and dispatches it.

### JSON-RPC Message Components

The processor extracts the following from the incoming JSON:
- `jsonrpc`: Must be `"2.0"`
- `method`: The RPC method name
- `params`: Method-specific parameters
- `id`: Request identifier (if present)

### Processing Flow

```mermaid
flowchart TD
    start["process_mcp_message(ss, msg)"] --> parse["r_json_parse(msg)"]
    parse --> check{"Parse successful?"}
    
    check -->|"No"| error["jsonrpc_error_response(-32700)"]
    error --> send["send_response()"]
    
    check -->|"Yes"| extract["Extract id, method, params"]
    extract --> hasMethod{"method present?"}
    
    hasMethod -->|"No"| invalidReq["jsonrpc_error_response(-32600)"]
    invalidReq --> send
    
    hasMethod -->|"Yes"| checkId{"id present?"}
    
    checkId -->|"Yes (Request)"| dispatch["handle_mcp_request(ss, method, params, id)"]
    dispatch --> send
    
    checkId -->|"No (Notification)"| handleNotif["Handle notification internally"]
    
    send --> cleanup["r_json_free(request)"]
    cleanup --> end["Return"]
```

Sources: [src/r2mcp.c:413-469]()

## Response Generation and Output

The `send_response()` function writes JSON-RPC responses to `stdout`.

```mermaid
flowchart TD
    response["Response string"] --> check{"response != NULL?"}
    check -->|"Yes"| write1["write(STDOUT_FILENO, response, len)"]
    write1 --> checkNL{"Ends with newline?"}
    
    checkNL -->|"No"| write2["write(STDOUT_FILENO, '\\n', 1)"]
    checkNL -->|"Yes"| sync
    write2 --> sync["fsync(STDOUT_FILENO) on Unix"]
    
    sync --> done["Return"]
```

The function ensures each response is followed by a newline and explicitly syncs output on Unix systems via `fsync()` to ensure the client receives the data promptly.

Sources: [src/r2mcp.c:396-410]()

## Error Handling and Capabilities

Before a request is dispatched in `handle_mcp_request()`, the server performs capability checks:

1. **Client/Server Capability Check**: `check_capabilities()` verifies that both the client and server support the requested method category (e.g., `tools/`, `prompts/`).
2. **Method Routing**: If capabilities are satisfied, the request is routed to handlers like `handle_initialize()`, `handle_tools_list()`, or `handle_tools_call()`.

| Function | Purpose |
|----------|---------|
| `check_capabilities` | Validates method against `server_caps` and `client_caps` |
| `handle_mcp_request` | Main routing logic for all JSON-RPC methods |

Sources: [src/r2mcp.c:221-226](), [src/r2mcp.c:296-393]()

---

# Page: Request Routing and Dispatch

# Request Routing and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsonrpc.c](src/jsonrpc.c)
- [src/jsonrpc.h](src/jsonrpc.h)
- [src/r2mcp.c](src/r2mcp.c)

</details>



## Purpose and Scope

This document describes how r2mcp parses incoming JSON-RPC 2.0 messages, validates them against protocol requirements and server capabilities, and routes them to appropriate handler functions. The routing layer sits between the message extraction (covered in [Event Loop and Message Processing]()) and the actual tool/prompt execution logic (covered in [Tool System]() and [Prompt System]()).

The routing system is responsible for:
- Parsing raw JSON into structured request objects
- Extracting method names, parameters, and request identifiers
- Validating requests against JSON-RPC 2.0 requirements
- Checking server and client capability compatibility
- Dispatching to appropriate handler functions
- Handling errors during parsing and validation

## Request Processing Entry Point

Once a complete JSON-RPC message has been extracted from the input stream, it is passed to `process_mcp_message()` which serves as the entry point for request routing [src/r2mcp.c:413-413]().

### process_mcp_message Flow

The `process_mcp_message` function manages the transition from a raw string to a structured JSON-RPC interaction.

| Step | Code Entity | Action |
| :--- | :--- | :--- |
| **1. Parse** | `r_json_parse` | Converts raw string to `RJson` object [src/r2mcp.c:416-416](). |
| **2. Validate** | `r_json_get` | Extracts `method` and `params` [src/r2mcp.c:425-426](). |
| **3. Identify** | `id_json` | Determines if message is a Request (has ID) or Notification [src/r2mcp.c:431-440](). |
| **4. Dispatch** | `handle_mcp_request` | Routes valid requests to logic handlers [src/r2mcp.c:452-452](). |
| **5. Respond** | `send_response` | Transmits the final JSON-RPC string [src/r2mcp.c:454-454](). |

**Sources:** [src/r2mcp.c:413-469]()

### ID Field Handling

The `id` field can be a string or integer according to JSON-RPC 2.0. The code handles both types by converting numeric IDs to strings for internal processing [src/r2mcp.c:432-438](). Conversely, when generating responses, `jsonrpc_success_response` and `jsonrpc_error_response` check if the ID string represents a number and encode it as a numeric JSON type if appropriate [src/jsonrpc.c:67-74](), [src/jsonrpc.c:99-108]().

## Method Routing Architecture

The `handle_mcp_request()` function serves as the central dispatcher, routing methods to their corresponding handler functions based on the method name string [src/r2mcp.c:296-393]().

### Method-to-Handler Mapping

```mermaid
graph TD
    Request["handle_mcp_request() [src/r2mcp.c:296]"]
    Request --> CapCheck["check_capabilities() [src/r2mcp.c:221]"]
    CapCheck --> Router{Method Name}
    
    Router -->|"initialize"| HInit["handle_initialize() [src/r2mcp.c:232]"]
    Router -->|"ping"| HPing["Inline Response '{}'"]
    Router -->|"tools/list"| HToolList["handle_list_tools() [src/r2mcp.c:265]"]
    Router -->|"tools/call"| HToolCall["handle_call_tool() [src/r2mcp.c:315]"]
    Router -->|"prompts/list"| HPromptList["handle_list_prompts() [src/r2mcp.c:271]"]
    Router -->|"prompts/get"| HPromptGet["handle_get_prompt() [src/r2mcp.c:277]"]
    Router -->|unknown| HUnknown["jsonrpc_error_response(-32601)"]
    
    HInit --> Format["jsonrpc_success_response() [src/jsonrpc.c:91]"]
    HToolList --> Format
    HToolCall --> Format
    HPromptList --> Format
    HPromptGet --> Format
    
    Format --> Return["Return to process_mcp_message()"]
```

**Sources:** [src/r2mcp.c:296-393](), [src/jsonrpc.c:91-119]()

### Supported Methods Table

| Method Name | Handler Function | Purpose |
| :--- | :--- | :--- |
| `initialize` | `handle_initialize` | Capability negotiation and server info [src/r2mcp.c:232](). |
| `ping` | Inline | Connection keep-alive [src/r2mcp.c:311](). |
| `tools/list` | `handle_list_tools` | Catalog of available r2 tools [src/r2mcp.c:265](). |
| `tools/call` | `handle_call_tool` | Execution of a specific tool [src/r2mcp.c:315](). |
| `prompts/list` | `handle_list_prompts` | Catalog of available r2 prompts [src/r2mcp.c:271](). |
| `prompts/get` | `handle_get_prompt` | Retrieval of a rendered prompt [src/r2mcp.c:277](). |

**Sources:** [src/r2mcp.c:306-388]()

## Capability Checking System

Before routing a request, r2mcp validates that both client and server support the required capabilities via `check_capabilities()` [src/r2mcp.c:221-226]().

### Capability Mapping

The system uses `CapMap` structures to associate method prefixes with specific capability flags [src/r2mcp.c:167-171]().

- **Server Capabilities**: Checked via `has_server_cap()`, which looks at the `ServerState.capabilities` struct [src/r2mcp.c:194-205]().
- **Client Capabilities**: Checked via `has_client_cap()`, which inspects the `ServerState.client_capabilities` JSON object provided during initialization [src/r2mcp.c:187-192]().

```mermaid
flowchart LR
    subgraph "Logic: check_cap() [src/r2mcp.c:207]"
        direction TB
        M["Method Prefix Match"] --> S["Server Cap Check [has_server_cap]"]
        S --> C["Client Cap Check [has_client_cap]"]
    end
    
    subgraph "Data: ServerState [src/r2mcp.h:17]"
        SC["ss->capabilities (struct)"]
        CC["ss->client_capabilities (RJson*)"]
    end
    
    S -.-> SC
    C -.-> CC
```

**Sources:** [src/r2mcp.c:167-226](), [src/r2mcp.h:17-45]()

## Handler Function Implementations

### initialize Handler
`handle_initialize()` must be the first method called. It stores client information and returns the server's identity and supported features [src/r2mcp.c:232-263](). It sets the `protocolVersion` to `2025-06-18` [src/r2mcp.c:16, 242]().

### Tool Call Handler
`handle_call_tool()` is the most complex router. It extracts the tool name and arguments, then checks if a supervisor service (`ss->svc_baseurl`) is configured [src/r2mcp.c:315-325](). If a supervisor exists, the request is forwarded via HTTP; otherwise, it is dispatched directly to `tools_call()` [src/r2mcp.c:375-375]().

### Prompt Handlers
- `handle_list_prompts()`: Delegates to `prompts_build_list_json()` with optional cursor-based pagination [src/r2mcp.c:271-275]().
- `handle_get_prompt()`: Requires a `name` parameter and calls `prompts_get_json()` to render the template [src/r2mcp.c:277-288]().

**Sources:** [src/r2mcp.c:232-377]()

## Response Generation and Transmission

### Success and Error Responses
The `jsonrpc.c` module provides standardized helpers for creating responses:
- `jsonrpc_success_response()`: Wraps a result in a JSON-RPC 2.0 success object [src/jsonrpc.c:91-119]().
- `jsonrpc_error_response()`: Constructs an error object with a code and message [src/jsonrpc.c:62-88]().
- Specialized errors like `jsonrpc_error_missing_param()` or `jsonrpc_error_file_required()` ensure consistent API feedback [src/jsonrpc.c:122-138]().

### send_response
The `send_response()` function writes the final string to `STDOUT_FILENO` [src/r2mcp.c:404-404](). On Unix systems, it calls `fsync()` to ensure the client receives the data immediately [src/r2mcp.c:408-408]().

**Sources:** [src/r2mcp.c:396-410](), [src/jsonrpc.c:1-139]()

---

# Page: State Management (ServerState)

# State Management (ServerState)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.c](src/main.c)
- [src/r2mcp.h](src/r2mcp.h)

</details>



## Purpose and Scope

The `ServerState` structure serves as the central coordination point for all server operations in r2mcp. It aggregates configuration from multiple sources (command-line arguments, environment variables, client capabilities), maintains operational mode flags, and coordinates access to the radare2 backend. This document details the structure's composition, lifecycle, and how different subsystems interact with it.

---

## ServerState Structure Overview

The `ServerState` structure is defined in [src/r2mcp.h:29-84]() and acts as a centralized registry for all server configuration, operational state, and subsystem references.

**Structure Composition Diagram**

```mermaid
graph TB
    ServerState["ServerState"]
    
    subgraph "Identity & Capabilities"
        Info["ServerInfo<br/>{name, version}"]
        Caps["ServerCapabilities<br/>{tools, prompts, resources}"]
        Instructions["instructions"]
    end
    
    subgraph "Client Negotiation"
        ClientCaps["client_capabilities<br/>(RJson*)"]
        ClientInfo["client_info<br/>(RJson*)"]
        Initialized["initialized<br/>(bool)"]
    end
    
    subgraph "Operational Modes"
        Minimode["minimode"]
        ReadonlyMode["readonly_mode"]
        HttpMode["http_mode"]
        FridaMode["frida_mode"]
        PermissiveTools["permissive_tools"]
        EnableRunCmd["enable_run_command_tool"]
        IgnoreAnalysisLevel["ignore_analysis_level"]
        UseSessions["use_sessions"]
    end
    
    subgraph "Service Configuration"
        BaseURL["baseurl<br/>(char*)"]
        SvcBaseURL["svc_baseurl<br/>(char*)"]
        Sandbox["sandbox<br/>(char*)"]
        SandboxGrain["sandbox_grain<br/>(char*)"]
        Logfile["logfile<br/>(char*)"]
        PromptsDir["prompts_dir<br/>(char*)"]
    end
    
    subgraph "Radare2 Backend"
        RState["RadareState<br/>{core, file_opened, current_file}"]
    end
    
    subgraph "Tool Management"
        EnabledTools["enabled_tools<br/>(RList*)"]
        DisabledTools["disabled_tools<br/>(RList*)"]
    end
    
    subgraph "Subsystem References"
        Prompts["prompts<br/>(void*)"]
        LogBuffer["sb<br/>(RStrBuf*)"]
    end
    
    ServerState --> Info
    ServerState --> Caps
    ServerState --> Instructions
    ServerState --> ClientCaps
    ServerState --> ClientInfo
    ServerState --> Initialized
    ServerState --> Minimode
    ServerState --> ReadonlyMode
    ServerState --> HttpMode
    ServerState --> FridaMode
    ServerState --> PermissiveTools
    ServerState --> EnableRunCmd
    ServerState --> IgnoreAnalysisLevel
    ServerState --> UseSessions
    ServerState --> BaseURL
    ServerState --> SvcBaseURL
    ServerState --> Sandbox
    ServerState --> SandboxGrain
    ServerState --> Logfile
    ServerState --> PromptsDir
    ServerState --> RState
    ServerState --> EnabledTools
    ServerState --> DisabledTools
    ServerState --> Prompts
    ServerState --> LogBuffer
```

**Sources:** [src/r2mcp.h:29-84]()

---

## Core Sub-Structures

### ServerInfo

The `ServerInfo` structure provides server identity information exposed during MCP protocol initialization.

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `const char*` | Server name: "Radare2 MCP Connector" |
| `version` | `const char*` | Server version from `R2MCP_VERSION` |

**Sources:** [src/r2mcp.h:18-21](), [src/main.c:200-202]()

### ServerCapabilities

The `ServerCapabilities` structure declares which MCP protocol features the server supports.

| Field | Type | Purpose |
|-------|------|---------|
| `tools` | `bool` | Server exposes tool execution capability |
| `prompts` | `bool` | Server exposes prompt template system |
| `resources` | `bool` | Server exposes resource access |

These capabilities are initialized at startup in [src/main.c:203]().

**Sources:** [src/r2mcp.h:23-27](), [src/main.c:203]()

### RadareState

The `RadareState` structure encapsulates the radare2 backend state and is used when not in HTTP mode.

| Field | Type | Purpose |
|-------|------|---------|
| `core` | `RCore*` | Pointer to radare2 core instance |
| `file_opened` | `bool` | Whether a binary file has been opened |
| `current_file` | `char*` | Path to currently opened file |

The `RCore` instance is managed via `r2mcp_state_init()` and `r2mcp_state_fini()` [src/r2mcp.h:97-98]().

**Sources:** [src/r2mcp.h:29-33]()

---

## Configuration Sources and State Initialization

The `ServerState` is populated from three primary sources during initialization: command-line arguments, environment variables, and client capabilities negotiated via JSON-RPC.

**State Initialization Flow**

```mermaid
sequenceDiagram
    participant Main as "main()<br/>[main.c]"
    participant CLI as "r_getopt<br/>CLI Parser"
    participant Init as "ServerState<br/>Initializer"
    participant R2Init as "r2mcp_state_init()<br/>[r2mcp.c]"
    
    Main->>CLI: "Parse argc/argv"
    CLI-->>Main: "flags and options"
    
    Main->>Init: "Create ServerState struct"
    Note over Init: "Set operational flags:<br/>minimode, readonly_mode,<br/>http_mode, permissive_tools,<br/>enable_run_command_tool,<br/>sandbox, logfile, etc."
    
    alt "HTTP mode disabled"
        Main->>R2Init: "r2mcp_state_init(ss)"
        Note over R2Init: "Initializes RCore in ss->rstate.core"
    end
```

**Sources:** [src/main.c:67-225](), [src/r2mcp.h:97-98]()

### Command-Line Configuration

Command-line arguments parsed in [src/main.c:98-189]() populate the following `ServerState` fields:

| Flag | ServerState Field | Description |
|------|-------------------|-------------|
| `-m` | `minimode` | Expose minimal tool set |
| `-R` | `readonly_mode` | Expose only non-mutating tools |
| `-r` | `enable_run_command_tool` | Enable dangerous `run_command` tool |
| `-p` | `permissive_tools` | Allow calling tools not in whitelist |
| `-u <url>` | `http_mode`, `baseurl` | Connect to remote r2 via HTTP |
| `-S <url>` | `svc_baseurl` | Enable supervisor service integration |
| `-s <dir>` | `sandbox` | Restrict file operations to directory |
| `-g <grain>`| `sandbox_grain` | Set radare2 sandbox grain |
| `-l <file>` | `logfile` | Append debug logs to file |
| `-i` | `ignore_analysis_level` | Ignore analysis level in tool calls |
| `-L` | `use_sessions` | Enable session management tools |
| `-e <tool>` | `enabled_tools` | Whitelist specific tools (repeatable) |
| `-D <tool>` | `disabled_tools` | Blacklist specific tools (repeatable) |
| `-P <dir>` | `prompts_dir` | Custom prompts directory |
| `-N` | `load_prompts` | Disable prompt loading |

The complete initialization occurs at [src/main.c:199-225]() where a `ServerState` struct is created and populated with these values.

**Sources:** [src/main.c:98-225]()

---

## Operational Modes and Flags

The `ServerState` structure contains multiple boolean flags that control server behavior and security.

### Mode Flags Table

| Field | Type | Purpose |
|-------|------|---------|
| `minimode` | `bool` | Exposes only essential tools |
| `readonly_mode` | `bool` | Exposes only non-mutating tools |
| `http_mode` | `bool` | Routes commands to remote r2 instance via HTTP |
| `frida_mode` | `bool` | Operate in Frida mode |
| `permissive_tools` | `bool` | Allows calling tools not explicitly whitelisted |
| `enable_run_command_tool` | `bool` | Enables dangerous `run_command` and `run_javascript` tools |
| `ignore_analysis_level` | `bool` | Ignores analysis level parameter in analyze tool calls |
| `use_sessions` | `bool` | Enable session management (list/open/close) |
| `initialized` | `bool` | Set to `true` after successful JSON-RPC handshake |

**Sources:** [src/r2mcp.h:39-66]()

### Mode Impact on Tool Filtering

The tool system uses these flags to filter which tools are exposed to the MCP client.

```mermaid
graph LR
    Request["Tool Registry Request"]
    
    subgraph "Mode-Based Filtering"
        CheckMini["Check minimode"]
        CheckRO["Check readonly_mode"]
        CheckHTTP["Check http_mode"]
    end
    
    subgraph "List-Based Filtering"
        CheckWhite["Check enabled_tools"]
        CheckBlack["Check disabled_tools"]
    end
    
    Allow["Tool Registered"]
    Deny["Tool Excluded"]
    
    Request --> CheckMini
    CheckMini --> CheckRO
    CheckRO --> CheckWhite
    CheckWhite --> CheckBlack
    CheckBlack --> Allow
```

**Sources:** [src/r2mcp.h:39-46](), [src/r2mcp.h:71-82]()

---

## Service Configuration Fields

The `ServerState` contains configuration for external service integration:

| Field | Type | Purpose |
|-------|------|---------|
| `baseurl` | `char*` | Base URL of remote r2 HTTP server (r2pipe mode) |
| `svc_baseurl` | `char*` | Base URL of supervisor service for tool call mediation |
| `sandbox` | `char*` | Directory path for sandboxed file operations |
| `sandbox_grain` | `char*` | Radare2 sandbox grain mask |
| `logfile` | `char*` | Path to debug log file |
| `prompts_dir` | `char*` | Directory for custom prompts |

**Sources:** [src/r2mcp.h:47-60]()

### HTTP Mode Operation

When `http_mode` is `true` [src/r2mcp.h:48](), the server does not initialize a local `RCore`. Instead, commands are routed via `curl_post_capture` [src/r2mcp.h:117]() to the `baseurl`.

**Sources:** [src/r2mcp.h:47-50](), [src/r2mcp.h:117]()

---

## Subsystem Integration Fields

### Tool Whitelists and Blacklists

The `enabled_tools` [src/r2mcp.h:76]() and `disabled_tools` [src/r2mcp.h:82]() fields are `RList*` structures containing tool names. These are used to dynamically filter the tool registry during initialization.

**Sources:** [src/r2mcp.h:71-82]()

### Prompt Registry

The `prompts` field [src/r2mcp.h:83]() is an opaque pointer to the prompt registry (an `RList` of `PromptSpec`). It is initialized by `prompts_registry_init()` if `load_prompts` is true [src/main.c:240-242]().

**Sources:** [src/r2mcp.h:83](), [src/main.c:240-242]()

### Log Buffer

The `sb` field [src/r2mcp.h:70]() is an `RStrBuf*` used for accumulating logs that can be drained or published via `r2mcp_log_pub()` [src/r2mcp.h:101]().

**Sources:** [src/r2mcp.h:70](), [src/r2mcp.h:101]()

---

## State Lifecycle Management

**State Lifecycle Diagram**

```mermaid
stateDiagram-v2
    [*] --> Created: "ServerState ss = {...}"
    
    Created --> R2Initialized: "r2mcp_state_init(ss)"
    Created --> HTTPMode: "http_mode=true"
    
    R2Initialized --> PromptsLoaded: "prompts_registry_init()"
    HTTPMode --> PromptsLoaded: "prompts_registry_init()"
    
    PromptsLoaded --> EventLoop: "r2mcp_eventloop()"
    
    EventLoop --> Cleanup: "r2mcp_state_fini()"
    Cleanup --> [*]
```

**Sources:** [src/main.c:199-245](), [src/r2mcp.h:97-98]()

### Initialization Phase

The initialization sequence in [src/main.c:199-245]() proceeds as follows:

1. **ServerState Creation** [src/main.c:199-225]() - Struct is initialized with CLI flags.
2. **Prompts Loading** [src/main.c:240-242]() - Registry is populated from `prompts_dir`.
3. **Radare2 Core** [src/main.c:244-245]() - If not in HTTP mode, `r2mcp_state_init()` is called to allocate `RCore`.

**Sources:** [src/main.c:199-245]()

### Cleanup Phase

Cleanup is handled via `r2mcp_state_fini()` [src/r2mcp.h:98](), which frees the `RCore` and associated `RadareState` resources.

**Sources:** [src/r2mcp.h:98]()

---

# Page: Logging and Error Handling

# Logging and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsonrpc.c](src/jsonrpc.c)
- [src/jsonrpc.h](src/jsonrpc.h)
- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)
- [src/r2mcp.c](src/r2mcp.c)

</details>



This document describes the logging and error handling systems in `r2mcp`. The logging system captures diagnostic messages from radare2 and the MCP server itself, while the error handling system generates standardized JSON-RPC 2.0 error responses for client communication.

## Purpose and Scope

The logging system provides:
- Capture of radare2 internal log messages via callback registration.
- Accumulation of logs in a buffer during command execution.
- Optional file-based debug logging.
- Integration of log output with tool responses using `<log>` tags.

The error handling system provides:
- Standardized JSON-RPC 2.0 compliant error responses.
- Consistent error codes across all failure scenarios.
- Helper functions for common error patterns (missing parameters, security restrictions).
- Integration with capability checking and validation.

## Logging Architecture

The logging system uses a callback-based architecture to intercept radare2's internal logging and accumulate messages for later retrieval.

### Log Flow Diagram

```mermaid
graph TB
    subgraph "Radare2 Core Space"
        R2_LOG["RCore Log Functions<br/>(R_LOG_INFO, R_LOG_ERROR)"]
    end
    
    subgraph "r2mcp Log Callback System"
        CALLBACK["logcb()<br/>[src/r2api.inc.c:34]"]
        REGISTER["r_log_add_callback()<br/>[src/r2mcp.c:115]"]
    end
    
    subgraph "ServerState Entity"
        STRBUF["ss->sb (RStrBuf*)<br/>Accumulator"]
        LOGFILE["ss->logfile<br/>Debug File Path"]
    end
    
    subgraph "Management Logic"
        RESET["r2mcp_log_reset()<br/>[src/r2api.inc.c:52]"]
        DRAIN["r2mcp_log_drain()<br/>[src/r2api.inc.c:57]"]
        LOG_PUB["r2mcp_log_pub()<br/>[src/r2mcp.c:161]"]
    end
    
    subgraph "Response Pipeline"
        CMD_EXEC["r2mcp_cmd()<br/>[src/r2mcp.c:131]"]
        OUTPUT["Tool Output + Log Tags"]
    end
    
    R2_LOG --> CALLBACK
    REGISTER -.registers.-> CALLBACK
    CALLBACK --> STRBUF
    LOG_PUB --> STRBUF
    LOG_PUB -.if ss->logfile.-> LOGFILE
    
    CMD_EXEC --> RESET
    RESET --> STRBUF
    CMD_EXEC --> DRAIN
    DRAIN --> STRBUF
    DRAIN --> OUTPUT
```

Sources: [src/r2api.inc.c:34-72](), [src/r2mcp.c:106-163]()

## Log Callback Registration

The logging callback is registered during `ServerState` initialization in `r2mcp_state_init`.

**Callback Registration:**
[src/r2mcp.c:106-117]()

The `logcb` function filters log messages by severity level and accumulates them in the `ss->sb` string buffer.

**Log Callback Implementation:**
[src/r2api.inc.c:34-50]()

| Filter Criteria | Behavior |
|----------------|----------|
| `type > R_LOG_LEVEL_WARN` | Message is ignored (only WARN and higher captured) |
| Empty message or origin | Returns true without logging |
| Valid message | Appends to `ss->sb` with level prefix and prints to `stderr` |

Sources: [src/r2mcp.c:115](), [src/r2api.inc.c:34-50]()

## Log Lifecycle During Command Execution

Each command execution follows a reset-execute-drain pattern to ensure logs are properly associated with the command that generated them.

### Command Execution Log Flow

```mermaid
sequenceDiagram
    participant Tool as Tool Execution
    participant CMD as r2mcp_cmd()
    participant Reset as r2mcp_log_reset()
    participant Core as r_core_cmd_str()
    participant CB as logcb callback
    participant SB as ServerState->sb
    participant Drain as r2mcp_log_drain()
    
    Tool->>CMD: Execute command
    CMD->>Reset: Clear previous logs
    Reset->>SB: r_strbuf_free / r_strbuf_new
    
    CMD->>Core: Execute radare2 command
    Core->>CB: R_LOG_WARN/ERROR emitted
    CB->>SB: r_strbuf_appendf("[LEVEL] msg")
    Core-->>CMD: Command output string
    
    CMD->>Drain: Retrieve logs
    Drain->>SB: r_strbuf_drain
    Drain-->>CMD: Accumulated log string
    
    CMD->>CMD: Append logs to output with tags
    CMD-->>Tool: Output + <log>...</log>
```

Sources: [src/r2mcp.c:131-159](), [src/r2api.inc.c:52-64]()

## Log Management Functions

### r2mcp_log_reset
Clears the log buffer before command execution to prevent log message cross-contamination.
[src/r2api.inc.c:52-55]()

### r2mcp_log_drain
Retrieves accumulated log messages and resets the buffer pointer. Returns `NULL` if no logs were captured.
[src/r2api.inc.c:57-64]()

### r2mcp_log
General-purpose logging function for MCP server internal messages. It writes to `R_LOG_INFO` and optionally to a file if `ss->logfile` is configured.
[src/r2api.inc.c:66-72]()

Sources: [src/r2api.inc.c:52-72]()

## JSON-RPC Error Response System

The error handling system generates standardized JSON-RPC 2.0 error responses.

### Error Code Reference

| Code | Meaning | Usage Context |
|------|---------|---------------|
| -32700 | Parse Error | Invalid JSON received by server |
| -32600 | Invalid Request | Request structure is incorrect |
| -32601 | Method Not Found | Unknown method or capability check failed |
| -32602 | Invalid Params | Missing or malformed parameters |
| -32611 | Custom: Action Denied | Tool not allowed or file not opened |

Sources: [src/jsonrpc.c:62-88](), [src/jsonrpc.c:122-139]()

### Error Response Builders

The `jsonrpc.c` module provides helper functions for creating consistent error responses using the `PJ` (Print JSON) API.

**Core Error Builder:**
[src/jsonrpc.c:62-88]()

**Specialized Helpers:**
- `jsonrpc_error_missing_param`: Generates `-32602` error for a specific parameter name. [src/jsonrpc.c:122-127]()
- `jsonrpc_error_tool_not_allowed`: Generates `-32611` error when a tool is restricted by mode. [src/jsonrpc.c:129-134]()
- `jsonrpc_error_file_required`: Generates `-32611` error when `open_file` hasn't been called. [src/jsonrpc.c:136-138]()

## Capability Validation

Before a request is routed, `r2mcp` verifies both client and server capabilities.

```mermaid
graph TD
    subgraph "Capability Logic"
        REQ["Incoming Request"]
        CHK_CAP["check_capabilities()<br/>[src/r2mcp.c:221]"]
        HAS_CLIENT["has_client_cap()<br/>[src/r2mcp.c:187]"]
        HAS_SERVER["has_server_cap()<br/>[src/r2mcp.c:194]"]
        MAP["server_caps / client_caps<br/>[src/r2mcp.c:173-184]"]
    end
    
    REQ --> CHK_CAP
    CHK_CAP --> HAS_CLIENT
    CHK_CAP --> HAS_SERVER
    HAS_CLIENT -.uses.-> MAP
    HAS_SERVER -.uses.-> MAP
```

Sources: [src/r2mcp.c:173-226]()

## Security and Sandbox Errors

The system performs path validation to prevent traversal and enforce sandbox restrictions.

**Sandbox Check:**
[src/path.inc.c:93-104]()

| Check Type | Error Message |
|------------|---------------|
| Absolute Path | "Relative paths are not allowed..." |
| Path Traversal | "Path traversal is not allowed (contains '..')..." |
| Sandbox Boundary | "Access denied: path is outside of the sandbox" |

Sources: [src/path.inc.c:93-104]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/readbuffer.h](src/readbuffer.h)
- [src/tools.c](src/tools.c)
- [src/tools.h](src/tools.h)

</details>



The Tool System is the primary interface through which AI clients interact with radare2 functionality. It provides a registry of approximately 40 tools that expose binary analysis capabilities via the MCP protocol. Each tool encapsulates a specific radare2 operation (e.g., disassembly, decompilation, symbol listing) with structured JSON inputs and outputs. The system implements multi-layered security controls including mode-based filtering, whitelist enforcement, optional supervisor mediation, and sandbox validation.

For JSON-RPC protocol details, see [MCP Protocol Implementation](#6). For radare2 command execution internals, see [Radare2 Integration](#7). For guidance on adding new tools, see [Adding New Tools](#10.3).

## Architecture Overview

The tool system operates as a request dispatcher that validates, filters, and executes tool calls. Tools are statically defined in a registry array and dynamically filtered based on operational mode, whitelist configuration, and supervisor policies.

### Core Data Structures

```mermaid
classDiagram
    class ToolSpec {
        +const char* name
        +const char* description
        +const char* schema_json
        +int modes
        +ToolHandler func
    }
    
    class ToolHandler {
        <<typedef>>
        char* (*)(ServerState*, RJson*)
    }
    
    class ToolMode {
        <<enum>>
        TOOL_MODE_MINI
        TOOL_MODE_HTTP
        TOOL_MODE_NORMAL
        TOOL_MODE_RO
        TOOL_MODE_SESSIONS
        TOOL_MODE_FRIDA
    }
    
    class ServerState {
        +bool minimode
        +bool readonly_mode
        +bool http_mode
        +bool frida_mode
        +bool use_sessions
        +bool permissive_tools
        +char* sandbox
        +RList* enabled_tools
        +char* svc_baseurl
        +RadareState rstate
    }
    
    class RadareState {
        +RCore* core
        +bool file_opened
        +char* current_file
    }
    
    ToolSpec --> ToolHandler : uses
    ToolSpec --> ToolMode : flags
    ServerState --> RadareState : contains
    ServerState --> ToolSpec : filters
```

**Sources:** [src/tools.h:6-26](), [src/r2mcp.h:34-67]()

The `ToolSpec` structure defines each tool's interface:
- **name**: Unique identifier used in `tools/call` requests [src/tools.h:21]()
- **description**: Human-readable description [src/tools.h:22]()
- **schema_json**: JSON Schema string defining required/optional parameters [src/tools.h:23]()
- **modes**: Bitmask of `ToolMode` flags indicating which operational modes allow this tool [src/tools.h:24]()
- **func**: Function pointer implementing the tool's logic, signature `char *(*)(ServerState *, RJson *)` [src/tools.h:18-25]()

The global `tool_specs[]` array [src/tools.c:1013-1050]() (referenced in [src/tools.h:28]()) contains all tool definitions, terminated by a NULL entry.

**Sources:** [src/tools.h:1-31](), [src/tools.c:1013-1050]()

## Tool Execution Pipeline

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Loop as "r2mcp_eventloop"
    participant Dispatcher as "tools_call"
    participant Validator as "tools_is_tool_allowed"
    participant Supervisor as "check_supervisor_permission"
    participant Tool as "ToolHandler"
    participant R2 as "r2mcp_cmd"
    
    Client->>Loop: "tools/call JSON-RPC"
    Loop->>Dispatcher: "tools_call(ss, name, args)"
    
    Dispatcher->>Validator: "tools_is_tool_allowed(ss, name)"
    
    alt "permissive_tools enabled"
        Validator-->>Dispatcher: "true (bypass)"
    else "mode/whitelist check"
        Validator->>Validator: "current_mode(ss)"
        Validator->>Validator: "tool_matches_mode(spec, mode)"
        Validator->>Validator: "tool_allowed_by_whitelist(ss, name)"
        Validator-->>Dispatcher: "true/false"
    end
    
    alt "tool not allowed"
        Dispatcher-->>Loop: "error response"
        Loop-->>Client: "JSON-RPC error"
    end
    
    opt "supervisor configured"
        Dispatcher->>Supervisor: "check_supervisor_permission"
        Supervisor->>Supervisor: "POST to svc_baseurl"
        alt "supervisor rejects"
            Supervisor-->>Dispatcher: "error response"
            Dispatcher-->>Loop: "supervisor error"
            Loop-->>Client: "JSON-RPC error"
        else "supervisor modifies"
            Supervisor-->>Dispatcher: "new tool_name/args"
        else "supervisor replaces with r2cmd"
            Supervisor->>R2: "r2mcp_cmd(r2cmd)"
            R2-->>Supervisor: "output"
            Supervisor-->>Dispatcher: "direct response"
            Dispatcher-->>Loop: "formatted output"
            Loop-->>Client: "JSON-RPC result"
        end
    end
    
    Dispatcher->>Tool: "ToolHandler(ss, args)"
    Tool->>Tool: "validate_required_string_param"
    Tool->>R2: "r2mcp_cmd/r2mcp_cmdf"
    R2-->>Tool: "command output"
    Tool->>Tool: "jsonrpc_tooltext_response"
    Tool-->>Dispatcher: "JSON result"
    Dispatcher-->>Loop: "result"
    Loop-->>Client: "JSON-RPC response"
```

**Sources:** [src/tools.c:923-1012](), [src/tools.c:88-109](), [src/tools.c:854-919]()

### Entry Point: tools_call()

The `tools_call()` function [src/tools.c:923-1012]() is the main entry point for all tool invocations. It implements the following pipeline:

1. **Parameter validation**: Ensures `tool_name` is provided [src/tools.c:931-934]()
2. **Permission checking**: Calls `tools_is_tool_allowed()` [src/tools.c:936-939]()
3. **Supervisor consultation**: If `ss->svc_baseurl` is set, calls `check_supervisor_permission()` [src/tools.c:942-946]()
4. **Special case handling**: For `open_file`, `open_session`, `list_sessions` [src/tools.c:952-986]()
5. **File requirement check**: Most tools require `ss->rstate.file_opened` [src/tools.c:988-991]()
6. **Tool dispatch**: Lookup in `tool_specs[]` and invoke `func()` [src/tools.c:994-1000]()
7. **Error handling**: Return JSON-RPC error for unknown tools [src/tools.c:1002-1006]()
8. **Cleanup**: Free allocated resources [src/tools.c:1008-1011]()

**Sources:** [src/tools.c:923-1012]()

### Parameter Validation Helpers

Tools use standardized validation functions:

- `validate_required_string_param()` [src/tools.c:21-28](): Extracts and validates string parameters from `RJson`
- `validate_address_param()` [src/tools.c:30-32](): Alias for string validation, semantically indicates address parameters

These return `false` if a required parameter is missing, allowing tools to return `jsonrpc_error_missing_param()` early.

**Sources:** [src/tools.c:21-32]()

## Security and Access Control

```mermaid
graph TB
    Request["Tool Request<br/>(name, args)"]
    
    Request --> PermissiveCheck["permissive_tools<br/>enabled?"]
    
    PermissiveCheck -->|yes| AllowTool["ALLOW TOOL"]
    PermissiveCheck -->|no| ModeFilter
    
    subgraph "Layer 1: Mode Filtering"
        ModeFilter["current_mode(ss)"]
        ModeFilter --> RoCheck{readonly_mode?}
        RoCheck -->|yes| RoMode["TOOL_MODE_RO"]
        RoCheck -->|no| HttpCheck{http_mode?}
        HttpCheck -->|yes| HttpMode["TOOL_MODE_HTTP"]
        HttpCheck -->|no| FridaCheck{frida_mode?}
        FridaCheck -->|yes| FridaMode["TOOL_MODE_FRIDA"]
        FridaCheck -->|no| SessionCheck{use_sessions?}
        SessionCheck -->|yes| SessionMode["TOOL_MODE_SESSIONS"]
        SessionCheck -->|no| MiniCheck{minimode?}
        MiniCheck -->|yes| MiniMode["TOOL_MODE_MINI"]
        MiniCheck -->|no| NormalMode["TOOL_MODE_NORMAL"]
        
        RoMode --> ModeMatch
        HttpMode --> ModeMatch
        FridaMode --> ModeMatch
        SessionMode --> ModeMatch
        MiniMode --> ModeMatch
        NormalMode --> ModeMatch
        
        ModeMatch["tool_matches_mode(spec, mode)"]
        ModeMatch -->|no match| DenyTool1["DENY: mode mismatch"]
    end
    
    ModeMatch -->|match| WhitelistCheck
    
    subgraph "Layer 2: Whitelist/Blacklist Filtering"
        WhitelistCheck{"enabled_tools<br/>list exists?"}
        WhitelistCheck -->|no list| BlacklistCheck
        WhitelistCheck -->|list exists| CheckList["tool_allowed_by_whitelist"]
        CheckList -->|not in list| DenyTool2["DENY: not whitelisted"]
        CheckList -->|in list| BlacklistCheck
        
        BlacklistCheck{"disabled_tools<br/>list exists?"}
        BlacklistCheck -->|no list| AllowTool
        BlacklistCheck -->|list exists| CheckBlacklist["tool_not_disabled"]
        CheckBlacklist -->|in blacklist| DenyTool2
        CheckBlacklist -->|not in blacklist| AllowTool
    end
    
    AllowTool --> SupervisorCheck
    
    subgraph "Layer 3: Supervisor Mediation"
        SupervisorCheck{"svc_baseurl<br/>configured?"}
        SupervisorCheck -->|no| ExecuteTool
        SupervisorCheck -->|yes| PostSupervisor["POST to supervisor"]
        PostSupervisor --> SupervisorResponse{"supervisor<br/>response"}
        SupervisorResponse -->|error| DenyTool3["DENY: supervisor rejected"]
        SupervisorResponse -->|r2cmd| DirectCmd["Execute r2cmd directly"]
        SupervisorResponse -->|approve/modify| ExecuteTool
    end
    
    ExecuteTool["Execute Tool Function"]
    
    ExecuteTool --> SandboxCheck
    
    subgraph "Layer 4: Sandbox Validation"
        SandboxCheck{"sandbox path<br/>configured?"}
        SandboxCheck -->|no| RunTool["r2mcp_cmd/cmdf"]
        SandboxCheck -->|yes| ValidatePath["Validate file path<br/>within sandbox"]
        ValidatePath -->|invalid| DenyTool4["DENY: outside sandbox"]
        ValidatePath -->|valid| RunTool
    end
```

**Sources:** [src/tools.c:48-154](), [src/tools.c:854-919](), [src/tools.c:342-368]()

### Layer 1: Mode-Based Filtering

The `current_mode()` function [src/tools.c:88-109]() determines the active operational mode by checking flags in priority order:

| Flag | Mode | Typical Use Case |
|------|------|------------------|
| `ss->readonly_mode` | `TOOL_MODE_RO` | Analysis-only, no mutations |
| `ss->http_mode` | `TOOL_MODE_HTTP` | Remote r2pipe client |
| `ss->frida_mode` | `TOOL_MODE_FRIDA` | Instrumentation via frida-core |
| `ss->use_sessions` | `TOOL_MODE_SESSIONS` | Managed remote sessions |
| `ss->minimode` | `TOOL_MODE_MINI` | Reduced tool set for lightweight use |
| (none) | `TOOL_MODE_NORMAL` | Full tool access, local RCore |

Each `ToolSpec` has a `modes` bitmask [src/tools.c:1013-1050](). A tool is allowed only if `(tool_spec.modes & current_mode) != 0` [src/tools.c:111-113]().

**Sources:** [src/tools.c:88-113](), [src/tools.h:6-13]()

### Layer 2: Whitelist and Blacklist Filtering

- **Whitelist**: If `ss->enabled_tools` is set, only names in this list are allowed [src/tools.c:48-60]().
- **Blacklist**: If `ss->disabled_tools` is set, names in this list are explicitly denied [src/tools.c:64-76]().
- **Runtime Flags**: Tools like `run_command` and `run_javascript` require explicit `ss->enable_run_command_tool` activation [src/tools.c:78-86]().

**Sources:** [src/tools.c:48-86]()

### Layer 3: Supervisor Integration

If `ss->svc_baseurl` is configured, the `check_supervisor_permission()` function [src/tools.c:854-919]() sends an HTTP POST request to an external supervisor service before tool execution.

#### Supervisor Response Formats
1. **Approval**: Empty response or `{}`.
2. **Modification**: `{"tool": "new_tool", "arguments": {...}}` - supervisor replaces tool/args.
3. **Direct command**: `{"r2cmd": "pdf @ 0x1000"}` - supervisor provides r2 command to execute instead.
4. **Rejection**: `{"error": "Not allowed"}` - returns JSON-RPC error.

**Sources:** [src/tools.c:854-919]()

### Layer 4: Sandbox Validation

For file-related tools (e.g., `list_files`, `open_file`), sandbox validation ensures paths stay within allowed boundaries. The `tool_list_files()` function [src/tools.c:342-368]() demonstrates path validation:
- Reject paths not starting with `/` [src/tools.c:349-351]()
- Reject paths containing `/../` [src/tools.c:352-354]()
- Verify sandbox prefix match [src/tools.c:355-362]()

**Sources:** [src/tools.c:342-368]()

## Tool Catalog and Discovery

AI clients discover tools via the `tools/list` method, which calls `tools_build_catalog_json()` [src/tools.c:156-208]().

1. **Filtering**: `tools_filtered_for_mode()` [src/tools.c:115-128]() returns an `RList` of `ToolSpec` pointers allowed in the current state.
2. **Pagination**: Supports `cursor` and `page_size` [src/tools.c:157-173]().
3. **Serialization**: Iterates the list and formats each `ToolSpec` as JSON including its `inputSchema` [src/tools.c:182-198]().

For human-readable inspection, `tools_print_table()` [src/tools.c:210-264]() generates a table showing tool names, supported modes (M, H, F, R, S, N), and descriptions.

**Sources:** [src/tools.c:115-264]()

## Tool Implementation Patterns

### Standard Tool Template

Most tools follow this pattern:
1. **Parameter extraction**: Using `validate_required_string_param()` [src/tools.c:21]().
2. **Command execution**: via `r2mcp_cmd()` or `r2mcp_cmdf()`.
3. **Response formatting**: Using `tool_cmd_response()` [src/tools.c:35-39]().

### Pagination Support

Tools returning large datasets (e.g., `list_strings`, `decompile_function`) support pagination. The `paginate_text_by_lines()` utility (in utils.inc.c) handles line-based slicing, and tools return results via `jsonrpc_tooltext_response_paginated()` [src/tools.c:527-552]().

**Sources:** [src/tools.c:35-39](), [src/tools.c:527-552]()

## Tool Registry Reference

For a complete list of tools and their specific parameters, see [Available Tools Reference](#4.5). The registry includes:
- **Core Analysis**: `analyze`, `list_functions`, `show_function_details`
- **Disassembly**: `disassemble`, `disassemble_function`, `decompile_function`
- **Symbols**: `list_symbols`, `list_imports`, `xrefs_to`
- **File Ops**: `open_file`, `list_files`, `list_sections`
- **Sessions**: `list_sessions`, `open_session`, `close_session`

**Sources:** [src/tools.c:1013-1050]()

---

# Page: Tool Architecture and Registry

# Tool Architecture and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/readbuffer.h](src/readbuffer.h)
- [src/tools.c](src/tools.c)
- [src/tools.h](src/tools.h)

</details>



## Purpose and Scope

This document describes the architecture and implementation of r2mcp's tool system registry. It focuses on how tools are defined, registered, and discovered at runtime. The tool registry is the foundational layer that maps MCP tool names to their implementations, defines their schemas, and specifies which operational modes they support.

The system is designed around a central registry that allows the server to dynamically filter available capabilities based on the environment (e.g., local vs. remote) and security constraints (e.g., read-only vs. full access).

---

## ToolSpec Structure

Each tool in r2mcp is defined by a `ToolSpec` structure that encapsulates all metadata needed for registration, discovery, and invocation.

```mermaid
classDiagram
    class ToolSpec {
        +const char* name
        +const char* description
        +const char* schema_json
        +int modes
        +ToolHandler func
    }
    
    class ToolMode {
        <<enumeration>>
        TOOL_MODE_MINI
        TOOL_MODE_HTTP
        TOOL_MODE_NORMAL
        TOOL_MODE_RO
        TOOL_MODE_SESSIONS
        TOOL_MODE_FRIDA
    }
    
    class ToolHandler {
        <<typedef>>
        char* (*)(ServerState*, RJson*)
    }
    
    ToolSpec --> ToolMode : modes (bitmask)
    ToolSpec --> ToolHandler : func pointer
```

**Structure Members:**

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `const char*` | Unique tool identifier used in JSON-RPC `tools/call` requests. |
| `description` | `const char*` | Human-readable description shown in the tool catalog. |
| `schema_json` | `const char*` | JSON Schema defining input parameters as a raw string literal. |
| `modes` | `int` | Bitmask of `ToolMode` indicating which operational modes support this tool. |
| `func` | `ToolHandler` | Function pointer to the tool's implementation. |

**Sources:** [src/tools.h:20-26](), [src/tools.h:6-13](), [src/tools.h:18]()

---

## Tool Registry Array

All tools are registered in a single global array named `tool_specs[]`. This is a static, compile-time-initialized array terminated by a sentinel entry with a `NULL` name.

```mermaid
graph TD
    subgraph "tool_specs[] Array in tools.c"
        A["tool_specs[0]<br/>'open_file'"]
        B["tool_specs[1]<br/>'run_command'"]
        C["tool_specs[2]<br/>'list_functions'"]
        D["..."]
        E["tool_specs[N]<br/>{NULL sentinel}"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    A -.points_to.-> A1["tool_open_file()"]
    B -.points_to.-> B1["tool_run_command()"]
    C -.points_to.-> C1["tool_list_functions()"]
```

The array is declared with external linkage in the header and defined in the implementation file. The sentinel entry allows the system to iterate through the registry without requiring a pre-defined count.

**Sources:** [src/tools.h:28](), [src/tools.c:18](), [src/tools.c:121-126]()

---

## Tool Modes and Operational Filtering

Tools declare supported modes via bitflags. The `ServerState` determines the active mode at runtime, which is then used to filter the registry.

```mermaid
graph TB
    subgraph "ToolMode Bitflags (src/tools.h)"
        MINI["TOOL_MODE_MINI (1<<0)"]
        HTTP["TOOL_MODE_HTTP (1<<1)"]
        NORMAL["TOOL_MODE_NORMAL (1<<2)"]
        RO["TOOL_MODE_RO (1<<3)"]
        SESS["TOOL_MODE_SESSIONS (1<<4)"]
        FRIDA["TOOL_MODE_FRIDA (1<<5)"]
    end
    
    subgraph "ServerState Logic (src/tools.c)"
        SS_RO["ss->readonly_mode"]
        SS_HTTP["ss->http_mode"]
        SS_FRIDA["ss->frida_mode"]
        SS_SESS["ss->use_sessions"]
        SS_MINI["ss->minimode"]
    end
    
    subgraph "current_mode() Resolution"
        CM["current_mode(ss)"]
    end
    
    SS_RO --> CM
    SS_HTTP --> CM
    SS_FRIDA --> CM
    SS_SESS --> CM
    SS_MINI --> CM
    
    CM -->|"returns bitmask"| RESULT["Active Mode"]
    RESULT -.matches.-> MINI
```

**Mode Resolution Logic:**
The `current_mode` function calculates the effective mode bitmask. If `ss->readonly_mode` is set, it returns `TOOL_MODE_RO` exclusively. Otherwise, it constructs a bitmask by checking individual flags like `http_mode`, `frida_mode`, and `minimode`. If no specific flags are set, it defaults to `TOOL_MODE_NORMAL`.

**Sources:** [src/tools.c:88-109](), [src/tools.h:6-13]()

---

## Tool Discovery and Filtering

When a client requests a list of tools via `tools/list`, the server filters the global registry based on the current mode, runtime flags, and optional white/blacklists.

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Catalog as tools_build_catalog_json
    participant Filter as tools_filtered_for_mode
    participant Check as tool_matches_mode
    participant Security as tool_allowed_by_runtime_flags
    participant Specs as tool_specs[]
    
    Client->>Catalog: tools/list request
    Catalog->>Filter: Get allowed tools
    
    loop For each tool in tool_specs[]
        Filter->>Check: Does tool support current mode?
        Check-->>Filter: bool
        Filter->>Security: Is tool allowed by flags/whitelist?
        Security-->>Filter: bool
        alt All checks pass
            Filter->>Filter: Append ToolSpec* to RList
        end
    end
    
    Filter-->>Catalog: RList of ToolSpec*
    Catalog-->>Client: JSON Catalog Response
```

**Filtering Criteria:**
1.  **Mode Match:** The tool must have the bit for the current `ToolMode` set in its `modes` field. [src/tools.c:111-113]()
2.  **Runtime Flags:** Certain tools like `run_command` or `run_javascript` require explicit enabling in `ServerState`. [src/tools.c:78-86]()
3.  **Whitelist/Blacklist:** If `ss->enabled_tools` is set, only those tools are allowed. If `ss->disabled_tools` is set, matching tools are excluded. [src/tools.c:48-76]()

**Sources:** [src/tools.c:115-128](), [src/tools.c:130-154]()

---

## Catalog Generation and Pagination

The `tools_build_catalog_json` function converts the filtered list of tools into the JSON format required by the MCP protocol. It supports cursor-based pagination to handle large toolsets efficiently.

| Parameter | Purpose |
|-----------|---------|
| `cursor` | The starting index for the current page (parsed from string). |
| `page_size` | The maximum number of tools to return in one response. |

**Pagination Logic:**
- The function iterates through the filtered `RList`.
- It skips entries until reaching the `start_index` defined by the `cursor`.
- It appends up to `page_size` tools to the JSON buffer.
- If more tools remain after the current page, it appends a `nextCursor` field containing the index for the next request.

**Sources:** [src/tools.c:156-208]()

---

## Tool Dispatch Mechanism

When a `tools/call` request arrives, the server uses `tools_is_tool_allowed` to verify permissions and then iterates through the registry to find the implementation.

```mermaid
graph LR
    subgraph "tools_call() Dispatch"
        REQ["Tool Name"]
        PERM["tools_is_tool_allowed()"]
        LOOKUP["Iterate tool_specs[]"]
        MATCH{"Name Match?"}
        EXEC["t->func(ss, args)"]
    end
    
    REQ --> PERM
    PERM -->|"Allowed"| LOOKUP
    LOOKUP --> MATCH
    MATCH -->|"Yes"| EXEC
    MATCH -->|"No"| LOOKUP
    EXEC --> RES["JSON Response"]
```

The dispatcher performs a linear search. If a match is found and the tool is allowed in the current context, the associated `ToolHandler` is executed with the provided JSON arguments.

**Sources:** [src/tools.c:130-154](), [src/tools.h:44]()

---

## Implementation Patterns

Tool implementations follow a standardized pattern using helper functions for parameter validation and response formatting.

**Common Helpers:**
- `validate_required_string_param`: Ensures a required string argument exists. [src/tools.c:21-28]()
- `tool_cmd_response`: Wraps a raw radare2 command output string into a standard MCP JSON text response. [src/tools.c:35-39]()
- `fx(ss)`: A helper that returns `":"` if in Frida mode, used for prefixing commands correctly. [src/tools.c:41-43]()

**Sources:** [src/tools.c:21-43]()

---

# Page: Tool Execution Pipeline

# Tool Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile](src/Makefile)
- [src/tools.c](src/tools.c)
- [src/validation.c](src/validation.c)
- [src/validation.h](src/validation.h)

</details>



This document describes the complete execution flow for tool calls in `r2mcp`, from the moment a JSON-RPC tool request arrives through validation, permission checks, supervisor integration, command execution, and response formatting.

## Pipeline Overview

The tool execution pipeline processes requests through several distinct stages to ensure security and parameter correctness. The main entry point is `tools_call()`, which orchestrates the flow.

### Logic Flow Diagram
The following diagram bridges the high-level request flow with the specific C functions and structures defined in the codebase.

```mermaid
flowchart TD
    Start["JSON-RPC 'tools/call' request"] --> Entry["tools_call() [src/tools.c]"]
    Entry --> ValSchema["validate_arguments() [src/validation.c]"]
    ValSchema --> Allow["tools_is_tool_allowed() [src/tools.c]"]
    
    subgraph SecurityChecks ["Security & Permission Layer"]
        Allow --> Whitelist["tool_allowed_by_whitelist()"]
        Whitelist --> ModeCheck["tool_matches_mode()"]
        ModeCheck --> Supervisor["check_supervisor_permission() [src/tools.c]"]
    end

    Supervisor --> Special["Special Case Handling<br/>(open_file, sessions)"]
    Special --> FileCheck["ss->rstate.file_opened Check"]
    
    FileCheck --> Dispatch["ToolFunc Execution<br/>(tool_specs[].func)"]
    
    subgraph Execution ["Execution Layer"]
        Dispatch --> R2Cmd["r2mcp_cmd() [src/r2api.inc.c]"]
        R2Cmd --> Filter["r2_cmd_filter() [src/r2api.inc.c]"]
        Filter --> RCore["r_core_cmd_str() [libr/core]"]
    end

    RCore --> Format["tool_cmd_response() [src/tools.c]"]
    Format --> JSON["jsonrpc_tooltext_response() [src/jsonrpc.c]"]
    JSON --> Return["Final JSON-RPC Response"]

    ValSchema -- "Invalid" --> ErrVal["jsonrpc_error_invalid_params()"]
    Allow -- "Denied" --> ErrDeny["jsonrpc_error_tool_not_allowed()"]
    FileCheck -- "No File" --> ErrFile["jsonrpc_error_file_required()"]
```

**Sources:** [src/tools.c:923-1012](), [src/validation.c:132-196](), [src/r2api.inc.c:67-129]()

---

## 1. Entry Point: tools_call()

The `tools_call()` function is the central dispatcher. It receives the `ServerState`, the requested tool name, and the parsed JSON arguments.

**Function Signature:**
`char *tools_call(ServerState *ss, const char *tool_name, RJson *tool_args)` [src/tools.c:923-928]()

**State Context:**
The `ServerState *ss` structure carries the `RCore` instance, current operational modes (HTTP, Read-only, Frida), and configuration for whitelists/blacklists [src/r2mcp.h]().

---

## 2. Parameter and Schema Validation

Before any logic is executed, the pipeline validates the incoming `tool_args` against the JSON schema defined in the tool's registry entry.

### Schema Validation Process
1. **Lookup:** The pipeline finds the `ToolSpec` in the `tool_specs` array [src/tools.c:930-935]().
2. **Validation:** `validate_arguments()` is called with the provided JSON and the `schema_json` string from the spec [src/validation.c:132-135]().
3. **Type Checking:** It verifies required fields exist and that types (string, integer, boolean, etc.) match the schema using `json_matches_schema_type()` [src/validation.c:67-93](), [src/validation.c:172-190]().

**Sources:** [src/validation.c:7-44](), [src/validation.c:132-196]()

---

## 3. Permission and Mode Filtering

The system enforces a multi-layer security check via `tools_is_tool_allowed()` [src/tools.c:130-154]().

### Security Layers
| Check | Function | Description |
|-------|----------|-------------|
| **Permissive Mode** | `ss->permissive_tools` | If true, bypasses mode and whitelist checks [src/tools.c:137-139](). |
| **Runtime Flags** | `tool_allowed_by_runtime_flags()` | Blocks sensitive tools like `run_command` unless explicitly enabled [src/tools.c:78-86](). |
| **Blacklist** | `tool_not_disabled()` | Explicitly denies tools listed in `ss->disabled_tools` [src/tools.c:64-76](). |
| **Whitelist** | `tool_allowed_by_whitelist()` | If a whitelist exists, only tools in it are allowed [src/tools.c:48-60](). |
| **Mode Match** | `tool_matches_mode()` | Ensures the tool supports the current `ToolMode` (e.g., `TOOL_MODE_RO` for read-only) [src/tools.c:88-113](). |

**Sources:** [src/tools.c:48-154]()

---

## 4. Supervisor Integration

If `ss->svc_baseurl` is configured, the pipeline calls `check_supervisor_permission()` [src/tools.c:854](). This allows an external service (like `r2mcp-svc`) to intercept the call.

**Supervisor Capabilities:**
- **Reject:** Returns an error response [src/tools.c:883-889]().
- **Replace:** The supervisor can provide an `r2cmd` string to be executed directly, bypassing the tool function [src/tools.c:890-906]().
- **Modify:** The supervisor can return a new `tool` name or modified `arguments` [src/tools.c:907-917]().

**Sources:** [src/tools.c:854-919]()

---

## 5. Execution and Command Filtering

If the tool is dispatched, it invokes the specific `ToolFunc`. Most tools eventually call `r2mcp_cmd()` or `r2mcp_cmdf()` to interact with radare2 [src/r2api.inc.c:67-102]().

### Command Sanitization
To prevent command injection, all commands passed to `r2mcp_cmd` (in local mode) are processed by `r2_cmd_filter()` [src/r2api.inc.c:105]().

```mermaid
graph TD
    Input["r2mcp_cmd(cmd)"] --> Filter["r2_cmd_filter()"]
    Filter --> ShellCheck["Block leading '!' (Shell)"]
    Filter --> PipeCheck["Truncate at '|', '>', '`'"]
    Filter --> SubCheck["Truncate at '$', '('"]
    Filter --> Final["r_core_cmd_str(clean_cmd)"]
```

**Sources:** [src/r2api.inc.c:105-129]()

---

## 6. Response Formatting and Pagination

The output of a tool is formatted into a JSON-RPC response using `tool_cmd_response()` [src/tools.c:35-39]().

### Pagination Support
For tools returning large amounts of data (e.g., `list_strings`), the pipeline supports cursor-based pagination via `paginate_text_by_lines()` [src/utils.inc.c:34]().

**Pagination Data Flow:**
1. **Capture:** Tool executes command and gets full output.
2. **Slice:** `paginate_text_by_lines()` extracts a range of lines based on the `cursor` and `page_size` parameters [src/utils.inc.c:45-75]().
3. **Metadata:** If more data remains, a `nextCursor` is generated and included in the JSON `_meta` field [src/jsonrpc.c:230-244]().

**Sources:** [src/utils.inc.c:34-86](), [src/jsonrpc.c:215-251]()

---

## Summary Table: Key Pipeline Entities

| Entity | Type | File | Role |
|--------|------|------|------|
| `ToolSpec` | Struct | `src/tools.h` | Defines tool name, description, schema, and modes. |
| `tool_specs` | Array | `src/tools.c` | The registry of all available tools. |
| `ToolFunc` | Typedef | `src/tools.c` | Function signature for tool implementations. |
| `r2mcp_cmd` | Function | `src/r2api.inc.c` | Bridge between MCP tools and RCore commands. |
| `validate_arguments` | Function | `src/validation.c` | Logic for JSON Schema enforcement. |

**Sources:** [src/tools.c:11-18](), [src/validation.c:132-135](), [src/r2api.inc.c:67-70]()

---

# Page: Security and Access Control

# Security and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)
- [src/tools.c](src/tools.c)
- [test2.sh](test2.sh)

</details>



This document describes the multi-layered security and access control mechanisms implemented in r2mcp's tool execution system. These safeguards ensure that AI clients can safely interact with radare2 while preventing malicious or unintended operations.

For information about the overall tool execution pipeline, see **4.2 Tool Execution Pipeline**. For details on the supervisor service that provides additional human-in-the-loop security, see **4.4 Supervisor Integration**.

## Overview

r2mcp implements a defense-in-depth security model with four primary layers:

1.  **Mode-based filtering** - Tools are filtered based on operational mode (mini, readonly, http, frida, sessions, normal).
2.  **Whitelist/Blacklist enforcement** - Explicit lists of allowed or forbidden tools.
3.  **Sandbox constraints** - File operations are restricted to a configured directory tree with path resolution.
4.  **Command sanitization** - Input filtering prevents shell injection, piping, and command chaining.

These layers work together to restrict tool availability and validate parameters before execution reaches the underlying radare2 core.

Sources: [src/tools.c:48-154](), [src/r2api.inc.c:74-96](), [src/path.inc.c:93-104]()

## Security Architecture

The following diagram illustrates how security checks are applied during tool execution, mapping the logic to specific code entities.

```mermaid
graph TD
    Request["Tool Request<br/>(name, arguments)"] --> ToolsCall["tools_call()"]
    
    ToolsCall --> IsAllowed["tools_is_tool_allowed()"]
    
    IsAllowed --> PermCheck{"ss->permissive_tools"}
    PermCheck -->|true| SupervisorCheck["check_supervisor_permission()"]
    
    PermCheck -->|false| FlagCheck["tool_allowed_by_runtime_flags()"]
    FlagCheck -->|false| Reject["jsonrpc_error_tool_not_allowed"]
    
    FlagCheck -->|true| BlacklistCheck["tool_not_disabled()"]
    BlacklistCheck -->|false| Reject
    
    BlacklistCheck -->|true| ModeCheck["tool_matches_mode()"]
    ModeCheck -->|false| Reject
    
    ModeCheck -->|true| WhitelistCheck["tool_allowed_by_whitelist()"]
    WhitelistCheck -->|false| Reject
    WhitelistCheck -->|true| SupervisorCheck
    
    SupervisorCheck --> Exec["Execute Tool Function"]
    
    subgraph PathSecurity["Path & Command Security"]
        Exec --> Sandbox["r2mcp_sandbox_check()"]
        Sandbox --> RealPath["r2mcp_path_is_within_sandbox()"]
        Exec --> CmdFilter["r2_cmd_filter()"]
    end
    
    CmdFilter --> R2["RCore / r_core_cmd_str()"]
    RealPath --> R2
```

Sources: [src/tools.c:130-154](), [src/tools.c:78-86](), [src/r2api.inc.c:74-96](), [src/path.inc.c:93-104]()

## Tool Modes and Mode-Based Filtering

### Mode Types

r2mcp supports several operational modes defined in the `ToolMode` enum, each exposing a different subset of tools. The `current_mode()` function [src/tools.c:88-109]() calculates the active mode bitmask.

| Mode | `ToolMode` Constant | Description |
| :--- | :--- | :--- |
| **Normal** | `TOOL_MODE_NORMAL` | Default mode; full tool set. |
| **Read-Only** | `TOOL_MODE_RO` | No modifications allowed. |
| **HTTP** | `TOOL_MODE_HTTP` | Compatible with remote r2pipe/webserver. |
| **Frida** | `TOOL_MODE_FRIDA` | Dynamic instrumentation mode (`frida://`). |
| **Mini** | `TOOL_MODE_MINI` | Lightweight subset of essential tools. |
| **Sessions** | `TOOL_MODE_SESSIONS` | Multi-file session management enabled. |

### Tool Specification Filtering

Each tool in the `tool_specs` array [src/tools.c:121]() declares which modes it supports. The `tool_matches_mode()` function [src/tools.c:111-113]() performs a bitwise AND check: `(t->modes & mode) != 0`.

Sources: [src/tools.c:88-113]()

## Whitelist and Blacklist Enforcement

r2mcp provides granular control over tool availability via explicit lists in the `ServerState`.

### Whitelist (`enabled_tools`)
If `ss->enabled_tools` is not NULL, only tools explicitly present in this `RList` are allowed. This is checked in `tool_allowed_by_whitelist()` [src/tools.c:48-60]().

### Blacklist (`disabled_tools`)
If a tool name exists in `ss->disabled_tools`, it is immediately rejected by `tool_not_disabled()` [src/tools.c:64-76]().

### Runtime Tool Flags
Certain dangerous tools like `run_command` or `run_javascript` require explicit enablement via `ss->enable_run_command_tool`. This is enforced in `tool_allowed_by_runtime_flags()` [src/tools.c:78-86]().

Sources: [src/tools.c:48-86]()

## Sandbox Enforcement

The sandbox system restricts radare2's file access to a specific directory tree.

### Path Validation
The function `r2mcp_sandbox_check()` [src/path.inc.c:93-104]() performs three critical checks:
1.  **Absolute Path**: Rejects relative paths to prevent ambiguity.
2.  **Parent Reference**: Rejects paths containing `..` using `r2mcp_path_contains_parent_ref()` [src/path.inc.c:9-21]() to prevent directory traversal.
3.  **Boundary Check**: Uses `r2mcp_path_is_within_sandbox()` [src/path.inc.c:66-91]() to ensure the resolved `realpath` of the target is within the resolved `realpath` of the sandbox.

### Implementation in `r2_open_file`
When a tool attempts to open a file, `r2_open_file()` [src/r2api.inc.c:138-216]() invokes these checks. If the path is a URI (e.g., `http://` or `frida://`), filesystem sandbox checks are bypassed in favor of protocol-specific logic [src/r2api.inc.c:146-154]().

Sources: [src/path.inc.c:1-104](), [src/r2api.inc.c:138-216]()

## Command Filtering and Injection Prevention

To prevent the AI from escaping the radare2 command environment into the host shell, all commands passed to the core are sanitized via `r2_cmd_filter()` [src/r2api.inc.c:74-96]().

### Sanitization Logic
The filter scans the command string and truncates it at the first occurrence of a dangerous character:
-   `!` : Rejects shell escapes.
-   `|` : Prevents piping to external processes.
-   `>` : Prevents writing to arbitrary files.
-   `` ` `` : Prevents backtick command substitution.
-   `$(` : Prevents subshell execution.

```mermaid
graph LR
    Input["'px 64 | !rm -rf /'"] --> Filter["r2_cmd_filter()"]
    Filter --> Detection{"Found '|'"}
    Detection -->|Truncate| Output["'px 64 '"]
    Output --> RCore["r_core_cmd_str()"]
```

Sources: [src/r2api.inc.c:74-96]()

## Security Configuration Summary

| Feature | Code Entity | Control Mechanism |
| :--- | :--- | :--- |
| **Tool Filtering** | `tools_is_tool_allowed()` | Checks Mode, Whitelist, Blacklist, and Flags. |
| **Sandbox** | `r2mcp_sandbox_check()` | Enforces absolute paths and directory boundaries. |
| **Command Safety** | `r2_cmd_filter()` | Strips shell metacharacters (`!`, `|`, `>`, `` ` ``). |
| **HTTP Security** | `curl_post_capture()` | Ensures remote commands are transmitted safely via POST. |
| **Frida Mode** | `ss->frida_mode` | Automatically enabled for `frida://` URIs. |

Sources: [src/tools.c:130-154](), [src/path.inc.c:93-104](), [src/r2api.inc.c:74-109]()

---

# Page: Supervisor Integration

# Supervisor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/curl.inc.c](src/curl.inc.c)
- [src/tools.c](src/tools.c)
- [svc/Makefile](svc/Makefile)
- [svc/r2mcp-svc.c](svc/r2mcp-svc.c)

</details>



This document describes the optional supervisor service (`r2mcp-svc`) that provides human-in-the-loop security for tool execution. The supervisor acts as an HTTP-based intermediary that can intercept, approve, reject, or modify tool calls before they execute.

For information about the tool system itself, see [Tool System](). For security and access control mechanisms built into the tool system, see [Security and Access Control]().

## Overview

The supervisor integration provides an external policy enforcement point for tool execution. When enabled, r2mcp makes an HTTP POST request to the supervisor service before executing any tool, allowing a human operator or automated system to:

- **Approve** the tool call as-is
- **Reject** the tool call with an error message
- **Modify** the tool name or arguments before execution
- **Replace** the tool call entirely with a direct radare2 command

This creates a flexible security boundary that can be customized for different deployment scenarios, from fully automated workflows to high-security environments requiring manual approval of every operation.

**Architecture Position**: The supervisor sits between the tool dispatcher and tool execution. It is optional—when not configured (`ss->svc_baseurl` is NULL), tools execute directly after passing the built-in security checks.

Sources: [src/tools.c:854-919]()

## Supervisor Service (r2mcp-svc)

### Service Implementation

The supervisor service is a standalone HTTP server implemented in `svc/r2mcp-svc.c` that listens for tool call requests and presents them to a user for approval. The service is built using radare2's socket (`RSocket`), console (`RCons`), and JSON parsing (`RJson`) libraries.

```mermaid
graph TB
    subgraph "r2mcp Process (Client)"
        TOOL_CALL["tools_call() [src/tools.c]"]
        CHECK_PERM["check_supervisor_permission() [src/tools.c]"]
        CURL_POST["curl_post_capture() [src/curl.inc.c]"]
        EXECUTE["Tool Execution"]
    end
    
    subgraph "r2mcp-svc Process (Server)"
        HTTP_SERVER["RSocket HTTP Server<br/>r_socket_http_accept()"]
        PARSE["Parse POST body<br/>r_json_parse()"]
        MENU["Interactive Menu<br/>show_menu_and_get_response()"]
        HANDLERS["Response Handlers<br/>handle_modify()<br/>handle_r2cmd()"]
    end
    
    TOOL_CALL --> CHECK_PERM
    CHECK_PERM --> CURL_POST
    CURL_POST -->|"HTTP POST (JSON)"| HTTP_SERVER
    HTTP_SERVER --> PARSE
    PARSE --> MENU
    MENU --> HANDLERS
    HANDLERS -->|"JSON Response"| CURL_POST
    CURL_POST --> CHECK_PERM
    CHECK_PERM -->|"Approved/Modified"| EXECUTE
    CHECK_PERM -->|"Rejected/R2cmd"| TOOL_CALL
```

**Diagram: Supervisor Request Flow and Code Entities**

Sources: [svc/r2mcp-svc.c:1-230](), [src/tools.c:854-919](), [src/curl.inc.c:32-232]()

### Starting the Service

The service is invoked from the command line with a required port number:

```bash
r2mcp-svc [-y] [-q] <port>
```

**Command-line Options**:
- `-y`: Enable YOLO mode (auto-approve all requests) [svc/r2mcp-svc.c:24-25]()
- `-q`: Single request mode (quit after processing one request) [svc/r2mcp-svc.c:26-27]()
- `<port>`: Port number to listen on (required) [svc/r2mcp-svc.c:38-42]()

The server initialization flow:

| Function | Purpose |
|----------|---------|
| `parse_args()` | Parse command-line arguments into `R2McpSvcContext` [svc/r2mcp-svc.c:20-44]() |
| `setup_server()` | Create `RSocket`, bind to port, start listening via `r_socket_listen()` [svc/r2mcp-svc.c:46-61]() |
| `handle_request()` | Main request processing loop using `r_socket_http_accept()` [svc/r2mcp-svc.c:147-213]() |

Sources: [svc/r2mcp-svc.c:20-213]()

## Integration Point in r2mcp

### check_supervisor_permission Function

The integration point in r2mcp is the `check_supervisor_permission()` function, called from `tools_call()` before tool execution. It constructs a JSON object containing the tool name, arguments, and a list of all available tools.

```mermaid
sequenceDiagram
    participant TC as "tools_call()"
    participant CSP as "check_supervisor_permission()"
    participant CURL as "curl_post_capture()"
    participant SVC as "r2mcp-svc"
    
    TC->>CSP: "tool_name, tool_args"
    
    alt "svc_baseurl is NULL"
        CSP-->>TC: "NULL (skip supervisor)"
    else "svc_baseurl configured"
        CSP->>CSP: "Build JSON request (RJson)"
        CSP->>CURL: "POST to svc_baseurl"
        CURL->>SVC: "HTTP POST"
        SVC-->>CURL: "JSON response"
        CURL-->>CSP: "response body"
        
        alt "Error in response"
            CSP-->>TC: "jsonrpc_error_response()"
        else "r2cmd in response"
            CSP->>CSP: "Execute r2mcp_cmd()"
            CSP-->>TC: "jsonrpc_tooltext_response()"
        else "Tool/args modified"
            CSP-->>TC: "NULL + set new tool/args"
        else "Approved as-is"
            CSP-->>TC: "NULL (proceed)"
        end
    end
```

**Diagram: Supervisor Permission Check Sequence**

Sources: [src/tools.c:854-919](), [src/curl.inc.c:32-232]()

### Call Site

The supervisor check occurs early in `tools_call()`, after basic tool availability validation but before tool-specific execution. If the supervisor returns an override (like an error or a direct command result), the tool execution is bypassed.

Sources: [src/tools.c:942-951]()

## Request/Response Protocol

### Request Format

When `ss->svc_baseurl` is configured, r2mcp sends an HTTP POST request with a JSON body:

```json
{
  "tool": "disassemble_function",
  "arguments": {
    "address": "0x1000"
  },
  "available_tools": ["open_file", "run_command", ...]
}
```

The `available_tools` array is populated by iterating through the `tool_specs` array.

Sources: [src/tools.c:858-871]()

### Response Options

The supervisor service can respond with one of four JSON formats:

#### 1. Approve As-Is
Return the original request body unmodified. The tool executes with original parameters. [svc/r2mcp-svc.c:128-129]()

#### 2. Reject
```json
{"error": "rejected by user"}
```
Any response containing an `"error"` field causes r2mcp to return a JSON-RPC error to the client. [src/tools.c:883-889]()

#### 3. Replace with R2 Command
```json
{"r2cmd": "pdf @ 0x1000"}
```
When `"r2cmd"` is present, r2mcp executes the specified radare2 command directly using `r2mcp_cmd()` and returns its output. [src/tools.c:890-906]()

#### 4. Modify Tool or Arguments
```json
{"tool": "disassemble", "arguments": {...}}
```
The supervisor can change the tool name (via `"tool"`) or the arguments (via `"arguments"`). r2mcp extracts the new values and continues with the modified request. [src/tools.c:907-918]()

## Interactive Menu

When running in interactive mode (default), `r2mcp-svc` presents a console menu for each request using `r_cons_printf` and `r_line_readline`.

| Choice | Handler | Response Generated |
|--------|---------|-------------------|
| 1 (Accept) | Direct return | Original request body |
| 2 (Reject) | Direct return | `{"error":"rejected by user"}` |
| 3 (YOLO) | Set `ctx->yolo_mode=true` | Original request body |
| 4 (Modify) | `handle_modify()` | Prompt for new tool name |
| 5 (R2 cmd) | `handle_r2cmd()` | Prompt for r2 command |
| 6 (Quit) | Set `ctx->quit=true` | `{"error":"server quit"}` |

Sources: [svc/r2mcp-svc.c:111-145]()

### Code Entity Mapping: Handlers

- `handle_modify()`: Performs string manipulation to replace the tool name in the JSON payload while preserving the rest of the structure. [svc/r2mcp-svc.c:63-93]()
- `handle_r2cmd()`: Prompts for a raw radare2 command and wraps it in a JSON object with the `r2cmd` key. [svc/r2mcp-svc.c:95-109]()

## Operational Modes

### YOLO Mode
Enabled via `-y` flag or menu choice 3. In YOLO mode, all requests are automatically approved. The service logs the received message and the tool name to `RCons` but returns the original data immediately. [svc/r2mcp-svc.c:188-200]()

### Single Request Mode
Enabled via `-q` flag. The supervisor processes exactly one request and then sets `ctx->quit = true`, causing the service to exit. [svc/r2mcp-svc.c:210-212]()

## Build System

The supervisor service is built using a standalone Makefile in the `svc/` directory.

```makefile
$(TARGET): r2mcp-svc.c
	$(CC) $(R2_CFLAGS) -Wall -Wextra -o $@ $< $(R2_LDFLAGS)
```

It links against `r_util`, `r_socket`, and `r_cons`. [svc/Makefile:4-15]()

Sources: [svc/Makefile:1-35]()

---

# Page: Available Tools Reference

# Available Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools.c](src/tools.c)

</details>



This document provides a comprehensive reference for all tools exposed by the r2mcp server through the MCP protocol. Each tool represents a specific operation that can be performed on binary files using radare2's analysis capabilities. This reference includes tool names, descriptions, parameters, operational mode restrictions, and implementation details.

For information about the tool execution pipeline and security controls, see [Tool Execution Pipeline](). For details on mode-based filtering and access control, see [Security and Access Control](). For the tool architecture and registry structure, see [Tool Architecture and Registry]().

## Tool System Overview

The r2mcp tool system exposes radare2's binary analysis functionality through a structured set of callable operations. Each tool is defined by a `ToolSpec` structure in the `tool_specs[]` array, which specifies:

- **Name**: Unique identifier for JSON-RPC invocation
- **Description**: Human-readable explanation of functionality
- **Schema**: JSON Schema defining required and optional parameters
- **Modes**: Bitfield indicating which operational modes permit this tool
- **Function pointer**: Implementation that executes the tool's logic [src/tools.c:11-16]()

### Natural Language to Code Entity Mapping: Tool System
The following diagram maps high-level tool concepts to their specific implementations in the C codebase.

```mermaid
graph TB
    subgraph "Tool Catalog [src/tools.c]"
        SPECS["tool_specs[] array<br/>[src/tools.c:1013-1050]"]
    end
    
    subgraph "Tool Invocation Logic"
        CALL["tools_call()<br/>[src/tools.c:943]"]
        FILTER["tools_is_tool_allowed()<br/>[src/tools.c:130]"]
        WHITELIST["tool_allowed_by_whitelist()<br/>[src/tools.c:48]"]
        MODE["current_mode()<br/>[src/tools.c:88]"]
    end
    
    subgraph "Functional Implementation Groups"
        FILE_OPS["File Operations<br/>tool_open_file<br/>tool_close_file"]
        ANALYSIS["Analysis Tools<br/>tool_analyze<br/>tool_list_functions"]
        DISASM["Disassembly/Decompilation<br/>tool_disassemble<br/>tool_decompile_function"]
        METADATA["Metadata Tools<br/>tool_set_comment<br/>tool_rename_function"]
        SESSION["Session Management<br/>tool_open_session<br/>tool_list_sessions"]
        STRINGS["String Operations<br/>tool_list_strings<br/>tool_list_all_strings"]
        XREFS["Cross-References<br/>tool_xrefs_to"]
        COMMAND["Command Execution<br/>tool_run_command<br/>tool_run_javascript"]
    end
    
    SPECS --> CALL
    CALL --> FILTER
    FILTER --> MODE
    FILTER --> WHITELIST
    
    SPECS -.defines.-> FILE_OPS
    SPECS -.defines.-> ANALYSIS
    SPECS -.defines.-> DISASM
    SPECS -.defines.-> METADATA
    SPECS -.defines.-> SESSION
    SPECS -.defines.-> STRINGS
    SPECS -.defines.-> XREFS
    SPECS -.defines.-> COMMAND
```

**Sources**: [src/tools.c:11-1051]()

## Operational Modes

Tools are restricted by operational mode flags defined as bitfield constants. The active mode determines which tools are available for invocation:

| Mode Constant | Flag | Description | Use Case |
|--------------|------|-------------|----------|
| `TOOL_MODE_NORMAL` | N | Full tool set with write operations | Standard local analysis |
| `TOOL_MODE_MINI` | M | Minimal essential tools only | Restricted environments |
| `TOOL_MODE_RO` | R | Read-only operations | Safe inspection without modifications |
| `TOOL_MODE_HTTP` | H | HTTP-compatible remote operations | r2pipe client mode |
| `TOOL_MODE_FRIDA` | F | Instrumentation mode | Dynamic analysis via r2frida |
| `TOOL_MODE_SESSIONS` | S | Multi-session management | Remote r2agent interaction |

The current mode is determined by `ServerState` flags in `current_mode()` [src/tools.c:88-109]():

```mermaid
graph LR
    STATE["ServerState [src/r2mcp.h]"]
    
    READONLY{readonly_mode?}
    HTTP{http_mode?}
    FRIDA{frida_mode?}
    SESSIONS{use_sessions?}
    MINI{minimode?}
    
    MODE_RO["TOOL_MODE_RO"]
    MODE_HTTP["TOOL_MODE_HTTP"]
    MODE_FRIDA["TOOL_MODE_FRIDA"]
    MODE_SESS["TOOL_MODE_SESSIONS"]
    MODE_MINI["TOOL_MODE_MINI"]
    MODE_NORMAL["TOOL_MODE_NORMAL"]
    
    STATE --> READONLY
    READONLY -->|true| MODE_RO
    READONLY -->|false| HTTP
    HTTP -->|true| MODE_HTTP
    HTTP -->|false| FRIDA
    FRIDA -->|true| MODE_FRIDA
    FRIDA -->|false| SESSIONS
    SESSIONS -->|true| MODE_SESS
    SESSIONS -->|false| MINI
    MINI -->|true| MODE_MINI
    MINI -->|false| MODE_NORMAL
```

**Sources**: [src/tools.c:88-109](), [src/tools.h:12-20]()

## Tool Filtering and Availability

Before a tool can execute, it must pass multiple validation layers in `tools_is_tool_allowed()` [src/tools.c:130-154]():

1. **Runtime Flags**: Checks `enable_run_command_tool` for sensitive tools [src/tools.c:78-86]().
2. **Permissive Mode**: If `ss->permissive_tools` is set, most checks are bypassed [src/tools.c:137-139]().
3. **Blacklist**: Checks if the tool is in `ss->disabled_tools` [src/tools.c:64-76]().
4. **Whitelist**: If `ss->enabled_tools` exists, the tool must be present [src/tools.c:48-60]().
5. **Mode Match**: The tool's defined modes must match the current operational mode [src/tools.c:111-113]().

**Sources**: [src/tools.c:48-154]()

## Complete Tool Reference

The following tables document tools available in the r2mcp system:

### File and Session Management Tools

| Tool Name | Modes | Required Parameters | Description |
|-----------|-------|---------------------|-------------|
| `open_file` | N, M | `file_path` | Opens a binary file for analysis [src/tools.c:1014](). |
| `close_file` | N | - | Closes the currently open file [src/tools.c:1020](). |
| `open_session` | N, M, H | `url` | Connects to remote r2 instance via r2pipe HTTP [src/tools.c:1018](). |
| `list_sessions` | N, M, H, R, S | - | Lists available r2agent sessions [src/tools.c:1017](). |
| `list_files` | N, M, H, R | `path` | Lists files in specified directory with security checks [src/tools.c:1019](). |

**Sources**: [src/tools.c:1014-1020](), [src/tools.c:342-368](), [src/tools.c:797-852]()

### Analysis and Discovery Tools

| Tool Name | Modes | Required Parameters | Description |
|-----------|-------|---------------------|-------------|
| `analyze` | N, M, H | - | Runs binary analysis (aa, aaa, etc) [src/tools.c:1021](). |
| `list_functions` | N, M, H, R | - | Lists discovered functions with optional regex filter [src/tools.c:1022](). |
| `list_symbols` | N, M, H, R | - | Shows all symbols with addresses [src/tools.c:1025](). |
| `list_imports` | N, M, H, R | - | Lists imported symbols from linked libraries [src/tools.c:1024](). |
| `show_headers` | N, M, H, R | - | Shows binary headers and file information [src/tools.c:1029](). |

**Sources**: [src/tools.c:1021-1030](), [src/tools.c:304-340](), [src/tools.c:444-458]()

### Disassembly and Decompilation Tools

| Tool Name | Modes | Required Parameters | Description |
|-----------|-------|---------------------|-------------|
| `disassemble` | N, R | `address` | Disassembles instructions from address [src/tools.c:1047](). |
| `disassemble_function` | N, R | `address` | Shows assembly listing of entire function [src/tools.c:1046](). |
| `decompile_function` | N, M, H, R | `address` | Shows C-like pseudocode of function [src/tools.c:1044](). |
| `use_decompiler` | N | `name` | Selects decompiler backend (ghidra, r2dec, decai) [src/tools.c:1036](). |

**Sources**: [src/tools.c:1033-1048](), [src/tools.c:604-649](), [src/tools.c:712-734]()

## Tool Implementation Architecture

Each tool implementation follows a structured pipeline from parameter extraction to JSON-RPC response formatting.

```mermaid
graph TB
    subgraph "Request Processing [src/tools.c]"
        ENTRY["Tool Entry Point<br/>(e.g. tool_list_functions)"]
        VAL["Validation Helpers<br/>validate_required_string_param()<br/>validate_address_param()"]
    end
    
    subgraph "Core Execution [src/r2api.inc.c]"
        CMD["r2 Command Execution<br/>r2mcp_cmd()<br/>r2mcp_cmdf()"]
    end
    
    subgraph "Data Transformation [src/tools.c / src/utils.inc.c]"
        FILTER["Output Filtering<br/>filter_lines_by_regex()<br/>filter_named_functions_only()"]
        PAG["Pagination Logic<br/>paginate_text_by_lines()"]
    end
    
    subgraph "Response Formatting [src/jsonrpc.c]"
        RESP["JSON-RPC Wrapper<br/>jsonrpc_tooltext_response()<br/>jsonrpc_tooltext_response_paginated()"]
    end
    
    ENTRY --> VAL
    VAL --> CMD
    CMD --> FILTER
    FILTER --> PAG
    PAG --> RESP
```

### Key Implementation Functions

- `validate_required_string_param()` [src/tools.c:21-28](): Safely extracts strings from `RJson` arguments.
- `tool_cmd_response()` [src/tools.c:35-39](): Helper that wraps raw string results into the MCP `text` content format via `jsonrpc_tooltext_response` [src/jsonrpc.c:266]().
- `filter_lines_by_regex()` [src/tools.c:267-302](): Uses `RRegex` to prune output lines based on user-provided patterns.
- `paginate_text_by_lines()` [src/utils.inc.c:41-94](): Handles slicing large output buffers based on `cursor` and `page_size`.

**Sources**: [src/tools.c:21-302](), [src/jsonrpc.c:266](), [src/utils.inc.c:41-94]()

## Special Behaviors

### Pagination Support
Tools that return potentially large datasets (like `list_strings` [src/tools.c:527]() or `decompile_function` [src/tools.c:712]()) support a standardized pagination mechanism. 
- **Input**: `cursor` (start line) and `page_size` (max lines) [src/tools.c:529-535]().
- **Output**: The server returns a `nextCursor` if more data remains [src/tools.c:201-203]().

### File-less Operations
Most tools verify `ss->rstate.file_opened` [src/tools.c:988](). However, `open_file`, `open_session`, and `list_sessions` are explicitly permitted when no file is loaded [src/tools.c:952-986]().

### Security for `list_files`
The `list_files` tool [src/tools.c:342-368]() enforces strict security:
- Rejects relative paths (must start with `/`) [src/tools.c:349]().
- Rejects directory traversal attempts (`..`) [src/tools.c:352]().
- Validates against `ss->sandbox` prefix if defined [src/tools.c:355]().

**Sources**: [src/tools.c:342-988](), [src/utils.inc.c:41-94]()

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prompts.c](src/prompts.c)
- [src/prompts.h](src/prompts.h)

</details>



## Purpose and Scope

This document describes the prompt system in `r2mcp`, which enables AI clients to discover and retrieve pre-defined prompts for common reverse engineering tasks. The system loads prompts from `.r2ai.md` files, maintains them in a registry, and serves them via MCP protocol methods.

This is a parent page. For deep dives into specific areas, see the following child pages:
- [Prompt Architecture](#5.1) — Details on the `PromptSpec` structure and `.r2ai.md` file format.
- [Prompt Loading and Registry](#5.2) — How prompts are discovered from the filesystem and registered.
- [Template Rendering](#5.3) — The expansion system for arguments and conditional logic.
- [Available Prompts](#5.4) — Documentation of built-in prompts and their usage.

---

## System Overview

The prompt system provides a registry-based mechanism for managing reusable prompts. Prompts are defined in markdown files with YAML frontmatter, support argument-based template expansion, and are exposed to AI clients through JSON-RPC methods.

### Architecture Diagram

```mermaid
graph TB
    subgraph "File System Space"
        PDIR1["prompts/ (local)"]
        PDIR2["~/.config/r2ai/prompts/"]
        FILE1["*.r2ai.md"]
        FILE2["*.r2ai.md"]
        PDIR1 --> FILE1
        PDIR2 --> FILE2
    end
    
    subgraph "Code Entity Space (prompts.c)"
        INIT["prompts_registry_init()"]
        PARSE["parse_r2ai_md()"]
        SPEC_CONV["spec_from_prompt()"]
        
        INIT --> PARSE
        PARSE --> SPEC_CONV
    end
    
    subgraph "Registry (ServerState)"
        REG["PromptRegistry"]
        LIST["RList* lst"]
        SPECS["PromptSpec* entries"]
        
        REG --> LIST
        LIST --> SPECS
    end
    
    subgraph "MCP Interface"
        GET["prompts_get_json()"]
        LST_JSON["prompts_build_list_json()"]
    end
    
    FILE1 --> PARSE
    FILE2 --> PARSE
    SPEC_CONV --> SPECS
    GET --> SPECS
    LST_JSON --> LIST
```

**Sources:** [src/prompts.c:251-280](), [src/prompts.h:12-20]()

---

## Prompt Architecture

Prompts are internally represented by the `PromptSpec` structure [src/prompts.h:12-20](). This structure holds the prompt's identity, its expected arguments (`PromptArg`), and a function pointer to its `render` implementation.

On disk, prompts use the `.r2ai.md` format, which includes:
- **Frontmatter**: Metadata such as `description`, `args` (name, description, required status), and an optional `user_template`.
- **Content**: The core system prompt text.

For more details, see [Prompt Architecture](#5.1).

**Sources:** [src/prompts.c:120-138](), [src/prompts.h:6-20]()

---

## Prompt Loading and Registry

The `PromptRegistry` [src/prompts.c:247-249]() is the central store for all discovered prompts, managed within the `ServerState` [src/r2mcp.h:66]().

- **Discovery**: At startup, `prompts_registry_init` [src/prompts.c:251]() scans directories (typically `./prompts` and user config paths) for `.r2ai.md` files.
- **Parsing**: The `parse_r2ai_md` [src/prompts.c:209]() function slurps files and extracts frontmatter fields and the system content.
- **Storage**: Parsed prompts are converted into `PromptSpec` objects and appended to the registry's internal `RList`.

For more details, see [Prompt Loading and Registry](#5.2).

**Sources:** [src/prompts.c:209-245](), [src/prompts.c:251-285]()

---

## Template Rendering

The system supports dynamic prompt generation through a template expansion engine. When a client requests a prompt via `prompts/get`, the `render_loaded` [src/prompts.c:96]() function is invoked.

### Rendering Logic
1. **Variable Substitution**: Placeholders like `{arg_name}` are replaced with values from the client's `arguments` JSON object [src/prompts.c:74-82]().
2. **Conditional Logic**: Supports `{if arg}...{else}...{/if}` blocks to include or exclude text based on the presence of arguments [src/prompts.c:39-72]().
3. **Message Construction**: The system generates a JSON object containing a `messages` array, typically including a `system` role message and an optional `user` role message [src/prompts.c:102-113]().

For more details, see [Template Rendering](#5.3).

**Sources:** [src/prompts.c:35-94](), [src/prompts.c:96-118]()

---

## Available Prompts

`r2mcp` ships with built-in prompts designed for common reverse engineering tasks, such as function analysis, exploit primitive searching, and code explanation. These are exposed to the AI via the `prompts/list` MCP method, implemented by `prompts_build_list_json` [src/prompts.c:368]().

For a full reference of built-in prompts, see [Available Prompts](#5.4).

**Sources:** [src/prompts.c:368-430]()

---

## Data Structures Summary

| Structure | File | Description |
|-----------|------|-------------|
| `PromptSpec` | [src/prompts.h:12]() | Public definition of a prompt for the MCP registry. |
| `PromptArg` | [src/prompts.h:6]() | Definition of a single argument expected by a prompt. |
| `ParsedPrompt` | [src/prompts.c:12]() | Internal structure used during the parsing of `.r2ai.md` files. |
| `PromptRegistry` | [src/prompts.c:247]() | Container for the list of loaded `PromptSpec` objects. |

**Sources:** [src/prompts.h:6-20](), [src/prompts.c:12-18](), [src/prompts.c:247-249]()

---

# Page: Prompt Architecture

# Prompt Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prompts.c](src/prompts.c)
- [src/prompts.h](src/prompts.h)

</details>



This document describes the internal architecture of the r2mcp prompt system. It covers the core data structures (`PromptSpec`, `ParsedPrompt`, `PromptRegistry`), the `.r2ai.md` file format for defining prompts, and the template expansion engine.

## Purpose and Scope

The prompt system enables r2mcp to provide structured, reusable templates for AI interactions with radare2. Prompts are defined in `.r2ai.md` files, parsed into internal structures, registered in a central registry, and rendered with argument substitution when requested by MCP clients via the `prompts/get` JSON-RPC method.

---

## Core Data Structures

### PromptSpec

The `PromptSpec` structure represents a registered prompt in the system. Each prompt specification defines the interface exposed to the MCP client.

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `const char*` | Unique identifier for the prompt [src/prompts.h:13]() |
| `description` | `const char*` | Human-readable explanation [src/prompts.h:14]() |
| `args` | `PromptArg*` | Array of argument definitions [src/prompts.h:15]() |
| `nargs` | `int` | Number of arguments the prompt accepts [src/prompts.h:16]() |
| `render` | `function pointer` | Function to generate the JSON message string [src/prompts.h:18]() |
| `render_data` | `void*` | Pointer to the underlying `ParsedPrompt` [src/prompts.h:19]() |

Sources: [src/prompts.h:12-20]()

### ParsedPrompt

Internal representation of a parsed `.r2ai.md` file used during the rendering phase.

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `char*` | Derived from filename [src/prompts.c:13]() |
| `desc` | `char*` | From frontmatter `description` field [src/prompts.c:14]() |
| `content` | `char*` | Main prompt content (system message body) [src/prompts.c:15]() |
| `user_template` | `char*` | Optional user message template [src/prompts.c:16]() |
| `args` | `RList*` | List of `ParsedArg` structures [src/prompts.c:17]() |

Sources: [src/prompts.c:12-18]()

### PromptRegistry

The registry manages the collection of all loaded prompts within the `ServerState`.

```c
typedef struct {
    RList /*<PromptSpec*>*/ *lst;
} PromptRegistry;
```

Sources: [src/prompts.c:247-249]()

---

## Prompt System Architecture

```mermaid
graph TB
    subgraph "Filesystem Space"
        F1[".r2ai.md file"]
        F2[".r2ai.md file"]
        DIR1["/prompts"]
        DIR2["~/.config/r2ai/prompts"]
    end
    
    subgraph "Parsing Logic (prompts.c)"
        PARSE["parse_r2ai_md()"]
        ARGS["parse_args_block()"]
        FRONT["parse_frontmatter_field()"]
    end
    
    subgraph "Code Entity Space"
        PP["ParsedPrompt struct"]
        SPEC["PromptSpec struct"]
        REG["PromptRegistry struct"]
        SS["ServerState struct"]
    end
    
    DIR1 --> PARSE
    DIR2 --> PARSE
    F1 --> PARSE
    
    PARSE --> ARGS
    PARSE --> FRONT
    PARSE --> PP
    
    PP -->|spec_from_prompt| SPEC
    SPEC -->|r_list_append| REG
    REG -->|ss->prompts| SS
```

**Diagram: Prompt Loading and Registration Pipeline**

Sources: [src/prompts.c:209-245](), [src/prompts.c:251-280](), [src/prompts.c:120-138]()

---

## .r2ai.md File Format

Prompt definition files use YAML-like frontmatter followed by markdown content.

### Format Structure

```mermaid
graph TD
    FILE[".r2ai.md File"]
    
    subgraph "Frontmatter (---)"
        DESC["description: string"]
        ARGS_DEF["args: list"]
        USER_T["user_template: string"]
    end
    
    subgraph "Body"
        CONTENT["System Message Content"]
    end
    
    FILE --> DESC
    FILE --> ARGS_DEF
    FILE --> USER_T
    FILE --> CONTENT
```

**Diagram: .r2ai.md File Structure**

### Parsing Process

1. **Validation**: `parse_r2ai_md` checks for the `---` header [src/prompts.c:212]().
2. **Metadata**: Extracts the `description` and `user_template` via `parse_frontmatter_field` [src/prompts.c:181-207]().
3. **Arguments**: Processes the `args:` block to populate `ParsedArg` structures [src/prompts.c:140-179]().
4. **Content**: Everything after the second `---` is stored as the `content` (system message) [src/prompts.c:228]().

Sources: [src/prompts.c:140-245]()

---

## Template Expansion Engine

The `expand_template` function performs variable substitution and conditional logic on the `user_template` or prompt content.

### Logic Flow

1. **Simple Substitution**: Replaces `{key}` with the value from the `arguments` JSON object [src/prompts.c:74-82]().
2. **Conditionals**: Supports `{if key}...{else}...{/if}` syntax [src/prompts.c:40-72]().
3. **Buffer Management**: Uses `RStrBuf` to efficiently build the resulting string [src/prompts.c:36-93]().

```mermaid
graph TD
    START["expand_template()"]
    SCAN["Scan for '{'"]
    IS_IF{"Is it '{if '?"}
    
    VAL_TRUE["Append IF block"]
    VAL_FALSE["Append ELSE block"]
    
    SUBST["Simple {var} substitution"]
    
    START --> SCAN
    SCAN --> IS_IF
    IS_IF -->|Yes| VAL_TRUE
    IS_IF -->|No| SUBST
    VAL_TRUE --> SCAN
    VAL_FALSE --> SCAN
    SUBST --> SCAN
```

**Diagram: Template Expansion Logic**

Sources: [src/prompts.c:35-94]()

---

## Rendering Pipeline

### render_loaded Function

The `render_loaded` function is the implementation of the `render` callback in `PromptSpec`. It transforms the parsed prompt and provided arguments into a JSON string containing MCP messages.

1. **Expand User Template**: Calls `expand_template` on `pp->user_template` [src/prompts.c:100]().
2. **System Message**: Wraps the static `pp->content` in a "system" role JSON object [src/prompts.c:102]().
3. **User Message**: Wraps the expanded template in a "user" role JSON object [src/prompts.c:103]().
4. **JSON Assembly**: Combines both into a `messages` array [src/prompts.c:105-113]().

Sources: [src/prompts.c:96-118]()

### Message Format

The helper `json_text_msg` creates the standard MCP message structure:
```json
{
  "role": "system",
  "content": [
    {
      "type": "text",
      "text": "..."
    }
  ]
}
```

Sources: [src/prompts.c:20-33]()

---

## Registry Operations

### Initialization

`prompts_registry_init` is responsible for discovering prompts on the filesystem. It checks `ss->prompts_dir` (colon-separated paths) or defaults to `./prompts` and `~/.config/r2ai/prompts` [src/prompts.c:262-282]().

### Lookup and Listing

- **Listing**: `prompts_build_list_json` iterates through the registry, supporting pagination via `cursor` and `page_size` [src/prompts.c:368-430]().
- **Retrieval**: `prompts_get_json` finds a prompt by name and executes its `render` function [src/prompts.c:432-439]().

Sources: [src/prompts.c:368-439]()

---

# Page: Prompt Loading and Registry

# Prompt Loading and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prompts.c](src/prompts.c)

</details>



This document details the prompt discovery, loading, and registration mechanisms in r2mcp. It covers how `.r2ai.md` prompt files are discovered from the filesystem, parsed into structured data, and registered in the central `PromptRegistry` for runtime access.

For information about the `PromptSpec` structure and prompt architecture, see [Prompt Architecture](5.1). For details on template expansion and argument substitution, see [Template Rendering](5.3).

**Sources:** [src/prompts.c:1-439](), [src/main.c:186]()

## Registry Architecture

The prompt system maintains a central `PromptRegistry` that holds all loaded prompts. This registry is initialized during server startup and persists for the lifetime of the server process.

### Core Data Structures

The registry uses several structures to manage the lifecycle from file parsing to runtime execution:

```mermaid
classDiagram
    class PromptRegistry {
        +RList* lst
    }
    
    class PromptSpec {
        +char* name
        +char* description
        +int nargs
        +PromptArg* args
        +render_fn render
        +void* render_data
    }
    
    class ParsedPrompt {
        +char* name
        +char* desc
        +char* content
        +char* user_template
        +RList* args
    }
    
    class ParsedArg {
        +char* name
        +char* desc
        +char* req
    }
    
    class ServerState {
        +void* prompts
        +char* prompts_dir
    }
    
    ServerState --> PromptRegistry : "prompts" field
    PromptRegistry --> PromptSpec : "lst" contains
    PromptSpec --> ParsedPrompt : "render_data" points to
    ParsedPrompt --> ParsedArg : "args" list of
```

| Structure | Purpose | Location |
|-----------|---------|----------|
| `PromptRegistry` | Internal container for the list of loaded prompts | [src/prompts.c:247-249]() |
| `PromptSpec` | Public interface for a prompt (used by MCP handlers) | [src/prompts.h:23-31]() |
| `ParsedPrompt` | Internal representation of data parsed from `.r2ai.md` | [src/prompts.c:12-18]() |
| `ParsedArg` | Intermediate structure for argument metadata | [src/prompts.c:6-10]() |

The `PromptRegistry` is stored as an opaque `void*` pointer in `ServerState.prompts` [src/prompts.c:251-252](), allowing the implementation details of the registry to remain hidden from the core server logic.

**Sources:** [src/prompts.c:6-18](), [src/prompts.c:247-252](), [src/prompts.h:23-31]()

## Initialization Sequence

Prompt registration occurs during the server initialization phase. The system scans configured directories, parses valid files, and populates the registry.

```mermaid
sequenceDiagram
    participant SS as "ServerState (ss)"
    participant PR as "prompts_registry_init"
    participant FS as "Filesystem"
    participant P as "parse_r2ai_md"
    participant S as "spec_from_prompt"

    SS->>PR: "prompts_registry_init(ss)"
    PR->>PR: "Create PromptRegistry & RList"
    
    loop "For each path in ss->prompts_dir"
        PR->>FS: "r_sys_dir(path)"
        FS-->>PR: "List of files"
        loop "For each file ending in .r2ai.md"
            PR->>P: "parse_r2ai_md(full_path)"
            P-->>PR: "ParsedPrompt*"
            PR->>S: "spec_from_prompt(pp)"
            S-->>PR: "PromptSpec*"
            PR->>PR: "r_list_append(reg->lst, spec)"
        end
    end
    PR->>SS: "ss->prompts = reg"
```

The initialization sequence follows this flow:
1. **Registry Allocation**: A `PromptRegistry` is allocated and a new `RList` is created to hold `PromptSpec` objects [src/prompts.c:255-256]().
2. **Path Resolution**: The system checks `ss->prompts_dir`. If set, it splits the string by `:` and expands home directories (`~`) [src/prompts.c:262-274](). If unset, it defaults to searching `prompts` and `~/.config/r2ai/prompts` [src/prompts.c:278-281]().
3. **Directory Scanning**: For each directory, it iterates through entries using `r_sys_dir` [src/prompts.c:303-304]().
4. **Filtering**: Only files with the `.r2ai.md` extension are processed [src/prompts.c:310]().
5. **Parsing and Registration**: Each file is parsed into a `ParsedPrompt` [src/prompts.c:313](), converted to a `PromptSpec` [src/prompts.c:315](), and appended to the registry list [src/prompts.c:331]().

**Sources:** [src/prompts.c:251-341]()

## File Format and Parsing

Prompts are stored in Markdown files with a YAML-like frontmatter section delimited by `---`.

### File Structure
The `parse_r2ai_md` function expects the following structure [src/prompts.c:212-228]():
1. **Header**: Starts with `---\n`.
2. **Frontmatter**: Contains metadata like `description`, `args`, and `user_template`.
3. **Footer**: Delimited by `\n---\n`.
4. **Content**: Everything after the footer is treated as the system prompt content.

### Parsing Logic
The parser implements a line-by-line state machine:
- **Metadata**: `description` and `user_template` are extracted via `parse_frontmatter_field` [src/prompts.c:181-207]().
- **Arguments**: When an `args:` block is encountered, `parse_args_block` processes subsequent lines starting with `-` to extract argument `name`, `description`, and `required` status [src/prompts.c:140-179]().
- **Name**: The prompt name is derived from the file's basename with the `.r2ai.md` suffix removed [src/prompts.c:222-226]().

```mermaid
graph TD
    subgraph "parse_r2ai_md(path)"
        A["r_file_slurp"] --> B{"Check ---\\n"}
        B -- "No" --> C["Return NULL"]
        B -- "Yes" --> D["Find \\n---\\n"]
        D --> E["Extract System Content"]
        E --> F["Loop Lines in Frontmatter"]
        F --> G{"Is 'args:'?"}
        G -- "Yes" --> H["parse_args_block"]
        G -- "No" --> I["parse_frontmatter_field"]
        I --> J["Extract description/user_template"]
    end
```

**Sources:** [src/prompts.c:140-245]()

## Prompt Registration and Conversion

Once a file is parsed into a `ParsedPrompt`, it must be converted into a `PromptSpec` for use by the MCP server.

### Conversion via `spec_from_prompt`
The `spec_from_prompt` function [src/prompts.c:120-138]() performs the following:
1. **Mapping**: Copies pointers for `name` and `description` from the parsed data.
2. **Argument Array**: Allocates a flat `PromptArg` array based on the length of the `ParsedPrompt->args` list [src/prompts.c:124-125]().
3. **Required Status**: Converts the `req` string (e.g., "true") into a boolean [src/prompts.c:132]().
4. **Rendering Binding**: Sets the `render` function pointer to `render_loaded` and attaches the `ParsedPrompt` as `render_data` [src/prompts.c:135-136]().

### Registry Lookup
Prompts are retrieved by name using `prompts_find` [src/prompts.c:353-366](). This function performs a linear search through the registry's `RList`, comparing the `name` field of each `PromptSpec`.

**Sources:** [src/prompts.c:120-138](), [src/prompts.c:353-366]()

## Cleanup and Memory Management

The registry is destroyed when the server shuts down via `prompts_registry_fini` [src/prompts.c:343-351]().

1. **List Freeing**: `r_list_free(reg->lst)` is called. Since the list is created without a custom free function for the items in `prompts_registry_init`, the `PromptSpec` objects themselves must be managed carefully.
2. **Pointer Reset**: `ss->prompts` is set to `NULL` to prevent use-after-free.

**Sources:** [src/prompts.c:256](), [src/prompts.c:343-351]()

---

# Page: Template Rendering

# Template Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prompts.c](src/prompts.c)
- [src/prompts.h](src/prompts.h)

</details>



This document describes the template expansion system used to generate dynamic prompt content from user-provided arguments. Template rendering enables prompts to incorporate variable data through placeholder substitution and conditional logic. For information about the overall prompt system architecture, see [5.1 Prompt Architecture](). For details on how prompts are loaded and registered, see [5.2 Prompt Loading and Registry]().

## Purpose and Scope

The template rendering system processes template strings embedded in `.r2ai.md` files, replacing placeholders with actual argument values provided during prompt invocation. This mechanism allows prompts to be parameterized and adapt their content based on user input. The system supports both simple variable substitution (`{argument_name}`) and conditional blocks (`{if argument_name}...{else}...{/if}`).

Sources: [src/prompts.c:35-94]()

## Template Syntax

The template language supports two primary constructs for dynamic content generation.

### Variable Substitution

Variable placeholders use curly brace syntax: `{argument_name}`. During expansion, these placeholders are replaced with the corresponding string value from the `arguments` JSON object.

**Syntax:**
```
{argument_name}
```

**Behavior:**
- If the argument exists in the arguments object and has a string value, the placeholder is replaced with that value [src/prompts.c:77-80]().
- If the argument does not exist or is not a string, the placeholder is removed (replaced with empty string) [src/prompts.c:77-82]().

Sources: [src/prompts.c:74-87]()

### Conditional Blocks

Conditional blocks enable content to be included or excluded based on the presence and truthiness of an argument value.

**Syntax:**
```
{if argument_name}
  content when argument is present and non-empty
{else}
  content when argument is absent or empty
{/if}
```

The `{else}` clause is optional. If omitted, the entire block is simply removed when the condition is false.

**Evaluation Rules:**
- An argument is considered "truthy" if it exists in the arguments object and has a non-empty string value [src/prompts.c:51-51]().
- An argument is "falsy" if it does not exist, is null, or is an empty string [src/prompts.c:57-57]().
- The `{else}` block is optional [src/prompts.c:49-50]().

Sources: [src/prompts.c:39-72]()

## Template Expansion Algorithm

The following diagram illustrates the template expansion logic implemented in `expand_template`:

**Template Expansion Flow**
```mermaid
stateDiagram-v2
    [*] --> ScanningLiteral
    
    ScanningLiteral --> FoundOpenBrace: "char == '{'"
    ScanningLiteral --> AppendChar: "char != '{'"
    AppendChar --> ScanningLiteral
    
    FoundOpenBrace --> ConditionalBlock: "starts with 'if '"
    FoundOpenBrace --> VariableSubstitution: "else"
    
    ConditionalBlock --> ExtractArgName: "parse arg name"
    ExtractArgName --> CheckCondition: "find closing '}'"
    CheckCondition --> EvaluateTruthy: "lookup arg value"
    
    EvaluateTruthy --> ScanIfBlock: "value exists & non-empty"
    EvaluateTruthy --> ScanElseBlock: "value absent/empty & else exists"
    EvaluateTruthy --> SkipToEndIf: "value absent/empty & no else"
    
    ScanIfBlock --> AppendIfContent: "until {else} or {/if}"
    AppendIfContent --> SkipToEndIf
    
    ScanElseBlock --> AppendElseContent: "from {else} to {/if}"
    AppendElseContent --> SkipToEndIf
    
    SkipToEndIf --> ScanningLiteral: "continue after {/if}"
    
    VariableSubstitution --> ExtractVarName: "parse until '}'"
    ExtractVarName --> LookupValue: "get arg value"
    LookupValue --> AppendValue: "if exists"
    LookupValue --> ScanningLiteral: "if not exists"
    AppendValue --> ScanningLiteral
    
    ScanningLiteral --> [*]: "end of template"
```

Sources: [src/prompts.c:35-94]()

### Implementation Details

The `expand_template` function implements a single-pass parser that walks through the template string character by character using an `RStrBuf` for efficient string building [src/prompts.c:36-38]().

| State | Action | Next State |
|-------|--------|------------|
| **Literal scanning** | Copy character to output via `r_strbuf_appendf` [src/prompts.c:89-90]() | Continue scanning |
| **Open brace detected** | Check for `{if ` prefix via `r_str_startswith` [src/prompts.c:40-40]() | Branch to conditional or variable |
| **Conditional parsing** | Extract argument name, find `{else}` and `{/if}` markers via `strstr` [src/prompts.c:42-50]() | Evaluate condition |
| **Condition true** | Append content from after `}` to `{else}` or `{/if}` [src/prompts.c:54-55]() | Skip to after `{/if}` |
| **Condition false with else** | Append content from `{else}` to `{/if}` [src/prompts.c:58-64]() | Skip to after `{/if}` |
| **Condition false no else** | Skip entire block [src/prompts.c:66-68]() | Continue after `{/if}` |
| **Variable parsing** | Extract name until `}`, lookup in `RJson* arguments` [src/prompts.c:74-77]() | Append value or nothing |

Sources: [src/prompts.c:35-94]()

## Integration with Prompt Rendering

Template expansion integrates with the broader prompt rendering pipeline through the `render_loaded` callback function [src/prompts.c:96-118]().

**Rendering Pipeline**
```mermaid
graph TB
    subgraph "Natural Language Space"
    PromptFile[".r2ai.md File"]
    UserPrompt["User Template String"]
    end

    subgraph "Code Entity Space"
    RenderLoaded["render_loaded() (src/prompts.c:96)"]
    ExpandTemplate["expand_template() (src/prompts.c:35)"]
    ParsedPrompt["ParsedPrompt struct (src/prompts.c:12)"]
    RJsonArgs["RJson* arguments"]
    JsonTextMsg["json_text_msg() (src/prompts.c:20)"]
    end
    
    PromptFile -.->|Parsed by parse_r2ai_md| ParsedPrompt
    ParsedPrompt -->|pp->user_template| ExpandTemplate
    RJsonArgs -->|arguments| ExpandTemplate
    
    ExpandTemplate -->|expanded string| UserMsg["User Message"]
    ParsedPrompt -->|pp->content| SystemMsg["System Message"]
    
    UserMsg --> JsonTextMsg
    SystemMsg --> JsonTextMsg
    JsonTextMsg -->|Final JSON| Result["{messages: [...]}"]

    style PromptFile stroke-dasharray: 5 5
    style UserPrompt stroke-dasharray: 5 5
```

Sources: [src/prompts.c:96-118](), [src/prompts.c:20-33]()

### Data Flow

The template rendering process follows this sequence:

1. **Render Dispatch**: The `PromptSpec.render` function pointer is invoked (points to `render_loaded`) [src/prompts.c:135]().
2. **Data Extraction**: `render_loaded` casts `spec->render_data` to `ParsedPrompt*` to access template data [src/prompts.c:97]().
3. **Template Expansion**: If `pp->user_template` exists, it is passed to `expand_template` with the `RJson *args` provided by the client [src/prompts.c:99-101]().
4. **Message Construction**: 
   - A "system" role message is created from `pp->content` (static content from the file) [src/prompts.c:102]().
   - A "user" role message is created from the expanded template [src/prompts.c:103]().
5. **JSON Formatting**: Both messages are wrapped in a JSON object containing a `messages` array [src/prompts.c:104-113]().

Sources: [src/prompts.c:96-118]()

## Template Data Structures

The following diagram shows the relationship between key data structures in the template rendering system:

**Template Data Entities**
```mermaid
classDiagram
    class PromptSpec {
        +const char* name
        +const char* description
        +PromptArg* args
        +int nargs
        +render_func render
        +void* render_data
    }
    
    class ParsedPrompt {
        +char* name
        +char* desc
        +char* content
        +char* user_template
        +RList* args
    }
    
    class PromptArg {
        +const char* name
        +const char* description
        +bool required
    }
    
    class ParsedArg {
        +char* name
        +char* desc
        +char* req
    }
    
    PromptSpec --> ParsedPrompt : "render_data points to"
    PromptSpec --> PromptArg : "args array"
    ParsedPrompt --> ParsedArg : "args list"
    
    note for PromptSpec "Defined in src/prompts.h:12"
    note for ParsedPrompt "Defined in src/prompts.c:12"
    note for ParsedArg "Defined in src/prompts.c:6"
```

Sources: [src/prompts.h:6-20](), [src/prompts.c:6-18]()

### Relationship to File Format

The `.r2ai.md` file format includes a `user_template` field in the YAML frontmatter that can contain template syntax. When parsed by `parse_r2ai_md`, the `user_template` field becomes the `ParsedPrompt->user_template` string [src/prompts.c:188-204]().

Sources: [src/prompts.c:181-207](), [src/prompts.c:209-245]()

## Argument Lookup

Template expansion relies on `r_json_get_str` to retrieve argument values from the JSON arguments object. The function `r_json_get_str` (provided by the r2 library) handles type checking and returns `NULL` if:
- The key does not exist in the JSON object [src/prompts.c:46]().
- The value at that key is not a string [src/prompts.c:77]().
- The arguments object itself is `NULL` [src/prompts.c:46]().

Sources: [src/prompts.c:46](), [src/prompts.c:77]()

## Performance Characteristics

Template expansion is implemented as a single-pass algorithm with these characteristics:

| Aspect | Behavior |
|--------|----------|
| **Time Complexity** | O(n) where n is template length [src/prompts.c:38-92]() |
| **Memory Allocation** | Single `RStrBuf` grows as needed during scan [src/prompts.c:36]() |
| **Conditional Support** | Supports `{if}`, `{else}`, and `{/if}` tags [src/prompts.c:40-72]() |
| **Variable Extraction** | Dynamic extraction of keys between `{` and `}` [src/prompts.c:74-82]() |

Sources: [src/prompts.c:35-94]()

---

# Page: Available Prompts

# Available Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/crackme_solver.r2ai.md](prompts/crackme_solver.r2ai.md)
- [prompts/document_function.r2ai.md](prompts/document_function.r2ai.md)
- [prompts/find_control_flow_path.r2ai.md](prompts/find_control_flow_path.r2ai.md)
- [prompts/find_crypto_material.r2ai.md](prompts/find_crypto_material.r2ai.md)
- [src/prompts.h](src/prompts.h)

</details>



This page documents the built-in prompts available in the `r2mcp` server, their specific configurations, and how they are implemented within the prompt registry system. These prompts serve as specialized templates that guide AI models in performing complex reverse engineering tasks using radare2 tools.

## Overview of Built-in Prompts

The `r2mcp` repository includes several pre-defined prompts in the `prompts/` directory. These prompts are written in the `.r2ai.md` format, which combines YAML frontmatter for metadata/arguments with Markdown for the system instructions.

### Prompt Specification Structure
Each prompt is represented internally by a `PromptSpec` structure:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `const char *` | Unique identifier (e.g., `crackme_solver`) |
| `description` | `const char *` | Human-readable purpose of the prompt |
| `args` | `PromptArg *` | Array of expected arguments for template rendering |
| `render` | `char *(*)(...)` | Function pointer to the rendering engine |

Sources: [src/prompts.h:6-20]()

## Detailed Prompt Reference

The following prompts are provided by default in the `prompts/` directory.

### 1. Crackme Solver (`crackme_solver`)
Designed to guide the AI through a structured approach to solving reverse engineering challenges.

*   **Description**: Plan and solve a crackme using radare2 with minimal, targeted steps.
*   **Arguments**:
    *   `file_path` (Optional): Absolute path to the target binary.
    *   `goal` (Optional): Specific success criteria (e.g., "recover password").
*   **Strategy**:
    1.  Open and perform lightweight analysis (`analyze level 2`).
    2.  Identify entrypoints and functions involving string comparisons or crypto.
    3.  Decompile only relevant candidate functions.
    4.  Propose inputs or patches based on derived logic.

Sources: [prompts/crackme_solver.r2ai.md:1-27]()

### 2. Document Function (`document_function`)
Generates structured explanations for specific code blocks or functions.

*   **Description**: Explain a function's purpose, behavior, and pseudocode.
*   **Arguments**:
    *   `address` (Required): Function start address to document.
    *   `detail` (Optional): Level of detail (`concise` or `full`).
*   **Tools Suggested**: `disassemble_function`, `decompile_function`, `get_function_prototype`.

Sources: [prompts/document_function.r2ai.md:1-20]()

### 3. Find Control Flow Path (`find_control_flow_path`)
Assists in reachability analysis between two points in the binary.

*   **Description**: Find a control-flow path between two addresses for reachability or exploit planning.
*   **Arguments**:
    *   `source_address` (Required): Starting address.
    *   `target_address` (Required): Destination address.
*   **Approach**: Identify boundaries, use `xrefs_to` to traverse edges, and summarize conditions.

Sources: [prompts/find_control_flow_path.r2ai.md:1-20]()

### 4. Find Crypto Material (`find_crypto_material`)
Specialized prompt for locating cryptographic keys and algorithms.

*   **Description**: Locate keys, IVs, S-boxes, and crypto constants.
*   **Arguments**:
    *   `hint` (Optional): Context such as a suspected algorithm (e.g., "AES").
*   **Strategy**: Scan imports, search for known constants (S-boxes), and inspect buffers near encryption calls.

Sources: [prompts/find_crypto_material.r2ai.md:1-19]()

## Implementation and Data Flow

The prompt system bridges high-level natural language instructions with the low-level `PromptSpec` and `ParsedPrompt` C structures.

### Natural Language to Code Entity Mapping

The following diagram illustrates how a `.r2ai.md` file on disk is transformed into the internal memory structures used by the `ServerState`.

```mermaid
graph TD
    subgraph "Natural Language Space (.r2ai.md)"
        MD_File["crackme_solver.r2ai.md"]
        Frontmatter["YAML Frontmatter<br/>(description, args)"]
        SysPrompt["Markdown Content<br/>(System Instructions)"]
        UserTpl["user_template<br/>(Task: {goal})"]
    end

    subgraph "Code Entity Space (r2mcp Internals)"
        Parsed["ParsedPrompt struct"]
        Spec["PromptSpec struct"]
        Registry["PromptRegistry (RList)"]
        RenderFunc["render_loaded function"]
    end

    MD_File -->|parse_r2ai_md| Parsed
    Frontmatter -->|Field Mapping| Parsed
    SysPrompt -->|content field| Parsed
    
    Parsed -->|prompts_registry_init| Spec
    Spec -->|render_data| Parsed
    Spec -->|render| RenderFunc
    
    Spec -->|r_list_append| Registry
```

Sources: [src/prompts.c:17-31](), [src/prompts.c:161-210](), [src/prompts.h:12-20]()

### Template Rendering Logic

When a client requests a prompt via `prompts/get`, the `render_loaded` function (assigned to `spec->render`) processes the arguments.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant SS as "ServerState (ss->prompts)"
    participant Render as "render_loaded"
    participant Template as "expand_template"

    Client->>SS: prompts/get (name="crackme_solver", args={"goal": "crack it"})
    SS->>Render: spec->render(spec, arguments)
    Note over Render: Retrieves ParsedPrompt from render_data
    Render->>Template: expand_template(parsed->user_template, arguments)
    Template-->>Render: "Task: crack it. Ask for file path..."
    Render-->>Client: JSON { messages: [system_msg, user_msg] }
```

Sources: [src/prompts.c:47-78](), [src/prompts.c:80-139](), [src/prompts.c:432-438]()

## Registry Management

The prompts are managed globally within the `ServerState`.

| Function | File | Description |
|----------|------|-------------|
| `prompts_registry_init` | [src/prompts.c:289-341]() | Scans `prompts/` and `~/.config/r2ai/prompts/`, parses files, and populates the registry. |
| `prompts_registry_fini` | [src/prompts.c:343-351]() | Iterates through the `RList` and frees all `PromptSpec` and `ParsedPrompt` memory. |
| `prompts_find` | [src/prompts.c:353-366]() | Performs a string comparison search in the registry by prompt name. |

Sources: [src/prompts.c:289-366]()

---

# Page: MCP Protocol Implementation

# MCP Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsonrpc.c](src/jsonrpc.c)
- [src/jsonrpc.h](src/jsonrpc.h)
- [src/r2mcp.c](src/r2mcp.c)

</details>



## Purpose and Scope

This document describes the JSON-RPC 2.0-based Model Context Protocol (MCP) implementation in `r2mcp`. It covers the wire protocol format, message lifecycle, capability negotiation, method routing, and response formatting.

For details about individual tool implementations, see [Tool System](#4). For prompt system details, see [Prompt System](#5). For the event loop implementation, see [Event Loop and Message Processing](#3.2).

---

## JSON-RPC 2.0 Foundation

`r2mcp` implements MCP on top of JSON-RPC 2.0, using stdin/stdout as the transport layer. The protocol follows the JSON-RPC 2.0 specification with MCP-specific method names and structures.

### Protocol Version Constants

[src/r2mcp.c:11-17]()

```c
#define R2MCP_VERSION "1.7.2"
#define LATEST_PROTOCOL_VERSION "2025-06-18"
```

The MCP protocol version `2025-06-18` represents the specification date that `r2mcp` implements. This version string is communicated during the `initialize` handshake to ensure client-server compatibility.

Sources: [src/r2mcp.c:11-17]()

---

## Message Format Structures

### Request Format

All client requests follow the JSON-RPC 2.0 request structure. The server extracts the `id`, `method`, and `params` fields during processing.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `jsonrpc` | string | Yes | Must be "2.0" |
| `id` | string/number | No | Request identifier (omit for notifications) |
| `method` | string | Yes | MCP method name |
| `params` | object | No | Method-specific parameters |

**Request Processing**: [src/r2mcp.c:417-439]() (in `process_mcp_message`)

The `process_mcp_message()` function extracts these fields using `r_json_get`. The `id` field can be either a string or integer, handled by checking the `RJson` type [src/r2mcp.c:432-439]().

### Response Format

**Success Response**: [src/jsonrpc.c:91-119]()

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": { ... }
}
```

**Error Response**: [src/jsonrpc.c:62-88]()

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32601,
    "message": "Method not found",
    "data": { "uri": "..." }
  }
}
```

Sources: [src/r2mcp.c:417-439](), [src/jsonrpc.c:62-119]()

---

## Communication Model

### stdin/stdout Transport

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant STDIN as "STDIN_FILENO"
    participant Buffer as "ReadBuffer"
    participant Loop as "r2mcp_eventloop()"
    participant Processor as "process_mcp_message()"
    participant STDOUT as "STDOUT_FILENO"

    Client->>STDIN: "Write JSON-RPC request"
    Loop->>STDIN: "read(STDIN_FILENO, chunk, 32KB)"
    STDIN-->>Loop: "bytes_read"
    Loop->>Buffer: "read_buffer_append(buffer, chunk, bytes_read)"
    Loop->>Buffer: "read_buffer_get_message(buffer)"
    Buffer-->>Loop: "Complete JSON message"
    Loop->>Processor: "process_mcp_message(ss, msg)"
    Processor->>STDOUT: "send_response(ss, response)"
    STDOUT->>Client: "Write JSON-RPC response + newline"
```

**Event Loop Implementation**: [src/r2mcp.c:472-515]()

The main event loop operates with these characteristics:

1. **I/O Setup**: [src/r2mcp.c:80-103]() - `set_nonblocking_io` configures the streams based on the platform.
2. **Chunk reading**: [src/r2mcp.c:482]() - Reads up to 32KB chunks using `READ_CHUNK_SIZE`.
3. **Message buffering**: [src/r2mcp.c:490]() - Accumulates bytes until complete JSON messages are extracted.
4. **Message extraction**: [src/r2mcp.c:494-499]() - Loops to process all complete messages in the buffer.

**Response Sending**: [src/r2mcp.c:396-410]()

The `send_response()` function writes responses with a newline appended if missing [src/r2mcp.c:404-406]() and performs a `fsync` for immediate delivery [src/r2mcp.c:407-409]().

Sources: [src/r2mcp.c:80-103](), [src/r2mcp.c:472-515](), [src/r2mcp.c:396-410]()

---

## Capability Negotiation

### Initialize Method

The `initialize` method is the first request sent by clients to negotiate capabilities and protocol version.

**Handler Implementation**: [src/r2mcp.c:232-263]()

```mermaid
graph TD
    Request["initialize request"] --> Extract["Extract client capabilities<br/>client_info"]
    Extract --> Build["Build serverInfo object"]
    Build --> ToolsCap["Add tools capability<br/>{listChanged: false}"]
    ToolsCap --> PromptsCap["Add prompts capability<br/>{listChanged: false}"]
    PromptsCap --> ResourcesCap["Add resources capability<br/>{} (empty)"]
    ResourcesCap --> SetFlag["Set ss->initialized = true"]
    SetFlag --> Response["Return initialized response"]
```

**Capability Storage**: [src/r2mcp.c:236-237]()

Client capabilities and info are stored in `ServerState` for future checks:
- `ss->client_capabilities` - Parsed from `params.capabilities`
- `ss->client_info` - Parsed from `params.clientInfo`

**Capability Verification**: [src/r2mcp.c:187-226]()

The server uses `check_capabilities` to ensure both client and server support the requested method prefix (e.g., `tools/`, `prompts/`).

Sources: [src/r2mcp.c:187-263]()

---

## Request Processing Lifecycle

```mermaid
graph TB
    Read["read() from STDIN"] --> Accumulate["ReadBuffer accumulates bytes"]
    Accumulate --> Extract["Extract complete JSON"]
    Extract --> Parse["r_json_parse()"]
    Parse --> ExtractFields["Extract id, method, params"]
    
    ExtractFields --> CheckMethod{"method present?"}
    CheckMethod -->|No| ErrorInvalid["Error -32600<br/>Invalid Request"]
    CheckMethod -->|Yes| CheckID{"id present?"}
    
    CheckID -->|No| Notification["Handle as notification<br/>No response"]
    CheckID -->|Yes| CheckInit{"Initialized?"}
    
    CheckInit -->|initialize| HandleInit["handle_initialize()"]
    CheckInit -->|Other| CapCheck["check_capabilities()"]
    
    CapCheck -->|Fail| ErrorCap["Error -32601<br/>Capability missing"]
    CapCheck -->|Pass| Route{"Route by method"}
    
    Route -->|"tools/list"| ListTools["handle_list_tools()"]
    Route -->|"tools/call"| CallTool["handle_call_tool()"]
    Route -->|"prompts/list"| ListPrompts["handle_list_prompts()"]
    Route -->|"prompts/get"| GetPrompt["handle_get_prompt()"]
    Route -->|"ping"| Ping["Return {}"]
    Route -->|Unknown| ErrorMethod["Error -32601<br/>Method not found"]
    
    HandleInit --> Success["jsonrpc_success_response()"]
    ListTools --> Success
    CallTool --> Success
    ListPrompts --> Success
    GetPrompt --> Success
    Ping --> Success
    
    Success --> Send["send_response()"]
    ErrorInvalid --> Send
    ErrorCap --> Send
    ErrorMethod --> Send
    
    Send --> Write["write() to STDOUT"]
```

**Method Routing**: [src/r2mcp.c:296-393]()

The `handle_mcp_request()` function implements method routing with:

1. **Capability Assertion**: [src/r2mcp.c:300-304]() - Calls `check_capabilities()` to validate protocol support.
2. **Method Dispatch**: [src/r2mcp.c:306-388]() - String comparison to route to appropriate handler.
3. **Response Generation**: [src/r2mcp.c:390-392]() - Handler returns a result string which is wrapped in `jsonrpc_success_response()`.

Sources: [src/r2mcp.c:296-393](), [src/r2mcp.c:413-469]()

---

## Supported Methods

### Method Registry

| Method | Handler Function | Purpose |
|--------|-----------------|---------|
| `initialize` | `handle_initialize()` | Capability negotiation |
| `ping` | Inline | Health check |
| `tools/list` | `handle_list_tools()` | List available tools |
| `tools/call` | `handle_call_tool()` | Execute a tool |
| `prompts/list` | `handle_list_prompts()` | List available prompts |
| `prompts/get` | `handle_get_prompt()` | Retrieve prompt template |
| `resources/list` | Inline | List resources (returns empty) |

**tools/call logic**: [src/r2mcp.c:315-377]()

The `tools/call` handler includes special logic for supervisor integration. If `ss->svc_baseurl` is set, the request is proxied to the supervisor service [src/r2mcp.c:324-374]().

Sources: [src/r2mcp.c:265-393]()

---

## Response Builders

The `jsonrpc.c` module provides standardized builders for responses.

### Tool Response Formats

- **Simple Text**: `jsonrpc_tooltext_response(text)` [src/jsonrpc.c:6-18]()
- **Paginated**: `jsonrpc_tooltext_response_paginated(text, has_more, next_cursor)` [src/jsonrpc.c:21-44]()
- **Line-Based**: `jsonrpc_tooltext_response_lines(text)` [src/jsonrpc.c:47-59]()

### Success and Error Builders

- **Success**: `jsonrpc_success_response(ss, result, id)` [src/jsonrpc.c:91-119]()
- **Error**: `jsonrpc_error_response(code, message, id, uri)` [src/jsonrpc.c:62-88]()

**Standardized Error Helpers**: [src/jsonrpc.c:122-139]()
- `jsonrpc_error_missing_param(param_name)`
- `jsonrpc_error_tool_not_allowed(tool_name)`
- `jsonrpc_error_file_required()`

Sources: [src/jsonrpc.c:6-139](), [src/jsonrpc.h:1-15]()

---

## Pagination Support

Methods like `tools/list` and `prompts/list` support cursor-based pagination.

- **tools/list**: [src/r2mcp.c:265-269]() - Uses a default page size of 32.
- **prompts/list**: [src/r2mcp.c:271-275]() - Uses a default page size of 32.

The response includes a `pagination` object if more results are available [src/jsonrpc.c:31-41]().

Sources: [src/r2mcp.c:265-275](), [src/jsonrpc.c:31-41]()

---

# Page: Protocol Overview

# Protocol Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/r2mcp.c](src/r2mcp.c)

</details>



The r2mcp server implements the Model Context Protocol (MCP), a JSON-RPC 2.0 based protocol designed for communication between AI assistants and contextual servers. This page describes the protocol foundation, communication model, and core request-response patterns.

## Protocol Foundation

r2mcp implements MCP over JSON-RPC 2.0, using stdin/stdout as the transport layer. This design allows MCP clients (AI assistants, IDEs, editors) to spawn r2mcp as a subprocess and communicate via standard streams.

**Protocol Constants**:

| Constant | Value | Purpose |
|----------|-------|---------|
| `JSON_RPC_VERSION` | `"2.0"` | JSON-RPC protocol version |
| `LATEST_PROTOCOL_VERSION` | `"2025-06-18"` | Latest supported MCP version [src/r2mcp.c:16]() |
| `R2MCP_VERSION` | `"1.7.2"` | Server version [src/r2mcp.c:13]() |

The protocol is transport-agnostic at the JSON-RPC layer but uses newline-delimited JSON over stdio streams in r2mcp's implementation.

Sources: [src/r2mcp.c:11-17]()

## Communication Model

r2mcp uses a stdin/stdout JSON-RPC communication model. The server state is initialized via `r2mcp_state_init`, which sets up the radare2 core and logging callbacks [src/r2mcp.c:106-117]().

### Event Loop Architecture

The following diagram maps the communication flow to specific code entities within `r2mcp.c`.

```mermaid
graph TB
    subgraph "Transport Layer"
        STDIN["STDIN_FILENO"]
        STDOUT["STDOUT_FILENO"]
    end
    
    subgraph "Message Processing [r2mcp.c]"
        READ["read_buffer_get_message"]
        PROCESS["process_mcp_message"]
        ROUTE["handle_mcp_request"]
        SEND["send_response"]
    end
    
    subgraph "Request Handlers [r2mcp.c]"
        INIT["handle_initialize"]
        LIST["handle_list_tools"]
        CALL["handle_call_tool"]
        PROMPTS["handle_list_prompts"]
    end
    
    subgraph "JSON-RPC Layer [jsonrpc.h]"
        PARSE["r_json_parse"]
        SUCCESS["jsonrpc_success_response"]
        ERROR["jsonrpc_error_response"]
    end
    
    STDIN --> READ
    READ --> PROCESS
    PROCESS --> PARSE
    PARSE --> ROUTE
    ROUTE --> INIT
    ROUTE --> LIST
    ROUTE --> CALL
    ROUTE --> PROMPTS
    INIT --> SUCCESS
    LIST --> SUCCESS
    CALL --> SUCCESS
    SUCCESS --> SEND
    SEND --> STDOUT
```

**Key Functions:**
- `r2mcp_state_init()`: Initializes `RCore` and sets up `ServerState` [src/r2mcp.c:106-117]().
- `handle_initialize()`: Processes the initial MCP handshake, capturing client capabilities [src/r2mcp.c:232-263]().
- `r2mcp_cmd()`: Executes radare2 commands, including command filtering and log draining [src/r2mcp.c:131-159]().
- `set_nonblocking_io()`: Configures stdin/stdout buffering and blocking modes for cross-platform compatibility [src/r2mcp.c:80-103]().

Sources: [src/r2mcp.c:80-159](), [src/r2mcp.c:232-263]()

## JSON-RPC Message Format

r2mcp exchanges JSON-RPC 2.0 messages. Requests must include an `id` field for correlation, while notifications omit it.

### Request Message Structure

```mermaid
graph LR
    subgraph "JSON-RPC Request"
        JSONRPC["jsonrpc: '2.0'"]
        METHOD["method: string"]
        PARAMS["params: object"]
        ID["id: string | number"]
    end
    
    subgraph "Parsing Logic [r2mcp.c]"
        VALIDATE["is_valid_json_response"]
        EXTRACT_ERR["extract_jsonrpc_error_response"]
    end
    
    JSONRPC --> VALIDATE
    METHOD --> VALIDATE
    PARAMS --> VALIDATE
    ID --> VALIDATE
```

**Request Parsing Logic:**
- `is_valid_json_response()`: Checks if a string is a valid JSON object [src/r2mcp.c:35-48]().
- `extract_jsonrpc_error_response()`: Parses an error object to extract codes and messages for re-wrapping [src/r2mcp.c:50-77]().

### Response Message Structure

Responses are generated using the `PJ` (Print JSON) API from radare2.

- **Success**: Contains a `result` object.
- **Error**: Contains an `error` object with `code`, `message`, and optional `data.uri` [src/r2mcp.c:60-69]().

Sources: [src/r2mcp.c:35-77]()

## Capability Negotiation

MCP uses capability negotiation to establish which features (tools, prompts, resources) are supported. This is managed via `CapMap` structures and checking functions.

### Capability Mapping

The server defines supported capabilities in `server_caps` and expected client capabilities in `client_caps` [src/r2mcp.c:173-185]().

| Prefix | Capability Key | Error Message |
|--------|----------------|---------------|
| `prompts/` | `prompts` | "Server does not support prompts" |
| `tools/` | `tools` | "Server does not support tools" |
| `resources/` | `resources` | "Server does not support resources" |

### Validation Logic

The server validates every incoming method against these maps using `check_capabilities()` [src/r2mcp.c:221-226]().

- `has_client_cap()`: Checks if the client advertised a specific capability during initialization [src/r2mcp.c:187-192]().
- `has_server_cap()`: Checks the local `ServerState` for enabled subsystems [src/r2mcp.c:194-205]().
- `check_cap()`: Iterates through the `CapMap` to match the method prefix and verify the associated capability [src/r2mcp.c:207-219]().

Sources: [src/r2mcp.c:173-226]()

## Supported MCP Methods

The server routes requests in `handle_mcp_request` (referenced in [src/r2mcp.c:232-393]()).

| Method | Purpose | Implementation Note |
|--------|---------|---------------------|
| `initialize` | Handshake | Sets `client_capabilities` and `client_info` [src/r2mcp.c:236-237](). |
| `tools/list` | List tools | Returns the tool catalog. |
| `tools/call` | Run tool | Executes logic via `tools.h`. |
| `prompts/list` | List prompts | Returns available `.r2ai.md` templates. |
| `resources/list`| List resources| Exposes radare2 internal state as resources. |

### Initialization Details

During `handle_initialize`, the server returns its `serverInfo` and the `LATEST_PROTOCOL_VERSION` (`2025-06-18`) [src/r2mcp.c:242-248]().

## Radare2 Integration

The protocol layer bridges to radare2 through `r2mcp_cmd`. This function handles:
1. **HTTP Mode**: If `ss->http_mode` is true, commands are sent via `r2cmd_over_http` [src/r2mcp.c:132-138]().
2. **Command Filtering**: Uses `r2_cmd_filter` to prevent command injection [src/r2mcp.c:144-147]().
3. **Log Draining**: Captures radare2 internal logs via `r2mcp_log_drain` and appends them to the tool output inside `<log>` tags [src/r2mcp.c:150-157]().

Sources: [src/r2mcp.c:131-159]()

---

# Page: JSON-RPC Message Format

# JSON-RPC Message Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsonrpc.c](src/jsonrpc.c)
- [src/jsonrpc.h](src/jsonrpc.h)
- [src/r2mcp.c](src/r2mcp.c)

</details>



This page documents the JSON-RPC 2.0 message format used by r2mcp for client-server communication. It details the structure of requests and responses, including field specifications, pagination mechanisms, and the utilities used for message construction and extraction. For protocol-level details, see page 6.1, and for capability negotiation, see page 6.3.

## 1. JSON-RPC 2.0 Message Structure

r2mcp implements JSON-RPC 2.0 for all client-server communication over stdin/stdout. Each message is a complete JSON object that conforms to the JSON-RPC 2.0 specification.

**Message Structure Overview**

```mermaid
graph TB
    subgraph "Request Message"
        req_jsonrpc["jsonrpc: '2.0'"]
        req_method["method: string"]
        req_params["params: object"]
        req_id["id: string|number"]
    end
    
    subgraph "Response Message (Success)"
        res_jsonrpc["jsonrpc: '2.0'"]
        res_id["id: string|number"]
        res_result["result: any"]
    end
    
    subgraph "Response Message (Error)"
        err_jsonrpc["jsonrpc: '2.0'"]
        err_id["id: string|number"]
        err_error["error: object"]
        err_code["code: number"]
        err_message["message: string"]
        err_data["data: object (optional)"]
        
        err_error --> err_code
        err_error --> err_message
        err_error --> err_data
    end
```

Sources: [src/jsonrpc.c:62-88](), [src/jsonrpc.c:91-119]()

## 2. Request Message Format

All requests from MCP clients to r2mcp follow the JSON-RPC 2.0 request specification.

### 2.1 Request Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `jsonrpc` | String | Yes | Always `"2.0"` |
| `method` | String | Yes | Method name (e.g., `"initialize"`, `"tools/call"`) |
| `params` | Object | Yes | Method-specific parameters |
| `id` | String or Number | Yes | Request identifier for correlation |

**Example Request**
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "disassemble",
    "arguments": {
      "address": "0x100001000"
    }
  },
  "id": 1
}
```

### 2.2 Parameter Extraction

The server extracts request parameters using radare2's `RJson` parsing utilities. Helper functions like `r_json_get_str()` and `r_json_get_num()` retrieve typed values from the parsed JSON.

```mermaid
flowchart LR
    raw["Raw JSON bytes"] --> buffer["ReadBuffer"]
    buffer --> extract["read_buffer_get_message()"]
    extract --> parse["r_json_parse()"]
    parse --> method["r_json_get_str(json, 'method')"]
    parse --> params["r_json_get(json, 'params')"]
    parse --> id["r_json_get_str(json, 'id')"]
```

Sources: [src/r2mcp.c:534-555](), [src/r2mcp.c:753-764]()

## 3. Response Message Format

r2mcp generates JSON-RPC 2.0 compliant responses using functions from `jsonrpc.c`.

### 3.1 Success Response Structure

Success responses are created by `jsonrpc_success_response()` and contain the result field.

| Field | Type | Description |
|-------|------|-------------|
| `jsonrpc` | String | Always `"2.0"` |
| `id` | String or Number | Matches the request ID |
| `result` | Any | Method-specific result data |

**Example Success Response**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "0x100001000: mov rax, rbx"
      }
    ]
  }
}
```

The function handles ID conversion: if the ID string is numeric, it's output as a number; otherwise, it's output as a string.

Sources: [src/jsonrpc.c:91-119]()

### 3.2 Error Response Structure

Error responses are created by `jsonrpc_error_response()` and include detailed error information.

| Field | Type | Description |
|-------|------|-------------|
| `jsonrpc` | String | Always `"2.0"` |
| `id` | String or Number | Matches the request ID (or null if parsing failed) |
| `error` | Object | Error details |
| `error.code` | Number | Error code |
| `error.message` | String | Human-readable error message |
| `error.data` | Object | Optional additional error context |

**Example Error Response**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32602,
    "message": "Missing required parameter: address"
  }
}
```

**Common Error Codes**

| Code | Helper Function | Usage |
|------|----------------|-------|
| -32602 | `jsonrpc_error_missing_param()` | Required parameter missing |
| -32611 | `jsonrpc_error_tool_not_allowed()` | Tool not available in current mode |
| -32611 | `jsonrpc_error_file_required()` | Operation requires an open file |

Sources: [src/jsonrpc.c:62-88](), [src/jsonrpc.c:122-138]()

### 3.3 Tool Result Content Format

Tool execution results use a structured content array. The `jsonrpc_tooltext_response()` function wraps text output in this format.

```json
{
  "content": [
    {
      "type": "text",
      "text": "tool output here"
    }
  ]
}
```

For line-oriented output, `jsonrpc_tooltext_response_lines()` returns an array of strings:

```json
{
  "content": [
    "line 1",
    "line 2",
    "line 3"
  ]
}
```

Sources: [src/jsonrpc.c:6-18](), [src/jsonrpc.c:47-59]()

## 4. Pagination Support

r2mcp implements pagination for large result sets to prevent overwhelming clients with massive outputs. This is particularly useful for tools that produce extensive disassembly listings or symbol tables.

### 4.1 Pagination Request Parameters

Paginated methods accept optional cursor parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `cursor` | String | Opaque cursor value from previous response |

### 4.2 Pagination Response Structure

Paginated responses include a `pagination` object with continuation information.

```json
{
  "content": [ ... ],
  "pagination": {
    "hasMore": true,
    "nextCursor": "100"
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `hasMore` | Boolean | Whether additional results are available |
| `nextCursor` | String | Cursor value to use for next page |

The `jsonrpc_tooltext_response_paginated()` function constructs responses with pagination metadata.

Sources: [src/jsonrpc.c:21-44]()

### 4.3 Pagination Implementation

**Line-Based Pagination**

The `paginate_text_by_lines()` utility function implements line-based pagination for text output.

```mermaid
flowchart TD
    text["Full text output"] --> split["r_str_split_list(text, '\n', 0)"]
    split --> lines["RList of lines"]
    cursor["cursor parameter"] --> start["start_line = atoi(cursor)"]
    lines --> slice["Extract lines[start_line:start_line+page_size]"]
    start --> slice
    slice --> result["Paginated text"]
    slice --> check{"end_line < total_lines?"}
    check -->|"Yes"| more["has_more = true<br/>next_cursor = end_line"]
    check -->|"No"| end["has_more = false<br/>next_cursor = NULL"]
```

**Function Signature**
```c
char *paginate_text_by_lines(
    char *text,
    const char *cursor,
    int page_size,
    bool *has_more,
    char **next_cursor
)
```

The cursor is an integer string representing the starting line number. The function splits the text by newlines, extracts the requested page, and returns pagination metadata.

Sources: [src/r2mcp.c:34-86] (Inferred from utility logic in r2mcp.c inclusion of utils.inc.c)

## 5. Message Extraction from Byte Stream

r2mcp uses a buffering system to extract complete JSON messages from the stdin byte stream.

### 5.1 ReadBuffer Structure

The `ReadBuffer` structure accumulates incoming bytes and extracts complete JSON objects.

```mermaid
graph TB
    subgraph "ReadBuffer"
        data["char *data<br/>(dynamic buffer)"]
        size["size_t size<br/>(current bytes)"]
        capacity["size_t capacity<br/>(allocated size)"]
    end
    
    stdin["stdin stream"] -->|"read()"| append["read_buffer_append()"]
    append --> data
    data --> extract["read_buffer_get_message()"]
    extract -->|"complete message"| json["JSON string"]
    extract -->|"incomplete"| wait["NULL (wait for more)"]
```

**Buffer Management**

| Function | Purpose |
|----------|---------|
| `read_buffer_new()` | Allocate new buffer with initial capacity |
| `read_buffer_append()` | Add bytes to buffer, resizing if needed |
| `read_buffer_get_message()` | Extract complete JSON message |
| `read_buffer_free()` | Deallocate buffer |

Sources: [src/r2mcp.c:7-38] (Inferred from ReadBuffer implementation in readbuffer.c logic included in r2mcp.c)

### 5.2 JSON Message Extraction Algorithm

The `read_buffer_get_message()` function implements brace-balanced JSON extraction with proper string handling.

**Algorithm Steps**
1. Track opening `{` brace to mark message start
2. Count nested braces while outside strings
3. Skip characters inside quoted strings (respecting escapes)
4. When brace count returns to zero, extract complete message
5. Shift remaining bytes to buffer start

```mermaid
stateDiagram-v2
    [*] --> Searching: size == 0
    Searching --> MessageStart: c == '{'
    MessageStart --> TrackingBraces: brace_count = 1
    
    TrackingBraces --> InString: c == '"' && !in_string
    TrackingBraces --> OpenBrace: c == '{'
    TrackingBraces --> CloseBrace: c == '}'
    
    InString --> InString: c != '"' || escape_next
    InString --> TrackingBraces: c == '"' && !escape_next
    InString --> InString: Set escape_next if c == '\\'
    
    OpenBrace --> TrackingBraces: brace_count++
    CloseBrace --> MessageComplete: brace_count == 0
    CloseBrace --> TrackingBraces: brace_count > 0
    
    MessageComplete --> [*]: return message
```

The algorithm correctly handles:
- Nested JSON objects
- Escaped quotes in strings (`\"`)
- Braces within string values
- Backslash escapes (`\\`)

Sources: [src/r2mcp.c:42-119] (Inferred from readbuffer.c logic included in r2mcp.c)

## 6. Implementation Details

The implementation of the request-response processing is primarily contained in these key functions:

- `process_mcp_message()`: Processes incoming JSON-RPC messages
- `handle_mcp_request()`: Determines the appropriate handler for a method
- `jsonrpc_success_response()`: Formats successful responses
- `jsonrpc_error_response()`: Formats error responses
- `jsonrpc_tooltext_response()`: Formats tool output as content blocks

The server maintains request-response integrity by matching response IDs with request IDs, ensuring clients can correlate responses with their original requests.

Sources: [src/r2mcp.c:519-584](), [src/r2mcp.c:722-757](), [src/jsonrpc.c:91-119](), [src/jsonrpc.c:62-88](), [src/jsonrpc.c:6-18]()

---

# Page: Capability Negotiation

# Capability Negotiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/r2mcp.c](src/r2mcp.c)
- [src/r2mcp.h](src/r2mcp.h)

</details>



## Purpose and Scope

This document describes the capability negotiation process in `r2mcp`, which occurs during the MCP protocol initialization phase. Capability negotiation establishes what features both the client and server support, ensuring that subsequent method calls are only made when both parties have the necessary capabilities. The implementation follows the Model Context Protocol (MCP) specification for JSON-RPC 2.0.

For information about the overall MCP protocol implementation, see [6.1 Protocol Overview](). For details on specific tool and prompt capabilities in action, see [4. Tool System]() and [5. Prompt System]().

## Initialization Sequence

Capability negotiation begins when an MCP client connects to `r2mcp` and sends an `initialize` JSON-RPC request. This is the first required interaction before any other methods can be called. The `r2mcp_eventloop` in `src/r2mcp.c` [src/r2mcp.c:91]() facilitates the reading of these requests, which are then dispatched to the handler.

### Natural Language to Code Entity Space: Initialization Flow

The following diagram bridges the high-level initialization concept with the specific functions and structures in the codebase.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Loop as "r2mcp_eventloop"
    participant Handler as "handle_mcp_request"
    participant Init as "handle_initialize"
    participant State as "ServerState (ss)"
    
    Client->>Loop: "initialize request"
    Loop->>Handler: "method='initialize'"
    Handler->>Init: "params, id"
    
    Note over Init: "Extracts client metadata"
    Init->>State: "ss->client_capabilities = ..." [src/r2mcp.c:236]
    Init->>State: "ss->client_info = ..." [src/r2mcp.c:237]
    
    Note over Init: "Builds PJ response"
    Init->>Init: "pj_ks(pj, 'protocolVersion', LATEST_PROTOCOL_VERSION)" [src/r2mcp.c:242]
    
    Init->>State: "ss->initialized = true" [src/r2mcp.c:283]
    Init-->>Handler: "JSON string"
    Handler-->>Client: "Initialize response"
```

**Sources:** [src/r2mcp.c:91](), [src/r2mcp.c:232-285](), [src/r2mcp.c:425-440]()

### Initialize Request Handler

The `handle_initialize` function [src/r2mcp.c:232-285]() processes the initialization request and performs the following operations:

1.  **Extracts client metadata**: It saves the `capabilities` and `clientInfo` fields from the incoming JSON parameters into the `ServerState` [src/r2mcp.c:236-237]().
2.  **Constructs the server's capability response**: It uses the `PJ` (Print JSON) API to build a response containing the server's name, version, and supported feature sets (tools, prompts, resources) [src/r2mcp.c:240-281]().
3.  **Marks the server as initialized**: The `ss->initialized` flag is set to `true`, allowing subsequent requests to proceed [src/r2mcp.c:283]().

**Sources:** [src/r2mcp.c:232-285]()

## Capability Data Structures

The `r2mcp` system maintains separate tracking of client and server capabilities through the `ServerState` structure.

```mermaid
classDiagram
    class ServerState {
        +ServerInfo info
        +ServerCapabilities capabilities
        +RJson* client_capabilities
        +RJson* client_info
        +bool initialized
        +bool minimode
        +bool readonly_mode
        +bool http_mode
    }
    
    class ServerInfo {
        +const char* name
        +const char* version
    }
    
    class ServerCapabilities {
        +bool tools
        +bool prompts
        +bool resources
    }
    
    ServerState *-- ServerInfo : "ss->info"
    ServerState *-- ServerCapabilities : "ss->capabilities"
    
    note for ServerState "Defined in src/r2mcp.h:35-84"
    note for ServerCapabilities "Boolean flags for local support"
```

**Sources:** [src/r2mcp.h:18-84]()

### Server Capability Response Format

The server responds with a structured JSON response. The `LATEST_PROTOCOL_VERSION` is currently defined as `"2025-06-18"` [src/r2mcp.c:16]().

| Field | Code Entity | Description |
| :--- | :--- | :--- |
| `protocolVersion` | `LATEST_PROTOCOL_VERSION` | The MCP spec version supported [src/r2mcp.c:16]() |
| `serverInfo.name` | `ss->info.name` | "r2mcp" [src/r2mcp.c:246]() |
| `serverInfo.version` | `ss->info.version` | `R2MCP_VERSION` (e.g., "1.7.2") [src/r2mcp.c:247]() |
| `capabilities.tools` | `ss->capabilities.tools` | Object with `listChanged: false` [src/r2mcp.c:255]() |
| `capabilities.prompts` | `ss->capabilities.prompts` | Object with `listChanged: false` [src/r2mcp.c:264]() |
| `capabilities.resources` | `ss->capabilities.resources` | Empty object [src/r2mcp.c:273]() |

**Sources:** [src/r2mcp.c:16](), [src/r2mcp.c:240-281]()

## Capability Validation Flow

Before executing any method, `r2mcp` validates that both the client and server possess the required capabilities via the `check_capabilities` function [src/r2mcp.c:221-226]().

### Natural Language to Code Entity Space: Capability Check Logic

This diagram maps the abstract requirement check to the internal `CapMap` and lookup functions.

```mermaid
flowchart TD
    Req["Incoming Request (method)"] --> Check["check_capabilities(ss, method, &err)"]
    Check --> ClientCheck["check_cap(ss, client_caps, has_client_cap, ...)"]
    Check --> ServerCheck["check_cap(ss, server_caps, has_server_cap, ...)"]
    
    subgraph "CapMap Lookup [src/r2mcp.c:167-185]"
        client_caps["client_caps[]: sampling, roots"]
        server_caps["server_caps[]: prompts/, tools/, resources/"]
    end
    
    ClientCheck -->|Fail| ErrC["'Client does not support...'"]
    ServerCheck -->|Fail| ErrS["'Server does not support...'"]
    ServerCheck -->|Pass| Exec["Dispatch to Handler"]
    
    ErrC --> Resp["jsonrpc_error_response"]
    ErrS --> Resp
```

**Sources:** [src/r2mcp.c:167-226]()

### Internal Validation Helpers

*   **`has_client_cap`**: Performs a JSON lookup in `ss->client_capabilities` to see if the client declared a specific feature [src/r2mcp.c:187-192]().
*   **`has_server_cap`**: Checks the boolean flags in `ss->capabilities` (e.g., `ss->capabilities.tools`) [src/r2mcp.c:194-205]().
*   **`check_cap`**: Iterates through a `CapMap` array (like `server_caps` or `client_caps`) to match the method prefix and verify the associated capability via the provided check function [src/r2mcp.c:207-219]().

**Sources:** [src/r2mcp.c:187-219]()

## Protocol Version Negotiation

The protocol version is strictly defined. While the server provides its version, it expects the client to be compatible with the defined `LATEST_PROTOCOL_VERSION`.

*   **`LATEST_PROTOCOL_VERSION`**: `"2025-06-18"` [src/r2mcp.c:16]().
*   **`R2MCP_VERSION`**: Fallback is `"1.7.2"` [src/r2mcp.c:13](), [src/r2mcp.h:10]().

During `handle_initialize`, the server returns the `LATEST_PROTOCOL_VERSION` to the client [src/r2mcp.c:242]().

**Sources:** [src/r2mcp.c:13-16](), [src/r2mcp.c:242](), [src/r2mcp.h:10]()

## Initialization State Management

The `ServerState.initialized` flag tracks the handshake completion.

*   **Initial State**: `ss->initialized` is `false`.
*   **Transition**: Set to `true` at the end of `handle_initialize` [src/r2mcp.c:283]().
*   **Enforcement**: The `handle_mcp_request` function checks this flag for any method that is not `"initialize"` or `"notifications/cancelled"`. If `initialized` is false, it returns a `-32002` error ("Server not initialized") [src/r2mcp.c:429-432]().

**Sources:** [src/r2mcp.c:283](), [src/r2mcp.c:425-432](), [src/r2mcp.h:39]()

---

# Page: Supported Methods

# Supported Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsonrpc.c](src/jsonrpc.c)
- [src/jsonrpc.h](src/jsonrpc.h)
- [src/r2mcp.c](src/r2mcp.c)

</details>



This page documents all JSON-RPC 2.0 methods that `r2mcp` implements as part of the Model Context Protocol (MCP) specification. Each method serves a specific purpose in the client-server communication lifecycle, from initialization through tool execution and prompt retrieval.

For information about the JSON-RPC message format and framing, see [JSON-RPC Message Format](#6.2). For capability negotiation details, see [Capability Negotiation](#6.3). For the complete list of available tools and their parameters, see [Available Tools Reference](#4.5).

## Method Categories

`r2mcp` implements methods across five functional categories:

| Category | Methods | Purpose |
|----------|---------|---------|
| Initialization | `initialize` | Capability negotiation and session establishment |
| Tools | `tools/list`, `tools/call` | Tool discovery and execution |
| Prompts | `prompts/list`, `prompts/get` | Prompt discovery and retrieval |
| Resources | `resources/list`, `resources/templates/list` | Resource management (stub implementation) |
| Notifications | `notifications/initialized`, `notifications/cancelled` | Asynchronous event signaling |
| Utility | `ping` | Connection health check |

Sources: [src/r2mcp.c:305-403]()

## Method Routing Architecture

```mermaid
graph TB
    subgraph "Message Processing"
        STDIN["stdin<br/>(JSON-RPC messages)"]
        BUFFER["ReadBuffer<br/>read_buffer_get_message()"]
        PROCESS["process_mcp_message()"]
        PARSE["r_json_parse()"]
    end
    
    subgraph "Request Routing: handle_mcp_request()"
        ROUTER["Method Router"]
        CAP_CHECK["check_capabilities()<br/>check_cap()"]
        
        ROUTER --> CAP_CHECK
        CAP_CHECK -->|"capability error"| ERROR_RESP
    end
    
    subgraph "Method Handlers"
        INIT["handle_initialize()<br/>line 232"]
        TOOLS_LIST["handle_list_tools()<br/>line 274"]
        TOOLS_CALL["handle_call_tool()<br/>line 301"]
        PROMPTS_LIST["handle_list_prompts()<br/>line 280"]
        PROMPTS_GET["handle_get_prompt()<br/>line 286"]
        RESOURCES["resources/*<br/>stub handlers"]
        PING["ping handler"]
        NOTIF["notification handlers"]
    end
    
    subgraph "Response Generation"
        SUCCESS["jsonrpc_success_response()"]
        ERROR_RESP["jsonrpc_error_response()"]
        SEND["send_response()<br/>write to stdout"]
    end
    
    STDIN --> BUFFER
    BUFFER --> PROCESS
    PROCESS --> PARSE
    PARSE --> ROUTER
    
    ROUTER -->|"initialize"| INIT
    ROUTER -->|"tools/list"| TOOLS_LIST
    ROUTER -->|"tools/call"| TOOLS_CALL
    ROUTER -->|"prompts/list"| PROMPTS_LIST
    ROUTER -->|"prompts/get"| PROMPTS_GET
    ROUTER -->|"resources/*"| RESOURCES
    ROUTER -->|"ping"| PING
    ROUTER -->|"notifications/*"| NOTIF
    ROUTER -->|"unknown"| ERROR_RESP
    
    INIT --> SUCCESS
    TOOLS_LIST --> SUCCESS
    TOOLS_CALL --> SUCCESS
    PROMPTS_LIST --> SUCCESS
    PROMPTS_GET --> SUCCESS
    RESOURCES --> SUCCESS
    PING --> SUCCESS
    
    SUCCESS --> SEND
    ERROR_RESP --> SEND
    NOTIF -.no response.-> SEND
```

**Method Routing Flow**: Incoming messages are accumulated in a buffer until complete JSON-RPC messages can be extracted. The `process_mcp_message()` function parses the JSON and routes requests through `handle_mcp_request()`, which performs capability checks via `check_capabilities()` before dispatching to specific handlers. Responses are formatted via `jsonrpc_success_response()` or `jsonrpc_error_response()` and written to stdout.

Sources: [src/r2mcp.c:221-226](), [src/r2mcp.c:305-403](), [src/r2mcp.c:423-479](), [src/r2mcp.c:482-525]()

## Initialization Methods

### initialize

The `initialize` method performs capability negotiation and establishes the MCP session. It must be the first method called by any client.

**Request Parameters:**
- `capabilities` (object): Client capability declarations
- `clientInfo` (object, optional): Client name and version metadata

**Response Structure:**
```json
{
  "protocolVersion": "2025-06-18",
  "serverInfo": {
    "name": "r2mcp",
    "version": "1.7.2"
  },
  "capabilities": {
    "tools": { "listChanged": false },
    "prompts": { "listChanged": false },
    "resources": {}
  }
}
```

**Implementation Details:**

The `handle_initialize` function stores client capabilities and info in the `ServerState` structure for subsequent capability checks, then constructs a response declaring server capabilities. The server advertises support for tools, prompts, and resources (stub).

**Special Behaviors:**
- Stores `client_capabilities` and `client_info` in `ServerState` [src/r2mcp.c:236-237]()
- Sets `ss->initialized = true` to track session state [src/r2mcp.c:316]()
- Returns `LATEST_PROTOCOL_VERSION` ("2025-06-18") [src/r2mcp.c:16](), [src/r2mcp.c:242]()

Sources: [src/r2mcp.c:232-272](), [src/r2mcp.c:315-316]()

```mermaid
sequenceDiagram
    participant Client
    participant Router as "handle_mcp_request()"
    participant Handler as "handle_initialize()"
    participant State as "ServerState"
    
    Client->>Router: "initialize request<br/>{capabilities, clientInfo}"
    Router->>Handler: "params"
    Handler->>State: "store client_capabilities"
    Handler->>State: "store client_info"
    Handler->>State: "set initialized=true"
    Handler->>Handler: "build capabilities response"
    Handler-->>Router: "response JSON"
    Router-->>Client: "JSON-RPC success"
```

Sources: [src/r2mcp.c:232-272]()

## Tool Methods

### tools/list

Lists all available tools, filtered by operational mode and security settings. Supports pagination via cursor parameter.

**Implementation Details:**
The method delegates to `tools_build_catalog_json()` which filters tools based on current operational mode (e.g., `readonly_mode`, `http_mode`) and enabled tool whitelists.

**Alternate Method Name:** `tool/list` is accepted as an alias for backward compatibility.

Sources: [src/r2mcp.c:274-278](), [src/r2mcp.c:323-324]()

### tools/call

Executes a specified tool with provided arguments. This is the primary method for invoking radare2 analysis capabilities.

**Supervisor Integration:**
When `ss->svc_baseurl` is configured, the method implements human-in-the-loop supervision via the `r2mcp-svc` service.

```mermaid
graph TB
    CLIENT["Client Request<br/>tools/call"]
    HANDLER["handle_mcp_request()"]
    CHECK{{"svc_baseurl<br/>configured?"}}
    
    subgraph "Supervisor Flow"
        POST["curl_post_capture()<br/>POST to supervisor"]
        PARSE["Parse supervisor response"]
        DECISION{{"Supervisor<br/>Decision"}}
        
        ERROR_PATH["Return error<br/>response"]
        R2CMD_PATH["Execute r2cmd<br/>from supervisor"]
        MODIFY_PATH["Use modified<br/>tool/arguments"]
        ALLOW_PATH["Execute original<br/>tool/arguments"]
    end
    
    DIRECT["tools_call()<br/>Direct execution"]
    RESULT["Format JSON-RPC<br/>response"]
    
    CLIENT --> HANDLER
    HANDLER --> CHECK
    
    CHECK -->|"yes"| POST
    CHECK -->|"no"| DIRECT
    
    POST --> PARSE
    PARSE --> DECISION
    
    DECISION -->|"error field"| ERROR_PATH
    DECISION -->|"r2cmd field"| R2CMD_PATH
    DECISION -->|"modified tool/args"| MODIFY_PATH
    DECISION -->|"allow unchanged"| ALLOW_PATH
    
    ERROR_PATH --> RESULT
    R2CMD_PATH --> RESULT
    MODIFY_PATH --> DIRECT
    ALLOW_PATH --> DIRECT
    DIRECT --> RESULT
    RESULT --> CLIENT
```

**Implementation Details:**
The method performs security checks via `tools_is_tool_allowed()` before execution. If a supervisor is enabled, it sends the request to the supervisor service which can reject, modify, or approve the call. Approved calls are dispatched to `tools_call()`.

Sources: [src/r2mcp.c:301-303](), [src/r2mcp.c:325-387]()

## Prompt Methods

### prompts/list

Lists all available prompts loaded from `.r2ai.md` files.

**Implementation Details:**
Delegates to `prompts_build_list_json()` which enumerates prompts from the prompt registry. Prompts are loaded during server initialization from filesystem locations.

Sources: [src/r2mcp.c:280-284](), [src/r2mcp.c:388-389]()

### prompts/get

Retrieves a specific prompt by name with template argument substitution.

**Implementation Details:**
The handler validates that the `name` parameter is provided, then delegates to `prompts_get_json()` which performs template argument substitution and formats the result according to MCP specifications.

Sources: [src/r2mcp.c:286-297](), [src/r2mcp.c:390-391]()

## Capability Enforcement

`r2mcp` enforces capability requirements for methods to ensure protocol compliance:

```mermaid
graph TB
    REQUEST["Incoming Method Request"]
    
    subgraph "Capability Checks"
        CLIENT_CAP["check_capabilities()<br/>Check client capabilities"]
        SERVER_CAP["check_capabilities()<br/>Check server capabilities"]
    end
    
    subgraph "Client Capability Requirements"
        SAMPLING["sampling/createMessage<br/>requires client.sampling"]
        ROOTS["roots/list<br/>requires client.roots"]
    end
    
    subgraph "Server Capability Requirements"
        PROMPTS["prompts/*<br/>requires server.prompts"]
        TOOLS["tools/*<br/>requires server.tools"]
        RESOURCES["resources/*<br/>requires server.resources"]
    end
    
    ERROR["Return -32601<br/>Method Not Found"]
    DISPATCH["Dispatch to Handler"]
    
    REQUEST --> CLIENT_CAP
    CLIENT_CAP -->|"fail"| ERROR
    CLIENT_CAP -->|"pass"| SERVER_CAP
    
    SERVER_CAP -->|"fail"| ERROR
    SERVER_CAP -->|"pass"| DISPATCH
    
    CLIENT_CAP -.checks.-> SAMPLING
    CLIENT_CAP -.checks.-> ROOTS
    
    SERVER_CAP -.checks.-> PROMPTS
    SERVER_CAP -.checks.-> TOOLS
    SERVER_CAP -.checks.-> RESOURCES
```

**Capability Check Functions:**
The `check_capabilities()` function validates that the client and server have declared/enabled necessary capabilities for specific method prefixes (e.g., `prompts/`, `tools/`).

Sources: [src/r2mcp.c:167-226](), [src/r2mcp.c:305-313]()

## Error Handling

All method handlers follow consistent error handling patterns using standard JSON-RPC 2.0 error codes defined in `jsonrpc.c`.

| Error Code | Meaning | Usage |
|------------|---------|-------|
| `-32700` | Parse error | Invalid JSON received |
| `-32600` | Invalid Request | Missing required fields like `method` |
| `-32601` | Method not found | Unknown method or capability not met |
| `-32602` | Invalid params | Missing or invalid parameters |
| `-32611` | Not Allowed | Tool not available in mode or file not opened |

Sources: [src/jsonrpc.c:62-88](), [src/jsonrpc.c:122-138](), [src/r2mcp.c:429-432](), [src/r2mcp.c:453-457]()

---

# Page: Radare2 Integration

# Radare2 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)
- [src/r2mcp.c](src/r2mcp.c)

</details>



## Purpose and Scope

This page documents how `r2mcp` interfaces with the radare2 framework, including the wrapper layer that abstracts command execution, file operations, and analysis invocation. It covers both local `RCore` integration and HTTP `r2pipe` client mode.

For information about how tools invoke these wrappers, see [Tool Execution Pipeline](#4.2). For details on the supervisor service HTTP architecture, see [Supervisor Integration](#4.4).

---

## Integration Architecture

`r2mcp` provides two distinct modes of radare2 integration:

1. **Local Mode**: Direct integration with radare2's `RCore` API, embedding a radare2 instance within the `r2mcp` process.
2. **HTTP Mode**: Client integration via `r2pipe` HTTP protocol, allowing `r2mcp` to connect to remote radare2 or iaito instances.

The integration layer is implemented primarily in [src/r2api.inc.c](), with public interfaces exposed through [src/r2mcp.h]().

```mermaid
graph TB
    subgraph "r2mcp Process"
        TOOLS["tools.c<br/>Tool Implementations"]
        WRAPPERS["Public Wrappers<br/>r2mcp_cmd()<br/>r2mcp_cmdf()<br/>r2_open_file()<br/>r2_analyze()"]
        STATE["ServerState<br/>Configuration & State"]
    end
    
    subgraph "r2api.inc.c Implementation"
        FILTER["r2_cmd_filter()<br/>Command Sanitization"]
        HTTP["r2cmd_over_http()<br/>HTTP Client"]
        LOCAL["RCore API Calls<br/>r_core_cmd_str()"]
        OPENFILE["r2_open_file()<br/>File Operations"]
        ANALYZE["r2_analyze()<br/>Analysis Engine"]
    end
    
    subgraph "Radare2 Backend"
        RCORE["RCore Instance<br/>(Local Mode)"]
        R2PIPE["r2pipe HTTP Server<br/>(Remote Mode)"]
    end
    
    TOOLS --> WRAPPERS
    WRAPPERS --> STATE
    
    WRAPPERS --> FILTER
    WRAPPERS --> OPENFILE
    WRAPPERS --> ANALYZE
    
    FILTER --> HTTP
    FILTER --> LOCAL
    
    HTTP --> R2PIPE
    LOCAL --> RCORE
    OPENFILE --> RCORE
    ANALYZE --> RCORE
    
    STATE -.http_mode flag.-> HTTP
    STATE -.local mode.-> LOCAL
```

**Integration Architecture Diagram**: Shows the layering from tools through public wrappers to backend implementations.

Sources: [src/r2mcp.h:82-90](), [src/r2api.inc.c:1-260]()

---

## RadareState Management

The `RadareState` structure maintains the connection to radare2 and tracks file state:

| Field | Type | Purpose |
|-------|------|---------|
| `core` | `RCore*` | Pointer to radare2 core instance (NULL in HTTP mode) |
| `file_opened` | `bool` | Tracks whether a binary has been loaded |
| `current_file` | `char*` | Path to the currently opened file |

This structure is embedded within `ServerState` [src/r2mcp.h:58]() and serves as the central state for all radare2 operations.

```mermaid
graph LR
    subgraph "ServerState"
        RSTATE["rstate: RadareState"]
        HTTP_MODE["http_mode: bool"]
        BASEURL["baseurl: char*"]
        SANDBOX["sandbox: char*"]
    end
    
    subgraph "RadareState"
        CORE["core: RCore*"]
        FILE_OPEN["file_opened: bool"]
        CURR_FILE["current_file: char*"]
    end
    
    RSTATE --> CORE
    RSTATE --> FILE_OPEN
    RSTATE --> CURR_FILE
    
    HTTP_MODE -. controls .-> CORE
    BASEURL -. HTTP target .-> CORE
    SANDBOX -. enforced by .-> FILE_OPEN
```

**RadareState Structure Diagram**: Core state management for radare2 integration.

The `ServerState` fields that control radare2 behavior include:

- **`http_mode`**: When true, bypass local `RCore` and use HTTP `r2pipe` client [src/r2mcp.c:132-138]().
- **`baseurl`**: Target URL for HTTP mode (e.g., "http://localhost:9080") [src/r2api.inc.c:102]().
- **`sandbox`**: Optional path prefix restricting file operations [src/path.inc.c:100]().
- **`readonly_mode`**: Limits available tools to non-mutating operations.
- **`ignore_analysis_level`**: Forces default analysis level regardless of request [src/r2api.inc.c:228]().

Sources: [src/r2mcp.h:28-67](), [src/r2mcp.c:132-138](), [src/r2api.inc.c:102-228]()

---

## Command Execution

### r2mcp_cmd

The `r2mcp_cmd()` function is the primary interface for executing radare2 commands:

```mermaid
sequenceDiagram
    participant Tool as Tool Implementation
    participant Wrapper as r2mcp_cmd()
    participant Filter as r2_cmd_filter()
    participant Backend as Local/HTTP Backend
    
    Tool->>Wrapper: r2mcp_cmd(ss, "pdf @ main")
    Wrapper->>Filter: Sanitize command
    Filter->>Filter: Check for ! | > $ etc.
    Filter-->>Wrapper: Filtered command
    
    alt HTTP Mode
        Wrapper->>Backend: r2cmd_over_http()
        Backend->>Backend: curl_post_capture()
        Backend-->>Wrapper: HTTP response
    else Local Mode
        Wrapper->>Backend: r_core_cmd_str()
        Backend-->>Wrapper: Command output
    end
    
    Wrapper-->>Tool: Result string
```

**Command Execution Flow Diagram**: Path from tool invocation through filtering to backend execution.

The function operates in two modes based on `ServerState.http_mode`:

**Local Mode**: Executes commands directly against the embedded `RCore` instance [src/r2mcp.c:139-158]():
- Calls `r2_cmd_filter()` to sanitize input [src/r2mcp.c:144]().
- Calls `r_core_cmd_str()` from radare2 API [src/r2mcp.c:149]().
- Appends captured logs via `r2mcp_log_drain()` if errors occurred [src/r2mcp.c:150-157]().

**HTTP Mode**: Forwards commands to remote radare2 instance:
- Uses `r2cmd_over_http()` [src/r2api.inc.c:100-109]().
- Wraps `curl_post_capture()` for HTTP communication.

Sources: [src/r2mcp.c:131-159](), [src/r2api.inc.c:100-109]()

### r2mcp_cmdf

The `r2mcp_cmdf()` function provides `printf`-style command formatting [src/r2api.inc.c:112-136]():

Implementation details:
1. Uses `vsnprintf()` with `NULL` buffer to calculate required size [src/r2api.inc.c:120]().
2. Allocates command buffer dynamically [src/r2api.inc.c:126]().
3. Formats command string with variadic arguments [src/r2api.inc.c:131]().
4. Forwards to `r2mcp_cmd()` for execution [src/r2api.inc.c:133]().

Sources: [src/r2api.inc.c:112-136]()

---

## Command Filtering and Security

The `r2_cmd_filter()` function sanitizes commands to prevent injection attacks [src/r2api.inc.c:74-96]():

| Filtered Character | Reason |
|-------------------|--------|
| `!` at start | Prevents shell command execution |
| `\|` | Blocks pipe operations |
| `>` | Prevents file redirection |
| `` ` `` | Disallows backtick expansion |
| `$ (` | Blocks command substitution |

```mermaid
graph TD
    INPUT["Input Command"]
    TRIM["r_str_trim_dup()"]
    CHECK_BANG{Starts with '!'?}
    CHECK_SUBST{Contains '$ ('?}
    CHECK_SPECIAL{Contains | > ` ?}
    TRUNCATE["Truncate at unsafe char"]
    OUTPUT["Filtered Command"]
    FLAG["Set changed=true"]
    
    INPUT --> TRIM
    TRIM --> CHECK_BANG
    CHECK_BANG -->|yes| FLAG
    CHECK_BANG -->|no| CHECK_SUBST
    CHECK_SUBST -->|yes| FLAG
    CHECK_SUBST -->|no| CHECK_SPECIAL
    CHECK_SPECIAL -->|yes| FLAG
    FLAG --> TRUNCATE
    CHECK_SPECIAL -->|no| OUTPUT
    TRUNCATE --> OUTPUT
```

**Command Filtering Logic Diagram**: Shows the multi-stage filtering process.

Sources: [src/r2api.inc.c:74-96]()

---

## File Operations and Sandbox

### r2_open_file

The `r2_open_file()` function loads binary files with comprehensive security validation [src/r2api.inc.c:138-216]():

```mermaid
graph TD
    START["r2_open_file(ss, filepath)"]
    CHECK_EMPTY{Empty path?}
    CHECK_URI{Is URI (://)?}
    CHECK_SANDBOX{Sandbox check?}
    HTTP_MODE{HTTP mode?}
    HTTP_SET["Set rstate.current_file<br/>Set rstate.file_opened=true"]
    LOCAL_INIT{RCore exists?}
    CLOSE_PREV{Previous file?}
    OPEN_CMD["'o filepath command"]
    OPEN_API["r_core_file_open()"]
    LOAD_BIN["r_core_bin_load()"]
    SUCCESS["Set rstate.current_file<br/>Set rstate.file_opened=true"]
    ERROR["Return false + log error"]
    
    START --> CHECK_EMPTY
    CHECK_EMPTY -->|yes| ERROR
    CHECK_EMPTY -->|no| CHECK_URI
    CHECK_URI -->|no| CHECK_SANDBOX
    CHECK_URI -->|yes| HTTP_MODE
    CHECK_SANDBOX -->|fail| ERROR
    CHECK_SANDBOX -->|pass| HTTP_MODE
    HTTP_MODE -->|yes| HTTP_SET
    HTTP_MODE -->|no| LOCAL_INIT
    LOCAL_INIT -->|no| ERROR
    LOCAL_INIT -->|yes| CLOSE_PREV
    CLOSE_PREV -->|yes| OPEN_CMD
    CLOSE_PREV -->|no| OPEN_CMD
    OPEN_CMD -->|fail| OPEN_API
    OPEN_CMD -->|success| LOAD_BIN
    OPEN_API -->|fail| ERROR
    OPEN_API -->|success| LOAD_BIN
    LOAD_BIN --> SUCCESS
    HTTP_SET --> SUCCESS
```

### Security Validation

**1. Path Traversal & Sandbox**:
- `r2mcp_sandbox_check()` [src/path.inc.c:93-104]() rejects relative paths, blocks `..` segments, and ensures the path resides within the configured `ss->sandbox` using `realpath` resolution [src/path.inc.c:66-91]().

**2. HTTP Mode Behavior**:
- In HTTP mode, file opening is virtual [src/r2api.inc.c:160-165](). It updates the local state to allow subsequent command forwarding.

**3. Local Mode Implementation**:
- Uses `r_core_cmd_str` with `'o path` [src/r2api.inc.c:192-194]().
- Falls back to `r_core_file_open()` and `r_core_bin_load()` if the command fails [src/r2api.inc.c:201-206]().

Sources: [src/r2api.inc.c:138-216](), [src/path.inc.c:66-104]()

---

## Analysis Invocation

### r2_analyze

The `r2_analyze()` function executes radare2's analysis engine [src/r2api.inc.c:218-260]():

| Level | Command | Description |
|-------|---------|-------------|
| Default | `aa` | Basic analysis |
| 1 | `aac` | Analyze function calls |
| 2 | `aaa` | Extended analysis |
| 3 | `aaaa` | Advanced analysis with emulation |
| 4 | `aaaaa` | Comprehensive analysis |

**Timeout Control**: If `timeout_seconds` is provided, it sets the `anal.timeout` config [src/r2api.inc.c:237]().

Sources: [src/r2api.inc.c:218-260]()

---

## HTTP Mode and r2pipe

HTTP mode enables `r2mcp` to operate as a client to remote radare2 instances.

### Implementation: r2cmd_over_http

The HTTP backend [src/r2api.inc.c:100-109]() uses `curl_post_capture()` to send raw radare2 commands to the `ss->baseurl`.

### Sandbox Grain

The function `r2mcp_effective_sandbox_grain()` determines the sandbox permissions [src/r2mcp.c:28-33](). In HTTP mode, it defaults to `exec,network`, whereas local mode defaults to `exec,socket`.

Sources: [src/r2mcp.c:28-33](), [src/r2api.inc.c:100-109]()

---

## Configuration and Settings

### r2state_settings

The `r2state_settings()` function configures the embedded `RCore` instance for optimal MCP operation (disabling colors, interactive prompts, and specific assembly/analysis features) [src/r2api.inc.c:3-22]().

### r2state_sandbox_settings

Applies the sandbox grain to the radare2 configuration using `cfg.sandbox` and `cfg.sandbox.grain` [src/r2api.inc.c:24-32]().

Sources: [src/r2api.inc.c:3-32]()

---

## Logging Integration

### Log Callback System

`r2mcp` integrates with radare2's logging system via `logcb()` [src/r2api.inc.c:34-50]().

- **Capture**: Logs are appended to `ss->sb` (an `RStrBuf`).
- **Drain**: `r2mcp_log_drain()` extracts the accumulated logs and resets the buffer [src/r2api.inc.c:57-64]().
- **Reset**: `r2mcp_log_reset()` clears previous logs [src/r2api.inc.c:52-55]().

Sources: [src/r2api.inc.c:34-64]()

---

# Page: r2 API Wrappers

# r2 API Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)

</details>



## Purpose and Scope

This document describes the wrapper layer that abstracts radare2's `RCore` API for use throughout `r2mcp`. The wrappers provide a unified interface that can operate in multiple modes: local (direct `RCore` API calls), HTTP (remote `r2pipe` communication via `curl`), or Frida mode. This abstraction layer is implemented primarily in [src/r2api.inc.c]() and exposed through public interfaces in [src/r2mcp.h:79-90]().

Key responsibilities of this layer include:
- **Command Sanitization**: Preventing command injection and shell escapes [src/r2api.inc.c:74-96]().
- **Sandbox Enforcement**: Validating file paths against a configured sandbox directory [src/path.inc.c:93-104]().
- **State Management**: Initializing and maintaining the `RCore` instance and configuration [src/r2api.inc.c:3-32]().
- **Log Capturing**: Draining internal radare2 logs for inclusion in MCP tool responses [src/r2api.inc.c:34-64]().

## Architecture Overview

The wrapper layer provides abstraction between `r2mcp`'s tool system and radare2's underlying engine. All tools execute radare2 commands through these wrappers rather than calling `RCore` APIs directly.

```mermaid
graph TB
    subgraph "Tool System Layer"
        TOOLS["tools.c<br/>Tool Implementations"]
    end
    
    subgraph "Wrapper Layer (r2api.inc.c)"
        CMD_WRAPPER["r2mcp_cmd()/<br/>r2mcp_cmdf()"]
        OPEN_WRAPPER["r2_open_file()"]
        ANALYZE_WRAPPER["r2_analyze()"]
        
        MODE_ROUTER{"ServerState<br/>http_mode?"}
        
        FILTER["r2_cmd_filter()<br/>Sanitization"]
        
        CMD_WRAPPER --> MODE_ROUTER
        OPEN_WRAPPER --> MODE_ROUTER
        ANALYZE_WRAPPER --> MODE_ROUTER
    end
    
    subgraph "Local Mode Backend"
        RCORE_CMD["r_core_cmd_str()"]
        RCORE_OPEN["r_core_file_open()"]
        RCORE_BIN["r_core_bin_load()"]
        
        MODE_ROUTER -->|"http_mode=false"| FILTER
        FILTER --> RCORE_CMD
        MODE_ROUTER -->|"open_file"| RCORE_OPEN
        RCORE_OPEN --> RCORE_BIN
    end
    
    subgraph "HTTP Mode Backend"
        HTTP_CMD["r2cmd_over_http()"]
        CURL["curl_post_capture()"]
        
        MODE_ROUTER -->|"http_mode=true"| HTTP_CMD
        HTTP_CMD --> CURL
    end
    
    subgraph "State Management"
        RSTATE["RadareState<br/>core, file_opened,<br/>current_file"]
        SETTINGS["r2state_settings()<br/>RConfig Setup"]
        
        RCORE_CMD --> RSTATE
        RCORE_OPEN --> RSTATE
        SETTINGS --> RSTATE
    end
    
    subgraph "Logging Infrastructure"
        LOGCB["logcb()<br/>Callback Handler"]
        LOG_DRAIN["r2mcp_log_drain()"]
        STRBUF["ServerState->sb<br/>RStrBuf*"]
        
        RCORE_CMD --> LOGCB
        LOGCB --> STRBUF
        STRBUF --> LOG_DRAIN
    end
    
    TOOLS --> CMD_WRAPPER
    TOOLS --> OPEN_WRAPPER
    TOOLS --> ANALYZE_WRAPPER
```

**Sources:** [src/r2api.inc.c:3-260](), [src/r2mcp.h:79-90](), [src/path.inc.c:93-104]()

## Core Wrapper Functions

### Command Execution Wrappers

The primary interface for executing radare2 commands is through two functions declared in [src/r2mcp.h:82-83]():

| Function | Signature | Purpose |
|----------|-----------|---------|
| `r2mcp_cmd` | `char *r2mcp_cmd(ServerState *ss, const char *cmd)` | Execute a single command string |
| `r2mcp_cmdf` | `char *r2mcp_cmdf(ServerState *ss, const char *fmt, ...)` | Execute a formatted command (printf-style) |

The `r2mcp_cmdf` wrapper is implemented in [src/r2api.inc.c:112-136]() and provides printf-style formatting by wrapping `vsnprintf` before calling `r2mcp_cmd`.

### File Operation Wrapper

File opening is handled by `r2_open_file()` [src/r2api.inc.c:138-216](). This wrapper implements the logic for loading binaries into the `RCore` instance or tracking state in HTTP mode.

```mermaid
graph TB
    START["r2_open_file(ss, filepath)"] --> SEC_CHECK
    
    subgraph "Security & Sandbox (path.inc.c)"
        SEC_CHECK["r2mcp_sandbox_check()"] --> ABS{is_abspath?}
        ABS -->|no| ERR_REL["Error: Relative path"]
        ABS -->|yes| TRAV{has_parent_ref?}
        TRAV -->|yes| ERR_TRAV["Error: Path traversal"]
        TRAV -->|no| SB_IN{within_sandbox?}
        SB_IN -->|no| ERR_SB["Error: Outside sandbox"]
    end
    
    subgraph "Opening Logic (r2api.inc.c)"
        SB_IN -->|yes| HTTP_MODE{http_mode?}
        HTTP_MODE -->|yes| SET_HTTP_STATE["Update ss->rstate<br/>(Remote handle)"]
        HTTP_MODE -->|no| LOCAL_INIT["r2mcp_state_init()"]
        LOCAL_INIT --> CLOSE_OLD["Close previous: o-*"]
        CLOSE_OLD --> R2_CMD_O["r_core_cmd_str('o path')"]
        R2_CMD_O --> FALLBACK{Success?}
        FALLBACK -->|no| R2_FILE_OPEN["r_core_file_open() fallback"]
    end
    
    SET_HTTP_STATE --> SUCCESS["Return true"]
    R2_FILE_OPEN --> SUCCESS
```

**Sources:** [src/r2api.inc.c:138-216](), [src/path.inc.c:9-104]()

### Analysis Wrapper

Binary analysis is invoked through `r2_analyze()` [src/r2api.inc.c:218-260](). It translates integer analysis levels to specific radare2 commands:

| Level | Command | Description |
|-------|---------|-------------|
| 1 | `aac` | Analyze function calls |
| 2 | `aaa` | Standard analysis (default) |
| 3 | `aaaa` | Experimental analysis |
| 4 | `aaaaa` | Deep analysis |

The function also handles `anal.timeout` configuration based on the `timeout_seconds` parameter [src/r2api.inc.c:237-241]().

**Sources:** [src/r2api.inc.c:218-260]()

## State Management and Configuration

### RCore Configuration

When initializing a local `RCore` instance, `r2state_settings()` [src/r2api.inc.c:3-22]() configures the core for machine-readable output:

- **UI/Output**: Disables colors (`scr.color=0`), UTF-8 (`scr.utf8=false`), and interactive prompts (`scr.prompt=false`).
- **Analysis**: Enables string emulation (`emu.str=true`) and string analysis (`anal.strings=true`).
- **Limits**: Sets a hard output limit of 16,768 characters (`scr.limit`) to prevent protocol overflow [src/r2api.inc.c:21]().

### Sandbox Settings

The function `r2state_sandbox_settings()` [src/r2api.inc.c:24-32]() applies radare2's internal sandbox grain settings based on the `ServerState` configuration. If the grain is not "all", it enforces `cfg.sandbox=true`.

**Sources:** [src/r2api.inc.c:3-32]()

## Logging and Security

### Log Callback (logcb)

To provide feedback to the AI model about what radare2 is doing internally, `logcb()` [src/r2api.inc.c:34-50]() captures logs into a `RStrBuf` within `ServerState`.

- **Filtering**: Only captures logs with a level <= `R_LOG_LEVEL_WARN` [src/r2api.inc.c:35]().
- **Draining**: The buffer is cleared via `r2mcp_log_reset()` [src/r2api.inc.c:52-55]() before a tool runs and extracted via `r2mcp_log_drain()` [src/r2api.inc.c:57-64]() to be sent back in the JSON-RPC response.

### Command Filtering (r2_cmd_filter)

To prevent the LLM from executing arbitrary shell commands, `r2_cmd_filter()` [src/r2api.inc.c:74-96]() sanitizes input:
1. **Shell Escape**: Truncates strings starting with `!` [src/r2api.inc.c:78-80]().
2. **Interpolation**: Truncates strings containing `$( )` [src/r2api.inc.c:82-86]().
3. **Redirection/Piping**: Truncates strings at characters `|`, `>`, or `` ` `` [src/r2api.inc.c:87-93]().

### Path Validation

The `r2mcp_sandbox_check()` function [src/path.inc.c:93-104]() performs three critical checks:
1. **Absolute Path**: Rejects relative paths [src/path.inc.c:94-96]().
2. **Traversal**: Rejects segments containing `..` [src/path.inc.c:97-99]().
3. **Sandbox Boundary**: Uses `realpath` (cross-platform implementation in [src/path.inc.c:24-64]()) to ensure the resolved path is inside the configured sandbox directory [src/path.inc.c:100-102]().

**Sources:** [src/r2api.inc.c:34-96](), [src/path.inc.c:9-104]()

## HTTP Mode Implementation

When operating as an HTTP client, `r2cmd_over_http()` [src/r2api.inc.c:100-109]() uses `curl_post_capture()` to send the command to a remote radare2 instance. In this mode:
- Local `RCore` is not initialized.
- `r2_analyze` returns an empty string as analysis is assumed to be handled by the remote side [src/r2api.inc.c:219-222]().
- Path validation still applies if the file is being referenced locally before being sent or mapped.

**Sources:** [src/r2api.inc.c:100-109](), [src/r2api.inc.c:219-222]()

---

# Page: Command Execution and Filtering

# Command Execution and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)
- [src/r2mcp.c](src/r2mcp.c)

</details>



This page documents the command execution layer in `r2mcp` that interfaces with radare2's command system. This layer is responsible for executing radare2 commands, sanitizing input to prevent injection attacks, and routing commands to either local `RCore` instances or remote `r2pipe` HTTP endpoints.

## Purpose and Scope

The command execution system provides a secure abstraction over radare2's command interpreter. It accepts commands from the tool layer, applies filtering to prevent shell injection and other security issues, routes execution to the appropriate backend (local or HTTP), and returns the results. This layer is critical for maintaining security while providing AI clients with powerful analysis capabilities.

## Command Execution Architecture

The command execution system sits between the tool layer and radare2, acting as a security gateway and execution router.

**Diagram: Command Flow from Tool to Backend**
```mermaid
graph TB
    subgraph "Tool Layer"
        TOOL_FUNCS["Tool Functions<br/>(e.g., tool_list_functions)"]
    end
    
    subgraph "Command Interface Layer [src/r2mcp.c]"
        R2MCP_CMD["r2mcp_cmd()"]
        R2MCP_CMDF["r2mcp_cmdf()"]
    end

    subgraph "Sanitization [src/r2api.inc.c]"
        CMD_FILTER["r2_cmd_filter()"]
    end
    
    subgraph "Execution Router [src/r2mcp.c]"
        MODE_CHECK{"ss->http_mode?"}
    end
    
    subgraph "Local Execution Path"
        RCORE["RCore Instance"]
        R_CORE_CMD["r_core_cmd_str()"]
    end
    
    subgraph "HTTP Execution Path [src/r2api.inc.c]"
        HTTP_FUNC["r2cmd_over_http()"]
        CURL["curl_post_capture()"]
        REMOTE_R2["Remote r2/iaito"]
    end
    
    subgraph "State Management"
        SERVERSTATE["ServerState"]
        LOG_CB["logcb()<br/>Log Collection"]
    end
    
    TOOL_FUNCS --> R2MCP_CMD
    TOOL_FUNCS --> R2MCP_CMDF
    
    R2MCP_CMD --> CMD_FILTER
    R2MCP_CMDF --> R2MCP_CMD
    
    CMD_FILTER --> MODE_CHECK
    
    MODE_CHECK -->|"false"| R_CORE_CMD
    MODE_CHECK -->|"true"| HTTP_FUNC
    
    R_CORE_CMD --> RCORE
    HTTP_FUNC --> CURL
    CURL --> REMOTE_R2
    
    SERVERSTATE -.-> MODE_CHECK
    SERVERSTATE -.-> RCORE
    SERVERSTATE -.-> HTTP_FUNC
    
    LOG_CB -.collects during.-> R_CORE_CMD
```
**Sources:** [src/r2mcp.c:131-159](), [src/r2api.inc.c:74-96](), [src/r2api.inc.c:100-109](), [src/r2api.inc.c:112-136]()

## Command Filtering and Sanitization

The `r2_cmd_filter` function implements critical security filtering to prevent command injection and execution of dangerous operations. This filter removes shell redirection operators, command chaining, and system command prefixes.

### Filter Implementation

**Diagram: r2_cmd_filter Logic**
```mermaid
graph TD
    INPUT["Input Command String"]
    TRIM["r_str_trim_dup()<br/>Create trimmed copy"]
    
    CHECK_BANG{"Starts with '!'<br/>(system command)?"}
    CHECK_SUBSHELL{"Contains '$('<br/>(subshell)?"}
    CHECK_REDIRECT{"Contains '|', '>', '`'<br/>(redirection)?"}
    
    NULLIFY_BANG["*res = 0<br/>(Truncate all)"]
    NULLIFY_SUBSHELL["*ch = 0<br/>(Truncate at $)"]
    NULLIFY_REDIRECT["*p = 0<br/>(Truncate at op)"]
    
    RETURN["Return filtered string<br/>Set *changed flag"]
    
    INPUT --> TRIM
    TRIM --> CHECK_BANG
    
    CHECK_BANG -->|yes| NULLIFY_BANG
    CHECK_BANG -->|no| CHECK_SUBSHELL
    NULLIFY_BANG --> RETURN
    
    CHECK_SUBSHELL -->|yes| NULLIFY_SUBSHELL
    CHECK_SUBSHELL -->|no| CHECK_REDIRECT
    NULLIFY_SUBSHELL --> RETURN
    
    CHECK_REDIRECT -->|yes| NULLIFY_REDIRECT
    CHECK_REDIRECT -->|no| RETURN
    NULLIFY_REDIRECT --> RETURN
```

### Filtered Characters and Patterns

| Pattern | Purpose | Action |
|---------|---------|--------|
| `!` prefix | System command execution | Nullifies entire command [src/r2api.inc.c:78-80]() |
| `$(` | Subshell evaluation | Truncates at occurrence [src/r2api.inc.c:82-86]() |
| `\|` | Pipe to external program | Truncates at occurrence [src/r2api.inc.c:87-93]() |
| `>` | File redirection | Truncates at occurrence [src/r2api.inc.c:87-93]() |
| `` ` `` | Command substitution | Truncates at occurrence [src/r2api.inc.c:87-93]() |

The filter operates on a copy of the input string. If any malicious pattern is detected, the `changed` boolean flag is set to `true`, and `r2mcp_cmd` logs "command injection prevented" [src/r2mcp.c:146-147]().

**Sources:** [src/r2api.inc.c:74-96](), [src/r2mcp.c:144-147]()

## Execution Modes

The command execution system supports two distinct modes based on the `ServerState->http_mode` flag.

### Local Mode Execution

In local mode, commands execute directly against the `RCore` instance managed by `r2mcp`. This provides full access to radare2's API and maintains state locally.

1. **Validation**: Checks if a file has been opened via `ss->rstate.file_opened` [src/r2mcp.c:140-142]().
2. **Filtering**: Runs `r2_cmd_filter` [src/r2mcp.c:144]().
3. **Execution**: Invokes `r_core_cmd_str(core, filteredCommand)` [src/r2mcp.c:149]().
4. **Log Collection**: Collects internal radare2 logs via `r2mcp_log_drain(ss)` and appends them to the result inside `<log>` tags [src/r2mcp.c:150-157]().

**Sources:** [src/r2mcp.c:139-158](), [src/r2api.inc.c:57-64]()

### HTTP Mode Execution

In HTTP mode, commands are sent via HTTP POST to a remote radare2 instance (e.g., `iaito` or `r2 -c=h`).

1. **Routing**: `r2mcp_cmd` detects `ss->http_mode` and calls `r2cmd_over_http` [src/r2mcp.c:132-138]().
2. **Transport**: `r2cmd_over_http` uses `curl_post_capture` to send the command to `ss->baseurl` [src/r2api.inc.c:100-109]().
3. **Response**: Returns the raw HTTP response body or an error message if the request fails [src/r2mcp.c:133-137]().

**Sources:** [src/r2mcp.c:132-138](), [src/r2api.inc.c:100-109]()

## Command Wrapper Functions

The command execution layer provides two primary wrapper functions.

### r2mcp_cmd()
`char *r2mcp_cmd(ServerState *ss, const char *cmd)`

The base command execution function. It handles the routing between HTTP and local modes, performs sanitization, and manages log capturing [src/r2mcp.c:131-159]().

### r2mcp_cmdf()
`char *r2mcp_cmdf(ServerState *ss, const char *fmt, ...)`

A `printf`-style wrapper that simplifies command construction. It calculates the required buffer size using `vsnprintf`, formats the string, and passes it to `r2mcp_cmd` [src/r2api.inc.c:112-136]().

**Sources:** [src/r2mcp.c:131-159](), [src/r2api.inc.c:112-136]()

## Logging and Output Collection

The system captures radare2's internal log messages during command execution using a callback mechanism.

### Log Callback (logcb)
The `logcb` function is registered with radare2 via `r_log_add_callback` [src/r2mcp.c:115](). It intercepts log messages and appends them to `ss->sb` (a `RStrBuf`) [src/r2api.inc.c:34-50]().

### Log Lifecycle
1. **Reset**: `r2mcp_log_reset(ss)` clears the buffer before a command runs [src/r2api.inc.c:52-55]().
2. **Execution**: Radare2 runs the command; `logcb` fills the buffer.
3. **Drain**: `r2mcp_log_drain(ss)` extracts the string and resets the buffer for the next command [src/r2api.inc.c:57-64]().

**Sources:** [src/r2api.inc.c:34-64](), [src/r2mcp.c:148-150]()

## Security and Sandbox Enforcement

Beyond command filtering, the execution layer enforces filesystem security through `r2mcp_sandbox_check` [src/path.inc.c:93-104]().

### Path Validation Logic
Before opening a file in `r2_open_file`, the following checks are performed:
- **Absolute Path**: Relative paths are rejected [src/path.inc.c:94-96]().
- **Traversal Prevention**: Paths containing `..` segments are rejected [src/path.inc.c:97-99]().
- **Sandbox Boundary**: If `ss->sandbox` is set, the resolved `realpath` of the file must start with the sandbox path [src/path.inc.c:100-102]().

**Sources:** [src/path.inc.c:9-21](), [src/path.inc.c:66-91](), [src/path.inc.c:93-104](), [src/r2api.inc.c:149-154]()

---

# Page: File Operations and Sandbox

# File Operations and Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)
- [test2.sh](test2.sh)

</details>



This document describes the file opening mechanism in `r2mcp` and its security enforcement through the sandbox system. The `r2_open_file` function serves as the primary entry point for opening binary files for analysis, implementing multiple layers of security validation before delegating to the radare2 core. This page focuses specifically on the security checks, path validation, and sandbox enforcement.

## File Opening Architecture

The file opening system is implemented in `r2_open_file` and provides a secure interface for loading binary files into radare2. The function performs security validation before any file system access occurs, ensuring that all file operations comply with configured security policies.

### File Opening Flow with Security Gates

```mermaid
flowchart TD
    Start["r2_open_file(ss, filepath)"]
    Start --> Check1["Validate filepath not empty"]
    Check1 -->|"empty"| Err1["Return false<br/>R_LOG_ERROR"]
    Check1 -->|"not empty"| URI_Check{"Is URI? (://)"}
    
    URI_Check -->|"No"| SandboxGate["r2mcp_sandbox_check(ss, filepath)"]
    URI_Check -->|"Yes"| ModeCheck
    
    SandboxGate -->|"Error"| Err2["Return false<br/>R_LOG_ERROR"]
    SandboxGate -->|"Success"| ModeCheck{"ss->http_mode?"}
    
    ModeCheck -->|"true"| HTTPMode["Set ss->rstate.current_file<br/>Set ss->rstate.file_opened = true<br/>Return true"]
    ModeCheck -->|"false"| LocalMode["Proceed to local r2 core"]
    
    LocalMode --> CoreCheck{"ss->rstate.core<br/>initialized?"}
    CoreCheck -->|"no"| InitCore["r2mcp_state_init(ss)"]
    InitCore -->|"failed"| Err3["Return false"]
    InitCore -->|"success"| CheckPrev
    CoreCheck -->|"yes"| CheckPrev{"ss->rstate.file_opened?"}
    
    CheckPrev -->|"true"| CloseFile["r_core_cmd0(core, 'o-*')<br/>Clear previous file"]
    CloseFile --> FridaCheck
    CheckPrev -->|"false"| FridaCheck{"Is frida://?"}
    
    FridaCheck -->|"Yes"| FridaMode["ss->frida_mode = true"]
    FridaCheck -->|"No"| StdConfig["Set bin.relocs.apply=true<br/>Set bin.cache=true"]
    
    FridaMode --> OpenCmd
    StdConfig --> OpenCmd["r_core_cmd_str(core, 'o filepath')"]
    
    OpenCmd --> CheckResult{"result valid?"}
    CheckResult -->|"no"| AltMethod["r_core_file_open(core, filepath)<br/>r_core_bin_load(core, filepath)"]
    CheckResult -->|"yes"| Success
    
    AltMethod --> Success["Set ss->rstate.current_file<br/>Set ss->rstate.file_opened = true<br/>r2state_sandbox_settings(ss, core)"]
    
    HTTPMode --> End["End"]
    Success --> End
    Err1 --> End
    Err2 --> End
    Err3 --> End
```

**Sources:** [src/r2api.inc.c:138-216]()

## Security Validation Functions

The file opening system relies on path validation functions defined in `src/path.inc.c`. These functions form the security perimeter by checking for path traversal and sandbox boundaries.

### Path Validation Function Specifications

| Function | Purpose | Return Value | Implementation |
|----------|---------|--------------|----------------|
| `r_file_is_abspath` | Verify path is absolute | `true` if absolute | [src/path.inc.c:94-96]() |
| `r2mcp_path_contains_parent_ref` | Detect `..` sequences | `true` if contains traversal | [src/path.inc.c:9-21]() |
| `r2mcp_path_is_within_sandbox` | Verify path prefix matches sandbox | `true` if within sandbox | [src/path.inc.c:66-91]() |
| `r2mcp_sandbox_check` | Orchestrate all path checks | `NULL` on success, else error msg | [src/path.inc.c:93-104]() |

### Path Validation Decision Tree

```mermaid
graph TD
    Input["filepath string"]
    Input --> V1{"r_file_is_abspath(filepath)"}
    V1 -->|"false (relative)"| Reject1["REJECT:<br/>Relative paths forbidden"]
    V1 -->|"true (absolute)"| V2{"r2mcp_path_contains_parent_ref(filepath)"}
    
    V2 -->|"true (has '..')"| Reject2["REJECT:<br/>Path traversal forbidden"]
    V2 -->|"false (clean)"| V3{"ss->sandbox configured?"}
    
    V3 -->|"no"| Accept["ACCEPT:<br/>Proceed"]
    V3 -->|"yes"| V4{"r2mcp_path_is_within_sandbox(filepath, sandbox)"}
    
    V4 -->|"false (outside)"| Reject3["REJECT:<br/>Outside sandbox boundary"]
    V4 -->|"true (within)"| Accept
```

**Sources:** [src/path.inc.c:9-104](), [src/r2api.inc.c:148-154]()

## Sandbox Configuration and Enforcement

The sandbox is configured via the `ServerState.sandbox` field. When active, it forces path resolution and prefix matching.

### Sandbox State Flow

```mermaid
sequenceDiagram
    participant SS as ServerState
    participant R2API as r2_open_file
    participant Path as r2mcp_sandbox_check
    participant Core as RCore
    
    Note over SS: sandbox path stored in ServerState
    R2API->>Path: r2mcp_sandbox_check(ss, filepath)
    Path-->>R2API: return NULL (Success)
    
    R2API->>Core: Open file via r_core_cmd_str
    R2API->>R2API: r2state_sandbox_settings(ss, core)
    
    alt Sandbox "all"
        R2API->>Core: r_config_set_b("cfg.sandbox", false)
    else Sandbox path set
        R2API->>Core: r_config_set_b("cfg.sandbox", true)
        R2API->>Core: r_config_set("cfg.sandbox.grain", grain)
    end
```

**Sources:** [src/r2api.inc.c:24-32](), [src/r2api.inc.c:212](), [src/path.inc.c:93-104]()

### Sandbox Boundary Checking Algorithm

The `r2mcp_path_is_within_sandbox` function implements strict boundary checking using `realpath` (or `GetFinalPathNameByHandleA` on Windows) to resolve symlinks and canonicalize paths before comparison.

1.  **Resolve Real Paths**: Both the input path and the sandbox path are resolved to their canonical absolute forms using `r2mcp_path_realpath`. [src/path.inc.c:71-81]()
2.  **Prefix Match**: It checks if the resolved input path starts with the resolved sandbox path. [src/path.inc.c:84]()
3.  **Separator Validation**: It ensures the character following the sandbox prefix in the input path is a path separator (`/` or `\`) or the null terminator. This prevents `/allowed/dir2` from matching sandbox `/allowed/dir`. [src/path.inc.c:85-86]()

**Sources:** [src/path.inc.c:66-91]()

## Code Entity Mapping

The following diagram maps natural language concepts to concrete code entities in the file operations system:

```mermaid
graph TB
    subgraph "Validation Logic"
        CheckAbs["r_file_is_abspath<br/>(path.inc.c:94)"]
        CheckDots["r2mcp_path_contains_parent_ref<br/>(path.inc.c:9)"]
        CheckInSB["r2mcp_path_is_within_sandbox<br/>(path.inc.c:66)"]
        RealP["r2mcp_path_realpath<br/>(path.inc.c:24/60)"]
    end
    
    subgraph "Entry Point"
        OpenF["r2_open_file<br/>(r2api.inc.c:138)"]
        SBCheck["r2mcp_sandbox_check<br/>(path.inc.c:93)"]
    end
    
    subgraph "Radare2 Integration"
        CoreOpen["r_core_file_open<br/>(r2api.inc.c:201)"]
        CoreBin["r_core_bin_load<br/>(r2api.inc.c:206)"]
        SBSettings["r2state_sandbox_settings<br/>(r2api.inc.c:24)"]
    end
    
    OpenF --> SBCheck
    SBCheck --> CheckAbs
    SBCheck --> CheckDots
    SBCheck --> CheckInSB
    CheckInSB --> RealP
    
    OpenF --> CoreOpen
    OpenF --> CoreBin
    OpenF --> SBSettings
```

**Sources:** [src/path.inc.c:1-104](), [src/r2api.inc.c:24-216]()

## Operational Mode Differences

File opening behavior differs between local mode (direct RCore access) and HTTP mode (remote r2pipe client):

### Local Mode vs HTTP Mode

| Aspect | Local Mode | HTTP Mode |
|--------|------------|-----------|
| **Core initialization** | Requires `RCore` instance | No local core needed |
| **Security checks** | `r2mcp_sandbox_check` executed | `r2mcp_sandbox_check` executed |
| **URI Handling** | `frida://` sets `ss->frida_mode` | URI treated as opaque string |
| **File opening** | `r_core_cmd_str` or `r_core_file_open` | State update only |
| **Sandbox Config** | `cfg.sandbox` set in `RCore` | No local config changed |

In HTTP mode, `r2_open_file` performs all security validation but skips local file operations. The state updates (`file_opened = true`, `current_file`) are still made to enable subsequent command execution via the HTTP helper.

**Sources:** [src/r2api.inc.c:160-165](), [src/r2api.inc.c:182-216]()

## Security Guarantee Properties

1.  **No Relative Paths**: Rejects any path that is not absolute to prevent working-directory-dependent behavior. [src/path.inc.c:94-96]()
2.  **No Path Traversal**: Explicitly blocks `..` segments to prevent escaping directory restrictions. [src/path.inc.c:97-99]()
3.  **Symlink Resolution**: Uses `realpath` to resolve symlinks, ensuring that a symlink pointing outside the sandbox is correctly identified and blocked. [src/path.inc.c:71-81]()
4.  **Config Persistence**: After a file is opened, `r2state_sandbox_settings` is called to enforce `cfg.sandbox` within the radare2 core itself, providing a secondary layer of protection for commands executed within that session. [src/r2api.inc.c:212](), [src/r2api.inc.c:24-32]()

**Sources:** [src/path.inc.c:1-104](), [src/r2api.inc.c:24-32]()

---

# Page: Analysis Invocation

# Analysis Invocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)
- [src/tools.c](src/tools.c)

</details>



This document describes the analysis invocation system in `r2mcp`, specifically the `r2_analyze` function that triggers radare2's binary analysis at various levels. Analysis is a critical operation that discovers functions, cross-references, and control flow in binary files.

For information about opening files before analysis, see [7.3 File Operations and Sandbox](). For details on command execution mechanisms, see [7.2 Command Execution and Filtering](). For the HTTP mode behavior, see [7.5 HTTP Mode and r2pipe]().

## Analysis Function Overview

The `r2_analyze` function [src/r2api.inc.c:218-245]() is the primary interface for triggering radare2 analysis operations. It accepts a `ServerState` pointer, an integer `level` parameter that determines the depth of analysis, and a `timeout_seconds` parameter to limit execution time.

**Function Signature:**
```c
R_IPI char *r2_analyze(ServerState *ss, int level, int timeout_seconds)
```

The function returns a string containing log output from the analysis operation, or `NULL` if analysis cannot be performed (e.g., no file is opened).

**Sources:** [src/r2api.inc.c:218-245]()

## Analysis Execution Flow

The following diagram illustrates the complete flow from tool invocation through analysis execution, configuration of timeouts, and log capture.

### Logic Flow: Analysis Request to RCore
```mermaid
flowchart TD
    Tool["Tool Handler<br/>(e.g., analyze tool)"] --> Check1{"HTTP Mode?<br/>ss->http_mode"}
    Check1 -->|Yes| HTTPReturn["Return empty string<br/>[src/r2api.inc.c:221]"]
    Check1 -->|No| Check2{"Core Initialized?<br/>ss->rstate.core"}
    
    Check2 -->|No| ReturnNull["Return NULL<br/>[src/r2api.inc.c:225]"]
    Check2 -->|Yes| Check3{"File Opened?<br/>ss->rstate.file_opened"}
    
    Check3 -->|No| ReturnNull
    Check3 -->|Yes| TimeoutSet{"timeout_seconds >= 0?"}
    
    TimeoutSet -->|Yes| ConfigTimeout["r_config_set_i(anal.timeout)<br/>[src/r2api.inc.c:237]"]
    TimeoutSet -->|No| LevelCheck["Check level &<br/>ignore_analysis_level"]
    ConfigTimeout --> LevelCheck
    
    LevelCheck -->|level=1| Cmd1["cmd = 'aac'"]
    LevelCheck -->|level=2| Cmd2["cmd = 'aaa'"]
    LevelCheck -->|level=3| Cmd3["cmd = 'aaaa'"]
    LevelCheck -->|level=4| Cmd4["cmd = 'aaaaa'"]
    LevelCheck -->|default| CmdDefault["cmd = 'aa'"]
    
    Cmd1 --> Reset["r2mcp_log_reset(ss)<br/>[src/r2api.inc.c:239]"]
    Cmd2 --> Reset
    Cmd3 --> Reset
    Cmd4 --> Reset
    CmdDefault --> Reset
    
    Reset --> Execute["r_core_cmd0(core, cmd)<br/>[src/r2api.inc.c:240]"]
    Execute --> Drain["r2mcp_log_drain(ss)<br/>[src/r2api.inc.c:244]"]
    
    HTTPReturn --> End["Return to caller"]
    ReturnNull --> End
    Drain --> End
```
**Sources:** [src/r2api.inc.c:218-245]()

## Analysis Levels and Commands

The `r2_analyze` function maps integer levels to specific radare2 analysis commands. The `ignore_analysis_level` flag [src/r2api.inc.c:228]() can be set in `ServerState` to always use the default `aa` command regardless of the requested level.

| Level | Command | Description | Code Mapping |
|-------|---------|-------------|--------------|
| 0 (default) | `aa` | Basic analysis: analyze all flags and function preludes | [src/r2api.inc.c:227]() |
| 1 | `aac` | Analyze function calls only | [src/r2api.inc.c:230]() |
| 2 | `aaa` | Analyze all referenced code (more comprehensive) | [src/r2api.inc.c:231]() |
| 3 | `aaaa` | Analyze all code and data references (aggressive) | [src/r2api.inc.c:232]() |
| 4 | `aaaaa` | Maximum analysis depth (very aggressive) | [src/r2api.inc.c:233]() |

**Sources:** [src/r2api.inc.c:227-235]()

## Preconditions and Timeout Handling

The function enforces strict preconditions and allows for optional execution limits:

1. **HTTP Mode Check** [src/r2api.inc.c:219-222](): If operating in HTTP mode, the function returns an empty string immediately. Analysis must be performed on the remote radare2 instance.
2. **Core and File State** [src/r2api.inc.c:223-226](): The `RCore` instance must exist and `ss->rstate.file_opened` must be true.
3. **Analysis Timeout** [src/r2api.inc.c:236-238](): If `timeout_seconds` is non-negative, it updates the radare2 configuration `anal.timeout`. This is reverted (or potentially overwritten) after the command execution if the same check is performed [src/r2api.inc.c:241]().

**Sources:** [src/r2api.inc.c:219-242]()

## Log Capture Mechanism

Analysis operations produce substantial log output that is captured and returned to the caller. The function uses the server's logging infrastructure:

### Data Flow: Log Capture
```mermaid
sequenceDiagram
    participant Analyze as r2_analyze [src/r2api.inc.c]
    participant LogSys as logcb [src/r2api.inc.c]
    participant Core as RCore (radare2)
    participant Buffer as ss->sb (RStrBuf)
    
    Analyze->>Analyze: r2mcp_log_reset(ss) [line 239]
    Note over Buffer: Buffer is initialized/cleared
    
    Analyze->>Core: r_core_cmd0(core, cmd) [line 240]
    loop During Analysis
        Core->>LogSys: R_LOG messages
        LogSys->>Buffer: r_strbuf_appendf [line 46]
    end
    
    Analyze->>Analyze: r2mcp_log_drain(ss) [line 244]
    Buffer-->>Analyze: Return accumulated string
    Note over Buffer: Buffer is freed
```

**Log Capture Components:**
- **Reset** [src/r2api.inc.c:52-55](): `r2mcp_log_reset` ensures the `ServerState->sb` buffer is ready for fresh output.
- **Callback** [src/r2api.inc.c:34-50](): `logcb` is the callback registered with radare2. It filters messages by level and appends them to `ss->sb`.
- **Drain** [src/r2api.inc.c:57-64](): `r2mcp_log_drain` extracts the final string and cleans up the buffer.

**Sources:** [src/r2api.inc.c:34-64](), [src/r2api.inc.c:239-244]()

## HTTP Mode Behavior

When `ServerState->http_mode` is enabled, the `r2_analyze` function exhibits special behavior:

In HTTP mode [src/r2api.inc.c:219-222](), the function immediately returns an empty string without performing analysis. This design decision reflects that:
- The local `RCore` instance is not used for heavy lifting.
- Analysis should be performed on the remote radare2 instance via HTTP requests (using `r2cmd_over_http`).
- Tools calling `r2_analyze` are expected to handle the empty response as a "no-op" locally, assuming the remote state is managed separately.

**Sources:** [src/r2api.inc.c:219-222]()

## Configuration Impact

Several `ServerState` fields directly affect analysis behavior:

| Field | Type | Effect |
|-------|------|--------|
| `ss->http_mode` | `bool` | Skips local analysis [src/r2api.inc.c:219]() |
| `ss->ignore_analysis_level` | `bool` | Forces `aa` command [src/r2api.inc.c:228]() |
| `ss->rstate.core` | `RCore*` | Required execution context [src/r2api.inc.c:223]() |
| `ss->sb` | `RStrBuf*` | Destination for analysis logs [src/r2api.inc.c:42]() |

**Sources:** [src/r2api.inc.c:218-245](), [src/r2api.inc.c:41-43]()

---

# Page: HTTP Mode and r2pipe

# HTTP Mode and r2pipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/curl.inc.c](src/curl.inc.c)
- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)

</details>



This document describes how r2mcp operates in **HTTP mode**, which enables it to function as an r2pipe client connecting to remote radare2 instances over HTTP. This mode allows r2mcp to leverage existing radare2 sessions (including iaito) without managing its own local `RCore` instance.

## Overview

In HTTP mode, r2mcp acts as an HTTP client that communicates with a remote radare2 server using the r2pipe protocol. Instead of initializing and managing a local `RCore` instance, all radare2 commands are forwarded to the remote endpoint via HTTP POST requests using a `curl` wrapper.

This deployment model enables several scenarios:
- Connecting to an existing radare2 session in another process.
- Integrating with iaito's built-in HTTP server.
- Distributing analysis workload to remote systems.
- Accessing radare2 functionality without local installation.

Sources: [src/r2api.inc.c:100-109](), [src/curl.inc.c:32-232]()

## Enabling HTTP Mode

### Command-Line Configuration
HTTP mode is triggered when a base URL is provided to the server state. The `baseurl` is stored in the `ServerState` structure, and the `http_mode` boolean flag is set to `true`.

### Initialization Differences
When `http_mode` is active, r2mcp skips the local `RCore` initialization process typically handled by `r2mcp_state_init`. This prevents unnecessary memory allocation and potential conflicts with local plugins when the intent is to control a remote instance.

Sources: [src/r2api.inc.c:160-165]()

## Architecture Comparison

### HTTP Mode vs Local Mode

The following diagram bridges the high-level operational modes to the specific code entities responsible for execution.

**Logic Flow: Local vs HTTP Command Dispatch**
```mermaid
graph TB
    subgraph "MCP_Client_Space"
        MCP["JSON-RPC Request"]
    end
    
    subgraph "r2mcp_Core_Logic"
        SS["ServerState struct"]
        CMD["r2mcp_cmd (r2api.inc.c)"]
        CMDF["r2mcp_cmdf (r2api.inc.c)"]
    end

    subgraph "Local_Execution_Path"
        RCORE["RCore (radare2)"]
        R_CMD["r_core_cmd_str"]
    end

    subgraph "HTTP_Execution_Path"
        R_HTTP["r2cmd_over_http (r2api.inc.c:100)"]
        CURL["curl_post_capture (curl.inc.c:32)"]
        REMOTE["Remote r2 -c=H"]
    end

    MCP --> CMDF
    CMDF --> CMD
    CMD -- "ss->http_mode == false" --> R_CMD
    R_CMD --> RCORE
    CMD -- "ss->http_mode == true" --> R_HTTP
    R_HTTP --> CURL
    CURL -- "POST /" --> REMOTE
```
Sources: [src/r2api.inc.c:100-136](), [src/curl.inc.c:32-42]()

### ServerState Configuration
The `ServerState` structure (defined in `r2mcp.h`) changes its behavior based on these fields:

| Field | Local Mode | HTTP Mode |
|-------|------------|-----------|
| `http_mode` | `false` | `true` |
| `baseurl` | `NULL` | URL string (e.g., `"http://localhost:9090"`) |
| `rstate.core` | Valid `RCore*` pointer | `NULL` |
| `rstate.file_opened`| Tracks local file status | Tracks remote file status |

Sources: [src/r2api.inc.c:160-165]()

## Command Execution Over HTTP

### HTTP Transport Implementation
The `r2cmd_over_http` function handles command transmission by wrapping `curl_post_capture`.

```c
static char *r2cmd_over_http(ServerState *ss, const char *cmd) {
	int rc = 0;
	char *res = curl_post_capture (ss->baseurl, cmd, &rc);
	if (rc != 0) {
		R_LOG_ERROR ("curl %d", rc);
		free (res);
		return NULL;
	}
	return res;
}
```
Sources: [src/r2api.inc.c:100-109]()

### Curl Wrapper (`curl_post_capture`)
Because r2mcp aims for portability, `curl_post_capture` implements platform-specific process spawning to execute the system `curl` binary:
- **Windows**: Uses `CreatePipe`, `CreateProcessA`, and `ReadFile` [src/curl.inc.c:43-133]().
- **Unix**: Uses `pipe`, `fork`, `dup2`, and `execvp` with `curl -sS --data-raw` [src/curl.inc.c:134-219]().

This approach avoids a direct dependency on `libcurl` while providing robust capture of the HTTP response body (the radare2 command output).

Sources: [src/curl.inc.c:32-232]()

## Behavioral Differences in HTTP Mode

### File Operations (`r2_open_file`)
In HTTP mode, `r2_open_file` performs local security checks but does not interact with a local `RCore`. Instead, it updates the state to allow subsequent tools to proceed.

```c
if (ss->http_mode) {
    free (ss->rstate.current_file);
    ss->rstate.current_file = strdup (filepath);
    ss->rstate.file_opened = true;
    return true;
}
```
Sources: [src/r2api.inc.c:160-165]()

**Security logic flow for `r2_open_file`:**
```mermaid
graph TD
    START["r2_open_file(filepath)"] --> EMPTY{"Path Empty?"}
    EMPTY -- "Yes" --> ERR1["Return False"]
    EMPTY -- "No" --> URI{"Is URI? (://)"}
    
    URI -- "No" --> SANDBOX["r2mcp_sandbox_check"]
    SANDBOX -- "Fail" --> ERR2["Return False"]
    SANDBOX -- "Pass" --> HTTP_CHECK
    URI -- "Yes" --> HTTP_CHECK{"ss->http_mode?"}
    
    HTTP_CHECK -- "Yes" --> SET_STATE["Set ss->rstate.file_opened = true"]
    SET_STATE --> RET_TRUE["Return True"]
    
    HTTP_CHECK -- "No" --> LOCAL_OPEN["Initialize Local RCore & Open File"]
```
Sources: [src/r2api.inc.c:138-165](), [src/path.inc.c:93-104]()

### Analysis Operations (`r2_analyze`)
The `r2_analyze` function returns an empty string immediately in HTTP mode [src/r2api.inc.c:219-222](). This assumes that analysis is either handled manually by the user on the remote instance or triggered via a standard `r2mcp_cmd` call (e.g., sending `aa` over HTTP).

### Log Handling
In local mode, r2mcp uses a log callback `logcb` [src/r2api.inc.c:34-50]() to capture `RCore` events into a `r_strbuf` (`ss->sb`). In HTTP mode, since there is no local `RCore` emitting events, `r2mcp_log_drain` will typically return `NULL` or empty unless the remote server explicitly includes logs in the command output.

Sources: [src/r2api.inc.c:57-64]()

## Security and Path Validation

Even when acting as an HTTP client, r2mcp enforces strict path validation via `r2mcp_sandbox_check` [src/path.inc.c:93-104]().

1. **Absolute Paths**: Relative paths are rejected [src/path.inc.c:94-96]().
2. **Parent References**: Paths containing `..` segments are blocked to prevent traversal [src/path.inc.c:97-99]().
3. **Sandbox Boundary**: If `ss->sandbox` is set, the path is resolved via `realpath` (or `GetFinalPathNameByHandleA` on Windows) and checked against the allowed directory [src/path.inc.c:66-91]().

Sources: [src/path.inc.c:9-21](), [src/path.inc.c:93-104]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [meson.build](meson.build)
- [src/config.h.acr](src/config.h.acr)
- [test.sh](test.sh)
- [test2.sh](test2.sh)

</details>



This page provides a high-level overview of the `r2mcp` build infrastructure. The project uses a dual-build system approach: a primary **Meson** configuration for cross-platform support (Linux, Windows, macOS) and a legacy **Makefile** wrapper for developer convenience and `r2pm` integration.

## Build Architecture Overview

The build system is designed to produce three distinct artifacts from a shared core of logic. It manages dependencies on `radare2` libraries (`r_core`, `r_util`, `r_cons`, etc.) across different operating systems and installation prefixes.

```mermaid
graph TD
    subgraph "Build Systems"
        M[Meson / Ninja]
        MK[Make / Autotools]
    end

    subgraph "Source Components"
        Core["Shared Core (r2mcp.c, tools.c, etc.)"]
        Main["main.c (CLI Entry)"]
        Plug["plugin.c (R2 Plugin)"]
        Svc["r2mcp-svc.c (Supervisor)"]
    end

    subgraph "Artifacts"
        EXE["r2mcp (Executable)"]
        SO["core_r2mcp (Shared Library)"]
        SVC_EXE["r2mcp-svc (Service)"]
    end

    M --> EXE
    M --> SO
    M --> SVC_EXE
    MK --> EXE
    
    Core --> EXE
    Main --> EXE
    Core --> SO
    Plug --> SO
    Svc --> SVC_EXE
```
Sources: [meson.build:114-185](), [Makefile:1-6]()

## Build Configuration (Meson)

Meson is the preferred build system for `r2mcp`, especially for Windows and CI/CD environments. It handles complex dependency resolution for `radare2` by searching via `pkg-config` or falling back to manual path lookups in common installation directories like `C:/radare2/lib` or `/usr/lib`.

Key features of the Meson configuration:
- **Dependency Tracking**: Automatically locates `r_core`, `r_util`, `r_cons`, and `r_config` [meson.build:88-111]().
- **Prefix Management**: Allows specifying a custom radare2 path via the `-Dr2_prefix` option [meson.build:20-24]().
- **Compiler Abstraction**: Handles MSVC/Clang-cl specific flags for Windows [meson.build:145-147]().

For details, see [Build Configuration (Meson)](#8.1).

Sources: [meson.build:1-111]()

## Makefiles and Build Targets

The project includes a top-level `Makefile` that delegates work to `src/Makefile` and `svc/Makefile`. This setup is primarily used for quick local development and by the `r2pm` (Radare2 Package Manager) ecosystem.

Common targets include:
- `all`: Builds the main `r2mcp` executable [Makefile:3-5]().
- `install` / `user-install`: Deploys the binary to system or user directories [Makefile:1]().
- `test`: Executes the test suite via `test.sh` and `test2.sh` [Makefile:7-9]().
- `format`: Applies `clang-format-radare2` style to the source code [Makefile:11-13]().

For details, see [Makefiles and Build Targets](#8.2).

Sources: [Makefile:1-21]()

## Build Artifacts

The build system generates three primary outputs:

| Artifact | Type | Purpose |
| :--- | :--- | :--- |
| `r2mcp` | Executable | The standalone MCP server used by AI clients [meson.build:160-167](). |
| `core_r2mcp` | Shared Library | A radare2 plugin that allows running the MCP server inside an r2 session [meson.build:169-176](). |
| `r2mcp-svc` | Executable | A supervisor service for mediating and filtering tool calls [meson.build:178-185](). |

For details, see [Build Artifacts](#8.3).

Sources: [meson.build:114-185]()

## CI/CD Pipeline

The project utilizes GitHub Actions for automated testing and release generation across Linux, macOS, and Windows.

The pipeline performs:
- **Multi-platform Compilation**: Tests builds on `ubuntu-22.04`, `macos-latest`, and `windows-latest` [.github/workflows/ci.yml:19,96,136]().
- **Testing**: Runs the dynamic test suite (`make test`) on Linux runners [.github/workflows/ci.yml:61-62]().
- **Packaging**: Generates `.zip` archives for binaries and `.deb` packages for Debian-based systems upon tag creation [.github/workflows/ci.yml:33-45,63-75]().

For details, see [CI/CD Pipeline](#8.4).

Sources: [.github/workflows/ci.yml:1-135]()

## Cross-Platform Builds

`r2mcp` is designed to be portable, with specific logic to handle platform differences:

- **Windows**: Uses `config.h.w64` and links against `setupapi.lib`. It searches for radare2 in `C:/radare2` by default [meson.build:136-147,24]().
- **Linux/macOS**: Uses `config.h.acr` (generated via Meson or Autotools) and defines `_GNU_SOURCE` and `_POSIX_C_SOURCE` [meson.build:148-158]().
- **macOS**: Supports universal builds (x86_64 and arm64) in the CI environment [.github/workflows/ci.yml:100-103]().

For details, see [Cross-Platform Builds](#8.5).

Sources: [meson.build:136-158](), [.github/workflows/ci.yml:96-135]()

---

# Page: Build Configuration (Meson)

# Build Configuration (Meson)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.h.w64](config.h.w64)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)

</details>



## Purpose and Scope

This document describes the Meson build system configuration used to compile `r2mcp` from source. It covers dependency resolution strategies, platform-specific configurations, build artifacts, and build options. The build system is designed to handle diverse environments, including standard Linux distributions, macOS, and Windows (both MSVC and MinGW).

## Project Configuration

The `meson.build` file defines the `r2mcp` project with specific compilation standards and version information.

**Project Declaration**

The project is declared with the following configuration:

| Property | Value | Description |
|----------|-------|-------------|
| Name | `r2mcp` | Project identifier [meson.build:2]() |
| Language | `c` | C language project [meson.build:3]() |
| Version | `1.7.2` | Current release version [meson.build:4]() |
| Warning Level | `2` | Medium warning verbosity [meson.build:5]() |
| C Standard | `c11` | ISO C11 standard [meson.build:5]() |

The compiler instance is captured in the `cc` variable for subsequent feature detection and library searches [meson.build:8]().

Sources: [meson.build:1-8]()

## Dependency Resolution Strategy

The build system implements a multi-stage dependency resolution strategy to locate radare2 libraries across different platforms and installation configurations.

### Resolution Flow

```mermaid
graph TD
    START["Start Dependency Resolution"] --> PKGCONFIG["pkg-config lookup for r_core"]
    
    PKGCONFIG -->|found| PKGOK["Use pkg-config dependency"]
    PKGCONFIG -->|not found| PLATFORM{"Platform Check"}
    
    PLATFORM -->|Windows/MSVC| WINPATH["Windows Library Search"]
    PLATFORM -->|Unix/Linux| UNIXPATH["Unix Library Search"]
    
    WINPATH --> R2PREFIX{"r2_prefix<br/>option set?"}
    R2PREFIX -->|yes| CUSTOMDIRS1["Search custom prefix paths"]
    R2PREFIX -->|no| DEFAULTDIRS1["Search default paths"]
    
    CUSTOMDIRS1 --> TRYWIN["Try r_core and libr_core"]
    DEFAULTDIRS1 --> TRYWIN
    
    TRYWIN -->|found| WINDEP["Create Windows dependency"]
    TRYWIN -->|not found| ERROR1["Error: Windows dependency lookup failed"]
    
    UNIXPATH --> PREFIXES{"r2_prefix<br/>option set?"}
    PREFIXES -->|yes| CUSTOMDIRS2["Search custom prefix paths"]
    PREFIXES -->|no| ERROR2["Error: Dependency lookup failed"]
    
    CUSTOMDIRS2 --> TRYUNIX["Try multiple library variants"]
    TRYUNIX -->|found| UNIXDEP["Create Unix dependency"]
    TRYUNIX -->|not found| ERROR2
    
    PKGOK --> OTHERDEPS["Resolve r_util, r_cons,<br/>r_config, r_socket"]
    WINDEP --> OTHERDEPS
    UNIXDEP --> OTHERDEPS
    
    OTHERDEPS --> DONE["Dependencies Ready"]
```

Sources: [meson.build:10-111]()

### Primary Dependency: r_core

The `r_core_dep` dependency is resolved using a fallback chain:

**Stage 1: pkg-config Lookup**

The build system first attempts to use `pkg-config` to locate radare2 [meson.build:10](). This is the preferred method when radare2 is properly installed with development files.

**Stage 2: Platform-Specific Fallback**

When `pkg-config` fails, the system determines the platform type [meson.build:16]():

```c
is_windows_like = host_machine.system() == 'windows' or cc.get_id() == 'msvc' or cc.get_id() == 'clang-cl'
```

**Windows Resolution** [meson.build:18-43]()

On Windows platforms, the build system searches for libraries in the following order:

1. User-specified `r2_prefix` option paths [meson.build:20-23]():
   - `{r2_prefix}/lib`
   - `{r2_prefix}/radare2/lib`
2. Local source directory: `./radare2/lib` [meson.build:24]()
3. Default installation: `C:/radare2/lib` [meson.build:24]()

The system attempts to find both `r_core` and `libr_core` library names [meson.build:26-29]().

**Unix/Linux Resolution** [meson.build:45-85]()

On Unix-like systems, if `r2_prefix` is provided via `-Dr2_prefix`, the build system searches multiple paths within that prefix [meson.build:51-64]():

| Path Template | Description |
|--------------|-------------|
| `{prefix}/lib` | Standard library directory |
| `{prefix}/lib64` | 64-bit library directory |
| `{prefix}/radare2/lib` | Radare2-specific lib path |
| `{prefix}/radare2/lib64` | Radare2-specific lib64 path |
| `{prefix}/mingw64/lib` | MinGW cross-compilation |
| `{prefix}/bin` | Binary directory (often contains DLLs) |

The system tries multiple library name variants [meson.build:65]():
- `r_core`, `r_core-6`, `r_core6`, `r_core64`, `libr_core`

Include directories are searched at [meson.build:59-63]():
- `{prefix}/include`
- `{prefix}/radare2/include`
- `{prefix}/include/radare2`

Sources: [meson.build:10-86]()

### Secondary Dependencies

After resolving `r_core_dep`, the build system resolves additional radare2 libraries using the same discovered paths [meson.build:88-111]():

| Dependency | Library Names | Usage |
|------------|---------------|-------|
| `r_util_dep` | `r_util`, `libr_util` | Utility functions [meson.build:89]() |
| `r_cons_dep` | `r_cons`, `libr_cons` | Console I/O [meson.build:90]() |
| `r_config_dep` | `r_config`, `libr_config` | Configuration management [meson.build:91]() |
| `r_socket_dep` | `r_socket`, `libr_socket` | Network operations (svc) [meson.build:92]() |

Each dependency first attempts `pkg-config` resolution, then falls back to searching the same directories discovered for `r_core` [meson.build:96-106]().

Sources: [meson.build:88-111]()

## Source File Organization

The build defines two distinct source file lists for different build targets:

### Executable Sources

```mermaid
graph LR
    SRCS["srcs array [meson.build:114]"] --> MAIN["src/main.c"]
    SRCS --> R2MCP["src/r2mcp.c"]
    SRCS --> READBUF["src/readbuffer.c"]
    SRCS --> VALIDATION["src/validation.c"]
    SRCS --> TOOLS["src/tools.c"]
    SRCS --> DSLTEST["src/dsltest.c"]
    SRCS --> PROMPTS["src/prompts.c"]
    SRCS --> JSONRPC["src/jsonrpc.c"]
```

The `srcs` array [meson.build:114-123]() is used for the `r2mcp` executable and includes `src/main.c` as the entry point.

### Plugin Sources

```mermaid
graph LR
    PLUGIN["plugin_srcs array [meson.build:125]"] --> PLUGIN_C["src/plugin.c"]
    PLUGIN --> R2MCP_C["src/r2mcp.c"]
    PLUGIN --> READBUF_C["src/readbuffer.c"]
    PLUGIN --> VALIDATION_C["src/validation.c"]
    PLUGIN --> TOOLS_C["src/tools.c"]
    PLUGIN --> DSLTEST_C["src/dsltest.c"]
    PLUGIN --> PROMPTS_C["src/prompts.c"]
    PLUGIN --> JSONRPC_C["src/jsonrpc.c"]
```

The `plugin_srcs` array [meson.build:125-134]() differs only in using `src/plugin.c` instead of `src/main.c`, providing the radare2 plugin interface.

Sources: [meson.build:114-134]()

## Platform-Specific Configuration

### Configuration File Generation

The build system generates a `config.h` file differently based on platform:

**Windows Configuration** [meson.build:136-141]()

On Windows, a pre-configured header `config.h.w64` is copied directly to `config.h`. This file contains hardcoded version info and platform-specific feature flags like `HAVE_WINSOCK2_H` [config.h.w64:37]() and `WINDOWS` [config.h.w64:13]().

**Unix/Linux Configuration** [meson.build:149-155]()

On non-Windows platforms, a template `src/config.h.acr` is processed. The `R2MCP_VERSION` variable is dynamically set to the project version [meson.build:150]().

### Compiler and Linker Flags

| Platform | C Args | Link Args | Purpose |
|----------|--------|-----------|---------|
| Windows (MSVC) | None | `/SUBSYSTEM:CONSOLE`<br>`/DEFAULTLIB:setupapi.lib` | Console subsystem, USB support [meson.build:146]() |
| Unix/Linux | `-D_GNU_SOURCE`<br>`-D_POSIX_C_SOURCE=200809L` | None | Enable GNU/POSIX extensions [meson.build:157]() |

Sources: [meson.build:136-158](), [config.h.w64:1-199]()

## Build Targets

The build system produces three distinct artifacts:

### Build Target Configuration

```mermaid
graph TD
    MESON["meson.build"] --> TARGET1["executable<br/>r2mcp"]
    MESON --> TARGET2["shared_library<br/>core_r2mcp"]
    MESON --> TARGET3["executable<br/>r2mcp-svc"]
    
    TARGET1 --> BIN1["r2mcp binary"]
    TARGET2 --> SO["core_r2mcp.so<br/>core_r2mcp.dll<br/>core_r2mcp.dylib"]
    TARGET3 --> BIN2["r2mcp-svc binary"]
    
    SRCS["srcs array"] --> TARGET1
    PLUGIN_SRCS["plugin_srcs array"] --> TARGET2
    SVC_SRC["svc/r2mcp-svc.c"] --> TARGET3
    
    R_CORE["r_core_dep"] --> TARGET1
    R_CORE --> TARGET2
    R_UTIL["r_util_dep"] --> TARGET1
    R_UTIL --> TARGET2
    R_UTIL --> TARGET3
    R_CONS["r_cons_dep"] --> TARGET1
    R_CONS --> TARGET2
    R_CONS --> TARGET3
    R_CONFIG["r_config_dep"] --> TARGET1
    R_CONFIG --> TARGET2
    R_SOCKET["r_socket_dep"] --> TARGET3
```

### Target 1: r2mcp Executable

The primary standalone MCP server executable [meson.build:160-167]():

| Property | Value |
|----------|-------|
| Name | `r2mcp` |
| Type | `executable` |
| Sources | `srcs` array [meson.build:162]() |
| Dependencies | `r_core_dep`, `r_util_dep`, `r_cons_dep`, `r_config_dep` [meson.build:163]() |
| Install | `true` |

### Target 2: core_r2mcp Plugin

The radare2 plugin library [meson.build:169-176]():

| Property | Value |
|----------|-------|
| Name | `core_r2mcp` |
| Type | `shared_library` |
| Sources | `plugin_srcs` array [meson.build:171]() |
| Dependencies | `r_core_dep`, `r_util_dep`, `r_cons_dep`, `r_config_dep` [meson.build:172]() |
| Install | `false` |

### Target 3: r2mcp-svc Service

The supervisor HTTP service daemon [meson.build:178-185]():

| Property | Value |
|----------|-------|
| Name | `r2mcp-svc` |
| Type | `executable` |
| Sources | `svc/r2mcp-svc.c` [meson.build:180]() |
| Dependencies | `r_socket_dep`, `r_util_dep`, `r_cons_dep` [meson.build:181]() |
| Install | `true` |

Sources: [meson.build:160-185]()

## Build Options

### User-Configurable Options

The build system accepts the following custom option defined in `meson_options.txt`:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `r2_prefix` | string | `''` | Path prefix where radare2 is installed [meson_options.txt:1-5]() |

**Usage Example:**

```bash
meson setup build -Dr2_prefix=/opt/radare2
```

When `r2_prefix` is provided, the build system prioritizes paths within that prefix for library and header searches [meson.build:20-22, 33-35, 46-48]().

Sources: [meson_options.txt:1-5](), [meson.build:20-48]()

---

# Page: Makefiles and Build Targets

# Makefiles and Build Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/Makefile](src/Makefile)
- [src/validation.c](src/validation.c)
- [src/validation.h](src/validation.h)
- [test2.sh](test2.sh)

</details>



This page documents the Makefile-based build system for r2mcp, including the available build targets, configuration variables, and the relationship between the root Makefile and component-specific Makefiles. For information about the Meson build configuration, see [8.1 Build Configuration (Meson)](). For details on the resulting build artifacts, see [8.3 Build Artifacts]().

## Build System Structure

The r2mcp project uses a two-tier Makefile hierarchy where the root `Makefile` acts as a delegating wrapper to component-specific Makefiles in the `src/` and `svc/` directories. This structure allows for modular builds of the main server executable and the supervisor service.

```mermaid
graph TB
    ROOT["Makefile<br/>(root)"]
    SRC_MK["src/Makefile<br/>(main build logic)"]
    SVC_MK["svc/Makefile<br/>(supervisor service)"]
    CONFIG["configure script"]
    
    ROOT -->|"delegates targets"| SRC_MK
    ROOT -->|"delegates targets"| SVC_MK
    CONFIG -->|"generates"| SRC_MK
    
    SRC_MK -->|"builds"| R2MCP["r2mcp<br/>executable"]
    SRC_MK -->|"builds"| PLUGIN["libcore_r2mcp.so<br/>plugin library"]
    SVC_MK -->|"builds"| SVC["r2mcp-svc<br/>service daemon"]
    
    SRC_MK -->|"reads"| PKGCONFIG["pkg-config<br/>r_core"]
    SRC_MK -->|"reads"| R2PM["r2pm -H"]
```

**Sources:** [Makefile:1-18](), [src/Makefile:1-110]()

## Root Makefile Delegation

The root `Makefile` defines a simple delegation pattern for standard targets. All build, installation, and cleaning operations are forwarded to the component Makefiles.

### Delegated Targets

| Target | Description | Delegation |
|--------|-------------|------------|
| `all` | Build all components | Calls `make -C src all` and `make -C svc all` |
| `clean` | Remove build artifacts | Calls `make -C src clean` and `make -C svc clean` |
| `install` | System-wide installation | Calls `make -C src install` and `make -C svc install` |
| `user-install` | User-local installation | Calls `make -C src user-install` and `make -C svc user-install` |
| `uninstall` | Remove system installation | Calls `make -C src uninstall` and `make -C svc uninstall` |
| `user-uninstall` | Remove user installation | Calls `make -C src user-uninstall` and `make -C svc user-uninstall` |
| `asan` | Build with AddressSanitizer | Calls `make -C src asan` and `make -C svc asan` |

The delegation mechanism is implemented using the `SRC_TARGETS` variable and pattern rules that apply the same target name to both subdirectories.

### Non-Delegated Targets

| Target | Description | Implementation |
|--------|-------------|----------------|
| `test` | Run test suites | Executes `test.sh` and `test2.sh` shell scripts |
| `format`, `fmt`, `indent` | Code formatting | Runs `clang-format-radare2` on all `.c` files in `src/` and `svc/` |
| `doc` | Display documentation | Outputs contents of `INSTALL.md` |

**Sources:** [Makefile:1-21](), [test2.sh:1-96]()

## Source Directory Makefile

The `src/Makefile` contains the core build logic for the r2mcp server executable and plugin library. It handles dependency detection, platform-specific configuration, and both system-wide and user-local installation.

```mermaid
graph LR
    subgraph "Source Files"
        MAIN["main.c"]
        R2MCP["r2mcp.c"]
        READBUF["readbuffer.c"]
        TOOLS["tools.c"]
        DSLTEST["dsltest.c"]
        PROMPTS["prompts.c"]
        PLUGIN["plugin.c"]
        JSONRPC["jsonrpc.c"]
        VALIDATION["validation.c"]
    end
    
    subgraph "Include Files"
        UTILS["utils.inc.c"]
        R2API["r2api.inc.c"]
    end
    
    subgraph "Build Process"
        OBJS["Object Files<br/>(*.o)"]
        LINK["Linker"]
    end
    
    subgraph "Artifacts"
        EXE["r2mcp<br/>executable"]
        LIB["libcore_r2mcp.so<br/>plugin library"]
    end
    
    MAIN --> OBJS
    R2MCP --> OBJS
    READBUF --> OBJS
    TOOLS --> OBJS
    DSLTEST --> OBJS
    PROMPTS --> OBJS
    PLUGIN --> OBJS
    JSONRPC --> OBJS
    VALIDATION --> OBJS
    
    UTILS -.included during compilation.-> OBJS
    R2API -.included during compilation.-> OBJS
    
    OBJS --> LINK
    LINK --> EXE
    LINK --> LIB
```

**Sources:** [src/Makefile:18-29](), [src/Makefile:49-64]()

## Build Variables and Configuration

The build system uses several configurable variables that affect compilation, linking, and installation paths.

### Compiler and Build Tools

| Variable | Default | Purpose |
|----------|---------|---------|
| `CC` | `gcc` | C compiler to use |
| `PKGCONFIG` | `pkg-config` | Package configuration tool |
| `INSTALL_DIR` | `install -d` | Directory creation command |
| `INSTALL_PROGRAM` | `install -m 755` | Program installation command |

### Installation Paths

| Variable | Default | Description |
|----------|---------|-------------|
| `PREFIX` | `/usr/local` | System-wide installation prefix |
| `DESTDIR` | (empty) | Staging directory for package builds |
| `R2PM_BINDIR` | From `r2pm -H` | User-local binary directory |
| `R2PM_PLUGDIR` | From `r2pm -H` | User-local plugin directory |

### Compiler Flags

The build system constructs compiler and linker flags from multiple sources:

```mermaid
graph TD
    BASE["Base CFLAGS<br/>-Wall -Wextra -g"]
    PLATFORM["Platform-specific<br/>Darwin: -I/usr/local/include/libr"]
    PKGCONFIG["pkg-config --cflags r_core"]
    ASAN["ASAN (Optional)<br/>-fsanitize=address"]
    
    FINAL_CFLAGS["Final CFLAGS"]
    FINAL_LDFLAGS["Final LDFLAGS<br/>from pkg-config --libs r_core"]
    
    BASE --> FINAL_CFLAGS
    PLATFORM --> FINAL_CFLAGS
    PKGCONFIG --> FINAL_CFLAGS
    ASAN --> FINAL_CFLAGS
    PKGCONFIG --> FINAL_LDFLAGS
```

**Sources:** [src/Makefile:1-16](), [src/Makefile:31-45]()

## Build Targets

### Primary Targets

#### `all` - Default Build

The default target builds both the standalone executable and the plugin library after verifying dependencies.

**Execution flow:**
1. Runs `check_deps` target to verify `pkg-config` and radare2 development files.
2. Compiles source files (`*.c`) into object files (`*.o`).
3. Links object files to create `r2mcp` executable.
4. Links object files to create `libcore_r2mcp.$(R2_LIBEXT)` library.

The `R2_LIBEXT` variable is detected at build time using `r2 -H R2_LIBEXT`, which returns the platform-appropriate shared library extension.

**Sources:** [src/Makefile:12](), [src/Makefile:49-64]()

#### `asan` - AddressSanitizer Build

Builds the project with memory safety instrumentation. It appends `-fsanitize=address -fsanitize=undefined` to `CFLAGS` and `LDFLAGS`, then triggers a `clean` and a rebuild of the `r2mcp` target.

**Sources:** [src/Makefile:6-9]()

#### `check_deps` - Dependency Verification

This target validates that required build dependencies are available before compilation begins:
1. Checks for `pkg-config` in system PATH.
2. Verifies that `r_core` package is available via pkg-config.

**Sources:** [src/Makefile:51-55]()

#### `clean` - Remove Build Artifacts

Removes generated files:
- All object files (`*.o`).
- The `r2mcp` executable.
- The `r2mcp.dSYM` debug symbol directory (macOS).

**Sources:** [src/Makefile:65-67]()

### Installation Targets

#### `install` - System-Wide Installation

Installs the r2mcp executable to the system binary directory:
1. Creates `$(DESTDIR)/$(PREFIX)/bin` if it doesn't exist.
2. Installs `r2mcp` to `$(DESTDIR)/$(PREFIX)/bin/r2mcp`.

**Sources:** [src/Makefile:72-75]()

#### `user-install` - User-Local Installation

Installs r2mcp to user-specific directories managed by `r2pm`:
1. Creates `$(R2PM_BINDIR)` and `$(HOME)/.config/r2mcp/prompts`.
2. Installs `r2mcp` executable to `$(R2PM_BINDIR)/r2mcp`.
3. Installs `libcore_r2mcp.$(R2_LIBEXT)` plugin to `$(R2PM_PLUGDIR)`.
4. Copies prompt templates (`*.r2ai.md`) to the user config directory.

**Sources:** [src/Makefile:79-84]()

## Platform-Specific Handling

The build system detects the operating system using `uname -s`. On macOS (`Darwin`), it adds specific include paths for Homebrew and system-wide radare2 installations.

```makefile
ifeq ($(UNAME_S),Darwin)
    CFLAGS += -I/usr/local/include/libr -I/usr/local/include
    CFLAGS += -I$(shell brew --prefix)/include
endif
```

**Sources:** [src/Makefile:31-37]()

## Source File Organization

The build system compiles the following source files into the final binaries:

| Source File | Primary Purpose |
|-------------|-----------------|
| `main.c` | Entry point and initialization |
| `r2mcp.c` | Core MCP logic and state |
| `readbuffer.c` | Buffered JSON message extraction |
| `tools.c` | Tool registry and execution |
| `dsltest.c` | Tool testing framework |
| `prompts.c` | Prompt management |
| `plugin.c` | Radare2 plugin wrapper |
| `jsonrpc.c` | JSON-RPC protocol implementation |
| `validation.c` | JSON Schema validation for tool arguments |

The `validation.c` file provides critical logic for checking tool arguments against schemas, including `validate_arguments`, `validate_required_string`, and `validate_required_number`.

**Sources:** [src/Makefile:18-28](), [src/validation.c:7-44](), [src/validation.c:132-196]()

---

# Page: Build Artifacts

# Build Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meson.build](meson.build)
- [src/dsltest.c](src/dsltest.c)
- [src/plugin.c](src/plugin.c)

</details>



## Purpose and Scope

This document details the three distinct build artifacts produced by the `r2mcp` build system: the `r2mcp` standalone executable, the `core_r2mcp` radare2 plugin, and the `r2mcp-svc` supervisor service. Each artifact serves different deployment scenarios and has unique build configurations, dependencies, and installation requirements.

---

## Overview of Build Artifacts

The `r2mcp` build system produces three distinct binary artifacts, each designed for specific deployment scenarios:

| Artifact | Type | Primary Purpose | Installation |
|----------|------|----------------|--------------|
| `r2mcp` | Executable | Standalone MCP server for AI client integration | Installed by default [meson.build:166]() |
| `core_r2mcp` | Shared Library | Loadable radare2 plugin for embedded MCP functionality | Manual installation [meson.build:175]() |
| `r2mcp-svc` | Executable | HTTP-based supervisor service for tool call mediation | Installed by default [meson.build:184]() |

### Build System Flow

The following diagram illustrates how `meson.build` orchestrates the creation of these artifacts from source components.

```mermaid
graph TB
    subgraph "Build System"
        MESON["meson.build"]
        MESON --> BUILD_EXE["Build r2mcp executable"]
        MESON --> BUILD_PLUGIN["Build core_r2mcp shared_library"]
        MESON --> BUILD_SVC["Build r2mcp-svc executable"]
    end
    
    subgraph "Build Artifacts"
        EXE["r2mcp<br/>Standalone Executable"]
        PLUGIN["core_r2mcp<br/>r2 Plugin Library"]
        SVC["r2mcp-svc<br/>Supervisor Service"]
    end
    
    BUILD_EXE --> EXE
    BUILD_PLUGIN --> PLUGIN
    BUILD_SVC --> SVC
    
    subgraph "Deployment Targets"
        AI_CLIENT["AI Clients<br/>Claude, VS Code, Zed"]
        R2_SESSION["radare2 Session<br/>r2pm -i core_r2mcp"]
        SUPERVISOR["Human-in-Loop<br/>HTTP Server"]
    end
    
    EXE --> AI_CLIENT
    PLUGIN --> R2_SESSION
    SVC --> SUPERVISOR
    
    EXE -.optional.-> SUPERVISOR
```

**Sources:** [meson.build:160-185]()

---

## r2mcp Executable

The `r2mcp` executable is the primary build artifact, serving as a standalone MCP server that communicates with AI clients via JSON-RPC over stdin/stdout.

### Build Configuration

The executable is built from the `srcs` array defined in the build configuration:

```mermaid
graph LR
    subgraph "Source Files (srcs)"
        MAIN["src/main.c<br/>main() entry point"]
        R2MCP["src/r2mcp.c<br/>Event loop & dispatch"]
        READBUF["src/readbuffer.c<br/>JSON message extraction"]
        TOOLS["src/tools.c<br/>Tool system"]
        DSLTEST["src/dsltest.c<br/>r2mcp_run_dsl_tests"]
        PROMPTS["src/prompts.c<br/>Prompt registry"]
        JSONRPC["src/jsonrpc.c<br/>Response formatting"]
    end
    
    subgraph "Build Target"
        EXEC["executable('r2mcp')"]
    end
    
    MAIN --> EXEC
    R2MCP --> EXEC
    READBUF --> EXEC
    TOOLS --> EXEC
    DSLTEST --> EXEC
    PROMPTS --> EXEC
    JSONRPC --> EXEC
    
    subgraph "Dependencies"
        R_CORE["r_core_dep"]
        R_UTIL["r_util_dep"]
        R_CONS["r_cons_dep"]
        R_CONFIG["r_config_dep"]
    end
    
    R_CORE --> EXEC
    R_UTIL --> EXEC
    R_CONS --> EXEC
    R_CONFIG --> EXEC
```

The executable target configuration:
- **Name:** `r2mcp` [meson.build:161]()
- **Sources:** `srcs` list [meson.build:114-123]()
- **Dependencies:** `r_core`, `r_util`, `r_cons`, `r_config` [meson.build:163]()
- **Installation:** `install: true` [meson.build:166]()

### Platform-Specific Build

The build process adapts based on the host operating system:

**Windows:** [meson.build:136-147]()
- Uses `config.h.w64` [meson.build:137-141]().
- Adds MSVC/Clang-cl link arguments: `/SUBSYSTEM:CONSOLE`, `/DEFAULTLIB:setupapi.lib` [meson.build:145-147]().

**Unix-like (Linux/macOS):** [meson.build:148-158]()
- Generates `config.h` with `R2MCP_VERSION` substitution [meson.build:149-155]().
- Adds POSIX compliance flags: `-D_GNU_SOURCE`, `-D_POSIX_C_SOURCE=200809L` [meson.build:157]().

**Sources:** [meson.build:114-167]()

---

## core_r2mcp Plugin

The `core_r2mcp` shared library is a loadable radare2 plugin that embeds MCP server functionality directly into radare2 sessions.

### Build Configuration

The plugin shares the majority of its logic with the standalone executable but uses `src/plugin.c` as its entry point instead of `src/main.c`.

```mermaid
graph TB
    subgraph "Plugin-Specific Source"
        PLUGIN_C["src/plugin.c<br/>r_core_plugin_r2mcp"]
    end
    
    subgraph "Shared Sources (plugin_srcs)"
        R2MCP["src/r2mcp.c"]
        READBUF["src/readbuffer.c"]
        TOOLS["src/tools.c"]
        DSLTEST["src/dsltest.c"]
        PROMPTS["src/prompts.c"]
        JSONRPC["src/jsonrpc.c"]
    end
    
    subgraph "Build Target"
        LIB["shared_library('core_r2mcp')"]
    end
    
    PLUGIN_C --> LIB
    R2MCP --> LIB
    READBUF --> LIB
    TOOLS --> LIB
    DSLTEST --> LIB
    PROMPTS --> LIB
    JSONRPC --> LIB
    
    subgraph "Radare2 Integration"
        R2_PLUG["RCorePlugin r_core_plugin_r2mcp"]
        R2_CALL["r2mcp_call"]
    end
    
    LIB --> R2_PLUG
    R2_PLUG --> R2_CALL
```

The plugin target configuration:
- **Name:** `core_r2mcp` [meson.build:170]()
- **Sources:** `plugin_srcs` list [meson.build:125-134]()
- **Dependencies:** Same as executable [meson.build:172]()
- **Installation:** `install: false` [meson.build:175]() (Typically managed via `r2pm`).

### Implementation Details

The plugin defines a `RCorePlugin` structure [src/plugin.c:64-74]() and an entry point for radare2 command execution called `r2mcp_call` [src/plugin.c:15-44](). It allows users to run MCP tools directly from the radare2 prompt using the `r2mcp` command [src/plugin.c:19]().

When the command is invoked without arguments, it prints the tools table via `tools_print_table` [src/plugin.c:36](). When arguments are provided, it executes them using the DSL runner `r2mcp_run_dsl_tests` [src/plugin.c:38]().

**Sources:** [meson.build:125-176](), [src/plugin.c:1-84]()

---

## r2mcp-svc Service

The `r2mcp-svc` executable is a standalone HTTP server that acts as a supervisor for tool execution, enabling human-in-the-loop workflows.

### Build Configuration

The service is built from a single source file and has a lighter dependency footprint than the core analysis tools.

```mermaid
graph LR
    subgraph "Source"
        SVC_C["svc/r2mcp-svc.c<br/>HTTP supervisor"]
    end
    
    subgraph "Dependencies"
        R_SOCKET["r_socket_dep"]
        R_UTIL["r_util_dep"]
        R_CONS["r_cons_dep"]
    end
    
    subgraph "Build Target"
        SVC_EXE["executable('r2mcp-svc')"]
    end
    
    SVC_C --> SVC_EXE
    R_SOCKET --> SVC_EXE
    R_UTIL --> SVC_EXE
    R_CONS --> SVC_EXE
```

The service target configuration:
- **Name:** `r2mcp-svc` [meson.build:179]()
- **Sources:** `svc/r2mcp-svc.c` [meson.build:180]()
- **Dependencies:** `r_socket`, `r_util`, `r_cons` [meson.build:181]() (Note: `r_core` is not required).
- **Installation:** `install: true` [meson.build:184]()

**Sources:** [meson.build:178-185]()

---

## Dependency Resolution

The build system employs a robust strategy to find radare2 development files across different environments.

### Resolution Strategy

1. **pkg-config:** Primary method for locating libraries like `r_core`, `r_util`, etc. [meson.build:10, 96]().
2. **r2_prefix Option:** If `pkg-config` fails, users can provide a manual path via `-Dr2_prefix` [meson.build:20, 46]().
3. **Fallback Search:** Meson iterates through candidate library names (e.g., `r_core`, `libr_core`, `r_core-6`) and standard system paths [meson.build:65-67, 98-99]().

### Required Library Groups

| Group | Libraries | Used By |
|-------|-----------|---------|
| Analysis Core | `r_core`, `r_config` | `r2mcp`, `core_r2mcp` |
| Foundation | `r_util`, `r_cons` | All artifacts |
| Networking | `r_socket` | `r2mcp-svc` |

**Sources:** [meson.build:10-111]()

---

## Source File Organization

The relationship between source files and artifacts is summarized below:

| File | r2mcp | core_r2mcp | r2mcp-svc | Description |
|------|:---:|:---:|:---:|-------------|
| `src/main.c` | ✓ | | | Standalone entry point |
| `src/plugin.c` | | ✓ | | Radare2 plugin entry point |
| `src/r2mcp.c` | ✓ | ✓ | | Server state and dispatch logic |
| `src/readbuffer.c` | ✓ | ✓ | | JSON framing and buffering |
| `src/tools.c` | ✓ | ✓ | | Tool registry and execution |
| `src/prompts.c` | ✓ | ✓ | | Prompt loading and management |
| `src/jsonrpc.c` | ✓ | ✓ | | JSON-RPC protocol implementation |
| `src/dsltest.c` | ✓ | ✓ | | DSL for tool testing [src/dsltest.c:157]() |
| `svc/r2mcp-svc.c` | | | ✓ | Supervisor HTTP service |

**Sources:** [meson.build:114-134, 180]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [TODO.md](TODO.md)
- [src/config.h.acr](src/config.h.acr)
- [test.sh](test.sh)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for `r2mcp`. The CI/CD system automates building, packaging, and releasing `r2mcp` across multiple platforms (Linux, macOS, Windows) using GitHub Actions. This includes building against both stable radare2 releases and development branches, creating platform-specific binary archives, generating Debian packages, and orchestrating release artifact publication.

The pipeline ensures that every change to the `main` branch is validated across all supported operating systems and build systems (Meson and Autotools).

---

## CI/CD Architecture

The CI/CD pipeline is implemented as a GitHub Actions workflow defined in `.github/workflows/ci.yml`. The workflow consists of several parallel jobs that handle specific platform/build-system combinations, followed by a release job that aggregates artifacts.

### Workflow Overview

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main<br/>branch"]
        TAG["Tag push<br/>(version tags)"]
        PR["Pull request<br/>to main"]
    end
    
    subgraph "Parallel Build Jobs"
        R2GIT["r2git<br/>(ubuntu-22.04)"]
        LINDEB["linux-deb<br/>(ubuntu-22.04)"]
        LINMESON["linux-meson<br/>(ubuntu-22.04)"]
        MACOS["macos<br/>(macos-latest)<br/>Matrix: x86_64, arm64"]
        WINDOWS["windows<br/>(windows-latest)"]
    end
    
    subgraph "Artifacts"
        LINBIN["linux-x64-binary<br/>ZIP archive"]
        DEBPKG["debian-package<br/>DEB file"]
        MACBIN["macos-{arch}-binary<br/>ZIP archives"]
        WINBIN["windows-binary<br/>ZIP archive"]
    end
    
    subgraph "Release Job"
        RELEASE["release<br/>(ubuntu-latest)"]
        GHRELEASE["GitHub Release<br/>with all artifacts"]
    end
    
    PUSH --> R2GIT
    PUSH --> LINDEB
    PUSH --> LINMESON
    PUSH --> MACOS
    PUSH --> WINDOWS
    
    TAG --> R2GIT
    TAG --> LINDEB
    TAG --> LINMESON
    TAG --> MACOS
    TAG --> WINDOWS
    
    PR --> R2GIT
    PR --> LINDEB
    PR --> LINMESON
    PR --> MACOS
    PR --> WINDOWS
    
    R2GIT -->|if tag| LINBIN
    LINDEB -->|if tag| DEBPKG
    MACOS -->|if tag| MACBIN
    WINDOWS -->|if tag| WINBIN
    
    LINBIN --> RELEASE
    DEBPKG --> RELEASE
    MACBIN --> RELEASE
    WINBIN --> RELEASE
    
    RELEASE -->|if tag| GHRELEASE
```

Sources: [.github/workflows/ci.yml:1-241]()

### Environment Configuration

The workflow defines global environment variables to pin the radare2 version and standardize artifact naming.

| Variable | Value | Purpose |
|----------|-------|---------|
| `R2V` | `6.1.2` | Radare2 version for stable builds [.github/workflows/ci.yml:5]() |
| `ZIP_PREFIX` | `radare2-mcp-` | Prefix for release archive filenames [.github/workflows/ci.yml:6]() |

---

## Build Jobs

### r2git Job: Development Branch Testing

The `r2git` job builds `r2mcp` against the latest radare2 development branch, ensuring compatibility with upcoming radare2 changes.

**Key Implementation Details:**
- **Radare2 installation**: Clones from `https://github.com/radareorg/radare2` at `--depth=1` [.github/workflows/ci.yml:28]().
- **Installation location**: Installs to `/usr` prefix using `sys/install.sh` [.github/workflows/ci.yml:30]().
- **Build method**: Uses Autotools via `./configure && make` [.github/workflows/ci.yml:32]().
- **Artifact naming**: `${ZIP_PREFIX}${{ github.ref_name }}-linux-x64.zip` [.github/workflows/ci.yml:37]().

Sources: [.github/workflows/ci.yml:19-45]()

### linux-deb Job: Debian Package and Testing

The `linux-deb` job builds `r2mcp` against a stable radare2 release, runs the test suite, and produces Debian packages.

**Test Execution:**
The job runs the project's test suite using `make test` [.github/workflows/ci.yml:62](). This typically invokes `test.sh`, which performs basic sanity checks like listing tools and running DSL commands [.test.sh:1-30]().

**Package Build Process:**
- **Radare2 Source**: Downloads `radare2` and `radare2-dev` `.deb` files for version `6.1.2` [.github/workflows/ci.yml:55-58]().
- **Build command**: `make -C dist/debian` [.github/workflows/ci.yml:65]().
- **Artifact name**: `debian-package` [.github/workflows/ci.yml:73]().

Sources: [.github/workflows/ci.yml:46-75](), [test.sh:1-30]()

### linux-meson Job: Meson Build Validation

The `linux-meson` job validates the Meson build system configuration.

**Meson Configuration:**
```bash
meson setup builddir --prefix=/usr --buildtype=release -Dr2_prefix=/usr
meson compile -C builddir
```
Sources: [.github/workflows/ci.yml:92-94]()

### macos Job: Universal macOS Binaries

The `macos` job uses a build matrix to produce separate binaries for Intel (`x86_64`) and Apple Silicon (`arm64`) architectures [.github/workflows/ci.yml:101]().

**Build Logic:**
- Clones radare2 at the specific version defined in `R2V` [.github/workflows/ci.yml:108]().
- Installs radare2 and builds `r2mcp` using the standard `make` workflow [.github/workflows/ci.yml:112-114]().
- Packages the resulting `src/r2mcp` binary into a ZIP archive [.github/workflows/ci.yml:123]().

Sources: [.github/workflows/ci.yml:96-135]()

### windows Job: Windows Binary with Meson

The `windows` job uses Meson with the Ninja backend to build `r2mcp` on Windows, handling path conversion and dependency management.

**Windows-Specific Logic:**
1. **Radare2 Setup**: Downloads the radare2 Windows ZIP release and extracts it to `C:\radare2` [.github/workflows/ci.yml:160-167]().
2. **Path Normalization**: Converts Windows backslashes to forward slashes for Meson's `r2_prefix` argument [.github/workflows/ci.yml:183-186]().
3. **Packaging**: Locates the compiled `r2mcp.exe` in the `builddir` and creates a ZIP archive using `Compress-Archive` [.github/workflows/ci.yml:199-209]().

Sources: [.github/workflows/ci.yml:136-214]()

---

## Release Orchestration

The `release` job coordinates the creation of GitHub releases after all platform builds complete successfully.

### Job Dependencies and Flow

```mermaid
graph TB
    R2GIT["r2git"]
    LINDEB["linux-deb"]
    LINMESON["linux-meson"]
    MACOS["macos"]
    WINDOWS["windows"]
    
    RELEASE["release job<br/>(ubuntu-latest)"]
    
    DOWNLOAD["Download all artifacts<br/>actions/download-artifact@v4<br/>path: release-artifacts"]
    
    CREATE["Create GitHub Release<br/>softprops/action-gh-release@v1"]
    
    R2GIT --> RELEASE
    LINDEB --> RELEASE
    LINMESON --> RELEASE
    MACOS --> RELEASE
    WINDOWS --> RELEASE
    
    RELEASE --> DOWNLOAD
    DOWNLOAD --> CREATE
    
    subgraph "Release Artifacts"
        ZIPFILES["release-artifacts/**/*.zip"]
        DEBFILES["release-artifacts/**/*.deb"]
    end
    
    CREATE --> ZIPFILES
    CREATE --> DEBFILES
```

**Release Conditions:**
- **Trigger**: Only executes on tag pushes (`startsWith(github.ref, 'refs/tags/')`) [.github/workflows/ci.yml:218]().
- **Permissions**: Requires `contents: write` to create releases [.github/workflows/ci.yml:222]().
- **Artifacts**: Includes all `.zip` and `.deb` files collected from the previous jobs [.github/workflows/ci.yml:236-237]().

Sources: [.github/workflows/ci.yml:216-241]()

---

## Build Verification (test.sh)

The CI pipeline utilizes `test.sh` to perform basic functional verification.

| Test Case | Description | Code Entity |
|-----------|-------------|-------------|
| **Build** | Rebuilds the binary in `src/` | `make -C src` [.test.sh:5]() |
| **List tools** | Verifies the `-t` flag works | `r2mcp -t` [.test.sh:10]() |
| **DSL: open_file** | Tests opening a file and listing functions | `r2mcp -T` [.test.sh:13]() |
| **Error Handling** | Ensures tools fail if no file is opened | `list_functions` [.test.sh:20]() |

Sources: [test.sh:1-30]()

---

## Version Management

The version string is managed through the Autotools configuration system and embedded in the compiled binary via a header file template.

**Configuration Template (`src/config.h.acr`):**
The file defines the `R2MCP_VERSION` macro, which is populated during the `./configure` step [.src/config.h.acr:5]().

```c
#ifndef R2MCP_CONFIG_H
#define R2MCP_CONFIG_H 1

#undef R2MCP_VERSION
#define R2MCP_VERSION "@R2MCP_VERSION@"

#endif
```

Sources: [src/config.h.acr:1-8]()

---

## Build Matrix and Platform Support

| Platform | Build System | R2 Source | Artifacts |
|----------|--------------|-----------|-----------|
| Linux | Autotools | git HEAD | `linux-x64.zip` [.github/workflows/ci.yml:43-44]() |
| Linux | Autotools | deb `6.1.2` | `*.deb` [.github/workflows/ci.yml:73-74]() |
| Linux | Meson | deb `6.1.2` | N/A (Validation) [.github/workflows/ci.yml:76]() |
| macOS | Autotools | git `6.1.2` | `macos-{arch}.zip` [.github/workflows/ci.yml:133-134]() |
| Windows | Meson | zip `6.1.2` | `windows.zip` [.github/workflows/ci.yml:212-213]() |

Sources: [.github/workflows/ci.yml:1-241]()

---

# Page: Cross-Platform Builds

# Cross-Platform Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [dist/debian/CONFIG](dist/debian/CONFIG)
- [dist/debian/DESCR](dist/debian/DESCR)
- [dist/debian/build.sh](dist/debian/build.sh)
- [dist/debian/deb.mk](dist/debian/deb.mk)
- [meson.build](meson.build)
- [src/config.h.acr](src/config.h.acr)
- [test.sh](test.sh)

</details>



This page documents the platform-specific build configurations and requirements for building `r2mcp` on Windows, Linux, and macOS. It covers platform detection mechanisms, dependency resolution strategies, compiler flags, and CI/CD integration.

## Platform Detection

The build system identifies the target platform to apply specific configurations for libraries, headers, and compiler arguments.

### Meson Platform Detection
The Meson build system uses `host_machine.system()` and compiler identification to branch logic [meson.build:16-18]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        WIN["Windows-like Environment"]
        NIX["Unix-like Environment"]
    end

    subgraph "Code Entity Space (meson.build)"
        IS_WIN["is_windows_like variable"]
        CC_ID["cc.get_id()"]
        HOST_SYS["host_machine.system()"]
        
        CONFIG_W64["config.h.w64"]
        CONFIG_ACR["src/config.h.acr"]
    end

    HOST_SYS -->|"'windows'"| IS_WIN
    CC_ID -->|"'msvc' or 'clang-cl'"| IS_WIN
    
    IS_WIN -->|true| WIN
    IS_WIN -->|false| NIX
    
    WIN --> CONFIG_W64
    NIX --> CONFIG_ACR
```

**Detection Logic:**
- **Windows-like**: Identified if `host_machine.system() == 'windows'` or the compiler is `msvc` or `clang-cl` [meson.build:16-18]().
- **Unix-like**: All other systems (Linux, macOS, BSD) [meson.build:44-45]().

Sources: [meson.build:1-18](), [meson.build:136-158]()

## Windows Build Configuration

### Dependency Search Strategy
On Windows, `r2mcp` searches for `radare2` libraries in multiple locations, prioritizing user-provided prefixes.

| Search Location Type | Path Pattern | Code Reference |
|----------------------|--------------|----------------|
| User Prefix (lib)    | `join_paths(p, 'lib')` | [meson.build:22]() |
| User Prefix (r2 lib) | `join_paths(p, 'radare2', 'lib')` | [meson.build:22]() |
| Local Source         | `meson.current_source_dir() + '/radare2/lib'` | [meson.build:24]() |
| System Default       | `C:/radare2/lib` | [meson.build:24]() |

The system attempts to find `r_core` or `libr_core` within these directories [meson.build:26-29](). If found, it configures include directories pointing to `include/libr` and `include` [meson.build:35-37]().

### Compiler and Linker Flags
Windows builds require specific subsystem and library links when using MSVC-compatible compilers [meson.build:143-147]():
- **Link Args**: `/SUBSYSTEM:CONSOLE`, `/DEFAULTLIB:setupapi.lib`
- **Configuration**: Uses `config.h.w64` as a static template for `config.h` [meson.build:137-141]().

Sources: [meson.build:18-43](), [meson.build:136-147]()

## Linux Build Configuration

### Dependency Resolution
Linux builds utilize `pkg-config` as the primary discovery mechanism [meson.build:10-15](). If `pkg-config` fails, a manual search is performed across standard Unix paths.

**Manual Search Paths [meson.build:52-64]():**
- `<prefix>/lib` and `<prefix>/lib64`
- `<prefix>/radare2/lib` and `<prefix>/radare2/lib64`
- `<prefix>/bin` (for environments like MSYS2/Cygwin)

**Library Name Candidates [meson.build:65]():**
`r_core`, `r_core-6`, `r_core6`, `r_core64`, `libr_core`.

### Compiler Flags and Configuration
Linux builds define POSIX and GNU source macros to ensure compatibility with modern C features [meson.build:157]():
- `-D_GNU_SOURCE`
- `-D_POSIX_C_SOURCE=200809L`

The `config.h` is generated dynamically from `src/config.h.acr` using `configuration_data()` to embed the project version [meson.build:149-155]().

Sources: [meson.build:44-86](), [meson.build:149-158](), [src/config.h.acr:1-8]()

## macOS Build Configuration

### Architecture Support
The macOS build supports both `x86_64` and `arm64` (Apple Silicon) through a CI matrix [ .github/workflows/ci.yml:97-101]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        INTEL["Intel Macs"]
        APPLE_SILICON["Apple Silicon"]
    end

    subgraph "Code Entity Space (.github/workflows/ci.yml)"
        MACOS_JOB["macos job"]
        ARCH_MATRIX["matrix.arch: [x86_64, arm64]"]
        R2V_ENV["env.R2V"]
        SYS_INSTALL["sys/install.sh"]
    end

    MACOS_JOB --> ARCH_MATRIX
    ARCH_MATRIX -->|x86_64| INTEL
    ARCH_MATRIX -->|arm64| APPLE_SILICON
    
    INTEL --> SYS_INSTALL
    APPLE_SILICON --> SYS_INSTALL
```

### Library Discovery
On macOS, the build typically finds `radare2` via `pkg-config` if installed via Homebrew or `sys/install.sh`. The CI workflow specifically clones `radare2` and runs its installer to ensure headers and libraries are available in standard paths before building `r2mcp` [.github/workflows/ci.yml:108-114]().

Sources: [.github/workflows/ci.yml:96-135](), [meson.build:10-15]()

## CI/CD Multi-Platform Pipeline

The project uses GitHub Actions to automate builds across all supported platforms.

| Job Name | Platform | Build Tool | Output Artifact |
|----------|----------|------------|-----------------|
| `r2git` | Ubuntu 22.04 | Autotools | `linux-x64-binary` |
| `linux-deb` | Ubuntu 22.04 | Make | `debian-package` |
| `linux-meson` | Ubuntu 22.04 | Meson | (Build Validation) |
| `macos` | macOS Latest | Autotools | `macos-arch-binary` |
| `windows` | Windows Latest | Meson/Ninja | `r2mcp.exe` |

### Artifact Packaging
Release artifacts are packaged as ZIP archives containing the `r2mcp` executable [.github/workflows/ci.yml:33-38](). For Linux, a Debian package is also generated using the logic in `dist/debian/` [.github/workflows/ci.yml:63-65]().

**Debian Package Metadata:**
- **Package Name**: `r2mcp` [dist/debian/CONFIG:1]()
- **Dependencies**: `radare2` [dist/debian/CONFIG:3]()
- **Architecture**: Detected via `uname -m` (amd64/arm64) [dist/debian/CONFIG:8-13]()

Sources: [.github/workflows/ci.yml:1-214](), [dist/debian/CONFIG:1-14](), [dist/debian/deb.mk:1-134]()

## Core Dependencies Across Platforms

Regardless of the platform, the build system resolves a consistent set of `radare2` modular dependencies [meson.build:88-111]().

| Dependency | Purpose | Target Artifacts |
|------------|---------|------------------|
| `r_core` | Core analysis and command engine | `r2mcp`, `core_r2mcp` |
| `r_util` | Basic data structures and utilities | All |
| `r_cons` | Console and UI handling | All |
| `r_config` | Configuration management | `r2mcp`, `core_r2mcp` |
| `r_socket` | Network communication | `r2mcp-svc` |

The `r2mcp-svc` supervisor service is built specifically with `r_socket` to handle mediation tasks [meson.build:179-185]().

Sources: [meson.build:88-111](), [meson.build:160-185]()

---

# Page: Additional Features

# Additional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dsltest.c](src/dsltest.c)
- [src/plugin.c](src/plugin.c)
- [src/readbuffer.c](src/readbuffer.c)
- [src/utils.inc.c](src/utils.inc.c)

</details>



This document covers supplementary features and operational modes in r2mcp that extend beyond the core server, tool system, and prompt registry. These features provide specialized functionality for testing, alternative deployment modes, and utility operations.

The core MCP server architecture and protocol implementation are documented in [Core Server Implementation](#3) and [MCP Protocol Implementation](#6). For information about the primary tool execution system, see [Tool System](#4).

## Scope

This page documents three categories of additional functionality:

1.  **DSL Testing Framework** - A domain-specific language for automated tool testing from the command line.
2.  **Plugin Mode** - Integration as a loadable radare2 core plugin that embeds r2mcp functionality within radare2 sessions.
3.  **Utilities and Helpers** - Common utility functions for JSON manipulation, string processing, and pagination support.

---

## DSL Testing Framework

### Overview

The DSL (Domain-Specific Language) testing framework provides a lightweight scripting interface for invoking r2mcp tools from the command line without requiring a full MCP client. This enables rapid testing during development and integration testing of tool implementations.

The DSL uses a simple semicolon-delimited statement syntax where each statement represents a tool invocation with key-value arguments.

### DSL Syntax

The DSL grammar is intentionally minimal:

```
program := stmt (';' stmt)*
stmt := TOOLNAME (WS key=val)*
```

**Syntax rules:**
*   Statements are separated by semicolons (`;`) [src/dsltest.c:163-169]().
*   Each statement begins with a tool name [src/dsltest.c:19-28]().
*   Arguments follow as `key=value` pairs separated by whitespace [src/dsltest.c:32-47]().
*   String values can be quoted with double quotes (`"`) [src/dsltest.c:50-62]().
*   Bare boolean (`true`/`false`) and integer values are supported [src/dsltest.c:75-95]().
*   Escape sequences are supported within quoted strings [src/dsltest.c:54-55]().

**Example:**
`open_file file_path="/bin/ls"; list_functions only_named=true; close_file` [src/dsltest.c:10-10]().

Sources: [src/dsltest.c:1-11](), [src/dsltest.c:163-169](), [src/dsltest.c:19-28](), [src/dsltest.c:32-47](), [src/dsltest.c:50-62](), [src/dsltest.c:75-95](), [src/dsltest.c:54-55]()

### DSL Parser Architecture

The following diagram maps the DSL parsing logic to the code entities responsible for execution.

**DSL Execution Flow**

```mermaid
flowchart TD
    Input["DSL Input String"] --> Parse["r2mcp_run_dsl_tests"]
    Parse --> Split["strchr(cur, ';')"]
    Split --> Loop["While statements remain"]
    
    Loop --> RunStmt["run_statement"]
    RunStmt --> ExtractTool["isspace() check for name"]
    ExtractTool --> ParseArgs["While *p tokens"]
    
    ParseArgs --> BuildJSON["RStrBuf *sb = r_strbuf_new('{')"]
    BuildJSON --> DetectType["isdigit() / strcmp('true')"]
    DetectType --> AppendJSON["r_strbuf_appendf"]
    
    AppendJSON --> ParseComplete["r_json_parse(jsonbuf)"]
    ParseComplete --> ToolsCall["tools_call(ss, tool, args)"]
    
    ToolsCall --> ExtractText["strstr(res, 'text')"]
    ExtractText --> Output["r_cons_printf"]
    
    Output --> NextStmt["Next statement"]
    NextStmt --> Loop
```

Sources: [src/dsltest.c:14-177]()

### Key Implementation Components

#### Statement Parser

The `run_statement` function [src/dsltest.c:14-155]() implements the core parsing logic:

1.  **Tool Name Extraction**: Reads the first whitespace-delimited token as the tool name [src/dsltest.c:19-28]().
2.  **Argument Parsing**: Iterates through `key=value` pairs [src/dsltest.c:32-103]().
3.  **Value Type Detection**: Distinguishes between bare values (booleans/integers) and quoted strings [src/dsltest.c:75-95]().
4.  **JSON Construction**: Builds a JSON object string using `RStrBuf` [src/dsltest.c:29-106]().

#### Value Type Handling

The parser automatically detects value types to construct valid JSON:

| Value Pattern | Type | JSON Output |
| :--- | :--- | :--- |
| `true` / `false` | Boolean | `{"key":true}` |
| `-?[0-9]+` | Integer | `{"key":42}` |
| Anything else | String | `{"key":"value"}` |
| `"quoted"` | String | `{"key":"value"}` |

Sources: [src/dsltest.c:74-102]()

#### Tool Invocation

After parsing, the DSL framework:
1.  Converts the argument string to an `RJson` object [src/dsltest.c:109-118]().
2.  Calls `tools_call(ss, tool, args)` [src/dsltest.c:120]().
3.  Extracts the `text` field from the JSON-RPC response [src/dsltest.c:127-141]().
4.  Outputs results to `r_cons_printf` (if `RCore` is present) or `printf` [src/dsltest.c:134-152]().

Sources: [src/dsltest.c:109-154]()

### Entry Point

The DSL runner is invoked via `r2mcp_run_dsl_tests`:

```c
int r2mcp_run_dsl_tests(ServerState *ss, const char *dsl, RCore *core);
```

**Parameters:**
*   `ss` - `ServerState` containing tool registry and configuration [src/dsltest.c:157]().
*   `dsl` - DSL script string to execute [src/dsltest.c:157]().
*   `core` - Optional `RCore` pointer for output formatting (NULL for standalone mode) [src/dsltest.c:157]().

The function splits input on semicolons and executes each statement sequentially [src/dsltest.c:157-177]().

Sources: [src/dsltest.c:157-177]()

---

## Plugin Mode (radare2 plugin)

### Overview

The r2mcp plugin (`core_r2mcp.so`) embeds r2mcp functionality directly into radare2 sessions as a loadable core plugin. This allows users to invoke r2mcp tools interactively from the radare2 command line without requiring a separate MCP server process.

### Plugin Architecture

```mermaid
flowchart TB
    subgraph R2["Radare2 Core"]
        CPS["RCorePluginSession"]
        RCore["RCore Instance"]
    end
    
    subgraph Plugin["core_r2mcp Plugin"]
        PluginStruct["r_core_plugin_r2mcp<br/>RCorePlugin"]
        Data["R2mcpData"]
        SS["ServerState"]
    end
    
    subgraph Lifecycle["Plugin Lifecycle"]
        Init["r2mcp_init"]
        Call["r2mcp_call"]
        Fini["r2mcp_fini"]
    end
    
    subgraph DSL["DSL Integration"]
        DSLRun["r2mcp_run_dsl_tests"]
        ToolsTable["tools_print_table"]
    end
    
    CPS --> Data
    Data --> SS
    SS --> RCore
    
    Init --> Data
    Call --> DSL
    Fini --> Data
    
    PluginStruct --> Init
    PluginStruct --> Call
    PluginStruct --> Fini
    
    DSL --> DSLRun
    DSL --> ToolsTable
```

Sources: [src/plugin.c:1-84]()

### Plugin Registration

The plugin is registered with radare2 via the `RCorePlugin` structure [src/plugin.c:64-74](). This structure is exported as `radare_plugin` for dynamic loading [src/plugin.c:77-83]().

Sources: [src/plugin.c:64-83]()

### Lifecycle Callbacks

#### Initialization (`r2mcp_init`)

Called when the plugin is loaded [src/plugin.c:46-50]():
*   Allocates `R2mcpData` structure.
*   Stores data pointer in `RCorePluginSession`.

#### Command Handler (`r2mcp_call`)

Invoked when a command starting with `r2mcp` is entered [src/plugin.c:15-44]():

**Processing flow:**
1.  Check if command starts with `r2mcp` prefix [src/plugin.c:19-21]().
2.  Lazy-initialize `ServerState` if needed [src/plugin.c:27-33]().
    *   Link to existing `RCore` instance [src/plugin.c:31]().
    *   Mark file as already opened [src/plugin.c:32]().
3.  Execute DSL or print tool table [src/plugin.c:35-41]().

#### Cleanup (`r2mcp_fini`)

Called when the plugin is unloaded [src/plugin.c:52-61]():
*   Frees `ServerState` if allocated.
*   Frees `R2mcpData` structure.

Sources: [src/plugin.c:15-61]()

---

## Utilities and Helpers

### Overview

The r2mcp codebase includes utility modules that provide common functionality across the tool system and core server.

### JSON Utilities (`src/utils.inc.c`)

Provides wrappers for `RJson` manipulation, specifically for older versions of radare2 [src/utils.inc.c:3-31]().

| Function | Purpose |
| :--- | :--- |
| `r_json_get_num` | Safely extracts a numeric value from an `RJson` field [src/utils.inc.c:4-20](). |
| `r_json_get_str` | Safely extracts a string pointer from an `RJson` field [src/utils.inc.c:22-29](). |
| `pj_append_rjson` | Appends an existing `RJson` tree to a `PJ` (Print JSON) context [src/utils.inc.c:88-129](). |

Sources: [src/utils.inc.c:4-129]()

### Pagination Support

The `paginate_text_by_lines` function [src/utils.inc.c:34-86]() enables splitting large tool outputs.

1.  **Splitting**: Breaks input text into a list of lines using `r_str_split_list` [src/utils.inc.c:44]().
2.  **Cursor Logic**: Uses a numeric cursor (starting line index) to determine the window [src/utils.inc.c:50-56]().
3.  **Output**: Builds a new string containing only the requested range [src/utils.inc.c:64-72]().
4.  **State**: Updates `has_more` and `next_cursor` to inform the MCP client of remaining data [src/utils.inc.c:75-84]().

Sources: [src/utils.inc.c:34-86]()

### Buffer Management (`src/readbuffer.c`)

The `ReadBuffer` utility provides streaming JSON message extraction from stdin.

**Buffer Management Flow**

```mermaid
graph LR
    subgraph ReadBuffer_API["readbuffer.c"]
        New["read_buffer_new"]
        Append["read_buffer_append"]
        GetMsg["read_buffer_get_message"]
    end
    
    subgraph Logic["JSON Extraction Logic"]
        Brace["brace_count"]
        String["in_string flag"]
        Escape["escape_next flag"]
    end
    
    Append --> GetMsg
    GetMsg --> Logic
    Logic --> Result["Extracted JSON String"]
```

**Key Implementation Details:**
*   **Dynamic Resizing**: `read_buffer_append` doubles capacity when full [src/readbuffer.c:23-35]().
*   **Message Boundary Detection**: `read_buffer_get_message` tracks `brace_count` while respecting JSON string escapes and quotes [src/readbuffer.c:58-100]().
*   **Buffer Shifting**: Once a message is extracted, remaining data is moved to the front using `memmove` [src/readbuffer.c:108-112]().

Sources: [src/readbuffer.c:7-119]()

---

# Page: DSL Testing Framework

# DSL Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [src/config.h.acr](src/config.h.acr)
- [src/dsltest.c](src/dsltest.c)
- [src/plugin.c](src/plugin.c)
- [test.sh](test.sh)
- [test2.sh](test2.sh)

</details>



The DSL Testing Framework provides a domain-specific language for testing `r2mcp` tools through a simplified text-based syntax. This framework enables developers to rapidly test tool functionality without constructing full JSON-RPC messages, making it useful for automated testing, debugging, and exploratory tool validation.

For information about the tool system itself, see **4. Tool System**. For details on tool execution and security, see **4.2 Tool Execution Pipeline**.

---

## Purpose and Design Goals

The DSL testing framework serves as a lightweight interface for invoking `r2mcp` tools using human-readable text commands. Rather than manually crafting JSON-RPC protocol messages, developers can write simple statements like `open_file file_path="/bin/ls"` to invoke tools directly.

The framework is designed for:
- **Automated testing**: Scripts can be executed to validate tool behavior [test.sh:13-16]().
- **Interactive debugging**: Quick tool invocation from command-line or radare2 console [src/plugin.c:38-41]().
- **Integration testing**: Sequential tool calls to test workflows [src/dsltest.c:10-10]().
- **Development validation**: Rapid iteration when adding new tools.

Sources: [src/dsltest.c:1-11](), [test.sh:13-16](), [src/plugin.c:38-41]()

---

## Grammar Specification

The DSL uses a minimal grammar optimized for readability and ease of parsing:

```
program := stmt (';' stmt)*
stmt    := TOOLNAME (WS key=val)*
```

### Token Types

| Token Type | Format | Example |
|------------|--------|---------|
| Tool Name | Alphanumeric identifier | `open_file`, `list_functions` |
| Key | Alphanumeric identifier | `file_path`, `only_named` |
| String Value | Quoted with `"` | `"/bin/ls"` |
| Boolean Value | `true` or `false` | `true` |
| Integer Value | Digit sequence | `42`, `-10` |
| Statement Separator | `;` | `;` |

### Syntax Rules

1. **Tool names** must be the first token in a statement [src/dsltest.c:19-28]().
2. **Arguments** follow the tool name as `key=value` pairs separated by whitespace [src/dsltest.c:32-48]().
3. **String values** containing whitespace must be quoted with double quotes [src/dsltest.c:50-62]().
4. **Escape sequences** are supported within quoted strings (e.g., `\"`) [src/dsltest.c:54-55]().
5. **Type inference**: Values matching `true`, `false`, or digit patterns are treated as their respective types; all others are strings [src/dsltest.c:75-95]().
6. **Multiple statements** are separated by semicolons [src/dsltest.c:163-169]().

Sources: [src/dsltest.c:4-10](), [src/dsltest.c:19-95](), [src/dsltest.c:163-169]()

---

## Architecture Overview

"Natural Language Space to Code Entity Space Mapping"
Title: DSL Processing Pipeline
```mermaid
graph TB
    subgraph "Entry Point"
        DSL_INPUT["DSL Text Input"]
        ENTRY["r2mcp_run_dsl_tests()"]
    end
    
    subgraph "Statement Processing"
        SPLIT["Statement Splitting<br/>(by semicolon)"]
        PARSE["run_statement()"]
        TOKENIZE["Tokenization<br/>(tool name + key=value)"]
    end
    
    subgraph "Argument Construction"
        JSON_BUILD["JSON Construction<br/>(RStrBuf)"]
        TYPE_INFER["Type Inference<br/>(bool/int/string)"]
        JSON_PARSE["r_json_parse()"]
    end
    
    subgraph "Tool System Integration"
        TOOLS_CALL["tools_call()<br/>(from tools.c)"]
        TOOL_DISPATCH["Tool Dispatcher"]
        R2_EXEC["r2mcp_cmd()"]
    end
    
    subgraph "Result Processing"
        EXTRACT["JSON Response Extraction"]
        TEXT_EXTRACT["Extract 'text' field"]
        OUTPUT["Console Output"]
    end
    
    DSL_INPUT --> ENTRY
    ENTRY --> SPLIT
    SPLIT --> PARSE
    PARSE --> TOKENIZE
    TOKENIZE --> JSON_BUILD
    JSON_BUILD --> TYPE_INFER
    TYPE_INFER --> JSON_PARSE
    JSON_PARSE --> TOOLS_CALL
    TOOLS_CALL --> TOOL_DISPATCH
    TOOL_DISPATCH --> R2_EXEC
    R2_EXEC --> EXTRACT
    EXTRACT --> TEXT_EXTRACT
    TEXT_EXTRACT --> OUTPUT
```

The framework operates in five distinct phases:

1. **Entry and splitting**: The main function `r2mcp_run_dsl_tests()` splits the input DSL text into individual statements [src/dsltest.c:157-177]().
2. **Statement parsing**: Each statement is parsed by `run_statement()` to extract the tool name and arguments [src/dsltest.c:14-155]().
3. **JSON construction**: Arguments are assembled into a JSON object with proper type inference [src/dsltest.c:69-105]().
4. **Tool invocation**: The constructed JSON is passed to `tools_call()` from the tool system [src/dsltest.c:120-120]().
5. **Result extraction**: JSON-RPC response is parsed and the text content is displayed [src/dsltest.c:126-142]().

Sources: [src/dsltest.c:14-177]()

---

## Implementation Components

### Main Entry Point: `r2mcp_run_dsl_tests()`

Title: r2mcp_run_dsl_tests Control Flow
```mermaid
graph LR
    INPUT["DSL String"] --> COPY["strdup()"]
    COPY --> LOOP["Statement Loop"]
    LOOP --> FIND["strchr(';')"]
    FIND -->|"Found"| NULL["Set ';' to '\\0'"]
    NULL --> RUN["run_statement()"]
    RUN --> NEXT["cur = semi + 1"]
    NEXT --> LOOP
    FIND -->|"Not found"| FINAL["Process remaining"]
    FINAL --> RUN
    RUN --> FREE["free(copy)"]
    FREE --> RETURN["Return status"]
```

This function serves as the main orchestrator:
- Takes a complete DSL program as a string.
- Splits it into statements by locating semicolon separators [src/dsltest.c:163-169]().
- Invokes `run_statement()` for each statement [src/dsltest.c:165-173]().
- Accumulates error codes and returns overall success/failure [src/dsltest.c:162-177]().

Sources: [src/dsltest.c:157-177]()

### Statement Parser: `run_statement()`

Title: run_statement Internal Logic
```mermaid
graph TB
    START["run_statement()"] --> TRIM["r_str_trim()"]
    TRIM --> CHECK{"Empty?"}
    CHECK -->|"Yes"| RETURN_OK["Return 0"]
    CHECK -->|"No"| EXTRACT["Extract tool name"]
    
    EXTRACT --> INIT_JSON["RStrBuf: '{'"]
    INIT_JSON --> ARG_LOOP["Argument parsing loop"]
    
    ARG_LOOP --> FIND_KEY["Find key token"]
    FIND_KEY --> CHECK_EQ{"Found '='?"}
    CHECK_EQ -->|"No"| END_LOOP["Break loop"]
    CHECK_EQ -->|"Yes"| PARSE_VAL["Parse value"]
    
    PARSE_VAL --> QUOTED{"Starts with '\"'?"}
    QUOTED -->|"Yes"| SCAN_QUOTE["Scan to closing '\"'"]
    QUOTED -->|"No"| SCAN_WS["Scan to whitespace"]
    
    SCAN_QUOTE --> TYPE_CHECK["Type inference"]
    SCAN_WS --> TYPE_CHECK
    
    TYPE_CHECK --> APPEND_JSON["Append to RStrBuf"]
    APPEND_JSON --> ARG_LOOP
    
    END_LOOP --> CLOSE_JSON["Append '}'"]
    CLOSE_JSON --> JSON_PARSE["r_json_parse()"]
    JSON_PARSE --> TOOLS_CALL["tools_call(ss, tool, args)"]
    TOOLS_CALL --> EXTRACT_TEXT["Extract text from response"]
    EXTRACT_TEXT --> PRINT["Output to console"]
    PRINT --> CLEANUP["r_json_free(args)"]
    CLEANUP --> RETURN_STATUS["Return status"]
```

The parser implements a state machine that:
1. Extracts the tool name (first token before whitespace) [src/dsltest.c:19-28]().
2. Iterates through remaining tokens looking for `key=value` patterns [src/dsltest.c:32-47]().
3. Handles quoted values with escape sequences [src/dsltest.c:50-62]().
4. Performs type inference on each value [src/dsltest.c:75-95]().
5. Constructs a JSON object incrementally using `RStrBuf` [src/dsltest.c:69-105]().
6. Parses the final JSON and invokes the tool via `tools_call()` [src/dsltest.c:112-120]().

Sources: [src/dsltest.c:14-155]()

---

## JSON Argument Construction

### Type Inference Logic

The parser automatically determines argument types without explicit annotations [src/dsltest.c:75-95]():
- **Boolean**: Literal match against `"true"` or `"false"` [src/dsltest.c:76-77]().
- **Integer**: Optional sign followed by digit sequence [src/dsltest.c:80-92]().
- **String**: All other values (default fallback) [src/dsltest.c:99-101]().

### JSON Assembly Process

Arguments are assembled using `RStrBuf` for efficient string building [src/dsltest.c:29-105]():

| Step | Code Operation | Example Output |
|------|----------------|----------------|
| Initialize | `r_strbuf_new("{")` | `{` |
| First key-value | `r_strbuf_appendf(sb, "\"%s\":%s", key, val)` | `{"file_path":"/bin/ls"` |
| Separator | `r_strbuf_append(sb, ",")` | `{"file_path":"/bin/ls",` |
| Additional pair | `r_strbuf_appendf(sb, "\"%s\":%s", key, val)` | `{"file_path":"/bin/ls","only_named":true` |
| Finalize | `r_strbuf_append(sb, "}")` | `{"file_path":"/bin/ls","only_named":true}` |

Sources: [src/dsltest.c:29-105]()

---

## Tool System Integration

The DSL framework delegates to the standard tool execution pipeline via `tools_call()` [src/dsltest.c:120](). 

- **No special handling**: DSL-invoked tools go through the same security checks as JSON-RPC invoked tools.
- **Mode filtering**: Tools respect `ServerState` restrictions.
- **Supervisor mediation**: If configured, the supervisor can intercept DSL tool calls.

Sources: [src/dsltest.c:120](), [src/plugin.c:27-33]()

---

## Result Processing and Output

### Response Format Extraction

The DSL framework extracts text content from JSON-RPC responses [src/dsltest.c:126-142]():
1. Searches for the `"text":"` pattern in the JSON response [src/dsltest.c:127]().
2. Skips the `"text":"` prefix (8 bytes) [src/dsltest.c:129]().
3. Locates the closing quote [src/dsltest.c:130]().
4. Extracts the substring [src/dsltest.c:132]().
5. Unescapes newline sequences (`\n` → actual newline) [src/dsltest.c:133]().
6. Outputs to console via `r_cons_printf()` or `printf()` [src/dsltest.c:134-143]().

### Output Modes

The framework supports two output modes based on context:

| Context | Output Function | Format |
|---------|----------------|---------|
| Radare2 Plugin | `r_cons_printf(core->cons, "%s\n", text)` | Extracted text only |
| Standalone | `printf("[DSL] %s -> %s\n", tool, res)` | Tool name + full response |

Sources: [src/dsltest.c:124-152]()

---

## Usage Examples

### Basic Tool Invocation
```
open_file file_path="/bin/ls"
```
Translates to: `{"file_path":"/bin/ls"}`

### Multiple Arguments with Type Inference
```
list_functions only_named=true filter="main.*"
```
Translates to: `{"only_named":true,"filter":"main.*"}`

### Sequential Workflow
```
open_file file_path="/bin/ls"; show_headers; get_current_address; close_file
```
Executes four tools in sequence [test.sh:16]().

Sources: [src/dsltest.c:4-10](), [test.sh:13-16]()

---

## Integration with Radare2 Plugin Mode

When `r2mcp` is loaded as a radare2 plugin, the DSL framework can be invoked from the radare2 console using the `r2mcp` command [src/plugin.c:15-44]().

Title: Radare2 Plugin Command Dispatch
```mermaid
graph TB
    R2_CMD["Radare2 Command (r2mcp ...)"] --> PLUGIN["r2mcp_call()"]
    PLUGIN --> INIT["Initialize ServerState if NULL"]
    INIT --> DSL_ENTRY["r2mcp_run_dsl_tests()"]
    DSL_ENTRY --> RUN["run_statement(ss, stmt, core)"]
    RUN --> TOOLS["tools_call()"]
    TOOLS --> EXTRACT["Extract 'text' field"]
    EXTRACT --> CONS["r_cons_printf(core->cons)"]
    CONS --> R2_OUTPUT["Radare2 console"]
```

When `core` is non-NULL, output goes through `r_cons_printf(core->cons)` instead of `printf()` [src/dsltest.c:134]().

Sources: [src/plugin.c:15-44](), [src/dsltest.c:125-134]()

---

## Automated Dynamic Testing (`test2.sh`)

Beyond manual DSL tests, the repository includes a dynamic test suite in `test2.sh` that performs fuzzing and injection testing on tools.

- **Smoke Tests**: Verifies basic tool functionality [test2.sh:156]().
- **Injection Testing**: Attempts to inject radare2 commands into tool parameters using markers like `__R2MCP_INJECTED__` [test2.sh:105-180]().
- **Type Validation**: Sends wrong types (e.g., string for integer) to verify error handling [test2.sh:167-168]().
- **Catalog Fetching**: Automatically discovers tools via `tools/list` to build test cases [test2.sh:70-96]().

Sources: [test2.sh:5-180]()

---

## Limitations and Constraints

The DSL framework maintains a minimal feature set [src/dsltest.c:6-10]():
1. **No nested structures**: Arguments must be flat key-value pairs.
2. **Limited escaping**: String escaping is basic.
3. **No variable substitution**: Values are literal.
4. **No control flow**: Sequential execution only.
5. **No result chaining**: Tool outputs cannot be used as inputs to subsequent tools.

Sources: [src/dsltest.c:6-10]()

---

# Page: Plugin Mode (radare2 plugin)

# Plugin Mode (radare2 plugin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meson.build](meson.build)
- [src/dsltest.c](src/dsltest.c)
- [src/plugin.c](src/plugin.c)

</details>



This document describes how `r2mcp` functions as a loadable radare2 core plugin, providing direct access to `r2mcp` tools and DSL testing functionality from within a radare2 session.

For information about `r2mcp`'s standalone executable mode (communicating via JSON-RPC), see [3. Core Server Implementation](). For details on the DSL testing framework syntax, see [9.1. DSL Testing Framework](). For information about building the plugin artifact, see [8.3. Build Artifacts]().

## Purpose and Scope

The plugin mode embeds `r2mcp` functionality directly into radare2 as a core plugin, enabling users to:
- Execute `r2mcp` tools directly from the radare2 command line.
- Run DSL test scripts for tool validation [src/plugin.c:38-40]().
- Access tool functionality without JSON-RPC protocol overhead.
- Integrate `r2mcp` capabilities into radare2 workflows and scripts.

Unlike the standalone mode, the plugin does not implement a JSON-RPC server or communicate via stdin/stdout. Instead, it provides a native radare2 command (`r2mcp`) that leverages the existing `RCore` instance of the current session [src/plugin.c:31-32]().

## Plugin Architecture

The plugin follows radare2's standard plugin architecture pattern, implementing the `RCorePlugin` interface with session-based lifecycle management.

### Architecture Diagram: Code Entity Mapping

This diagram maps radare2 system concepts to specific code entities within the `r2mcp` plugin implementation.

```mermaid
graph TB
    subgraph "Radare2 Core Space"
        CORE["RCore instance"]
        PLUGIN_MGR["Plugin Manager"]
        CMD_HANDLER["Command Handler"]
    end
    
    subgraph "r2mcp Plugin Entity Space (core_r2mcp)"
        PLUGIN_DEF["r_core_plugin_r2mcp<br/>(RCorePlugin)"]
        SESSION_DATA["R2mcpData<br/>(cps->data)"]
        SERVER_STATE["ServerState<br/>(ss)"]
        
        INIT["r2mcp_init()"]
        CALL["r2mcp_call()"]
        FINI["r2mcp_fini()"]
        
        PLUGIN_DEF --> INIT
        PLUGIN_DEF --> CALL
        PLUGIN_DEF --> FINI
        
        SESSION_DATA --> SERVER_STATE
    end
    
    subgraph "Logic & Tooling Space"
        TOOLS["tools.c<br/>(tools_call)"]
        DSL["dsltest.c<br/>(r2mcp_run_dsl_tests)"]
    end
    
    PLUGIN_MGR --> PLUGIN_DEF
    CMD_HANDLER --> CALL
    
    CALL --> SESSION_DATA
    INIT --> SESSION_DATA
    FINI --> SESSION_DATA
    
    SERVER_STATE --> CORE
    CALL --> TOOLS
    CALL --> DSL
    DSL --> TOOLS
    TOOLS --> CORE
```

**Architecture Overview**: The plugin registers with radare2's plugin manager and receives callbacks for initialization, command execution, and cleanup [src/plugin.c:64-74](). Each plugin session maintains an `R2mcpData` structure containing a `ServerState` that references the active `RCore` instance [src/plugin.c:11-13]().

Sources: [src/plugin.c:11-74](), [meson.build:169-176]()

## Plugin Lifecycle

### Initialization

The plugin lifecycle begins when radare2 loads the `core_r2mcp` shared library and calls the `init` callback.

The `r2mcp_init` function [src/plugin.c:46-50]() allocates the session data structure (`R2mcpData`) but defers `ServerState` initialization until the first command invocation. This lazy initialization ensures the plugin has minimal overhead when loaded but unused.

Sources: [src/plugin.c:46-50]()

### Command Invocation and Dispatch

When a user issues an `r2mcp` command, radare2 invokes the `call` callback with the command string and session data.

### Sequence: Natural Language Command to Code Execution

This diagram shows how a user-entered string flows through the plugin code entities.

```mermaid
sequenceDiagram
    participant User as "User (r2mcp tool args)"
    participant R2 as "RCore (Command Handler)"
    participant Call as "r2mcp_call() [plugin.c]"
    participant State as "ServerState (ss)"
    participant DSL as "r2mcp_run_dsl_tests() [dsltest.c]"
    participant Tool as "tools_call() [tools.c]"
    
    User->>R2: Types 'r2mcp list_functions'
    R2->>Call: Invokes callback with input string
    
    alt ServerState is NULL
        Call->>State: R_NEW0(ServerState)
        Call->>State: ss->rstate.core = cps->core
        Call->>State: ss->rstate.file_opened = true
    end
    
    Call->>DSL: Passes args to r2mcp_run_dsl_tests()
    DSL->>DSL: run_statement() parses 'list_functions'
    DSL->>Tool: tools_call(ss, tool_name, args)
    Tool-->>DSL: Returns JSON result
    DSL-->>Call: Formats and prints result to RCons
    Call-->>R2: Returns true (command handled)
```

The `r2mcp_call` function [src/plugin.c:15-44]() performs the following operations:
1. **Command validation**: Verifies the input starts with "r2mcp" [src/plugin.c:19-21]().
2. **Lazy state initialization**: Creates `ServerState` on first use, setting `rstate.core` to the active `RCore` and marking `file_opened` as true [src/plugin.c:27-33]().
3. **Command dispatch**:
   - Empty arguments → `tools_print_table` displays available tools [src/plugin.c:36]().
   - With arguments → `r2mcp_run_dsl_tests` executes the DSL script [src/plugin.c:38-40]().

Sources: [src/plugin.c:15-44](), [src/dsltest.c:157-177]()

### Cleanup

The `r2mcp_fini` function [src/plugin.c:52-61]() frees the `ServerState` if allocated and releases the session data structure when the plugin is unloaded or radare2 exits.

Sources: [src/plugin.c:52-61]()

## The r2mcp Command

The plugin exposes a single command: `r2mcp`. Its behavior depends on the provided arguments.

| Usage | Description | Code Reference |
|-------|-------------|----------------|
| `r2mcp` | Display table of available tools | [src/plugin.c:36]() |
| `r2mcp <dsl>` | Execute DSL test script | [src/plugin.c:38-40]() |

### DSL Test Execution
When invoked with arguments, the plugin interprets the string as a DSL test script. The DSL runner [src/dsltest.c:157-177]() parses the string into statements and calls `run_statement` [src/dsltest.c:14-155]().

The runner extracts the tool name and key-value pairs, converts them to a JSON object, and invokes `tools_call` [src/dsltest.c:120](). The result is then extracted from the JSON response and printed to the radare2 console (`RCons`) [src/dsltest.c:134]().

Sources: [src/dsltest.c:14-177](), [src/plugin.c:38-40]()

## State Management and RCore Integration

The plugin mode differs significantly from standalone mode in how it manages state.

### Shared RCore Instance
Unlike standalone mode which may create its own `RCore` or connect via HTTP, plugin mode always uses the existing `RCore` from the radare2 session [src/plugin.c:31](). This ensures:
- **Direct access** to the loaded binary and analysis results.
- **Shared state** with the user's active radare2 session.
- **Immediate visibility** of changes made by `r2mcp` tools.

Sources: [src/plugin.c:27-33]()

## Build Configuration

The plugin is built as a shared library named `core_r2mcp` via the Meson build system [meson.build:169-176]().

### Plugin Build Artifacts
| Artifact | Type | Sources | Dependencies |
|----------|------|---------|--------------|
| `core_r2mcp` | Shared Library | `plugin_srcs` | `r_core`, `r_util`, `r_cons`, `r_config` |

The `plugin_srcs` [meson.build:125-134]() includes core components like `tools.c`, `prompts.c`, and `jsonrpc.c`, but replaces the standalone `main.c` with `plugin.c`.

Sources: [meson.build:125-134](), [meson.build:169-176]()

## Comparison: Plugin Mode vs Standalone Mode

| Feature | Plugin Mode (`core_r2mcp`) | Standalone Mode (`r2mcp`) |
|---------|---------------------------|---------------------------|
| **Entry Point** | `r2mcp_call` [src/plugin.c:15]() | `main` [src/main.c:115]() |
| **Interface** | Native r2 command | JSON-RPC (MCP) |
| **Transport** | Internal function calls | Stdin/Stdout |
| **RCore** | Shared existing instance | New or Remote (HTTP) |
| **State** | Lazy initialization | Startup initialization |
| **Primary Use** | Manual tool testing/DSL | AI Agent integration |

Sources: [src/plugin.c:1-84](), [src/main.c:115-123]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/jsonrpc.c](src/jsonrpc.c)
- [src/jsonrpc.h](src/jsonrpc.h)
- [src/readbuffer.c](src/readbuffer.c)
- [src/utils.inc.c](src/utils.inc.c)

</details>



## Purpose and Scope

This document describes the utility functions and helper components that support r2mcp's core operations. These utilities provide essential functionality for JSON parsing, text pagination, message buffering, and data format conversion. The utilities are implemented in three primary locations: `src/utils.inc.c` (JSON and pagination helpers), `src/readbuffer.c` (stdin message buffering), and `src/jsonrpc.c` (standardized response builders).

For information about the JSON-RPC protocol implementation that uses these utilities, see [6. MCP Protocol Implementation](). For details on how pagination is used in tool responses, see [4.2. Tool Execution Pipeline]().

---

## System Overview

The utilities layer provides foundational services used throughout r2mcp:

### Natural Language to Code Entity Space: Utility Mapping
The following diagram maps high-level utility requirements to the specific C functions and structures that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        IN["Input Stream Processing"]
        PAG["Result Pagination"]
        ERR["Error Standardization"]
        CONV["Data Conversion"]
    end
    
    subgraph "Code Entity Space (r2mcp)"
        RB_STRUCT["ReadBuffer struct"]
        RB_FUNC["read_buffer_get_message()"]
        PAG_FUNC["paginate_text_by_lines()"]
        RPC_ERR["jsonrpc_error_response()"]
        PJ_CONV["pj_append_rjson()"]
    end
    
    IN --> RB_STRUCT
    IN --> RB_FUNC
    PAG --> PAG_FUNC
    ERR --> RPC_ERR
    CONV --> PJ_CONV
    
    style RB_STRUCT stroke-dasharray: 5 5
    style RB_FUNC stroke-dasharray: 5 5
```

**Sources:** [src/utils.inc.c:1-132](), [src/readbuffer.c:1-120](), [src/jsonrpc.c:1-139]()

---

## ReadBuffer: Message Extraction

The `ReadBuffer` component extracts complete JSON-RPC messages from the stdin byte stream, handling incomplete reads and respecting JSON string quoting.

### Structure and Lifecycle

The `ReadBuffer` structure manages a dynamically-sized buffer with automatic growth:

| Field | Type | Purpose |
|-------|------|---------|
| `data` | `char*` | Heap-allocated buffer storing accumulated bytes [src/readbuffer.c:9]() |
| `size` | `size_t` | Number of bytes currently in buffer [src/readbuffer.c:10]() |
| `capacity` | `size_t` | Total allocated buffer size [src/readbuffer.c:11]() |

```mermaid
graph LR
    NEW["read_buffer_new()"] --> INSTANCE["ReadBuffer*<br/>capacity=BUFFER_SIZE<br/>size=0"]
    INSTANCE --> APPEND["read_buffer_append()<br/>Accumulate bytes"]
    APPEND --> |"Auto-resize"| GROW["realloc()<br/>capacity *= 2"]
    GROW --> APPEND
    APPEND --> EXTRACT["read_buffer_get_message()<br/>Extract complete JSON"]
    EXTRACT --> |"Found message"| SHIFT["memmove()<br/>Shift remaining data"]
    EXTRACT --> |"Incomplete"| APPEND
    SHIFT --> FREE["read_buffer_free()"]
```

**Sources:** [src/readbuffer.c:7-20]()

### Message Extraction Algorithm

The `read_buffer_get_message()` function implements a stateful JSON parser that tracks brace depth and string boundaries:

- **Brace Counting**: Tracks `{` and `}` to identify message boundaries [src/readbuffer.c:58-99]().
- **String Quoting**: Ignores braces inside quoted strings by toggling `in_string` [src/readbuffer.c:73-85]().
- **Escape Sequences**: Handles `\"` and other escape characters via `escape_next` flag [src/readbuffer.c:68-76]().
- **Buffer Shifting**: Moves remaining data to the front of the buffer using `memmove()` after a message is extracted [src/readbuffer.c:108-112]().

**Sources:** [src/readbuffer.c:42-119]()

---

## JSON Parsing and Construction Utilities

### Compatibility Wrappers

For radare2 versions older than 5.9.9, `src/utils.inc.c` provides compatibility wrappers for JSON field extraction:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `r_json_get_num()` | Extract numeric value from RJson object, handling string, int, bool, and double types [src/utils.inc.c:4-20]() | `st64` |
| `r_json_get_str()` | Extract string value from RJson object with type validation [src/utils.inc.c:22-29]() | `const char*` |

### JSON-to-PJ Conversion

The `pj_append_rjson()` function recursively converts `RJson` objects (from radare2's internal parser) to `PJ` (PrettyJSON) format used for MCP response generation. It maps `R_JSON_ARRAY` and `R_JSON_OBJECT` types to their respective `PJ` equivalents [src/utils.inc.c:109-127]().

**Sources:** [src/utils.inc.c:88-129]()

### Standardized JSON-RPC Builders

The `src/jsonrpc.c` file provides helpers for constructing valid MCP responses:

| Function | Purpose |
|----------|---------|
| `jsonrpc_tooltext_response()` | Creates a standard "text" content tool result [src/jsonrpc.c:6-18](). |
| `jsonrpc_tooltext_response_paginated()` | Adds a `pagination` object with `hasMore` and `nextCursor` [src/jsonrpc.c:21-44](). |
| `jsonrpc_error_response()` | Generates a JSON-RPC 2.0 error object with optional data URI [src/jsonrpc.c:62-88](). |
| `jsonrpc_success_response()` | Wraps a result in a JSON-RPC 2.0 success envelope [src/jsonrpc.c:91-119](). |

**Sources:** [src/jsonrpc.c:1-119]()

---

## Pagination System

The `paginate_text_by_lines()` function implements cursor-based pagination for large text outputs, essential for managing memory and response sizes in the MCP protocol.

### Algorithm and Flow

The function splits the input text into a list of lines and extracts a specific window based on the `cursor` and `page_size`.

```mermaid
graph TB
    INPUT["Input: text, cursor, page_size"]
    INPUT --> SPLIT["r_str_split_list(text, '\\n', 0)"]
    SPLIT --> COUNT["total_lines = r_list_length(lines)"]
    
    COUNT --> CURSOR{cursor<br/>provided?}
    CURSOR -->|Yes| PARSE["start_line = atoi(cursor)"]
    CURSOR -->|No| ZERO["start_line = 0"]
    
    PARSE --> BOUNDS["end_line = start_line + page_size<br/>end_line = min(end_line, total_lines)"]
    ZERO --> BOUNDS
    
    BOUNDS --> ITERATE["Iterate lines [start_line, end_line)"]
    ITERATE --> BUILD["Append to RStrBuf with '\\n'"]
    BUILD --> RESULT["r_strbuf_drain(sb)"]
    
    RESULT --> HASMORE["*has_more = (end_line < total_lines)"]
    HASMORE --> NEXTCUR{end_line < total_lines?}
    NEXTCUR -->|Yes| SETNEXT["*next_cursor = r_str_newf('%d', end_line)"]
    NEXTCUR -->|No| NULLPTR["*next_cursor = NULL"]
    
    SETNEXT --> RETURN["return result"]
    NULLPTR --> RETURN
```

**Sources:** [src/utils.inc.c:34-86]()

---

## Usage Patterns: Tool Execution Pipeline

This diagram bridges the tool execution logic to the helper functions described above.

```mermaid
sequenceDiagram
    participant Tool as Tool Handler (tools.c)
    participant Paginate as paginate_text_by_lines (utils.inc.c)
    participant RPC as jsonrpc_tooltext_response_paginated (jsonrpc.c)
    
    Tool->>Tool: Execute r2 command
    Tool->>Paginate: Request page (cursor, size)
    Paginate-->>Tool: page_text, has_more, next_cursor
    
    Tool->>RPC: Build response
    RPC-->>Tool: JSON String
    Tool->>Tool: Send to AI Client
```

### Common Error Helpers
`src/jsonrpc.c` provides pre-defined error responses for common failure modes:
- `jsonrpc_error_missing_param(name)`: Returns code -32602 [src/jsonrpc.c:122-127]().
- `jsonrpc_error_tool_not_allowed(name)`: Returns code -32611 for mode violations [src/jsonrpc.c:129-134]().
- `jsonrpc_error_file_required()`: Enforces `open_file` prerequisite [src/jsonrpc.c:136-138]().

**Sources:** [src/utils.inc.c:34-86](), [src/jsonrpc.c:121-139]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [src/tools.c](src/tools.c)

</details>



This guide is for developers who want to extend, modify, or contribute to `r2mcp`. It covers the codebase structure, coding standards, and procedures for adding new tools and prompts.

For installation instructions, see [Installation and Setup](#2). For details about the internal server architecture, see [Core Server Implementation](#3).

## Repository Structure

Understanding the codebase organization is essential for contributing. The project follows a modular design with clear separation of concerns, utilizing `.inc.c` files for internal module organization.

### Source Code Layout

The following diagram maps the logical components of the repository to their physical locations in the file system.

**System Map: Repository to Code Entities**
```mermaid
graph TB
    subgraph "Repository Root"
        root_src["src/"]
        root_svc["svc/"]
        root_prompts["prompts/"]
    end
    
    subgraph "src/ - Core MCP Implementation"
        main_c["main.c - Entry point & CLI"]
        r2mcp_c["r2mcp.c - JSON-RPC Dispatcher"]
        tools_c["tools.c - Tool Logic & Registry"]
        prompts_c["prompts.c - Prompt Engine"]
        readbuf_c["readbuffer.c - Stdin JSON Parser"]
        
        subgraph "Internal Includes (*.inc.c)"
            r2api_inc["r2api.inc.c - RCore Wrappers"]
            utils_inc["utils.inc.c - JSON/String Helpers"]
            path_inc["path.inc.c - Path Sanitization"]
        end
    end
    
    subgraph "svc/ - Supervisor"
        svc_main["main.c - r2mcp-svc (Go-like)"]
    end
    
    subgraph "prompts/ - Data"
        md_files[".r2ai.md - Markdown Templates"]
    end
    
    root_src --> main_c
    root_src --> r2mcp_c
    root_src --> tools_c
    root_src --> prompts_c
    
    tools_c -.-> r2api_inc
    tools_c -.-> path_inc
    r2mcp_c -.-> utils_inc
    r2mcp_c -.-> readbuf_c
    
    root_svc --> svc_main
    root_prompts --> md_files
```

**Core Components:**

| Component | File | Purpose |
|-----------|------|---------|
| Entry Point | `src/main.c` | CLI parsing and `ServerState` initialization. |
| Message Loop | `src/r2mcp.c` | Main `r2mcp_run` loop and JSON-RPC method routing. |
| Tool System | `src/tools.c` | `tool_specs[]` registry and tool execution logic. |
| Prompt System | `src/prompts.c` | Loading and rendering `.r2ai.md` templates. |
| R2 Integration | `src/r2api.inc.c` | `r2mcp_cmd` and `r2mcp_cmdf` wrappers. |
| Buffer Management | `src/readbuffer.c` | `ReadBuffer` for extracting JSON objects from streams. |

Sources: [src/tools.c:1-15](), [AGENTS.md:1-4]()

### Key Abstractions

The codebase uses several key data structures to organize functionality:

**ServerState** (in `r2mcp.h`):
- Central state management structure.
- Contains operational modes (`readonly_mode`, `http_mode`, `frida_mode`), security settings, and the `RCore` instance.
- Passed as the first argument to almost all internal functions.

**ToolSpec** (in `tools.h` and `src/tools.c`):
- Defines a tool's `name`, `description`, and `schema_json`.
- Contains a `ToolMode` bitmask for environment filtering.
- Holds a `ToolFunc` pointer to the implementation.

**ToolFunc** (in `src/tools.c:11`):
```c
typedef char *(*ToolFunc)(ServerState *ss, RJson *tool_args);
```
Standard function signature for all tool implementations.

Sources: [src/tools.c:11-18](), [src/tools.c:88-109]()

## Code Organization Details

For detailed information on the repository structure, module boundaries, and how `.inc.c` files are used to manage complexity, see [Code Organization](#10.1).

## Code Style and Formatting

The project enforces a strict C89-compatible style (tabs for indentation, space before parentheses). For the full coding standards and formatting requirements, see [Code Style and Formatting](#10.2).

Sources: [AGENTS.md:15-26]()

## Tool System Architecture

The tool system is the most critical component for developers. It bridges the AI's natural language requests to radare2 commands.

### Tool Execution Pipeline

The following diagram maps the transition from a JSON-RPC request to the execution of code within `src/tools.c`.

**Logic Map: JSON-RPC to Tool Implementation**
```mermaid
graph TD
    subgraph "JSON-RPC Space"
        req["JSON-RPC: tools/call"]
    end
    
    subgraph "Dispatch Logic (r2mcp.c)"
        dispatch["r2mcp_dispatch_request()"]
        call["tools_call()"]
    end
    
    subgraph "Tool System (tools.c)"
        lookup["Find ToolSpec in tool_specs[]"]
        check_mode["tool_matches_mode()"]
        check_white["tool_allowed_by_whitelist()"]
        execute["Invoke ToolFunc"]
    end
    
    subgraph "R2 Space (r2api.inc.c)"
        cmd["r2mcp_cmd()"]
        r2core["RCore API"]
    end
    
    req --> dispatch
    dispatch --> call
    call --> lookup
    lookup --> check_mode
    check_mode --> check_white
    check_white --> execute
    execute --> cmd
    cmd --> r2core
```

**Key Execution Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `tools_is_tool_allowed()` | [src/tools.c:130-154]() | Validates tool against runtime flags and `ToolMode`. |
| `validate_required_string_param()` | [src/tools.c:21-28]() | Helper for parsing `RJson` arguments safely. |
| `tool_cmd_response()` | [src/tools.c:35-39]() | Wraps raw r2 output into an MCP-compliant JSON string. |
| `fx()` | [src/tools.c:41-43]() | Prepends `:` to commands when `ss->frida_mode` is active. |

Sources: [src/tools.c:111-128](), [src/tools.c:130-154]()

### Adding New Tools

For a step-by-step guide to implementing a new tool, defining its JSON schema, and registering it in the `tool_specs[]` array, see [Adding New Tools](#10.3).

## Prompt System

The prompt system allows developers to define complex multi-step instructions for AI models using Markdown files.

- **Prompts Registry**: Managed in `src/prompts.c`.
- **Templates**: Stored in the `prompts/` directory as `.r2ai.md`.
- **Rendering**: Supports argument expansion and conditional logic.

For a guide on creating and deploying new prompt files, see [Adding New Prompts](#10.4).

Sources: [src/prompts.c:1-20]()

## Testing and Debugging

The project includes a specialized Domain Specific Language (DSL) for testing tool chains without a full MCP client.

- **DSL Testing**: Run via `src/r2mcp -T 'command1; command2'`.
- **Unit Tests**: Located in `tests/` and executed via `make test`.
- **AddressSanitizer**: Use `make asan` to catch memory leaks and buffer overflows.

For details on testing approaches and debugging tips, see [Testing and Debugging](#10.5).

Sources: [AGENTS.md:5-13]()

---

# Page: Code Organization

# Code Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [meson.build](meson.build)
- [src/r2mcp.h](src/r2mcp.h)

</details>



This page documents the repository structure, module boundaries, and key abstractions in the `r2mcp` codebase. It provides a technical overview of how source files are organized, what each module is responsible for, and how the major data structures coordinate system behavior.

## Repository Structure

The `r2mcp` repository follows a simple directory layout with clear separation between build system, source code, service components, and tests:

```
radare2-mcp/
├── src/              # Core server implementation
│   ├── main.c        # Entry point and CLI parsing
│   ├── r2mcp.c       # Event loop and state management
│   ├── r2mcp.h       # Public API and data structures
│   ├── tools.c       # Tool registry and execution
│   ├── prompts.c     # Prompt registry and rendering
│   ├── jsonrpc.c     # JSON-RPC response formatting
│   ├── readbuffer.c  # Message buffering for stdin
│   ├── dsltest.c     # DSL testing framework
│   ├── plugin.c      # Radare2 plugin entry point
│   ├── r2api.inc.c   # Radare2 API wrappers (included file)
│   └── utils.inc.c   # Utility functions (included file)
├── svc/              # Supervisor service
│   └── r2mcp-svc.c   # HTTP server for tool mediation
├── meson.build       # Meson build configuration
├── Makefile          # Top-level build orchestration
└── AGENTS.md         # Coding guidelines and internal API usage
```

The use of `.inc.c` files ([src/r2mcp.c:103](), [src/r2mcp.c:104]()) indicates code that is textually included rather than separately compiled. These files contain helper functions that are included directly into compilation units to keep module boundaries clear while avoiding the overhead of separate object files.

Sources: [meson.build:114-134](), [AGENTS.md:3-3]()

## Build Artifacts

The build system produces three distinct binary artifacts, each with different deployment purposes:

**Diagram: Build artifacts and their source mappings**
```mermaid
graph TB
    subgraph "BuildSystem[Build System (meson.build)]"
        "MESON[meson.build]"
    end
    
    subgraph "SourceFiles[Source Files]"
        "MAIN_SRCS[Main Executable Sources<br/>main.c, r2mcp.c, readbuffer.c,<br/>tools.c, dsltest.c, prompts.c, jsonrpc.c]"
        "PLUGIN_SRCS[Plugin Sources<br/>plugin.c, r2mcp.c, readbuffer.c,<br/>tools.c, dsltest.c, prompts.c, jsonrpc.c]"
        "SVC_SRCS[Service Source<br/>r2mcp-svc.c]"
    end
    
    subgraph "Artifacts[Build Artifacts]"
        "EXECUTABLE[r2mcp executable<br/>Standalone MCP server]"
        "PLUGIN[core_r2mcp.so<br/>Radare2 plugin]"
        "SERVICE[r2mcp-svc executable<br/>Supervisor HTTP service]"
    end
    
    "MESON" --> "MAIN_SRCS"
    "MESON" --> "PLUGIN_SRCS"
    "MESON" --> "SVC_SRCS"
    
    "MAIN_SRCS" --> "EXECUTABLE"
    "PLUGIN_SRCS" --> "PLUGIN"
    "SVC_SRCS" --> "SERVICE"
```

| Artifact | Purpose | Source Files | Dependencies |
|----------|---------|--------------|--------------|
| `r2mcp` | Standalone MCP server executable | [src/main.c](), [src/r2mcp.c](), [src/readbuffer.c](), [src/tools.c](), [src/dsltest.c](), [src/prompts.c](), [src/jsonrpc.c]() | `r_core`, `r_util`, `r_cons`, `r_config` |
| `core_r2mcp.so` | Radare2 loadable plugin | [src/plugin.c](), [src/r2mcp.c](), [src/readbuffer.c](), [src/tools.c](), [src/dsltest.c](), [src/prompts.c](), [src/jsonrpc.c]() | `r_core`, `r_util`, `r_cons`, `r_config` |
| `r2mcp-svc` | Supervisor service daemon | [svc/r2mcp-svc.c]() | `r_socket`, `r_util`, `r_cons` |

The main executable and plugin share almost identical source files, differing only in their entry points ([src/main.c]() vs [src/plugin.c]()). Both artifacts link against the same radare2 libraries defined in [meson.build:88-111]().

Sources: [meson.build:114-185]()

## Core Module Responsibilities

The codebase is organized into focused modules with well-defined responsibilities:

**Diagram: Module responsibilities and dependencies**
```mermaid
graph TB
    subgraph "EntryPoints[Entry Points]"
        "MAIN[main.c<br/>r2mcp_main()]"
        "PLUGIN[plugin.c<br/>r_core_plugin_r2mcp]"
    end
    
    subgraph "EventProcessing[Event Processing]"
        "R2MCP[r2mcp.c<br/>r2mcp_eventloop()<br/>handle_mcp_request()]"
        "READBUF[readbuffer.c<br/>ReadBuffer<br/>read_buffer_extract()]"
    end
    
    subgraph "ToolSystem[Tool System]"
        "TOOLS[tools.c<br/>tool_specs registry<br/>tools_call()<br/>tools_is_tool_allowed()]"
    end
    
    subgraph "PromptSystem[Prompt System]"
        "PROMPTS[prompts.c<br/>PromptSpec registry<br/>prompts_load()<br/>prompts_render()]"
    end
    
    subgraph "Protocol[Protocol Layer]"
        "JSONRPC[jsonrpc.c<br/>create_jsonrpc_response()<br/>create_error_response()]"
    end
    
    subgraph "RadareIntegration[Radare2 Integration]"
        "R2API[r2api.inc.c<br/>r2mcp_cmd()<br/>r2_open_file()<br/>r2_analyze()]"
        "UTILS[utils.inc.c<br/>JSON parsing<br/>Pagination helpers]"
    end
    
    subgraph "Testing[Testing]"
        "DSL[dsltest.c<br/>r2mcp_run_dsl_tests()]"
    end
    
    "MAIN" --> "R2MCP"
    "PLUGIN" --> "R2MCP"
    "R2MCP" --> "READBUF"
    "R2MCP" --> "TOOLS"
    "R2MCP" --> "PROMPTS"
    "R2MCP" --> "JSONRPC"
    
    "TOOLS" --> "R2API"
    "PROMPTS" --> "R2API"
    "TOOLS" --> "UTILS"
    "PROMPTS" --> "UTILS"
    "JSONRPC" --> "UTILS"
    
    "DSL" --> "TOOLS"
```

### main.c - Entry Point and Configuration

The [src/main.c]() file provides the `r2mcp_main()` function which:
- Parses command-line arguments for operational modes.
- Initializes the `ServerState` structure with configuration.
- Invokes `r2mcp_eventloop()` to begin processing requests.

### r2mcp.c - Event Loop and State Management

The [src/r2mcp.c]() file implements the core event processing:
- `r2mcp_eventloop()`: Main loop reading from stdin, dispatching requests [src/r2mcp.h:91]().
- `handle_mcp_request()`: JSON-RPC method router.
- `r2mcp_state_init()` / `r2mcp_state_fini()`: `ServerState` lifecycle [src/r2mcp.h:97-98]().
- Includes [src/r2api.inc.c]() for radare2 command wrappers and [src/utils.inc.c]() for utility functions.

### readbuffer.c - Message Buffering

The [src/readbuffer.c]() file implements a `ReadBuffer` structure that accumulates bytes from stdin and extracts complete JSON-RPC messages.

### tools.c - Tool Registry and Execution

The [src/tools.c]() file manages the tool system:
- `tool_specs` array: Static registry of all tool definitions [AGENTS.md:64]().
- `tools_call()`: Dispatches tool invocations to handlers.
- `tools_is_tool_allowed()`: Multi-layer security checks (mode filtering, whitelists, supervisor).

### prompts.c - Prompt Registry and Rendering

The [src/prompts.c]() file manages prompts:
- `prompts_load()`: Scans filesystem for `.r2ai.md` files and registers prompt entries.
- `prompts_render()`: Expands template variables in prompt content.

### jsonrpc.c - Response Formatting

The [src/jsonrpc.c]() file provides JSON-RPC 2.0 response builders:
- `jsonrpc_success_response()`: Wraps result content in proper JSON-RPC envelope [AGENTS.md:83]().
- `jsonrpc_error_response()`: Formats error responses with standard error codes [AGENTS.md:83]().

Sources: [meson.build:114-134](), [src/r2mcp.h:87-114](), [AGENTS.md:57-84]()

## Module Boundaries and Included Files

The codebase uses textual inclusion (`.inc.c` files) for two specific purposes:

**Diagram: Module boundaries with textual inclusion**
```mermaid
graph LR
    subgraph "CompiledUnits[Compiled Units]"
        "R2MCP_C[r2mcp.c]"
        "TOOLS_C[tools.c]"
        "PROMPTS_C[prompts.c]"
        "JSONRPC_C[jsonrpc.c]"
    end
    
    subgraph "IncludedCode[Included Code<br/>(not separately compiled)]"
        "R2API[r2api.inc.c<br/>Radare2 API wrappers]"
        "UTILS[utils.inc.c<br/>JSON & pagination utilities]"
    end
    
    "R2MCP_C" -.-> "R2API"
    "R2MCP_C" -.-> "UTILS"
    "TOOLS_C" -.-> "R2API"
    "TOOLS_C" -.-> "UTILS"
    "PROMPTS_C" -.-> "UTILS"
    "JSONRPC_C" -.-> "UTILS"
```

The `.inc.c` pattern serves to:
1. **Avoid code duplication**: Both the standalone executable and plugin need the same radare2 wrapper functions.
2. **Maintain module cohesion**: Keep related functions together without creating separate object files.
3. **Simplify linking**: All radare2 interaction code is compiled directly into modules that need it.

Sources: [AGENTS.md:3-3](), [meson.build:114-134]()

## Key Data Structures

The system is coordinated through a central `ServerState` structure:

**Diagram: ServerState structure and its usage across subsystems**
```mermaid
graph TB
    subgraph "ServerState[ServerState Structure]"
        "INFO[ServerInfo<br/>name, version]"
        "CAPS[ServerCapabilities<br/>tools, prompts, resources]"
        "FLAGS[Operational Flags<br/>initialized, minimode,<br/>permissive_tools,<br/>enable_run_command_tool,<br/>readonly_mode, http_mode,<br/>ignore_analysis_level]"
        "URLS[Service URLs<br/>baseurl (r2 HTTP),<br/>svc_baseurl (supervisor)]"
        "SECURITY[Security Config<br/>sandbox, enabled_tools]"
        "CLIENT[Client Metadata<br/>client_capabilities,<br/>client_info]"
        "RSTATE[RadareState<br/>RCore*, file_opened,<br/>current_file]"
        "BUFFERS[Buffers<br/>sb (RStrBuf*),<br/>logfile]"
        "PROMPTS[prompts<br/>(Registry of PromptSpec*)]"
    end
    
    "INFO" --> "Serialization[JSON-RPC<br/>initialize response]"
    "CAPS" --> "Serialization"
    "FLAGS" --> "ToolFiltering[Tool Mode Checks]"
    "FLAGS" --> "SecurityChecks[Security Validation]"
    "URLS" --> "RemoteR2[HTTP r2pipe mode]"
    "URLS" --> "Supervisor[Supervisor integration]"
    "SECURITY" --> "SecurityChecks"
    "RSTATE" --> "R2Commands[r2mcp_cmd()]"
    "CLIENT" --> "Serialization"
    "PROMPTS" --> "PromptLookup[prompts registry]"
```

### ServerState
[src/r2mcp.h:29-84]() defines the central state:
- **RadareState**: Encapsulates `RCore*`, `file_opened` status, and `current_file` path [src/r2mcp.h:29-33]().
- **Operational Flags**: Controls behavior such as `minimode`, `readonly_mode`, `http_mode`, and `frida_mode` [src/r2mcp.h:40-66]().
- **Security**: Includes `sandbox` path and `enabled_tools`/`disabled_tools` whitelists/blacklists [src/r2mcp.h:54-82]().
- **Service URLs**: `baseurl` for remote r2 and `svc_baseurl` for the supervisor [src/r2mcp.h:50-52]().

Sources: [src/r2mcp.h:18-84]()

## Public API Surface

The [src/r2mcp.h]() header exposes a minimal public API for use by other modules:

**Diagram: Public API functions and their relationships**
```mermaid
graph TB
    subgraph "PublicAPI[Public API (r2mcp.h)]"
        "ENTRY[r2mcp_main(argc, argv)]"
        "LOOP[r2mcp_eventloop(ServerState*)]"
        "HELP[r2mcp_help()<br/>r2mcp_version()]"
        "SIGNALS[setup_signals()<br/>r2mcp_running_set()]"
    end
    
    subgraph "StateManagement[State Management]"
        "INIT[r2mcp_state_init(ServerState*)]"
        "FINI[r2mcp_state_fini(ServerState*)]"
    end
    
    subgraph "RadareWrappers[Radare2 Wrappers]"
        "CMD[r2mcp_cmd(ServerState*, cmd)]"
        "CMDF[r2mcp_cmdf(ServerState*, fmt, ...)]"
        "OPEN[r2_open_file(ServerState*, filepath)]"
        "ANALYZE[r2_analyze(ServerState*, level)]"
    end
    
    subgraph "Testing[Testing]"
        "DSL[r2mcp_run_dsl_tests(ServerState*, dsl, RCore*)]"
    end
    
    subgraph "Utilities[Utilities]"
        "LOG[r2mcp_log_pub(ServerState*, msg)]"
        "CURL[curl_post_capture(url, msg, exit_code_out)]"
    end
    
    "ENTRY" --> "LOOP"
    "LOOP" --> "StateManagement"
    "LOOP" --> "RadareWrappers"
    "DSL" --> "RadareWrappers"
```

### Core Functions
- `r2mcp_main()`: Primary entry point [src/r2mcp.h:87]().
- `r2mcp_eventloop()`: Core message processing loop [src/r2mcp.h:91]().
- `r2mcp_cmd()` / `r2mcp_cmdf()`: Execute radare2 commands [src/r2mcp.h:99-100]().
- `r2_open_file()`: Securely open files within sandbox constraints [src/r2mcp.h:107]().
- `r2_analyze()`: Trigger binary analysis [src/r2mcp.h:108]().

Sources: [src/r2mcp.h:87-118]()

## Dependency Management

The build system locates radare2 dependencies through multiple fallback strategies:

**Diagram: Dependency resolution strategy**
```mermaid
graph TD
    "START[Dependency Resolution<br/>(meson.build)]"
    
    "START" --> "PKG_CONFIG[Try pkg-config for r_core]"
    "PKG_CONFIG" -->|Found| "SUCCESS[Use pkg-config dependencies]"
    "PKG_CONFIG" -->|Not Found| "PLATFORM_CHECK[Check platform]"
    
    "PLATFORM_CHECK" -->|Windows| "WIN_SEARCH[Search Windows paths:<br/>- r2_prefix/lib<br/>- radare2/lib]"
    "PLATFORM_CHECK" -->|Unix-like| "UNIX_SEARCH[Search Unix paths:<br/>- r2_prefix/lib, lib64<br/>- radare2/lib]"
    
    "WIN_SEARCH" --> "TRY_NAMES[Try library names:<br/>r_core, libr_core]"
    "UNIX_SEARCH" --> "TRY_NAMES"
    
    "TRY_NAMES" -->|Found| "DECLARE_DEP[declare_dependency()]"
    "TRY_NAMES" -->|Not Found| "ERROR[Build Error:<br/>Provide r2_prefix option]"
    
    "DECLARE_DEP" --> "SUCCESS"
    
    "SUCCESS" --> "OTHER_DEPS[Resolve other deps:<br/>r_util, r_cons,<br/>r_config, r_socket]"
```

The [meson.build:10-111]() file implements a sophisticated dependency resolution system:
1. **pkg-config**: Primary method for `r_core` and related libraries [meson.build:10]().
2. **Path Search**: Fallback to searching `r2_prefix` or standard system paths on Windows and Unix [meson.build:18-85]().
3. **Library Discovery**: Searches for specific library names like `r_core`, `r_core-6`, `r_core64`, or `libr_core` [meson.build:65-67]().

Sources: [meson.build:1-111]()

---

# Page: Code Style and Formatting

# Code Style and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [dist/scripts/indent.pl](dist/scripts/indent.pl)
- [dist/scripts/indent.py](dist/scripts/indent.py)

</details>



This document defines the coding standards and formatting requirements for the `r2mcp` codebase. It covers indentation rules, spacing conventions, and the automated formatting pipeline. Developers contributing to `r2mcp` must follow these standards to maintain consistency with the radare2 ecosystem.

## Formatting Tools and Workflow

The `r2mcp` project uses a multi-stage automated formatting process to enforce consistent code style. The primary tool is `clang-format`, supplemented by custom scripts to handle specific radare2-style conventions.

### Automated Formatting

The `Makefile` provides targets for applying formatting to all source files:

```bash
make format    # or make fmt, or make indent
```

This command targets C source files in the `src/` and `svc/` directories using `clang-format-radare2` [Makefile:7-9]().

```mermaid
graph LR
    subgraph "Execution"
        MAKE["make format"]
        CLANG["clang-format-radare2"]
        PY_INDENT["indent.py"]
        PL_INDENT["indent.pl"]
    end

    subgraph "Filesystem"
        SRC["src/*.c<br/>svc/*.c"]
        R2MCP_C["r2mcp.c"]
    end
    
    SRC --> MAKE
    MAKE --> CLANG
    CLANG --> SRC
    
    PY_INDENT -->|"subprocess.run"| R2MCP_C
    PL_INDENT -->|"Regex filtering"| SRC
```

**Diagram: Formatting Tool Chain**

Sources: [Makefile:7-9](), [dist/scripts/indent.py:5-5](), [dist/scripts/indent.pl:5-13]()

### Formatting Scripts

Two specialized scripts provide formatting rules that standard `clang-format` configurations may not fully capture:

| Script | Purpose | Key Transformations |
|--------|---------|---------------------|
| `dist/scripts/indent.pl` | Indentation and basic spacing | Converts leading spaces to tabs; adjusts parenthesis spacing based on line starts [dist/scripts/indent.pl:6-11](). |
| `dist/scripts/indent.py` | Context-aware function spacing | Runs `clang-format -i` and then applies regex to ensure spaces in function calls but not control structures [dist/scripts/indent.py:4-28](). |

Sources: [dist/scripts/indent.pl:1-14](), [dist/scripts/indent.py:1-37]()

## Core Style Rules

### Indentation

The codebase strictly uses **tabs for indentation**. This is enforced by `indent.pl`, which globally substitutes leading spaces with tabs [dist/scripts/indent.pl:6]().

### Parenthesis Spacing

The project follows specific conventions for spacing around parentheses that differ based on whether the identifier is a function call, a control structure, or a definition.

#### Function Calls
Function calls must have a **space before the opening parenthesis**:
```c
// Correct
r2mcp_cmd (core, "aaa"); 

// Incorrect
r2mcp_cmd(core, "aaa");
```
This is enforced by `indent.py` using a regex pattern `\b([a-zA-Z_]\w*)\(` and inserting a space [dist/scripts/indent.py:20-26]().

#### Control Structures
Control flow keywords (e.g., `if`, `for`, `while`) must have **no space before the opening parenthesis**:
```c
// Correct
if(condition) { ... }

// Incorrect
if (condition) { ... }
```
The `is_control_structure` function in `indent.py` explicitly prevents space insertion for these keywords [dist/scripts/indent.py:10-11](), [dist/scripts/indent.py:24-25]().

#### Function Definitions
Function definitions (lines starting with the function name/return type without leading whitespace) must have **no space before the opening parenthesis** [dist/scripts/indent.pl:7-8]().

```mermaid
graph TD
    node_line["Line Content"]
    is_start{"Starts with<br/>[A-Za-z0-9]?"}
    is_ctrl{"Is control<br/>structure?"}
    
    node_line --> is_start
    is_start -- "Yes (Definition)" --> no_space["No Space:<br/>func("]
    is_start -- "No (Indented)" --> is_ctrl
    
    is_ctrl -- "Yes (if/for/while)" --> no_space
    is_ctrl -- "No (Call)" --> add_space["Add Space:<br/>func ("]
```

**Diagram: Logic for Parenthesis Spacing**

Sources: [dist/scripts/indent.py:7-11](), [dist/scripts/indent.py:24-26](), [dist/scripts/indent.pl:7-11]()

## Style Conventions Summary

| Context | Rule | Source Logic |
|---------|------|--------------|
| **Indentation** | Tabs (`\t`) only | `s/^ +/\t/g` [dist/scripts/indent.pl:6]() |
| **Function Calls** | Space before `(` | `return f'{name} ('` [dist/scripts/indent.py:26]() |
| **Control Keywords** | No space before `(` | `if name in {"if", "for", ...}` [dist/scripts/indent.py:11]() |
| **Definitions** | No space before `(` | `if (/^[A-Za-z0-9]/) { s/\s*\(/(/g; }` [dist/scripts/indent.pl:7-8]() |

## Implementation Details

### indent.py Logic
The Python script `indent.py` performs a two-step process:
1. It executes `clang-format -i r2mcp.c` to perform standard formatting [dist/scripts/indent.py:5]().
2. It reads `r2mcp.c` and applies a `replacer` function via `re.sub` to fix function call spacing while ignoring control structures like `if`, `for`, `while`, `switch`, `catch`, and `return` [dist/scripts/indent.py:11-28]().

### indent.pl Logic
The Perl script `indent.pl` processes input line-by-line:
1. It normalizes leading whitespace to tabs [dist/scripts/indent.pl:6]().
2. It uses a regex check `^[A-Za-z0-9]` to identify lines that are likely function definitions or top-level declarations, ensuring they do not have spaces before parentheses [dist/scripts/indent.pl:7-8]().
3. For indented lines (non-definitions), it ensures a space exists before the parenthesis [dist/scripts/indent.pl:10]().

Sources: [dist/scripts/indent.py:1-37](), [dist/scripts/indent.pl:1-13]()

---

# Page: Adding New Tools

# Adding New Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Makefile](src/Makefile)
- [src/readbuffer.h](src/readbuffer.h)
- [src/tools.c](src/tools.c)
- [src/tools.h](src/tools.h)
- [src/validation.c](src/validation.c)
- [src/validation.h](src/validation.h)

</details>



This document provides a step-by-step guide for developers extending `r2mcp` with new tools. Tools are the core mechanism by which AI clients interact with radare2's binary analysis capabilities through the Model Context Protocol (MCP).

## Tool System Architecture

The `r2mcp` tool system uses a registration-based architecture where tools are defined in a `tool_specs[]` array and dispatched through the `tools_call()` function.

### Tool Request Flow

The following diagram illustrates the data flow from a client request to the radare2 core and back.

**Diagram: Tool Execution Pipeline**
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant EventLoop as "r2mcp_eventloop"
    participant ToolsCall as "tools_call"
    participant ToolFunc as "ToolHandler (func)"
    participant R2API as "r2mcp_cmd / r2mcp_cmdf"
    participant RCore as "RCore (libr)"
    
    Client->>EventLoop: "tools/call request"
    EventLoop->>ToolsCall: "Dispatch tool"
    ToolsCall->>ToolsCall: "tools_is_tool_allowed"
    ToolsCall->>ToolsCall: "check_supervisor_permission"
    ToolsCall->>ToolFunc: "Execute ToolHandler"
    ToolFunc->>R2API: "r2mcp_cmd / r2mcp_cmdf"
    R2API->>RCore: "r_core_cmd_str"
    RCore-->>R2API: "Command output"
    R2API-->>ToolFunc: "Result string"
    ToolFunc->>ToolFunc: "tool_cmd_response"
    ToolFunc-->>ToolsCall: "JSON-RPC response"
    ToolsCall-->>EventLoop: "Tool result"
    EventLoop-->>Client: "JSON-RPC response"
```
Sources: [src/tools.c:923-1012](), [src/r2api.inc.c:105-129]()

### Core Data Structures

The tool system is built around the `ToolSpec` structure and the `ToolHandler` function pointer type.

**ToolSpec Structure**
Each tool is defined by a `ToolSpec` entry:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `const char*` | Unique tool identifier used in JSON-RPC calls. |
| `description` | `const char*` | Human-readable description for the LLM. |
| `schema_json` | `const char*` | JSON Schema string for parameter validation. |
| `modes` | `int (ToolMode)` | Bitmask of allowed operational modes. |
| `func` | `ToolHandler` | Function pointer to the C implementation. |

**ToolHandler Type**
Tool implementation functions must follow this signature defined in `src/tools.h`:
`typedef char *(*ToolHandler)(ServerState *ss, RJson *args);`

Sources: [src/tools.h:18-26](), [src/tools.c:13-16]()

### Tool Registration Registry

Tools are registered in the global `tool_specs[]` array. The dispatcher iterates this array to find matching tools and to generate the tool catalog for the client.

**Diagram: Tool Registry Organization**
```mermaid
graph LR
    subgraph "tool_specs Array [src/tools.c]"
        direction TB
        spec1["ToolSpec[0]: open_file"]
        spec2["ToolSpec[1]: run_command"]
        spec3["ToolSpec[2]: list_functions"]
        specN["..."]
        specNull["NULL terminator"]
        
        spec1 --> spec2
        spec2 --> spec3
        spec3 --> specN
        specN --> specNull
    end
    
    subgraph "ToolSpec Fields"
        name["name: const char*"]
        desc["description: const char*"]
        schema["schema_json: const char*"]
        modes["modes: ToolMode bitmask"]
        func["func: ToolHandler"]
    end
    
    spec3 -.-> name
    spec3 -.-> desc
    spec3 -.-> schema
    spec3 -.-> modes
    spec3 -.-> func
```
Sources: [src/tools.c:1013-1050](), [src/tools.h:28]()

## Step-by-Step: Adding a New Tool

### Step 1: Implement the Tool Function

Create a static function with the `ToolHandler` signature. Use the provided validation helpers to safely extract arguments.

**Example: Implementation Pattern**
```c
static char *tool_my_new_tool(ServerState *ss, RJson *args) {
    const char *addr;
    // Use validation helpers from validation.c
    if (!validate_required_string_param (args, "address", &addr)) {
        return jsonrpc_error_missing_param ("address");
    }
    
    // Execute r2 command via r2api.inc.c wrappers
    char *res = r2mcp_cmdf (ss, "pdf @ %s", addr);
    
    // Wrap in JSON response using tools.c helper
    return tool_cmd_response (res); 
}
```
Sources: [src/tools.c:21-39](), [src/validation.c:7-14]()

### Step 2: Register in tool_specs Array

Add an entry to the `tool_specs[]` array in `src/tools.c`. Ensure you select the correct `ToolMode` flags.

**Mode Flags (`ToolMode` enum):**
| Flag | Value | Description |
|------|-------|-------------|
| `TOOL_MODE_MINI` | `1 << 0` | Available in minimal mode (`-m`). |
| `TOOL_MODE_HTTP` | `1 << 1` | Available in HTTP client mode. |
| `TOOL_MODE_NORMAL` | `1 << 2` | Available in standard local mode. |
| `TOOL_MODE_RO` | `1 << 3` | Safe for read-only sessions. |

Sources: [src/tools.h:6-13](), [src/tools.c:1013-1050]()

### Step 3: Argument Validation

The system automatically validates incoming JSON-RPC parameters against the `schema_json` provided in the `ToolSpec` using `validate_arguments()` before the tool function is even called.

Sources: [src/validation.c:132-196](), [src/tools.c:943-947]()

## Helper Functions and Utilities

### Parameter Extraction
- `validate_required_string_param`: Extracts a string and returns `true` if found. [src/tools.c:21-28]()
- `r_json_get_str`: Low-level JSON string extraction. [src/tools.c:22]()
- `r_json_get_num`: Low-level JSON number extraction.

### Response Formatting
- `tool_cmd_response(char *res)`: Wraps raw text in a JSON-RPC "text" content block and **frees** the input string `res`. [src/tools.c:35-39]()
- `jsonrpc_tooltext_response(const char *text)`: Creates the JSON structure for a tool response. [src/jsonrpc.c]()

### Command Execution
- `r2mcp_cmd(ServerState *ss, const char *cmd)`: Executes a command string. [src/r2api.inc.c:105-114]()
- `r2mcp_cmdf(ServerState *ss, const char *fmt, ...)`: Formats and executes a command. [src/r2api.inc.c:116-129]()

## Security and Filtering

When implementing tools, be aware of the built-in security filters:

1.  **Whitelist/Blacklist**: Tools are checked against `ss->enabled_tools` and `ss->disabled_tools`. [src/tools.c:48-76]()
2.  **Mode Filtering**: `tool_matches_mode` ensures a tool isn't run in an incompatible environment (e.g., a mutation tool in `TOOL_MODE_RO`). [src/tools.c:111-113]()
3.  **Command Sanitization**: `r2mcp_cmd` and `r2mcp_cmdf` apply internal filtering to prevent certain types of command injection. [src/r2api.inc.c:105-129]()

**Diagram: Security Check Sequence**
```mermaid
graph TD
    A["tools_call(tool_name)"] --> B{"tools_is_tool_allowed?"}
    B --> C{"tool_allowed_by_runtime_flags"}
    C --> D{"tool_allowed_by_whitelist"}
    D --> E{"tool_not_disabled (blacklist)"}
    E --> F{"tool_matches_mode"}
    F --> G["Execute ToolHandler"]
```
Sources: [src/tools.c:130-154](), [src/tools.c:78-86]()

## Example: list_functions

The `list_functions` tool illustrates the standard pattern of using `r2mcp_cmd`, applying optional filters, and returning a formatted response.

```c
static char *tool_list_functions(ServerState *ss, RJson *tool_args) {
    // ... parameter extraction ...
    char *res = r2mcp_cmd (ss, "afl");
    // ... logic for analysis retry and filtering ...
    return tool_cmd_response (res);
}
```
Sources: [src/tools.c:304-340]()

---

# Page: Adding New Prompts

# Adding New Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/crackme_solver.r2ai.md](prompts/crackme_solver.r2ai.md)
- [prompts/document_function.r2ai.md](prompts/document_function.r2ai.md)
- [prompts/find_control_flow_path.r2ai.md](prompts/find_control_flow_path.r2ai.md)
- [prompts/find_crypto_material.r2ai.md](prompts/find_crypto_material.r2ai.md)
- [src/prompts.c](src/prompts.c)
- [src/prompts.h](src/prompts.h)

</details>



This document provides a practical guide for developers who want to create new prompts for the `r2mcp` prompt system. It covers the `.r2ai.md` file format, template syntax, deployment locations, and validation procedures. For architectural details about how prompts are loaded and rendered, see **5.1 Prompt Architecture**. For information about existing prompts, see **5.4 Available Prompts**.

## Purpose and Scope

Adding new prompts to `r2mcp` involves creating `.r2ai.md` files that follow a specific format with YAML-like frontmatter and markdown content. The prompt system automatically discovers these files from designated directories and makes them available to AI clients through the MCP protocol. This guide walks through the file format specification, template syntax, deployment procedures, and validation steps.

## File Format Specification

Prompts are defined in `.r2ai.md` files with a structured format consisting of frontmatter metadata and content. The parser expects a specific structure to correctly load prompts into the registry.

### Basic Structure

The `.r2ai.md` file format follows this pattern:

```markdown
---
description: 'Brief description of the prompt'
args:
  - name: arg_name
    description: 'What this argument does'
    required: true
user_template: |
  Optional template that expands with {arg_name}
---
System prompt content goes here.
This is what gets sent as the system message.
```

**Sources:** [src/prompts.c:209-245]()

### Frontmatter Parsing

The frontmatter section is delimited by `---` markers and contains key-value pairs. The parser extracts three main types of information:

| Field | Type | Description | Required |
|-------|------|-------------|----------|
| `description` | string | Human-readable description of the prompt's purpose | Yes |
| `args` | list | Array of argument specifications | Optional |
| `user_template` | multiline string | Template for user message with argument placeholders | Optional |

The parser in `parse_frontmatter_field` handles multi-line values (indicated by the `|` character) for `user_template` and nested structures like the `args` list via `parse_args_block`.

**Sources:** [src/prompts.c:140-179](), [src/prompts.c:181-207]()

### Argument Specification

Arguments are defined in a YAML-style list format:

```yaml
args:
  - name: file_path
    description: 'Path to the file to analyze'
    required: false
  - name: goal
    description: 'What success looks like'
    required: false
```

Each argument entry must contain:
- `name`: The argument identifier used in templates (e.g., `{file_path}`)
- `description`: Explanation of what the argument is for
- `required`: Boolean string (`"true"` or `"false"`) indicating if the argument must be provided

The parser creates `ParsedArg` structures from these definitions, which are then converted to `PromptArg` entries in the final `PromptSpec`.

**Sources:** [src/prompts.c:6-10](), [src/prompts.c:120-138](), [src/prompts.c:140-179]()

## Prompt Discovery and Loading

The system automatically discovers and loads prompts from specified directories during initialization.

### System to Code Mapping: Discovery

The following diagram maps the logical discovery process to the C functions and structures in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space (Process)"
        INIT["Initialize Registry"]
        FIND["Find Files"]
        LOAD["Load Markdown"]
        MAP["Map to MCP"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        PRI["prompts_registry_init()"]
        PRD["ServerState->prompts_dir"]
        PRS["parse_r2ai_md()"]
        PSP["PromptSpec struct"]
        PREG["PromptRegistry struct"]
    end
    
    INIT --> PRI
    PRI --> PRD
    PRD --> FIND
    FIND --> PRS
    PRS --> LOAD
    LOAD --> PSP
    PSP --> MAP
    MAP --> PREG

    style PRI stroke-dasharray: 5 5
    style PRS stroke-dasharray: 5 5
```

**Sources:** [src/prompts.c:251-314](), [src/prompts.h:12-20]()

### Directory Search Order

The system searches directories in sequence:

1. **Custom Directory**: Defined in `ServerState->prompts_dir` (often set via environment or CLI).
2. **Default Fallbacks**: If no directory is specified, it defaults to `./prompts` and `~/.config/r2ai/prompts`.

The system uses `r_file_home` to expand tilde paths and `r_str_split_duplist` to handle colon-separated path lists.

**Sources:** [src/prompts.c:262-281]()

### File Name Convention

Files must have the `.r2ai.md` extension. The prompt name is derived from the filename by removing the `.r2ai.md` suffix.

- File: `crackme_solver.r2ai.md`
- Prompt name: `crackme_solver`

**Sources:** [src/prompts.c:222-226]()

## Template Expansion System

The prompt system supports a template language for dynamic content generation based on provided arguments via `expand_template`.

### Variable Substitution and Conditionals

The template system supports variable substitution and conditional inclusion with `{if variable}...{else}...{/if}` syntax.

```mermaid
graph TD
    subgraph "Logic Flow: expand_template()"
        INPUT["Template String + RJson* arguments"]
        SCAN["Scan for '{'"]
        IF_CHECK{"is '{if '?"}
        VAR_CHECK{"is '{variable}'?"}
        JSON_GET["r_json_get_str()"]
        APPEND["r_strbuf_append()"]
    end

    INPUT --> SCAN
    SCAN --> IF_CHECK
    IF_CHECK -- "Yes" --> JSON_GET
    IF_CHECK -- "No" --> VAR_CHECK
    VAR_CHECK -- "Yes" --> JSON_GET
    JSON_GET --> APPEND
```

**Sources:** [src/prompts.c:35-94]()

### Message Structure Generation

Prompts are rendered into JSON-RPC message structures using `render_loaded`.

1. **System Message**: Contains the markdown content following the frontmatter.
2. **User Message**: Generated if `user_template` is present and expanded.

The output is a JSON string containing a `messages` array, compatible with the MCP `prompts/get` response.

**Sources:** [src/prompts.c:20-33](), [src/prompts.c:96-118]()

## Step-by-Step Implementation Guide

### Step 1: Create the Prompt File
Create a file like `prompts/my_analysis.r2ai.md`.

### Step 2: Define Frontmatter
Define the metadata and arguments.
```markdown
---
description: 'Analyze a function for specific patterns'
args:
  - name: address
    description: 'Target address'
    required: true
user_template: |
  Analyze the function at {address}.
---
```
**Sources:** [prompts/document_function.r2ai.md:1-12]()

### Step 3: Write System Content
Provide instructions for the LLM.
```markdown
You are an expert reverse engineer. Use 'pdf' and 'pdc' to analyze the provided address.
```
**Sources:** [prompts/document_function.r2ai.md:17-20]()

## Registry Integration Details

The `PromptRegistry` maintains a list of `PromptSpec` objects.

| Code Entity | Role |
| :--- | :--- |
| `ParsedPrompt` | Intermediate structure used during file parsing [src/prompts.c:12-18]() |
| `PromptSpec` | Public structure representing a prompt in the MCP registry [src/prompts.h:12-20]() |
| `render_loaded` | Function assigned to `spec->render` to handle template expansion [src/prompts.c:96-118]() |
| `prompts_get_json` | Top-level API to retrieve a rendered prompt by name [src/prompts.h:30]() |

**Sources:** [src/prompts.c:120-138](), [src/prompts.h:6-20]()

## Example: Crackme Solver Prompt
The `crackme_solver.r2ai.md` demonstrates complex argument usage and user templates.

```markdown
---
description: 'Plan and solve a crackme using radare2 with minimal, targeted steps'
args:
  - name: file_path
    description: 'Absolute path to target binary'
    required: false
user_template: |
  Task: {goal}.
  {if file_path}Open file: {file_path} (use tools/call open_file).{/if}
---
You are an expert reverse engineer using radare2 via r2mcp.
...
```

**Sources:** [prompts/crackme_solver.r2ai.md:1-20]()

---

# Page: Testing and Debugging

# Testing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [INSTALL.md](INSTALL.md)
- [Makefile](Makefile)
- [dist/scripts/indent.pl](dist/scripts/indent.pl)
- [dist/scripts/indent.py](dist/scripts/indent.py)
- [src/config.h.acr](src/config.h.acr)
- [src/dsltest.c](src/dsltest.c)
- [src/plugin.c](src/plugin.c)
- [test.sh](test.sh)
- [test2.sh](test2.sh)

</details>



## Purpose and Scope

This document covers testing methodologies and debugging techniques for `r2mcp`. It focuses on the Domain-Specific Language (DSL) testing framework, automated shell-based test suites, integration testing strategies, and debugging tools available to developers. For information about adding new tools and extending functionality, see [Adding New Tools](). For code organization and contribution guidelines, see [Code Organization]().

---

## DSL Testing Framework

`r2mcp` provides a lightweight Domain-Specific Language (DSL) for automated testing of tools via command-line invocation. This framework enables rapid testing of tool sequences without requiring a full MCP client setup or complex JSON-RPC handshakes.

### DSL Grammar and Syntax

The DSL grammar is minimal to support quick test authoring:

```
program := stmt (';' stmt)*
stmt := TOOLNAME (WS key=val)*
```

Values can be:
- Quoted strings: `file_path="/bin/ls"` [src/dsltest.c:50-62]()
- Boolean literals: `only_named=true` [src/dsltest.c:76-77]()
- Integer literals: `level=2` [src/dsltest.c:79-95]()

**Example DSL script:**
```
open_file file_path="/bin/ls"; list_functions only_named=true; close_file
```

### DSL Parser Implementation

The `run_statement()` function [src/dsltest.c:14-155]() tokenizes the input and builds a JSON object to pass to the tool execution engine.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        CMD["DSL Command: 'open_file file_path=/bin/ls'"]
    end

    subgraph "Code Entity Space"
        FUNC_RUN["run_statement() in src/dsltest.c"]
        STR_TRIM["r_str_trim()"]
        JSON_PARSE["r_json_parse()"]
        TOOL_CALL["tools_call() in src/tools.c"]
        R_CONS["r_cons_printf()"]
    end

    CMD --> FUNC_RUN
    FUNC_RUN --> STR_TRIM
    FUNC_RUN -- "Extract key=val" --> JSON_PARSE
    JSON_PARSE -- "RJson* args" --> TOOL_CALL
    TOOL_CALL -- "char* res" --> R_CONS
```
**DSL Execution Flow**

1. **Tokenization**: Extracts the tool name by searching for the first whitespace [src/dsltest.c:19-27]().
2. **Type Detection**: Distinguishes between bare booleans/integers and strings to generate valid JSON types [src/dsltest.c:75-95]().
3. **Tool Invocation**: Calls `tools_call()` [src/dsltest.c:120](), which is the same entry point used by the JSON-RPC server.
4. **Result Formatting**: If running within a radare2 session (via `RCore*`), it extracts the `text` field from the JSON response and prints it to the console using `r_cons_printf()` [src/dsltest.c:125-134]().

**Sources:** [src/dsltest.c:1-178](), [src/plugin.c:38-41]()

---

## Automated Test Suites

The repository includes two primary shell scripts for automated verification: `test.sh` and `test2.sh`.

### Smoke Testing (test.sh)

`test.sh` performs high-level sanity checks on the build and basic tool functionality.

- **Tool Listing**: Verifies `r2mcp -t` lists available tools [test.sh:9-10]().
- **DSL Sequences**: Executes sequences like `open_file`, `show_headers`, and `close_file` [test.sh:12-16]().
- **State Enforcement**: Validates that tools correctly error out if `open_file` hasn't been called first [test.sh:18-27]().

### Dynamic Fuzzing and Protocol Testing (test2.sh)

`test2.sh` is a sophisticated test runner that performs dynamic schema-based testing.

1. **Catalog Fetching**: It uses `tools/list` to fetch the full tool catalog, handling pagination via `nextCursor` [test2.sh:70-96]().
2. **Case Generation**: Using `jq`, it generates test cases for every tool based on its `inputSchema` [test2.sh:98-188]().
3. **Injection Testing**: It injects markers like `__R2MCP_INJECTED__` into string parameters to ensure command injection is prevented [test2.sh:105](), [test2.sh:176-180]().
4. **Type Validation**: It generates "wrong-type" cases (e.g., passing an integer where a string is expected) to verify server-side validation [test2.sh:164-168]().

**Sources:** [test.sh:1-30](), [test2.sh:1-235]()

---

## Manual Testing and Debugging

### Logging System

`r2mcp` captures radare2's internal logs and redirects them to `stderr` to avoid corrupting the `stdout` JSON-RPC stream.

- **Verbose Mode**: Running with `-V` increases the log level, which is useful for seeing the raw `r2` commands being executed.
- **Plugin Logging**: When running as a core plugin, it uses `R_LOG_ORIGIN "core.r2mcp"` for standard radare2 logging [src/plugin.c:3]().

### Plugin Mode Debugging

Testing `r2mcp` as a radare2 plugin allows for interactive debugging within a live `r2` session.

```mermaid
flowchart LR
    subgraph "radare2 Process"
        R2_CMD["RCore Command Prompt"]
        PLUGIN["r_core_plugin_r2mcp in src/plugin.c"]
        SS["ServerState (data->ss)"]
        DSL_RUN["r2mcp_run_dsl_tests()"]
    end

    R2_CMD -- "r2mcp open_file..." --> PLUGIN
    PLUGIN -- "Initialize if needed" --> SS
    PLUGIN --> DSL_RUN
```
**Plugin Debugging Architecture**

1. **Initialization**: The plugin initializes a `ServerState` on the first call, linking it to the current `RCore` session [src/plugin.c:27-33]().
2. **Command Dispatch**: Commands prefixed with `r2mcp` are routed to the DSL runner [src/plugin.c:38]().
3. **Tool Table**: Running `r2mcp` without arguments calls `tools_print_table()` to show all registered tools and their descriptions [src/plugin.c:35-36]().

**Sources:** [src/plugin.c:15-74](), [src/dsltest.c:142-152]()

### CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) ensures cross-platform stability.

- **Multi-Platform**: Builds and tests on Ubuntu, macOS (x86_64/arm64), and Windows [ci.yml:19-136]().
- **Build Systems**: Validates both `configure/make` and `meson/ninja` build paths [ci.yml:76-94]().
- **Test Execution**: Automatically runs `make test` on every pull request [ci.yml:61-62]().

**Sources:** [.github/workflows/ci.yml:1-136](), [Makefile:7-9]()

---

## Debugging Tips

| Scenario | Recommended Tool/Approach |
| :--- | :--- |
| **Protocol Issues** | Use `test2.sh` to generate raw JSON-RPC sequences and inspect the output [test2.sh:56-62](). |
| **Tool Logic Errors** | Use the DSL runner (`r2mcp -T '...'`) to isolate the tool without MCP overhead [test.sh:13](). |
| **Memory Leaks** | Run with AddressSanitizer via `make asan` [Makefile:1](). Note that `test2.sh` disables leak detection for certain environments [test2.sh:60](). |
| **Formatting** | Use `make format` to run `clang-format-radare2` across the source tree [Makefile:11-12](). |
| **Windows Build** | Use the Meson setup with `r2_prefix` pointed to the extracted radare2 zip [ci.yml:177-186](). |

**Sources:** [Makefile:1-21](), [test2.sh:60](), [ci.yml:185-186]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/path.inc.c](src/path.inc.c)
- [src/r2api.inc.c](src/r2api.inc.c)
- [src/r2mcp.c](src/r2mcp.c)
- [src/r2mcp.h](src/r2mcp.h)
- [src/tools.c](src/tools.c)

</details>



This page provides a comprehensive reference for codebase-specific terms, jargon, and architectural concepts used within the `r2mcp` project. It serves as a technical bridge for engineers to map high-level Model Context Protocol (MCP) concepts to specific radare2 implementations.

## Core System Concepts

### MCP (Model Context Protocol)
A standardized protocol that allows AI models (like Claude or GitHub Copilot) to interact with external tools and data sources. `r2mcp` implements the server-side of this protocol, exposing radare2's reverse engineering capabilities as MCP Tools, Prompts, and Resources [README.md:1-22]().

### ServerState
The central singleton structure that manages the lifecycle, configuration, and state of the MCP server. It coordinates between the JSON-RPC event loop and the radare2 core.

| Field | Type | Description |
| :--- | :--- | :--- |
| `rstate` | `RadareState` | Contains the active `RCore` instance and file status [src/r2mcp.h:35-84](). |
| `http_mode` | `bool` | If true, commands are sent via `r2pipe` HTTP instead of native C APIs [src/r2mcp.h:48](). |
| `readonly_mode` | `bool` | Restricts execution to non-mutating tools [src/r2mcp.h:46](). |
| `sandbox` | `char*` | Optional path prefix to restrict `open_file` operations [src/r2mcp.h:54](). |
| `enabled_tools` | `RList*` | A whitelist of tools allowed for the current session [src/r2mcp.h:71-76](). |

**Sources:** [src/r2mcp.h:29-84](), [src/r2mcp.c:106-117]()

### ToolMode
A bitmask used to filter which tools are available based on the server's current operational state.

*   `TOOL_MODE_NORMAL`: Standard local execution.
*   `TOOL_MODE_RO`: Read-only mode, hides tools that modify the binary or state.
*   `TOOL_MODE_HTTP`: Tools compatible with remote r2pipe sessions.
*   `TOOL_MODE_FRIDA`: Tools specifically for the `frida://` instrumentation backend.
*   `TOOL_MODE_MINI`: A reduced set of tools for minimal context environments.

**Sources:** [src/tools.c:88-109](), [src/tools.h:11-20]()

## Radare2 Integration Terms

### RCore
The primary object in radare2 that holds the state of a session, including loaded binaries, configuration (`RConfig`), and analysis data. In `r2mcp`, this is initialized via `r_core_new()` and wrapped in the `RadareState` struct [src/r2mcp.h:30-33](), [src/r2mcp.c:107-113]().

### Sandbox Grain
A security feature in radare2 that restricts what the core can do (e.g., preventing network access or filesystem writes). `r2mcp` calculates an "effective grain" based on the mode (e.g., `exec,socket` for local vs `exec,network` for HTTP) [src/r2mcp.c:28-33]().

### Command Filtering
A security mechanism that sanitizes input before passing it to `r_core_cmd_str`. It prevents command injection by blocking characters like `|`, `>`, or backticks (`` ` ``) and preventing shell escapes with `!` [src/r2api.inc.c:74-96]().

## Architectural Data Flow

The following diagram illustrates how an incoming JSON-RPC request is transformed into a radare2 command and how the state is managed.

### Request to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        User["'Analyze this function'"]
    end

    subgraph "Code Entity Space (r2mcp)"
        JSON["JSON-RPC Request"]
        Dispatch["r2mcp_eventloop()"]
        ToolRegistry["tool_specs[]"]
        Validation["validate_required_string_param()"]
        Execution["r2mcp_cmd()"]
        Filtering["r2_cmd_filter()"]
        R2Core["r_core_cmd_str()"]
    end

    User --> JSON
    JSON --> Dispatch
    Dispatch -- "Match Name" --> ToolRegistry
    ToolRegistry -- "Check Args" --> Validation
    Validation -- "Safe Cmd" --> Execution
    Execution -- "Sanitize" --> Filtering
    Filtering -- "Native Call" --> R2Core
```
**Sources:** [src/r2mcp.c:91](), [src/r2mcp.c:131-159](), [src/tools.c:11-28](), [src/r2api.inc.c:74-96]()

## Security and Protocol Terms

### Log Draining
The process of capturing internal radare2 log messages (INFO, WARN, ERROR) during a tool's execution and appending them to the JSON-RPC response within `<log>` tags. This provides the AI model with context about why a command might have failed [src/r2api.inc.c:57-64](), [src/r2mcp.c:153-157]().

### Path Traversal Prevention
A check performed during `open_file` to ensure paths do not contain `..` segments and stay within the defined `ServerState->sandbox` directory using `realpath` resolution [src/path.inc.c:9-21](), [src/path.inc.c:93-104]().

### Capability Negotiation
During the `initialize` method, the client and server exchange capabilities. `r2mcp` checks these via `check_capabilities` to ensure the client supports features like `sampling` or `prompts` before attempting to use them [src/r2mcp.c:187-226]().

### System Component Relationship
```mermaid
graph LR
    subgraph "External"
        Client["MCP Client (Claude/Zed)"]
        Supervisor["r2mcp-svc (Optional)"]
    end

    subgraph "r2mcp Server Process"
        SS["ServerState (Global Context)"]
        RB["ReadBuffer (JSON Fragmenter)"]
        RPC["jsonrpc_handler"]
        Tools["Tool Execution Pipeline"]
    end

    subgraph "Radare2 Ecosystem"
        Core["RCore (Native APIs)"]
        Pipe["r2pipe (HTTP/Pipe)"]
    end

    Client -- "stdin (JSON-RPC)" --> RB
    RB --> RPC
    RPC -- "Uses" --> SS
    RPC -- "Triggers" --> Tools
    Tools -- "Native Mode" --> Core
    Tools -- "HTTP Mode" --> Pipe
    Tools -- "Pre-approval" --> Supervisor
```
**Sources:** [src/r2mcp.h:35-84](), [src/r2mcp.c:91](), [src/r2mcp.c:131-140](), [src/r2api.inc.c:100-109]()

## Abbreviations Reference

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol | The communication standard used. |
| **r2** | radare2 | The underlying reverse engineering framework. |
| **ss** | ServerState | Variable name usually referring to the global state pointer. |
| **pj** | Print JSON | Refers to the radare2 `PJ` (Print JSON) utility used for building responses [src/r2mcp.c:240-248](). |
| **DSL** | Domain Specific Language | A custom syntax used for automated testing of tool calls [src/r2mcp.h:110-114](). |
| **rstate** | RadareState | The sub-structure within `ServerState` managing the `RCore` [src/r2mcp.h:29-33](). |

**Sources:** [src/r2mcp.h:1-118](), [src/r2mcp.c:240-248]()