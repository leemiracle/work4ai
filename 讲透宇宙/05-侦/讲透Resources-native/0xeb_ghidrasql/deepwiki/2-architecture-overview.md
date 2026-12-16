<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/include/ghidrasql/ghidrasql.hpp](src/lib/include/ghidrasql/ghidrasql.hpp)
- [src/lib/include/ghidrasql/source.hpp](src/lib/include/ghidrasql/source.hpp)
- [src/lib/src/entities_tables.cpp](src/lib/src/entities_tables.cpp)

</details>



GhidraSQL is built on a layered architecture that bridges the gap between Ghidra's hierarchical Java API and a relational SQL interface. The system transforms live binary analysis data into a queryable SQLite-compatible format through a series of abstractions and synthesis layers.

### System Architecture Overview

The following diagram illustrates the data flow from the Ghidra process to the end-user interfaces.

**Diagram: High-Level Subsystem Flow**
```mermaid
graph TD
    subgraph "Interface Space"
        CLI["CLI (main.cpp)"]
        HTTP["HttpServer (ghidrasql.hpp)"]
    end

    subgraph "Core Engine Space"
        QE["QueryEngine (ghidrasql.cpp)"]
        XSQL["xsql::Database"]
        TR["TableRegistry (entities_tables.cpp)"]
    end

    subgraph "Data Synthesis Space"
        ED["Entity Derivation (entities_detail.cpp)"]
        SA["Source Abstraction (source.hpp)"]
    end

    subgraph "Ghidra Space"
        LGS["LibGhidraSource (libghidra_source.cpp)"]
        GH["Ghidra (LibGhidraHost)"]
    end

    CLI --> QE
    HTTP --> QE
    QE --> XSQL
    XSQL -- "vtable callbacks" --> TR
    TR -- "synthesizes rows" --> ED
    ED -- "requests raw data" --> SA
    SA -- "concrete impl" --> LGS
    LGS -- "JSON RPC" --> GH
```
Sources: [src/lib/include/ghidrasql/ghidrasql.hpp:48-82](), [src/lib/src/entities_tables.cpp:29-144](), [src/lib/include/ghidrasql/source.hpp:18-303]()

---

### 1. Source Abstraction Layer
The foundation of the system is the `ghidrasql::Source` abstract base class. It defines the contract for reading and writing raw Ghidra entities (Functions, Instructions, Types, etc.) without concern for how they are retrieved. 

*   **LibGhidraSource**: The primary implementation that communicates with a Ghidra instance via the LibGhidraHost extension.
*   **Model Namespace**: Defines POD (Plain Old Data) structures like `FunctionRow`, `InstructionRow`, and `SymbolRow` that act as the exchange format between the backend and the SQL engine.

For details, see [Source Abstraction Layer](#2.1).

Sources: [src/lib/include/ghidrasql/source.hpp:313-435](), [src/lib/include/ghidrasql/source.hpp:18-303]()

---

### 2. Entity Derivation & Data Synthesis
Raw data from the `Source` is often too granular or unstructured for direct SQL mapping. The derivation layer in `entities_detail.cpp` performs complex transformations:
*   **CFG Synthesis**: Converts raw branch instructions into relational `cfg_edges`.
*   **Metrics**: Calculates cyclomatic complexity and instruction density.
*   **FTS Indexing**: Prepares data for full-text search via the `search_index` virtual table.

For details, see [Entity Derivation & Data Synthesis](#2.2).

Sources: [src/lib/src/entities_tables.cpp:8-27]() (Internal headers reference `entities_detail.hpp`)

---

### 3. Virtual Table Registry
The `TableRegistry` is responsible for registering over 50 virtual tables with the underlying `xsql` (SQLite) engine. It maps SQL queries to the appropriate derivation logic and handles:
*   **RowID Encoding**: Schemes like `encode_address_rowid` map 64-bit memory addresses to SQLite row IDs.
*   **Query Scoping**: The `QueryScopeState` class manages temporary caches for expensive operations like decompilation to ensure consistency within a single SQL statement.

For details, see [Virtual Table Registry](#2.3).

**Diagram: Virtual Table Mapping**
```mermaid
graph LR
    subgraph "SQL Space"
        T1["SELECT * FROM funcs"]
        T2["SELECT * FROM pseudocode"]
    end

    subgraph "Code Entity Space"
        TR["TableRegistry"]
        CTD["CachedTableDef"]
        QSS["QueryScopeState"]
    end

    T1 --> TR
    T2 --> TR
    TR --> CTD
    CTD -- "uses" --> QSS
```
Sources: [src/lib/src/entities_tables.cpp:42-66](), [src/lib/src/entities_tables.cpp:124-144]()

---

### 4. SQL Views & Built-in Functions
To simplify complex reverse engineering tasks, Ghidrasql provides pre-defined SQL views and custom functions.
*   **Views**: High-level abstractions like `callgraph_edges` and `function_metrics_scored` that join multiple virtual tables.
*   **Functions**: Custom scalar functions like `decompile(address)` or `rename_local(addr, id, name)` allow users to perform analysis and modifications directly from SQL.

For details, see [SQL Views & Built-in Functions](#2.4).

Sources: [src/lib/include/ghidrasql/ghidrasql.hpp:113-116]()

---

### 5. Interface Layer (CLI & HTTP)
GhidraSQL provides two primary entry points:
*   **CLI**: A REPL environment (using `main.cpp`) for interactive analysis.
*   **HttpServer**: An embedded REST API that allows external tools (like AI agents or web UIs) to execute SQL queries and receive JSON results.

For details, see [CLI & HTTP Server](#4).

Sources: [src/lib/include/ghidrasql/ghidrasql.hpp:138-208]()

---

