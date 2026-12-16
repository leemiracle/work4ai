<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · page 5 Virtual Table Schema Reference · fetched 2026-11-16 -->

# Virtual Table Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)

</details>



GhidraSQL exposes the internal state and analysis of a Ghidra program through a relational interface consisting of over 50 virtual tables and views. This reference categorizes these entities and provides high-level guidance on their structure and usage.

The schema is implemented in the virtual table registry, which maps Ghidra's object model to SQLite-compatible rows and columns [src/lib/src/entities_tables.cpp:30-144]().

## Code & Disassembly Tables

These tables represent the primary structural components of the binary's code. They cover the hierarchy from individual instructions and basic blocks up to functions and the global call graph.

*   **Core Entities**: `funcs` (or `functions`), `instructions`, and `blocks`.
*   **Relationship Tables**: `xrefs` (cross-references), `cfg_edges` (control flow within functions), and `call_edges` (direct calls).
*   **Optimized Views**: `callgraph_edges`, `callers`, and `callees` are provided for efficient navigation of the program's call hierarchy.

**Performance Note**: Large-scale scans on `instructions` or `xrefs` without address filters can be extremely slow. Always prefer filtering by `address` or `func_addr` [prompts/ghidrasql_agent.md:38-39]().

For details on columns and query patterns, see [Code & Disassembly Tables](#5.1).

## Decompilation Tables

GhidraSQL provides a deep integration with the Ghidra decompiler. Unlike static tables, these are often populated on-demand when a specific function is queried.

*   **Pseudocode**: The `pseudocode` table provides the high-level C-like representation.
*   **Variable Analysis**: `decomp_lvars` and `function_locals` expose the decompiler's view of local variables, parameters, and their storage (registers or stack).
*   **Granular Tokens**: `decomp_tokens` provides a token-by-token breakdown of the pseudocode, including semantic information for every symbol.

**Mandatory Filtering**: Queries against these tables **must** include a `WHERE func_addr = ...` clause to avoid triggering a global decompilation of the entire binary [prompts/ghidrasql_agent.md:36-36]().

For details on variable stability and write-back support, see [Decompilation Tables](#5.2).

## Symbols, Types & Data Tables

This category covers the non-executable portions of the binary and the logical type system reconstructed by Ghidra.

*   **Identification**: `names`, `symbols`, `imports`, and `exports`.
*   **Type System**: `types`, `type_members`, `type_enums`, and `type_unions`. These support CRUD operations to define or modify structures and enums programmatically.
*   **Data & Memory**: `strings`, `data_items`, and `memory_bytes`.

For details on the type system lifecycle and memory mapping, see [Symbols, Types & Data Tables](#5.3).

## Metadata & Analysis Tables

These tables provide context about the Ghidra project, the analysis state, and various annotations added by the user or automated scripts.

*   **Project Context**: `db_info`, `live_meta`, and `project_files`.
*   **Analysis State**: `analysis_passes` and `program_options`.
*   **Annotations**: `bookmarks`, `breakpoints`, `function_tags`, and `comments`.
*   **Search & Metrics**: `search_index` for full-text search and `function_metrics` for complexity analysis (e.g., cyclomatic complexity).

For details on analysis tracking and metrics, see [Metadata & Analysis Tables](#5.4).

## Data Mapping Architecture

The following diagrams illustrate how GhidraSQL bridges the gap between the natural language of reverse engineering and the underlying code entities.

### Logic to Entity Mapping
This diagram shows how user-level concepts map to specific virtual tables in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Func["'Who calls this function?'"]
        NL_Type["'What are the members of this struct?'"]
        NL_Decomp["'Show me the C code'"]
        NL_Strings["'Find all error messages'"]
    end

    subgraph "Code Entity Space (Virtual Tables)"
        V_Callers["callers / callgraph_edges"]
        V_Types["types / type_members"]
        V_Pseudo["pseudocode"]
        V_Strings["strings / string_refs"]
    end

    NL_Func --> V_Callers
    NL_Type --> V_Types
    NL_Decomp --> V_Pseudo
    NL_Strings --> V_Strings

    style V_Callers stroke-dasharray: 5 5
    style V_Types stroke-dasharray: 5 5
    style V_Pseudo stroke-dasharray: 5 5
    style V_Strings stroke-dasharray: 5 5
```

### RowID Encoding Strategy
GhidraSQL uses specific encoding schemes to generate stable `RowID`s for entities that do not have a single unique address, such as comments or decompiler variables [src/lib/src/entities_tables.cpp:42-66]().

```mermaid
graph LR
    subgraph "Encoding Logic"
        direction TB
        E_AddrSlot["encode_address_slot_rowid"]
        E_AddrRow["encode_address_rowid"]
    end

    subgraph "Table Usage"
        T_Comments["comments"]
        T_Lvars["decomp_lvars"]
        T_Params["function_params"]
    end

    E_AddrSlot -- "address * 0x10 + slot" --> T_Comments
    E_AddrRow -- "address * 0x1000 + slot" --> T_Lvars
    E_AddrRow -- "address * 0x1000 + slot" --> T_Params
```

**Sources:**
- [src/lib/src/entities_tables.cpp:39-66]() (RowID encoding constants and functions)
- [src/lib/src/entities_tables.cpp:124-144]() (QueryScopeState for decompiler tables)
- [prompts/ghidrasql_agent.md:32-60]() (Performance rules and table categorization)
- [prompts/ghidrasql_agent.md:173-183]() (Decompilation table examples)

---

