<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 9 Additional Features · fetched 2026-11-16 -->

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

