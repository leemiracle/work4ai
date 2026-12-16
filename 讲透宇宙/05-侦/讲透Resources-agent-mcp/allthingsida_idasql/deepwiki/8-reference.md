<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 8 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/idasql_agent.md](prompts/idasql_agent.md)

</details>



This page provides comprehensive reference documentation for IDASQL's SQL interface, command-line options, and configuration system. It serves as a quick lookup guide for all tables, functions, flags, and settings available in the system.

For detailed examples of using SQL tables and functions, see [Usage Examples](#6). For AI agent configuration and provider setup, see [AI Agent](#5). For architectural details about how virtual tables work internally, see [Virtual Tables System](#3.2).

## Data Access Model

The following diagram illustrates how SQL queries map to IDA SDK API calls through the virtual table layer:

### SQL to IDA SDK Mapping
```mermaid
graph TB
    subgraph "SQL Layer"
        Query["SQL Query<br/>SELECT, WHERE, JOIN"]
        SQLite["SQLite Engine<br/>Query Parser"]
    end
    
    subgraph "Virtual Table Definitions"
        VT_funcs["funcs table"]
        VT_strings["strings table"]
        VT_xrefs["xrefs table"]
        VT_instructions["instructions table"]
        VT_pseudocode["pseudocode table"]
        VT_blocks["blocks table"]
        VT_types["types table"]
        VT_jump_entities["jump_entities() TVF"]
        VT_segments["segments table"]
        VT_names["names table"]
        VT_imports["imports table"]
        VT_exports["exports table"]
    end
    
    subgraph "IDA SDK APIs"
        API_func["get_func_qty()<br/>getn_func()<br/>get_func_name()"]
        API_str["get_strlist_qty()<br/>get_strlist_item()"]
        API_xref["get_first_cref_from()<br/>get_next_cref_from()<br/>get_first_dref_from()"]
        API_insn["decode_insn()<br/>ua_mnem()<br/>print_operand()"]
        API_hexrays["decompile()<br/>cfunc_t<br/>requires Hex-Rays"]
        API_flowchart["qflow_chart_t<br/>fc.size()"]
        API_til["get_numbered_type()<br/>get_type_by_name()"]
        API_seg["get_segm_qty()<br/>getnseg()"]
        API_name["get_name()<br/>get_nlist_size()"]
        API_import["get_import_module_qty()"]
    end
    
    Query --> SQLite
    SQLite --> VT_funcs
    SQLite --> VT_strings
    SQLite --> VT_xrefs
    SQLite --> VT_instructions
    SQLite --> VT_pseudocode
    SQLite --> VT_blocks
    SQLite --> VT_types
    SQLite --> VT_jump_entities
    SQLite --> VT_segments
    SQLite --> VT_names
    SQLite --> VT_imports
    SQLite --> VT_exports
    
    VT_funcs --> API_func
    VT_strings --> API_str
    VT_xrefs --> API_xref
    VT_instructions --> API_insn
    VT_pseudocode --> API_hexrays
    VT_blocks --> API_flowchart
    VT_types --> API_til
    VT_jump_entities --> API_func
    VT_jump_entities --> API_til
    VT_segments --> API_seg
    VT_names --> API_name
    VT_imports --> API_import
    VT_exports --> API_import
```

**Sources:** [README.md:20-22](), [prompts/idasql_agent.md:16-21]()

## Virtual Tables Reference

IDASQL exposes IDA database contents through SQLite virtual tables. Each table maps to specific IDA SDK APIs and provides constraint pushdown optimization for efficient queries. For a full list of tables, see [SQL Tables & Functions](#8.1).

### Core Tables

| Table Name | Description | Key Columns | Constraint Pushdown |
|------------|-------------|-------------|---------------------|
| `funcs` | Function metadata | `address`, `name`, `size`, `end_ea`, `flags` | `address` (exact match) |
| `segments` | Segment information | `name`, `start_ea`, `end_ea`, `perm`, `class` | `start_ea`, `end_ea` |
| `names` | Named locations | `address`, `name`, `flags` | `address` (exact match) |
| `imports` | Imported functions | `module`, `name`, `address`, `ordinal` | `address`, `module`, `name` |
| `strings` | String literals | `address`, `content`, `length`, `type` | `address` (exact match) |
| `xrefs` | Cross-references | `from_ea`, `to_ea`, `type`, `is_code` | `from_ea`, `to_ea` (exact match) |
| `instructions` | Disassembly | `address`, `mnemonic`, `operand0`, `itype`, `func_addr` | `address`, `func_addr` |
| `blocks` | Basic blocks | `start_ea`, `end_ea`, `func_ea`, `size` | `func_ea` (exact match) |
| `pseudocode` | Decompiled code | `func_addr`, `line_num`, `line` | `func_addr` (exact match) |

**Sources:** [prompts/idasql_agent.md:43-98](), [README.md:22]()

### Address Handling

Everything in a binary has an **address** (`ea_t`). SQL shows these as integers; use `printf('0x%X', address)` for hex display. Address-taking SQL functions accept integer EAs, numeric strings, and global symbol names.

**Sources:** [prompts/idasql_agent.md:26-34]()

## SQL Helper Functions

IDASQL provides custom SQL functions that extend SQLite's capabilities with IDA-specific operations. For a full list, see [SQL Tables & Functions](#8.1).

| Function | Syntax | Description | Return Type |
|----------|--------|-------------|-------------|
| `printf` | `printf(format, ...)` | Format integers as hex addresses | `TEXT` |
| `decompile` | `decompile(ea)` | Decompile function (Primary display surface) | `TEXT` |
| `disasm_at` | `disasm_at(ea)` | Get disassembly for a single EA | `TEXT` |
| `get_ui_context_json` | `get_ui_context_json()` | Get live IDA UI state (plugin only) | `TEXT (JSON)` |

**Sources:** [prompts/idasql_agent.md:27-41](), [prompts/idasql_agent.md:87-92](), [prompts/idasql_agent.md:101-133]()

## Command-Line Interface Overview

The `idasql` CLI provides multiple operation modes and configuration options. Detailed reference is available in [Command-Line Options](#8.2).

### CLI Operation Modes
```mermaid
graph LR
    CLI["idasql executable"]
    
    subgraph "Standalone Mode"
        Single["-q query<br/>Single Query"]
        Interactive["-i<br/>Interactive REPL"]
        Script["-f script.sql<br/>Script Execution"]
    end
    
    subgraph "Server Modes"
        HTTP["--http PORT<br/>REST Server"]
        MCP["--mcp<br/>Model Context Protocol"]
    end
    
    subgraph "Remote Mode"
        RemoteQuery["--remote host:port<br/>Query Remote IDA"]
    end
    
    CLI --> Single
    CLI --> Interactive
    CLI --> Script
    CLI --> HTTP
    CLI --> MCP
    CLI --> RemoteQuery
    
    Single --> IDB[".i64/.idb file<br/>-s database.i64"]
    Interactive --> IDB
    Script --> IDB
    HTTP --> IDB
    MCP --> IDB
```

**Sources:** [README.md:24-28](), [prompts/idasql_agent.md:152-171]()

### Common CLI Patterns

| Task | Command Pattern |
|------|-----------------|
| Single query | `idasql -s DB -q "SQL"` |
| Interactive mode | `idasql -s DB -i` |
| Start HTTP Server | `idasql -s DB --http 8080` |
| Remote query | `idasql --remote HOST:PORT -q "SQL"` |

**Sources:** [prompts/idasql_agent.md:152-171]()

## Configuration System

IDASQL's configuration system manages agent settings, runtime timeouts, and plugin behavior. Detailed reference is available in [Configuration Files](#8.3).

### Configuration Sources
```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>IDASQL_TOKEN<br/>PATH"]
        Netnode["IDA Netnode Storage<br/>PinConfig/autostart"]
        Pragma["SQL PRAGMA<br/>PRAGMA idasql"]
    end
    
    subgraph "Runtime Settings"
        Timeouts["Timeouts<br/>query_timeout_ms"]
        Queue["Queue Limits<br/>max_queue_size"]
        Security["Security<br/>token, enable_idapython"]
    end
    
    EnvVars --> Security
    Netnode --> Timeouts
    Pragma --> RuntimeSettings
```

**Sources:** [README.md:124-151](), [prompts/idasql_agent.md:175-180]()

### Dot Commands

Interactive sessions and the IDA plugin CLI support special dot commands:

| Command | Description |
|---------|-------------|
| `.tables` | List all available virtual tables |
| `.schema` | Show schema for a table |
| `.http` | Start/stop the HTTP server |
| `.mcp` | Start/stop the MCP server |
| `.pin` | Pin/unpin configuration to the IDB |

**Sources:** [README.md:104-122](), [prompts/idasql_agent.md:175-180]()

## Performance & Optimization

### Constraint Pushdown

The virtual table system implements constraint pushdown to avoid full table scans. When `WHERE` clauses filter on indexed columns, the constraints are pushed to the IDA SDK layer.

| Table | Pushdown Columns | Recommendation |
|-------|------------------|----------------|
| `funcs` | `address` | Use `WHERE address = ...` |
| `instructions` | `func_addr`, `address` | Always filter by function or address range |
| `pseudocode` | `func_addr` | Filtering by `func_addr` is mandatory for performance |

**Sources:** [prompts/idasql_agent.md:50-52](), [prompts/idasql_agent.md:93-95]()

---

