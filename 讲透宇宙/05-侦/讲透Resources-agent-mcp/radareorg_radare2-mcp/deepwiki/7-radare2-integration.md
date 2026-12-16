<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 7 Radare2 Integration · fetched 2026-11-16 -->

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

