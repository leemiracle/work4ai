<!-- source: DeepWiki mcp.deepwiki.com · repo wonderwhy-er/DesktopCommanderMCP · page 4 Tool Reference · fetched 2026-11-19 -->

# Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/desktop-commander-default.mdc](rules/desktop-commander-default.mdc)
- [skills/desktop-commander-overview/SKILL.md](skills/desktop-commander-overview/SKILL.md)
- [src/server.ts](src/server.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)

</details>



This document provides comprehensive reference documentation for all tools exposed by Desktop Commander to Claude Desktop through the Model Context Protocol (MCP). These tools enable Claude to interact with the local operating system, including file operations, process management, text editing, and search capabilities.

For installation and configuration of these tools, see [Getting Started](#2). For understanding how these tools fit into the broader architecture, see [Architecture](#3). For specific implementation details and extending the tool system, see [Development Guide](#5).

## Tool Categories Overview

Desktop Commander exposes a suite of tools organized into 5 main categories. Each tool has a specific schema for parameters defined via Zod and provides structured responses back to Claude Desktop.

```mermaid
graph TB
    subgraph "Configuration Tools"
        get_config["get_config"]
        set_config_value["set_config_value"]
    end
    
    subgraph "Filesystem Tools"
        read_file["read_file"]
        read_multiple_files["read_multiple_files"]
        write_file["write_file"]
        write_pdf["write_pdf"]
        create_directory["create_directory"]
        list_directory["list_directory"]
        move_file["move_file"]
        get_file_info["get_file_info"]
    end
    
    subgraph "Terminal Tools"
        start_process["start_process"]
        read_process_output["read_process_output"]
        interact_with_process["interact_with_process"]
        force_terminate["force_terminate"]
        list_sessions["list_sessions"]
        list_processes["list_processes"]
        kill_process["kill_process"]
    end
    
    subgraph "Text Editing Tools"
        edit_block["edit_block"]
    end
    
    subgraph "Search Tools"
        start_search["start_search"]
        get_more_search_results["get_more_search_results"]
        stop_search["stop_search"]
        list_searches["list_searches"]
    end
    
    subgraph "Utility Tools"
        get_usage_stats["get_usage_stats"]
        give_feedback["give_feedback_to_desktop_commander"]
        get_prompts["get_prompts"]
        get_recent_tool_calls["get_recent_tool_calls"]
    end
    
    subgraph "Schema Definitions"
        schemas["src/tools/schemas.ts"]
    end
    
    subgraph "Server Logic"
        server["src/server.ts"]
    end
    
    schemas --> get_config
    schemas --> read_file
    schemas --> start_process
    schemas --> edit_block
    schemas --> start_search
    
    server --> get_config
    server --> read_file
    server --> start_process
    server --> edit_block
    server --> start_search
```

Sources: [src/server.ts:27-55](), [src/tools/schemas.ts:1-211]()

## Tool Execution Flow

The following diagram bridges the Natural Language requests from the user to the specific code entities responsible for execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        user_intent["'Search for text in src/'"]
        user_intent_2["'Run npm install'"]
    end
    
    subgraph "MCP Protocol Layer"
        call_req["CallToolRequestSchema"]
        list_req["ListToolsRequestSchema"]
    end
    
    subgraph "Code Entity Space (Server)"
        server_handler["server.setRequestHandler"]
        tool_dispatch["CallToolRequest handler logic"]
        validation["Zod validation (schemas.ts)"]
    end
    
    subgraph "Implementation Entities"
        config_impl["getConfig / setConfigValue<br/>src/tools/config.ts"]
        terminal_impl["StartProcessArgsSchema<br/>src/tools/schemas.ts"]
        search_impl["StartSearchArgsSchema<br/>src/tools/schemas.ts"]
        edit_impl["EditBlockArgsSchema<br/>src/tools/schemas.ts"]
    end
    
    user_intent --> call_req
    user_intent_2 --> call_req
    
    call_req --> server_handler
    server_handler --> validation
    validation --> tool_dispatch
    
    tool_dispatch --> config_impl
    tool_dispatch --> terminal_impl
    tool_dispatch --> search_impl
    tool_dispatch --> edit_impl
```

Sources: [src/server.ts:4-15](), [src/server.ts:27-55](), [src/tools/schemas.ts:1-211]()

## Configuration Tools

These tools manage Desktop Commander's runtime configuration and provide access to system settings. For details, see [Configuration Tools](#4.1).

### get_config
Retrieves the complete server configuration as JSON, including security settings, limits, and system information.
- **Schema**: `GetConfigArgsSchema` [src/tools/schemas.ts:4-8]()
- **Implementation**: `getConfig` [src/tools/config.js]() (imported in [src/server.ts:61-61]())

### set_config_value
Sets a specific configuration value by key.
- **Schema**: `SetConfigValueArgsSchema` [src/tools/schemas.ts:10-21]()
- **Implementation**: `setConfigValue` [src/tools/config.js]() (imported in [src/server.ts:61-61]())

Sources: [src/server.ts:61-61](), [src/tools/schemas.ts:4-21]()

## Filesystem Tools

These tools provide comprehensive file and directory operations with security controls. For details, see [Filesystem Tools](#4.2).

### read_file
Reads file contents with support for partial reading using offset and length parameters.
- **Schema**: `ReadFileArgsSchema` [src/tools/schemas.ts:56-68]()
- **Features**: Supports URLs, Excel sheets/ranges, and specific options for binary/structured formats.

### write_file / write_pdf
Writes or appends file contents. `write_pdf` supports markdown-to-PDF conversion and complex PDF operations like page insertion or deletion.
- **Schemas**: `WriteFileArgsSchema` [src/tools/schemas.ts:74-81](), `WritePdfArgsSchema` [src/tools/schemas.ts:99-120]()

### Directory Operations
Includes `create_directory` [src/tools/schemas.ts:122-124](), `list_directory` (with recursive depth support) [src/tools/schemas.ts:126-132](), `move_file` [src/tools/schemas.ts:134-137](), and `get_file_info` [src/tools/schemas.ts:139-141]().

Sources: [src/tools/schemas.ts:56-141](), [skills/desktop-commander-overview/SKILL.md:22-22]()

## Terminal Tools

Terminal tools enable process management and interactive command execution with persistent shell state. For details, see [Terminal Tools](#4.3).

### start_process
Starts new terminal processes. Required for long-running tasks, watchers, or REPLs.
- **Schema**: `StartProcessArgsSchema` [src/tools/schemas.ts:27-35]()

### interact_with_process
Sends input to running processes (PIDs) with support for waiting for specific prompts.
- **Schema**: `InteractWithProcessArgsSchema` [src/tools/schemas.ts:172-178]()

### Process Management
Includes `read_process_output` (with pagination/tailing) [src/tools/schemas.ts:37-43](), `force_terminate` [src/tools/schemas.ts:45-47](), `list_sessions` [src/tools/schemas.ts:49-49](), `list_processes` [src/tools/schemas.ts:24-24](), and `kill_process` [src/tools/schemas.ts:51-53]().

Sources: [src/tools/schemas.ts:22-53](), [src/tools/schemas.ts:172-178](), [skills/desktop-commander-overview/SKILL.md:14-17]()

## Text Editing Tools

### edit_block
Applies surgical text replacements to files. For details, see [Text Editing Tools](#4.4).
- **Schema**: `EditBlockArgsSchema` [src/tools/schemas.ts:148-169]()
- **Modes**: Supports either `old_string` + `new_string` replacement (with `expected_replacements` safety) or `range` + `content` rewrites for structured files.

Sources: [src/tools/schemas.ts:148-169](), [skills/desktop-commander-overview/SKILL.md:20-20]()

## Search Tools

Search tools provide streaming search capabilities using `ripgrep`. For details, see [Search Tools](#4.5).

### start_search
Initiates a search session for file names or content.
- **Schema**: `StartSearchArgsSchema` [src/tools/schemas.ts:194-206]()
- **Features**: Supports regex patterns, file patterns, context lines, and case sensitivity.

### Search Management
- `get_more_search_results`: Paginate through session results [src/tools/schemas.ts:208-212]().
- `stop_search`: Terminate a search session [src/tools/schemas.ts:214-216]().
- `list_searches`: List active search sessions [src/tools/schemas.ts:218-218]().

Sources: [src/tools/schemas.ts:194-218](), [skills/desktop-commander-overview/SKILL.md:24-24]()

## Utility Tools

| Tool | Purpose | Schema |
|------|---------|--------|
| `get_usage_stats` | Returns tool usage counts and platform info | `GetUsageStatsArgsSchema` [src/tools/schemas.ts:181-181]() |
| `give_feedback_to_desktop_commander` | Provides a mechanism for user feedback | `GiveFeedbackArgsSchema` [src/tools/schemas.ts:184-191]() |
| `get_prompts` | Retrieves specific system prompts | `GetPromptsArgsSchema` [src/tools/schemas.ts:221-226]() |
| `get_recent_tool_calls` | Lists historical tool execution data | `GetRecentToolCallsArgsSchema` [src/tools/schemas.ts:229-232]() |

Sources: [src/server.ts:62-64](), [src/tools/schemas.ts:181-232]()

---

