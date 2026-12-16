<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · page 3 Query Engine · fetched 2026-11-16 -->

# Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/include/ghidrasql/ghidrasql.hpp](src/lib/include/ghidrasql/ghidrasql.hpp)
- [src/lib/src/database.cpp](src/lib/src/database.cpp)

</details>



The `QueryEngine` is the central coordinator of GhidraSQL, responsible for bridging the SQL interface provided by `libxsql` with the domain-specific data provided by a `Source`. It manages the lifecycle of SQL execution, including virtual table registration, result formatting, and complex cache invalidation logic based on "freshness tokens."

## Execution Flow

When a query is submitted to the `QueryEngine`, it follows a structured execution path within the `QueryEngine::Impl` class. The engine ensures that the underlying data is "fresh" before execution and handles both single statements and multi-statement scripts.

1.  **Freshness Check**: Before any query, the engine calls `refresh_if_needed()` to compare the current `SourceFreshnessToken` against the last known state [src/lib/src/database.cpp:63-64]().
2.  **Statement Processing**: For scripts, the engine uses `xsql::collect_statements` to split the input into individual SQL commands [src/lib/src/database.cpp:85-89]().
3.  **Read-Only Detection**: The engine detects if a statement is read-only. If a write operation was previously performed in a batch, the engine may flush a refresh to ensure subsequent reads see the updated state [src/lib/src/database.cpp:99-107]().
4.  **Virtual Table Interaction**: Queries are executed against SQLite virtual tables (implemented via `xsql`) which pull data from the `Source` via the `TableRegistry`.

### System Mapping: SQL to Code Entities

The following diagram illustrates how high-level SQL concepts map to the internal C++ implementation within `ghidrasql`.

**SQL Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language / SQL Space"
        SQL["'SELECT * FROM funcs'"]
        Script["'UPDATE names...; SELECT...'"]
    end

    subgraph "Code Entity Space (QueryEngine::Impl)"
        QE_Query["QueryEngine::Impl::query()"]
        QE_Script["QueryEngine::Impl::execute_script()"]
        Batch["BatchScope"]
        XSQL_DB["xsql::Database"]
    end

    subgraph "Data Source Space"
        Src["ghidrasql::Source"]
        Token["SourceFreshnessToken"]
    end

    SQL --> QE_Query
    Script --> QE_Script
    QE_Script --> Batch
    QE_Query --> XSQL_DB
    QE_Query -- "refresh_if_needed()" --> Token
    XSQL_DB -- "Virtual Table" --> Src
```
**Sources:** [src/lib/src/database.cpp:45-134](), [src/lib/include/ghidrasql/ghidrasql.hpp:48-82]()

---

## Result Formatting

The `QueryEngine` returns results using the `QueryResult` and `Row` structures. These provide a uniform way to access column names and row data regardless of the underlying source.

| Component | Description | Code Reference |
| :--- | :--- | :--- |
| `Row` | A vector of strings representing a single result row. | [src/lib/include/ghidrasql/ghidrasql.hpp:28-33]() |
| `QueryResult` | Contains columns, rows, error messages, and timing metadata. | [src/lib/include/ghidrasql/ghidrasql.hpp:35-46]() |
| `JSON Export` | Helpers to convert results for HTTP/CLI consumption. | [src/lib/include/ghidrasql/ghidrasql.hpp:118-136]() |

**Sources:** [src/lib/src/database.cpp:29-43](), [src/lib/include/ghidrasql/ghidrasql.hpp:28-46]()

---

## Cache Invalidation & Freshness

To maintain performance, GhidraSQL heavily caches data in its virtual tables. However, because the underlying Ghidra database can change (e.g., via the Ghidra UI or a `ghidrasql` write operation), the engine uses a **Freshness Token** mechanism.

*   **Modification Tracking**: The engine tracks `modification_number` and `file_version` [src/lib/src/database.cpp:109-125]().
*   **Batch Scoping**: When executing scripts, the `BatchScope` pattern prevents redundant refreshes between statements, only triggering an invalidation at the end of the batch or when a read follows a write [src/lib/src/database.cpp:96-130]().

For details, see [Cache Invalidation & Freshness](#3.1).

**Sources:** [src/lib/src/database.cpp:96-130](), [src/lib/src/database.cpp:227-240]()

---

## SQL Function Registration

The `QueryEngine` initializes a suite of custom SQL functions that extend SQLite's capabilities to interact directly with Ghidra's analysis engine. These functions are registered during the `init()` phase of the engine implementation.

**Engine Initialization Logic**
```mermaid
graph LR
    subgraph "QueryEngine::Impl::init()"
        direction TB
        Init["init()"]
        RegTables["register_virtual_tables()"]
        RegFuncs["register_sql_functions()"]
        RegViews["register_standard_views()"]
    end

    Init --> RegTables
    Init --> RegFuncs
    Init --> RegViews

    RegFuncs -- "registers" --> decompile["decompile(addr)"]
    RegFuncs -- "registers" --> rename["rename_local(...)"]
    RegFuncs -- "registers" --> save["save_database()"]
```

Key functional categories include:
*   **Decompilation**: Accessing C-code representations of functions.
*   **Analysis**: Triggering re-analysis or parsing declarations.
*   **Persistence**: Manually saving or discarding changes in the Ghidra session.

For a complete list of available functions, see [SQL Function Reference](#3.2).

**Sources:** [src/lib/src/database.cpp:53-54](), [src/lib/include/ghidrasql/ghidrasql.hpp:84-91]()

---

## Sub-pages

*   [Cache Invalidation & Freshness](#3.1) — Deep dive into the `SourceFreshnessToken` and `BatchScope` mechanics.
*   [SQL Function Reference](#3.2) — Complete API reference for custom SQL functions like `decompile()` and `rename_local()`.

---

