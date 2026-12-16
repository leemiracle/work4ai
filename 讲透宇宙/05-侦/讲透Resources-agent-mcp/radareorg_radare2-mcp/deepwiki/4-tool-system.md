<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 4 Tool System · fetched 2026-11-16 -->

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

