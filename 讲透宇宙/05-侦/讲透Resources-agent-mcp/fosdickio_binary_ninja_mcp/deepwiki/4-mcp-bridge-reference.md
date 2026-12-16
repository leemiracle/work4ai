<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 4 MCP Bridge Reference · fetched 2026-11-16 -->

# MCP Bridge Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)

</details>



This document provides a complete reference for the MCP bridge component, which serves as the translation layer between MCP clients and the Binary Ninja HTTP server. The bridge implements 64 MCP tools using the FastMCP framework, translating high-level function calls into HTTP requests.

For detailed information about specific tool categories, see:
- Code analysis tools: [Code Analysis Tools](#4.3)
- Type system operations: [Type System Tools](#4.4)
- Data inspection capabilities: [Data Inspection Tools](#4.5)
- Bridge architecture and implementation: [Bridge Architecture](#4.1)

For HTTP endpoint details, see [HTTP API Reference](#5). For the Binary Ninja plugin implementation, see [Plugin Components](#6).

## Bridge Overview

The MCP bridge is implemented in [bridge/binja_mcp_bridge.py:1-810]() and serves as the adapter between the MCP protocol (JSON-RPC over stdio) and the Binary Ninja HTTP API. It instantiates a FastMCP server and decorates 64 functions with `@mcp.tool()` to expose them to MCP clients.

```mermaid
graph TB
    subgraph Client["MCP Client Layer"]
        LLM["LLM Application<br/>(Cline, Claude, etc)"]
    end
    
    subgraph Bridge["MCP Bridge (binja_mcp_bridge.py)"]
        FastMCP["FastMCP Server<br/>mcp = FastMCP('binja-mcp')"]
        Tools["64 @mcp.tool() Functions"]
        Helpers["Helper Functions"]
        
        FastMCP --> Tools
        Tools --> Helpers
    end
    
    subgraph Server["Binary Ninja HTTP Server"]
        HTTPEndpoints["HTTP Endpoints<br/>localhost:9009"]
    end
    
    LLM -->|"JSON-RPC<br/>(stdio)"| FastMCP
    Helpers -->|"HTTP GET/POST"| HTTPEndpoints
    
    Tools -->|"decompile_function()"| Helpers
    Tools -->|"list_methods()"| Helpers
    Tools -->|"rename_function()"| Helpers
    Tools -->|"get_xrefs_to()"| Helpers
```

**Sources:** [bridge/binja_mcp_bridge.py:1-18](), [bridge/binja_mcp_bridge.py:801-809]()

## Bridge Architecture Components

### FastMCP Server Instance

The bridge creates a FastMCP server instance that handles MCP protocol communication:

```python
mcp = FastMCP("binja-mcp")  # Line 17
```

This server listens on stdio and processes JSON-RPC requests from MCP clients. The main entry point runs the server indefinitely:

```python
if __name__ == "__main__":
    mcp.run()  # Line 805
```

**Sources:** [bridge/binja_mcp_bridge.py:17](), [bridge/binja_mcp_bridge.py:801-809]()

### Helper Functions

The bridge implements four core helper functions that encapsulate HTTP communication with the Binary Ninja server at `http://localhost:9009`:

```mermaid
graph LR
    Tools["MCP Tool Functions"]
    
    subgraph Helpers["Helper Functions"]
        safe_get["safe_get()<br/>Returns list of lines"]
        get_json["get_json()<br/>Returns parsed JSON"]
        get_text["get_text()<br/>Returns raw text"]
        safe_post["safe_post()<br/>POST with data"]
    end
    
    subgraph HTTP["HTTP Layer"]
        Requests["requests library"]
        Server["localhost:9009"]
    end
    
    Tools -->|"String lists"| safe_get
    Tools -->|"Structured data"| get_json
    Tools -->|"Text output"| get_text
    Tools -->|"Mutations"| safe_post
    
    safe_get --> Requests
    get_json --> Requests
    get_text --> Requests
    safe_post --> Requests
    
    Requests --> Server
```

**Sources:** [bridge/binja_mcp_bridge.py:30-136]()

#### Helper Function Details

| Function | Purpose | Return Type | Common Usage |
|----------|---------|-------------|--------------|
| `safe_get()` | GET request returning lines | `list[str]` | List endpoints (methods, strings, imports) |
| `get_json()` | GET request returning JSON | `dict | None` | Structured data (decompile, IL, xrefs) |
| `get_text()` | GET request returning text | `str` | Raw output (hexdump, status) |
| `safe_post()` | POST request with data | `str` | Mutations (rename, comment, define types) |

All helpers include error handling and return error messages as structured data rather than raising exceptions. This ensures LLMs receive actionable error information.

**Sources:** [bridge/binja_mcp_bridge.py:30-136]()

### Error Handling Strategy

The bridge implements defensive error handling at multiple levels:

```mermaid
graph TD
    Entry["Tool Function Entry"]
    Helper["Helper Function"]
    HTTP["HTTP Request"]
    
    Entry -->|"Validate params"| Helper
    Helper -->|"try/except"| HTTP
    
    HTTP -->|"200 OK"| ParseJSON["Parse JSON/Text"]
    HTTP -->|"4xx/5xx"| ErrorJSON["Return error dict"]
    HTTP -->|"Exception"| ErrorMsg["Return error message"]
    
    ParseJSON --> Return["Return to MCP Client"]
    ErrorJSON --> Return
    ErrorMsg --> Return
```

Error responses follow consistent patterns:
- Network errors: `{"error": "Request failed: <message>"}`
- HTTP errors: `{"error": "Error <code>: <text>", "status": <code>}`
- Validation errors: `{"error": "<validation message>"}`

**Sources:** [bridge/binja_mcp_bridge.py:6-10](), [bridge/binja_mcp_bridge.py:52-93]()

## Tool Organization

The 64 MCP tools are organized into functional categories:

```mermaid
graph TB
    Bridge["MCP Bridge<br/>64 Tools"]
    
    subgraph Analysis["Code Analysis (5)"]
        A1["decompile_function"]
        A2["get_il"]
        A3["fetch_disassembly"]
        A4["function_at"]
        A5["get_entry_points"]
    end
    
    subgraph Functions["Function Management (5)"]
        F1["list_methods"]
        F2["search_functions_by_name"]
        F3["rename_function"]
        F4["set_function_prototype"]
        F5["make_function_at"]
    end
    
    subgraph Types["Type System (6)"]
        T1["define_types"]
        T2["declare_c_type"]
        T3["get_user_defined_type"]
        T4["get_type_info"]
        T5["list_local_types"]
        T6["search_types"]
    end
    
    subgraph Variables["Variable Operations (4)"]
        V1["rename_single_variable"]
        V2["rename_multi_variables"]
        V3["retype_variable"]
        V4["set_local_variable_type"]
    end
    
    subgraph Data["Data Inspection (5)"]
        D1["hexdump_address"]
        D2["hexdump_data"]
        D3["get_data_decl"]
        D4["list_data_items"]
        D5["rename_data"]
    end
    
    subgraph Strings["String Operations (3)"]
        S1["list_strings"]
        S2["list_strings_filter"]
        S3["list_all_strings"]
    end
    
    subgraph Comments["Comments (6)"]
        C1["set_comment"]
        C2["get_comment"]
        C3["delete_comment"]
        C4["set_function_comment"]
        C5["get_function_comment"]
        C6["delete_function_comment"]
    end
    
    subgraph XRefs["Cross-References (6)"]
        X1["get_xrefs_to"]
        X2["get_xrefs_to_field"]
        X3["get_xrefs_to_struct"]
        X4["get_xrefs_to_type"]
        X5["get_xrefs_to_enum"]
        X6["get_xrefs_to_union"]
    end
    
    subgraph Structure["Binary Structure (8)"]
        B1["list_segments"]
        B2["list_sections"]
        B3["list_imports"]
        B4["list_exports"]
        B5["list_classes"]
        B6["list_namespaces"]
        B7["list_platforms"]
    end
    
    subgraph Management["Binary Management (3)"]
        M1["list_binaries"]
        M2["select_binary"]
        M3["get_binary_status"]
    end
    
    subgraph Utilities["Utilities (2)"]
        U1["format_value"]
        U2["convert_number"]
    end
    
    Bridge --> Analysis
    Bridge --> Functions
    Bridge --> Types
    Bridge --> Variables
    Bridge --> Data
    Bridge --> Strings
    Bridge --> Comments
    Bridge --> XRefs
    Bridge --> Structure
    Bridge --> Management
    Bridge --> Utilities
```

**Sources:** [bridge/binja_mcp_bridge.py:138-800]()

## Complete Tool Reference

### Code Analysis Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `decompile_function` | `name: str` | `str` | `/decompile` | Decompile function to HLIL-like C code |
| `get_il` | `name_or_address: str`<br/>`view: str = "hlil"`<br/>`ssa: bool = False` | `str` | `/il` | Get IL representation (HLIL/MLIL/LLIL, optional SSA) |
| `fetch_disassembly` | `name: str` | `str` | `/assembly` | Get assembly mnemonics for function |
| `function_at` | `address: str` | `str` | `/functionAt` | Get function name containing address |
| `get_entry_points` | None | `list[str]` | `/entryPoints` | List binary entry points |

**Sources:** [bridge/binja_mcp_bridge.py:304-356](), [bridge/binja_mcp_bridge.py:615-620](), [bridge/binja_mcp_bridge.py:147-161]()

### Function Management Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `list_methods` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/methods` | List all function names (paginated) |
| `search_functions_by_name` | `query: str`<br/>`offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/searchFunctions` | Search functions by substring |
| `rename_function` | `old_name: str`<br/>`new_name: str` | `str` | `/renameFunction` | Rename function (POST) |
| `set_function_prototype` | `name_or_address: str`<br/>`prototype: str` | `str` | `/setFunctionPrototype` | Set function signature |
| `make_function_at` | `address: str`<br/>`platform: str = ""` | `str` | `/makeFunctionAt` | Create function at address |

**Sources:** [bridge/binja_mcp_bridge.py:138-146](), [bridge/binja_mcp_bridge.py:358-363](), [bridge/binja_mcp_bridge.py:525-535](), [bridge/binja_mcp_bridge.py:710-752]()

### Type System Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `define_types` | `c_code: str` | `str` | `/defineTypes` | Define types from C code string |
| `declare_c_type` | `c_declaration: str` | `str` | `/declareCType` | Create/update type from C declaration |
| `get_user_defined_type` | `type_name: str` | `str` | `/getUserDefinedType` | Get type definition (struct/enum/typedef/union) |
| `get_type_info` | `type_name: str` | `str` | `/getTypeInfo` | Resolve type with declaration and members |
| `list_local_types` | `offset: int = 0`<br/>`count: int = 200`<br/>`include_libraries: bool = False` | `list[str]` | `/localTypes` | List local types (paginated) |
| `search_types` | `query: str`<br/>`offset: int = 0`<br/>`count: int = 200`<br/>`include_libraries: bool = False` | `list[str]` | `/searchTypes` | Search types by substring |

**Sources:** [bridge/binja_mcp_bridge.py:237-250](), [bridge/binja_mcp_bridge.py:770-783](), [bridge/binja_mcp_bridge.py:622-627](), [bridge/binja_mcp_bridge.py:697-708](), [bridge/binja_mcp_bridge.py:463-475]()

### Variable Operations Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `rename_single_variable` | `function_name: str`<br/>`variable_name: str`<br/>`new_name: str` | `str` | `/renameVariable` | Rename one local variable |
| `rename_multi_variables` | `function_identifier: str`<br/>`mapping_json: str = ""`<br/>`pairs: str = ""`<br/>`renames_json: str = ""` | `str` | `/renameVariables` | Batch rename locals (mapping/pairs/array) |
| `retype_variable` | `function_name: str`<br/>`variable_name: str`<br/>`type_str: str` | `str` | `/retypeVariable` | Change variable type |
| `set_local_variable_type` | `function_address: str`<br/>`variable_name: str`<br/>`new_type: str` | `str` | `/setLocalVariableType` | Set local variable type by address |

**Sources:** [bridge/binja_mcp_bridge.py:177-189](), [bridge/binja_mcp_bridge.py:191-235](), [bridge/binja_mcp_bridge.py:163-175](), [bridge/binja_mcp_bridge.py:785-800]()

### Data Inspection Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `hexdump_address` | `address: str`<br/>`length: int = -1` | `str` | `/hexdump` | Hexdump at address (length=-1 reads defined size) |
| `hexdump_data` | `name_or_address: str`<br/>`length: int = -1` | `str` | `/hexdumpByName` | Hexdump by symbol name or address |
| `get_data_decl` | `name_or_address: str`<br/>`length: int = -1` | `str` | `/getDataDecl` | Get C declaration and hexdump for data |
| `list_data_items` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/data` | List defined data labels (paginated) |
| `rename_data` | `address: str`<br/>`new_name: str` | `str` | `/renameData` | Rename data label (POST) |

**Sources:** [bridge/binja_mcp_bridge.py:260-301](), [bridge/binja_mcp_bridge.py:518-523](), [bridge/binja_mcp_bridge.py:365-371]()

### String Operations Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `list_strings` | `offset: int = 0`<br/>`count: int = 100` | `list[str]` | `/strings` | List strings (paginated) |
| `list_strings_filter` | `offset: int = 0`<br/>`count: int = 100`<br/>`filter: str = ""` | `list[str]` | `/strings/filter` | List strings matching filter (paginated) |
| `list_all_strings` | `batch_size: int = 500` | `list[str]` | `/strings` | Aggregate all strings across pages |

**Sources:** [bridge/binja_mcp_bridge.py:449-461](), [bridge/binja_mcp_bridge.py:477-500]()

### Comment Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `set_comment` | `address: str`<br/>`comment: str` | `str` | `/comment` | Set comment at address (POST) |
| `get_comment` | `address: str` | `str` | `/comment` | Get comment at address |
| `delete_comment` | `address: str` | `str` | `/comment` | Delete comment at address (POST with _method=DELETE) |
| `set_function_comment` | `function_name: str`<br/>`comment: str` | `str` | `/comment/function` | Set function comment (POST) |
| `get_function_comment` | `function_name: str` | `str` | `/comment/function` | Get function comment |
| `delete_function_comment` | `function_name: str` | `str` | `/comment/function` | Delete function comment (POST with _method=DELETE) |

**Sources:** [bridge/binja_mcp_bridge.py:374-412](), [bridge/binja_mcp_bridge.py:600-613]()

### Cross-Reference Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `get_xrefs_to` | `address: str` | `list[str]` | `/getXrefsTo` | All xrefs (code+data) to address |
| `get_xrefs_to_field` | `struct_name: str`<br/>`field_name: str` | `list[str]` | `/getXrefsToField` | Xrefs to struct field |
| `get_xrefs_to_struct` | `struct_name: str` | `list[str]` | `/getXrefsToStruct` | Xrefs/usages of struct |
| `get_xrefs_to_type` | `type_name: str` | `list[str]` | `/getXrefsToType` | Xrefs to type (globals, code refs, HLIL matches) |
| `get_xrefs_to_enum` | `enum_name: str` | `list[str]` | `/getXrefsToEnum` | Enum usages by member value matching |
| `get_xrefs_to_union` | `union_name: str` | `list[str]` | `/getXrefsToUnion` | Xrefs/usages of union |

**Sources:** [bridge/binja_mcp_bridge.py:629-671]()

### Binary Structure Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `list_segments` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/segments` | List memory segments (paginated) |
| `list_sections` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/sections` | List sections with semantics (paginated) |
| `list_imports` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/imports` | List imported symbols (paginated) |
| `list_exports` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/exports` | List exported symbols (paginated) |
| `list_classes` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/classes` | List namespace/class names (paginated) |
| `list_namespaces` | `offset: int = 0`<br/>`limit: int = 100` | `list[str]` | `/namespaces` | List non-global namespaces (paginated) |
| `list_platforms` | None | `str` | `/platforms` | List available platform names |

**Sources:** [bridge/binja_mcp_bridge.py:406-515](), [bridge/binja_mcp_bridge.py:252-257](), [bridge/binja_mcp_bridge.py:754-768]()

### Binary Management Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `list_binaries` | None | `list[str]` | `/binaries` | List open binaries with ids and active flag |
| `select_binary` | `view: str` | `str` | `/selectBinary` | Select active binary by id/filename |
| `get_binary_status` | None | `str` | `/status` | Get current binary status |

**Sources:** [bridge/binja_mcp_bridge.py:546-597](), [bridge/binja_mcp_bridge.py:538-543]()

### Utility Tools

| Tool | Parameters | Returns | HTTP Endpoint | Description |
|------|------------|---------|---------------|-------------|
| `format_value` | `address: str`<br/>`text: str`<br/>`size: int = 0` | `list[str]` | `/formatValue` | Convert value and add comment at address |
| `convert_number` | `text: str`<br/>`size: int = 0` | `str` | `/convertNumber` | Convert number to multiple representations (hex/dec/bin/LE/BE) |

**Sources:** [bridge/binja_mcp_bridge.py:674-695]()

## Request Translation Pattern

The bridge follows a consistent pattern for translating MCP tool calls into HTTP requests:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "@mcp.tool() Function"
    participant Helper as "Helper Function"
    participant HTTP as "HTTP Request"
    participant Server as "localhost:9009"
    
    Client->>Tool: decompile_function("main")
    Tool->>Tool: Build params dict
    Tool->>Helper: get_json("decompile", {name: "main"})
    Helper->>Helper: Construct URL with query string
    Helper->>HTTP: GET request with timeout
    HTTP->>Server: http://localhost:9009/decompile?name=main
    Server-->>HTTP: JSON response
    HTTP-->>Helper: Response object
    Helper->>Helper: Parse JSON or error
    Helper-->>Tool: Parsed data/error dict
    Tool->>Tool: Format for LLM
    Tool-->>Client: Formatted string/list
```

**Sources:** [bridge/binja_mcp_bridge.py:304-317](), [bridge/binja_mcp_bridge.py:56-94]()

### Parameter Resolution

Tools handle flexible parameter formats, especially for identifying functions and addresses:

```python
# Example from rename_multi_variables (lines 199-203)
ident = (function_identifier or "").strip()
if ident.lower().startswith("0x") or ident.isdigit():
    params["address"] = ident
else:
    params["functionName"] = ident
```

This pattern appears in multiple tools (`get_il`, `set_function_prototype`, `rename_multi_variables`, `get_data_decl`) to accept either names or hex addresses.

**Sources:** [bridge/binja_mcp_bridge.py:191-235](), [bridge/binja_mcp_bridge.py:710-730](), [bridge/binja_mcp_bridge.py:282-301]()

### Response Formatting

Tools format responses for LLM consumption, often including context information:

```python
# Example from decompile_function (lines 308-316)
file_line = f"File: {_active_filename()}\n\n"
data = get_json("decompile", {"name": name}, timeout=None)
if not data:
    return file_line + "Error: no response"
if "decompiled" in data:
    return file_line + data["decompiled"]
if "error" in data:
    return file_line + f"Error: {data.get('error')}"
return file_line + str(data)
```

The `_active_filename()` helper queries `/status` to include the current binary name in output, providing context to the LLM.

**Sources:** [bridge/binja_mcp_bridge.py:19-28](), [bridge/binja_mcp_bridge.py:304-317]()

## Tool Categories Deep Dive

### Category: Code Analysis (5 tools)

These tools retrieve function representations in various forms (decompiled, IL, assembly). They support the primary reverse engineering workflow of examining code.

Key characteristics:
- Support both function names and hex addresses
- Include file context in output
- Use `timeout=None` for potentially long operations
- Return formatted text suitable for LLM consumption

**Sources:** [bridge/binja_mcp_bridge.py:304-356](), [bridge/binja_mcp_bridge.py:615-620](), [bridge/binja_mcp_bridge.py:147-161]()

### Category: Type System (6 tools)

Type system tools enable LLMs to query, define, and search types. This supports the workflow of understanding and documenting data structures.

Key characteristics:
- `define_types` and `declare_c_type` accept C code strings
- Search and list operations support pagination
- `get_type_info` returns JSON with full type details
- Optional `include_libraries` parameter for type queries

**Sources:** [bridge/binja_mcp_bridge.py:237-250](), [bridge/binja_mcp_bridge.py:463-475](), [bridge/binja_mcp_bridge.py:697-708](), [bridge/binja_mcp_bridge.py:770-783]()

### Category: Cross-References (6 tools)

Cross-reference tools enable dependency analysis by finding all references to code/data elements. These are critical for understanding code relationships.

Key characteristics:
- Support addresses, structs, fields, types, enums, and unions
- Return lists of xref locations with context
- `get_xrefs_to_type` includes HLIL matches and signature references
- `get_xrefs_to_enum` matches member constant values

**Sources:** [bridge/binja_mcp_bridge.py:629-671]()

### Category: Binary Management (3 tools)

Multi-binary tools enable LLMs to work with multiple open binaries simultaneously, switching context as needed.

Key characteristics:
- `list_binaries` returns ids, filenames, basenames, and selectors
- `select_binary` accepts ordinal id, view id, full path, or basename
- Active binary marked with `*active*` flag
- Status includes analysis progress

**Sources:** [bridge/binja_mcp_bridge.py:546-597](), [bridge/binja_mcp_bridge.py:538-543]()

## Advanced Features

### Batch Variable Renaming

The `rename_multi_variables` tool supports three input formats for flexibility:

```python
# Option 1: JSON array of {old, new} objects
renames_json='[{"old":"var_8","new":"counter"},{"old":"var_10","new":"buffer"}]'

# Option 2: JSON mapping object
mapping_json='{"var_8":"counter","var_10":"buffer"}'

# Option 3: Compact pairs string
pairs="var_8:counter,var_10:buffer"
```

The tool processes renames in order, allowing later renames to reference earlier new names.

**Sources:** [bridge/binja_mcp_bridge.py:191-235]()

### Pagination Patterns

List operations consistently support offset/limit pagination:

```python
# Standard pagination parameters
offset: int = 0   # Start index
limit: int = 100  # Number of items
```

The `list_all_strings` tool demonstrates aggregation across pages:

```python
# Aggregates all pages automatically (lines 477-499)
while True:
    data = get_json("strings", {"offset": offset, "limit": batch_size})
    items = data.get("strings", [])
    if not items or len(items) < batch_size:
        break
    offset += batch_size
```

**Sources:** [bridge/binja_mcp_bridge.py:477-500]()

### Timeout Configuration

The bridge uses different timeout strategies based on operation type:

- Default timeout: 5 seconds (quick operations)
- Extended timeout: `timeout=None` (decompile, hexdump, IL, strings)
- Configurable timeout: passed to helper functions

Operations that analyze or process large amounts of data use `timeout=None` to avoid premature termination.

**Sources:** [bridge/binja_mcp_bridge.py:30-136](), [bridge/binja_mcp_bridge.py:260-268]()

---

