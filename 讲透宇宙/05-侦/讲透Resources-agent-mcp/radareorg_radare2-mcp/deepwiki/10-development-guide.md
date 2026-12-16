<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 10 Development Guide · fetched 2026-11-16 -->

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

