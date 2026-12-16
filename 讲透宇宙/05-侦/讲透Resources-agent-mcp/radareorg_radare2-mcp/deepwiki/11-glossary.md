<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 11 Glossary · fetched 2026-11-16 -->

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