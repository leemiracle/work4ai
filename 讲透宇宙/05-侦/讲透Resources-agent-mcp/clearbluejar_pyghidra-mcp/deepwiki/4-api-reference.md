<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/pyghidra-mcp · page 4 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyghidra_mcp/mcp_tools.py](src/pyghidra_mcp/mcp_tools.py)
- [src/pyghidra_mcp/models.py](src/pyghidra_mcp/models.py)

</details>



This page catalogs all 13 MCP tools exposed by `pyghidra-mcp`, describes the common conventions shared across them, and explains the error handling contract. For deep parameter documentation and usage examples per tool, see the child pages: [Binary Analysis Tools](#4.1), [Search and Discovery Tools](#4.2), [Project Management Tools](#4.3), and [Memory and Data Access](#4.4).

Tool implementations live in two files: `mcp_tools.py` (MCP handler layer, error wrapping, context injection) and `tools.py` (`GhidraTools` class, Ghidra API calls). See [Architecture](#2) for how these layers compose.

---

## Tool Catalog

The 13 tools are grouped into four functional categories.

| Tool | Category | Function in `mcp_tools.py` |
|---|---|---|
| `decompile_function` | Binary Analysis | `decompile_function` |
| `search_code` | Binary Analysis | `search_code` |
| `gen_callgraph` | Binary Analysis | `gen_callgraph` |
| `search_symbols_by_name` | Search & Discovery | `search_symbols_by_name` |
| `search_strings` | Search & Discovery | `search_strings` |
| `list_exports` | Search & Discovery | `list_exports` |
| `list_imports` | Search & Discovery | `list_imports` |
| `list_cross_references` | Search & Discovery | `list_cross_references` |
| `list_project_binaries` | Project Management | `list_project_binaries` |
| `list_project_binary_metadata` | Project Management | `list_project_binary_metadata` |
| `import_binary` | Project Management | `import_binary` |
| `delete_project_binary` | Project Management | `delete_project_binary` |
| `read_bytes` | Memory & Data Access | `read_bytes` |

Sources: [src/pyghidra_mcp/mcp_tools.py:111-424]()

---

## Tool Layer Architecture

The diagram below maps each MCP tool name to its implementation chain, from the MCP wire call through to the Ghidra JVM.

**Tool Dispatch Flow**

```mermaid
flowchart TD
    MCPClient["MCP Client"]

    subgraph "mcp_tools.py (MCP Handler Layer)"
        mcp_error_handler["mcp_error_handler decorator"]
        T1["decompile_function"]
        T2["search_code"]
        T3["gen_callgraph"]
        T4["search_symbols_by_name"]
        T5["search_strings"]
        T6["list_exports"]
        T7["list_imports"]
        T8["list_cross_references"]
        T9["list_project_binaries"]
        T10["list_project_binary_metadata"]
        T11["import_binary"]
        T12["delete_project_binary"]
        T13["read_bytes"]
    end

    subgraph "tools.py (GhidraTools)"
        GT["GhidraTools"]
        M1["decompile_function_by_name_or_addr"]
        M2["search_code"]
        M3["gen_callgraph"]
        M4["search_symbols_by_name"]
        M5["search_strings"]
        M6["list_exports"]
        M7["list_imports"]
        M8["list_cross_references"]
        M9["read_bytes"]
    end

    subgraph "context.py (PyGhidraContext)"
        C1["get_program_info"]
        C2["list_project_binary_infos"]
        C3["import_binary_backgrounded"]
        C4["delete_program"]
    end

    MCPClient --> mcp_error_handler
    mcp_error_handler --> T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 & T10 & T11 & T12 & T13

    T1 --> C1 --> GT --> M1
    T2 --> C1 --> GT --> M2
    T3 --> C1 --> GT --> M3
    T4 --> C1 --> GT --> M4
    T5 --> C1 --> GT --> M5
    T6 --> C1 --> GT --> M6
    T7 --> C1 --> GT --> M7
    T8 --> C1 --> GT --> M8
    T9 --> C2
    T10 --> C1
    T11 --> C3
    T12 --> C4
    T13 --> C1 --> GT --> M9
```

Sources: [src/pyghidra_mcp/mcp_tools.py:111-424](), [src/pyghidra_mcp/tools.py:54-718]()

---

## Common Parameter Patterns

Nearly every tool shares a small set of repeating parameter conventions.

### `binary_name`

All tools that operate on a specific binary accept `binary_name: str` as their first parameter. This name must match an entry from `list_project_binaries`. It is passed to `PyGhidraContext.get_program_info(binary_name)` which returns the associated `ProgramInfo` object for that binary [src/pyghidra_mcp/mcp_tools.py:127-128]().

The internal key used by `PyGhidraContext` is set during import via the `_gen_unique_bin_name` naming convention.

### Pagination: `offset` and `limit`

Listing and search tools expose `offset: int` and `limit: int` parameters for result pagination:

| Tool | Default `limit` | Supports `offset` |
|---|---|---|
| `search_symbols_by_name` | 25 | Yes |
| `list_exports` | 25 | Yes |
| `list_imports` | 25 | Yes |
| `search_code` | 5 | Yes |
| `search_strings` | 100 | No |

The slice is applied at the `GhidraTools` layer. For example, `search_symbols_by_name` applies the slice to the symbol list in [src/pyghidra_mcp/tools.py:316]().

### Query Filtering

Several tools accept a `query` parameter for server-side filtering before pagination is applied:

| Tool | Query Behavior |
|---|---|
| `search_symbols_by_name` | Case-insensitive regex match against symbol names [src/pyghidra_mcp/mcp_tools.py:160-163]() |
| `list_exports` | Regex match via `re.search(query, name, re.IGNORECASE)` [src/pyghidra_mcp/tools.py:319-331]() |
| `list_imports` | Regex match via `re.search(query, name, re.IGNORECASE)` [src/pyghidra_mcp/tools.py:334-345]() |
| `search_strings` | Exact `$contains` match first, then vector similarity query [src/pyghidra_mcp/tools.py:289-317]() |
| `search_code` | `LITERAL` mode: exact string match; `SEMANTIC` mode: ChromaDB vector query [src/pyghidra_mcp/models.py:163-168]() |

Sources: [src/pyghidra_mcp/mcp_tools.py:152-205](), [src/pyghidra_mcp/tools.py:319-345]()

---

## Error Handling: `mcp_error_handler`

All tool functions in `mcp_tools.py` are decorated with `mcp_error_handler`, defined at [src/pyghidra_mcp/mcp_tools.py:76-103]().

The decorator catches exceptions and converts them to typed `McpError` objects:

| Exception Type | MCP Error Code | Notes |
|---|---|---|
| `ValueError` | `INVALID_PARAMS` | Raised for bad inputs or missing binaries [src/pyghidra_mcp/mcp_tools.py:83-84]() |
| `McpError` | Passed through unchanged | Re-raised as-is [src/pyghidra_mcp/mcp_tools.py:85-86]() |
| Any other `Exception` | `INTERNAL_ERROR` | Message prefixed with a gerund action name [src/pyghidra_mcp/mcp_tools.py:87]() |

The decorator handles both `async` and `sync` tool functions transparently by checking `asyncio.iscoroutinefunction(func)` [src/pyghidra_mcp/mcp_tools.py:103]().

**Error Handling Flow**

```mermaid
flowchart LR
    ToolCall["Tool Call"]
    TryCatch["try / except in mcp_error_handler"]
    VE["ValueError"]
    MCPErr["McpError"]
    OtherErr["Exception"]
    INVALID["McpError INVALID_PARAMS"]
    INTERNAL["McpError INTERNAL_ERROR"]
    PassThrough["McpError re-raised"]

    ToolCall --> TryCatch
    TryCatch -->|"success"| ReturnResult["Return result model"]
    TryCatch -->|"raises"| VE --> INVALID
    TryCatch -->|"raises"| MCPErr --> PassThrough
    TryCatch -->|"raises"| OtherErr --> INTERNAL
```

Sources: [src/pyghidra_mcp/mcp_tools.py:76-103]()

---

## Return Model Pattern

Every tool returns a Pydantic model (defined in `models.py`). Most listing tools use the **singular/plural wrapper** pattern: a plural container model holds a list of singular item models.

| Tool | Return Type | Wrapper Model |
|---|---|---|
| `decompile_function` | `list[DecompiledFunction]` | — |
| `search_code` | `CodeSearchResults` | Wraps `list[CodeSearchResult]` |
| `gen_callgraph` | `CallGraphResult` | — |
| `search_symbols_by_name` | `SymbolSearchResults` | Wraps `list[SymbolInfo]` |
| `search_strings` | `StringSearchResults` | Wraps `list[StringSearchResult]` |
| `list_exports` | `ExportInfos` | Wraps `list[ExportInfo]` |
| `list_imports` | `ImportInfos` | Wraps `list[ImportInfo]` |
| `list_cross_references` | `CrossReferenceInfos` | Wraps `list[CrossReferenceInfo]` |
| `list_project_binaries` | `ProgramInfos` | Wraps `list[ProgramInfo]` |
| `list_project_binary_metadata` | `dict` | Raw metadata dictionary |
| `import_binary` | `ImportRequestResult` | — |
| `delete_project_binary` | `str` | Confirmation message |
| `read_bytes` | `BytesReadResult` | — |

Sources: [src/pyghidra_mcp/mcp_tools.py:111-424](), [src/pyghidra_mcp/models.py:6-230]()

---

## Tool-to-Model Mapping

The following diagram traces tool functions to the models they construct and the `GhidraTools` methods that supply the data.

**Tool → Model → GhidraTools Method**

```mermaid
flowchart LR
    subgraph "mcp_tools.py"
        TF1["decompile_function"]
        TF2["search_code"]
        TF3["gen_callgraph"]
        TF4["search_symbols_by_name"]
        TF5["search_strings"]
        TF6["list_exports"]
        TF7["list_imports"]
        TF8["list_cross_references"]
        TF9["read_bytes"]
    end

    subgraph "models.py"
        M1["DecompiledFunction"]
        M2["CodeSearchResults"]
        M3["CallGraphResult"]
        M4["SymbolSearchResults"]
        M5["StringSearchResults"]
        M6["ExportInfos"]
        M7["ImportInfos"]
        M8["CrossReferenceInfos"]
        M9["BytesReadResult"]
    end

    subgraph "tools.py GhidraTools"
        G1["decompile_function_by_name_or_addr"]
        G2["search_code"]
        G3["gen_callgraph"]
        G4["search_symbols_by_name"]
        G5["search_strings"]
        G6["list_exports"]
        G7["list_imports"]
        G8["list_cross_references"]
        G9["read_bytes"]
    end

    TF1 --> G1 --> M1
    TF2 --> G2 --> M2
    TF3 --> G3 --> M3
    TF4 --> G4 --> M4
    TF5 --> G5 --> M5
    TF6 --> G6 --> M6
    TF7 --> G7 --> M7
    TF8 --> G8 --> M8
    TF9 --> G9 --> M9
```

Sources: [src/pyghidra_mcp/mcp_tools.py:111-424](), [src/pyghidra_mcp/tools.py:54-718]()

---

## Child Pages

| Page | Tools Covered |
|---|---|
| [Binary Analysis Tools](#4.1) | `decompile_function`, `search_code`, `gen_callgraph` |
| [Search and Discovery Tools](#4.2) | `search_symbols_by_name`, `search_strings`, `list_exports`, `list_imports`, `list_cross_references` |
| [Project Management Tools](#4.3) | `list_project_binaries`, `list_project_binary_metadata`, `import_binary`, `delete_project_binary` |
| [Memory and Data Access](#4.4) | `read_bytes` |

---

