<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ida-mcp-rs · page 5 Tool System · fetched 2026-11-16 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOLS.md](docs/TOOLS.md)
- [src/server/requests.rs](src/server/requests.rs)
- [src/tool_registry.rs](src/tool_registry.rs)

</details>



## Purpose and Scope

This document describes ida-mcp's tool system, which provides 60+ tools organized into 12 categories for interacting with IDA Pro. The tool system includes:

- The `TOOL_REGISTRY` static registry containing all tool metadata.
- Tool discovery mechanisms (`tool_catalog`, `tool_help`).
- Request structures with JSON Schema validation.
- Integration with the server's routing and execution layers.

For information about how tools are routed and executed, see [Server Implementation](#3.2). For details on specific operational modes, see [Operational Modes](#7).

Sources: [src/tool_registry.rs:1-979](), [docs/TOOLS.md:1-175]()

## Tool Registry Architecture

The tool system is built around a static registry defined in `TOOL_REGISTRY`, which contains metadata for all available tools. This design allows for dynamic tool discovery without requiring code generation or reflection.

### Core Data Structures

Tool Registry Entity Relationship
```mermaid
classDiagram
    class TOOL_REGISTRY {
        &[ToolInfo] static
        +all_tools() Iterator~ToolInfo~
        +get_tool(name) Option~ToolInfo~
        +search_tools(query, limit) Vec
    }
    
    class ToolInfo {
        +name: &str
        +category: ToolCategory
        +short_desc: &str
        +full_desc: &str
        +example: &str
        +default: bool
        +keywords: &[&str]
    }
    
    class ToolCategory {
        <<enumeration>>
        Core
        Functions
        Disassembly
        Decompile
        Xrefs
        ControlFlow
        Memory
        Search
        Metadata
        Types
        Editing
        Scripting
        +as_str() &str
        +description() &str
    }
    
    TOOL_REGISTRY "1" *-- "60+" ToolInfo
    ToolInfo "1" --> "1" ToolCategory
```

The `ToolInfo` structure [src/tool_registry.rs:127-142]() captures all metadata needed for tool discovery and documentation:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `&'static str` | Unique tool identifier (e.g., `"list_functions"`) |
| `category` | `ToolCategory` | Category enum for grouping |
| `short_desc` | `&'static str` | One-line description (<100 chars) for catalog results |
| `full_desc` | `&'static str` | Complete documentation with usage details |
| `example` | `&'static str` | JSON example invocation |
| `default` | `bool` | Whether included in core toolset |
| `keywords` | `&'static [&'static str]` | Keywords for semantic search |

The `ToolCategory` enum [src/tool_registry.rs:10-41]() defines 12 categories, each with a description accessible via `description()` method [src/tool_registry.rs:63-80](). Categories support flexible string parsing with normalization (e.g., `"control_flow"`, `"controlflow"`, and `"cfg"` all map to `ControlFlow`) [src/tool_registry.rs:102-125]().

Sources: [src/tool_registry.rs:10-142](), [src/tool_registry.rs:866-884]()

## Tool Categories

The 60+ tools are organized into 12 categories based on their functionality:

| Category | Count | Description | Key Tools |
|----------|-------|-------------|-----------|
| **Core** | 12 | Database open/close and discovery | `open_idb`, `open_dsc`, `tool_catalog`, `tool_help`, `close_idb` |
| **Functions** | 6 | List, search, and resolve functions | `list_functions`, `resolve_function`, `function_at` |
| **Disassembly** | 3 | Disassemble code at addresses | `disasm`, `disasm_by_name`, `disasm_function_at` |
| **Decompile** | 2 | Decompile to pseudocode (requires Hex-Rays) | `decompile`, `pseudocode_at` |
| **Xrefs** | 5 | Cross-reference analysis | `xrefs_to`, `xrefs_from`, `xrefs_to_string` |
| **ControlFlow** | 5 | Basic blocks, call graphs | `callgraph`, `callers`, `callees`, `find_paths` |
| **Memory** | 8 | Read bytes, strings, and data | `get_bytes`, `get_string`, `get_u32`, `get_u64` |
| **Search** | 7 | Search for bytes, strings, patterns | `find_string`, `find_bytes`, `strings`, `find_insns` |
| **Metadata** | 8 | Database info, segments, imports | `segments`, `imports`, `exports`, `addr_info` |
| **Types** | 11 | Types, structs, stack variables | `structs`, `struct_info`, `apply_types`, `stack_frame` |
| **Editing** | 5 | Patching and renaming | `patch`, `rename`, `set_comments`, `patch_asm` |
| **Scripting** | 1 | Execute Python scripts | `run_script` (full IDAPython access) |

### Category Distribution Diagram

```mermaid
graph TB
    subgraph "Core Tools (12)"
        open_idb["open_idb"]
        open_dsc["open_dsc"]
        close_idb["close_idb"]
        tool_catalog["tool_catalog"]
        tool_help["tool_help"]
        task_status["task_status"]
        idb_meta["idb_meta"]
        analysis_status["analysis_status"]
        load_debug_info["load_debug_info"]
        recent_ops["recent_operations"]
    end
    
    subgraph "Analysis Tools (22)"
        list_functions["list_functions"]
        resolve_function["resolve_function"]
        disasm["disasm"]
        decompile["decompile"]
        xrefs_to["xrefs_to"]
        xrefs_from["xrefs_from"]
        callgraph["callgraph"]
        basic_blocks["basic_blocks"]
    end
    
    subgraph "Data Access Tools (15)"
        get_bytes["get_bytes"]
        get_string["get_string"]
        find_string["find_string"]
        strings["strings"]
        segments["segments"]
        imports["imports"]
        exports["exports"]
    end
    
    subgraph "Type System Tools (11)"
        structs["structs"]
        struct_info["struct_info"]
        apply_types["apply_types"]
        stack_frame["stack_frame"]
        declare_type["declare_type"]
    end
    
    subgraph "Editing Tools (5)"
        patch["patch"]
        rename["rename"]
        set_comments["set_comments"]
        lumina_apply["lumina_apply"]
    end
    
    subgraph "Scripting Tools (1)"
        run_script["run_script<br/>(IDAPython)"]
    end
```

The **Core** category tools are marked with `default: true` [src/tool_registry.rs:147-256](), making them immediately available to clients. Non-core tools must be discovered via `tool_catalog`.

Sources: [src/tool_registry.rs:145-864](), [docs/TOOLS.md:17-168]()

## Tool Discovery Workflow

The tool system supports a three-stage discovery workflow designed for AI agents:

```mermaid
sequenceDiagram
    participant Client as "AI Agent Client"
    participant List as "tools/list"
    participant Catalog as "tool_catalog"
    participant Help as "tool_help"
    participant Execute as "Tool Execution"
    
    Note over Client,Execute: Stage 1: Enumerate Available Tools
    Client->>List: tools/list
    List-->>Client: Full tool set names
    
    Note over Client,Execute: Stage 2: Semantic Discovery
    Client->>Catalog: tool_catalog(query="find callers")
    Note over Catalog: search_tools() in src/tool_registry.rs:886-950
    Note over Catalog: Score by keyword match:<br/>name=10, desc=5, keyword=3
    Catalog-->>Client: Top results:<br/>- callers (score 13)<br/>- callgraph (score 8)<br/>- xrefs_to (score 5)
    
    Note over Client,Execute: Stage 3: Get Full Documentation
    Client->>Help: tool_help(name="callers")
    Help-->>Client: Full ToolInfo:<br/>- description<br/>- parameter schema<br/>- example JSON
    
    Note over Client,Execute: Stage 4: Execute Tool
    Client->>Execute: tools/call(name="callers", arguments={...})
    Execute-->>Client: Result
```

### Discovery Mechanisms

**1. `tools/list`** - Returns the full tool set names (currently 73 tools) for clients that register tools at connection time [docs/TOOLS.md:8]().

**2. `tool_catalog(query, category?, limit?)`** - Semantic search using the `search_tools()` function [src/tool_registry.rs:886-950](). The scoring algorithm:
   - Name match: +10 points per query word [src/tool_registry.rs:911-917]()
   - Description match: +5 points per query word [src/tool_registry.rs:926-932]()
   - Keyword match: +3 points per query word [src/tool_registry.rs:918-925]()
   - Category match: +2 points per query word [src/tool_registry.rs:934-940]()

**3. `tool_help(name)`** - Returns complete `ToolInfo` for a specific tool, including full documentation and parameter schema [docs/TOOLS.md:10]().

Sources: [src/tool_registry.rs:886-950](), [docs/TOOLS.md:6-11]()

## Request Processing Pipeline

Tools are invoked via the MCP protocol's `tools/call` endpoint, which routes through the server implementation to appropriate handlers.

### Request Structure Patterns

The 40+ request structures in `src/server/requests.rs` follow consistent patterns:

**Address Resolution**: Many tools accept flexible address inputs. For example, `AddrInfoRequest` [src/server/requests.rs:189-193]() aliases `address` to `ea`, `addr`, and `addresses`.

**Pagination**: List operations like `ListFunctionsRequest` [src/server/requests.rs:149-163]() support `offset` and `limit` (default 100, max 10000).

**Auto-Analysis**: `OpenIdbRequest` [src/server/requests.rs:9-49]() includes an `auto_analyse` flag and `timeout_secs` to control initial analysis behavior.

### JSON Schema Validation

Request structures derive `JsonSchema` [src/server/requests.rs:5]() to provide type information and constraints (like ranges) to clients. For example, `ListFunctionsRequest.limit` is constrained to `min = 0, max = 10000` [src/server/requests.rs:155]().

Sources: [src/server/requests.rs:1-193](), [docs/TOOLS.md:171-182]()

## Special Features

### run_script: IDAPython Access

The `run_script` tool [src/tool_registry.rs:848-863]() provides an escape hatch for operations not covered by structured tools, allowing execution of arbitrary Python code via IDAPython.

### dyld_shared_cache Support

The `open_dsc` tool [src/tool_registry.rs:166-178]() handles Apple's dyld_shared_cache files. Because these files are large, the operation can be routed to a background task, returning a `task_id` for polling via `task_status` [src/tool_registry.rs:234-245]().

### Background Task Management

Operations that exceed standard timeouts or involve heavy processing (like large binary analysis) use a task system.
- `analyze_funcs` can be run with `background: true` [src/server/requests.rs:166-180]().
- `task_status` allows monitoring these long-running operations [src/tool_registry.rs:234-245]().

Sources: [src/tool_registry.rs:166-245](), [src/server/requests.rs:166-180]()

## Tool Categories Reference

For a complete list of tools and their specific parameters, refer to the following child pages:
- [Tool Categories](#5.2) — Detailed breakdown of all 12 categories.
- [Request and Response Structures](#5.3) — Technical definitions of parameter structs.
- [Special Features](#5.5) — Deep dive into DSC and Scripting capabilities.

Sources: [docs/TOOLS.md:19-168](), [src/tool_registry.rs:145-864]()

---

