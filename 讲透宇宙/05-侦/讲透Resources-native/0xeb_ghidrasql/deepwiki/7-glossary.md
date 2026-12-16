<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/ghidrasql_agent.md](prompts/ghidrasql_agent.md)
- [src/cli/main.cpp](src/cli/main.cpp)
- [src/lib/include/ghidrasql/source.hpp](src/lib/include/ghidrasql/source.hpp)
- [src/lib/src/entities_detail.cpp](src/lib/src/entities_detail.cpp)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)
- [src/lib/src/source_libghidra.cpp](src/lib/src/source_libghidra.cpp)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout GhidraSQL. It serves as a technical reference for onboarding engineers to understand the mapping between reverse engineering concepts and the GhidraSQL implementation.

## Core Concepts

### EA (Effective Address)
In GhidraSQL, an **EA** (or `address`) is a 64-bit integer representing a location in the program's virtual memory space. It is the primary key for most tables (e.g., `funcs`, `instructions`, `symbols`).
*   **Implementation**: Represented as `std::int64_t` in C++ models to maintain compatibility with SQLite's signed 64-bit integers.
*   **Sources**: [src/lib/include/ghidrasql/source.hpp:45-45](), [src/lib/include/ghidrasql/source.hpp:150-150]()

### Source
The `Source` is an abstract base class that defines the data-retrieval interface for GhidraSQL. It decouples the SQL query engine from the specific Ghidra backend (e.g., a live Ghidra instance vs. a headless process).
*   **Key Function**: `read_functions`, `read_instructions`, etc.
*   **Implementation**: `ghidrasql::Source` in `source.hpp`.
*   **Sources**: [src/lib/include/ghidrasql/source.hpp:312-315]()

### Row Model
A set of POD (Plain Old Data) structures defined in the `ghidrasql::model` namespace. These structures act as the intermediate data transfer format between the `Source` and the Virtual Tables.
*   **Examples**: `FunctionRow`, `InstructionRow`, `XrefRow`.
*   **Sources**: [src/lib/include/ghidrasql/source.hpp:44-52](), [src/lib/include/ghidrasql/source.hpp:149-156]()

### Freshness Token
A `SourceFreshnessToken` is used to track the state of the underlying Ghidra database. If the token changes (e.g., due to a user renaming a function in the Ghidra UI), the `QueryEngine` invalidates its internal caches.
*   **Components**: `modification_number` (increments on changes) and `file_version`.
*   **Sources**: [src/lib/include/ghidrasql/source.hpp:298-303]()

## System Mapping: Natural Language to Code Entities

The following diagrams bridge the gap between high-level concepts and the specific classes or functions that implement them.

### Data Retrieval Pipeline
This diagram shows how a request for "Functions" moves from a SQL query to the underlying Ghidra RPC client.

```mermaid
graph TD
    subgraph "SQL Space"
        SQL["SELECT * FROM funcs"]
    end

    subgraph "Registry & Table Space"
        VT["CachedTableDef&lt;FunctionRow&gt;"]
        TR["TableRegistry::register_table"]
    end

    subgraph "Source Abstraction"
        SRC["ghidrasql::Source"]
        LGS["LibGhidraSource"]
    end

    subgraph "RPC Space"
        HC["libghidra::client::HttpClient"]
        RPC["ListFunctions"]
    end

    SQL --> VT
    VT --> TR
    TR --> SRC
    SRC --> LGS
    LGS --> HC
    HC --> RPC
```
**Sources**: [src/lib/src/entities_tables.cpp:158-165](), [src/lib/src/source_libghidra.cpp:30-35](), [src/lib/src/source_libghidra.cpp:80-96]()

### Entity Derivation Logic
This diagram illustrates how raw data from the `Source` is synthesized into complex entities like `callgraph_edges`.

```mermaid
graph LR
    subgraph "Raw Source Data"
        R1["read_call_edges()"]
        R2["read_functions()"]
    end

    subgraph "Synthesis Logic (entities_detail.cpp)"
        ED["derive_callgraph_edges"]
        FM["map_function"]
    end

    subgraph "Virtual Table"
        V1["callgraph_edges view"]
    end

    R1 --> ED
    R2 --> ED
    ED --> V1
    FM --> R2
```
**Sources**: [src/lib/src/entities_detail.cpp:75-136](), [src/lib/src/source_libghidra.cpp:98-112]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **VTab** | SQLite Virtual Table. GhidraSQL uses these to expose Ghidra data as tables. | [src/lib/src/entities_tables.cpp:32-37]() |
| **RowID** | A unique 64-bit identifier for a row in a virtual table. Often encoded from an EA. | [src/lib/src/entities_tables.cpp:42-44]() |
| **Slot** | A sub-identifier used when multiple rows exist for a single address (e.g., multiple comments at one EA). | [src/lib/src/entities_tables.cpp:39-41]() |
| **QueryScopeState** | A container for data that is cached only for the duration of a single SQL query (e.g., decompilation results). | [src/lib/src/entities_tables.cpp:124-144]() |
| **Headless Mode** | Running Ghidra without a GUI via `analyzeHeadless`. GhidraSQL manages this lifecycle. | [src/cli/main.cpp:58-58](), [src/cli/main.cpp:186-190]() |
| **LibGhidraHost** | The Ghidra extension (Java) that provides the HTTP RPC endpoint for GhidraSQL. | [src/cli/main.cpp:14-15]() |
| **XSQL** | The underlying library used by GhidraSQL to bridge C++ and SQLite virtual tables. | [src/lib/src/entities_tables.cpp:159-159]() |

## RowID Encoding Schemes

GhidraSQL uses specific bit-packing schemes to generate stable `RowID` values for SQLite.

### Address-Slot Encoding
Used for tables where an address can have multiple entries (like `comments` or `decomp_tokens`).
*   **Formula**: `address * 0x10 + slot`
*   **Function**: `encode_address_slot_rowid`
*   **Sources**: [src/lib/src/entities_tables.cpp:42-44]()

### Address-RowID Encoding
Used for general tables to ensure the RowID is derived directly from the Effective Address.
*   **Formula**: `address * 0x1000 + slot`
*   **Function**: `encode_address_rowid`
*   **Sources**: [src/lib/src/entities_tables.cpp:55-57]()

## Data Flow: Write-Back Operations

When an `UPDATE` statement is executed against a virtual table (e.g., `UPDATE funcs SET name = 'new_name' WHERE address = 0x401000`), the following flow occurs:

1.  **SQLite** calls the `xUpdate` method of the virtual table.
2.  **Table Registry** identifies the target `Source`.
3.  **Source Implementation** (e.g., `LibGhidraSource`) translates the update into an RPC call.
4.  **LibGhidraHost** (Java) performs the actual modification in the Ghidra database.
5.  **Freshness Token** is incremented by Ghidra, signaling GhidraSQL to invalidate caches.

**Sources**: [src/lib/src/entities_tables.cpp:32-37](), [src/lib/src/source_libghidra.cpp:51-55](), [prompts/ghidrasql_agent.md:185-200]()