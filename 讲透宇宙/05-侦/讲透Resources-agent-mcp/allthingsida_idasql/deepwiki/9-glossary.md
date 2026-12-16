<!-- source: DeepWiki mcp.deepwiki.com · repo allthingsida/idasql · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [prompts/idasql_agent.md](prompts/idasql_agent.md)
- [src/common/http_server.cpp](src/common/http_server.cpp)
- [src/lib/include/idasql/database.hpp](src/lib/include/idasql/database.hpp)
- [src/lib/src/ida_compat.hpp](src/lib/src/ida_compat.hpp)
- [src/lib/src/symbols_bookmarks.cpp](src/lib/src/symbols_bookmarks.cpp)
- [src/lib/src/types_bookmarks.cpp](src/lib/src/types_bookmarks.cpp)
- [src/plugin/main.cpp](src/plugin/main.cpp)

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the IDASQL codebase. It serves as a reference for onboarding engineers to understand how IDA Pro concepts map to the SQL interface.

## Core Concepts

### ea_t (Effective Address)
The fundamental unit of location in IDA Pro, representing a 64-bit unsigned integer address. In IDASQL, these are exposed as `address`, `start_ea`, or `from_ea` columns.
*   **Implementation**: Address-taking SQL functions resolve these via `get_name_ea` [prompts/idasql_agent.md:29-33]().
*   **Code Pointers**: `ea_t` is used extensively in row definitions, such as `BookmarkRow::ea` [src/lib/src/symbols_bookmarks.cpp:49-50]().

### Virtual Table (vtable)
A SQLite mechanism that allows C++ code to present external data as a standard SQL table. IDASQL uses `libxsql` to map IDA SDK structures to these tables.
*   **Implementation**: Defined using patterns like `CachedTableDef` or `GeneratorTableDef`.
*   **Code Pointers**: [src/lib/src/symbols_bookmarks.cpp:77-78](), [src/lib/src/types_bookmarks.cpp:110-111]().

### batch_guard_t
An RAII guard used in the IDA Plugin to enable IDA's batch mode. This suppresses GUI dialogs and message boxes, preventing the HTTP/MCP servers from hanging while waiting for user interaction during a query.
*   **Implementation**: Sets the global `batch` variable to `true` and restores it on destruction [src/plugin/main.cpp:102-106]().
*   **Usage**: Wrapped around `engine->query()` calls inside `execute_sync` [src/plugin/main.cpp:119-121]().

---

## Architectural Entities

### QueryEngine
The Tier 1 API component. It provides the SQLite interface to the IDA database without managing the IDA lifecycle. It is the primary entry point for plugins and the CLI.
*   **Role**: Initializes the SQLite environment and registers all virtual tables.
*   **Code Pointers**: `idasql::QueryEngine` class [src/lib/include/idasql/database.hpp:150-153]().

### Session
The Tier 2 API component. Manages the lifecycle of the IDA database (`open_database` and `close`). Because IDA is a singleton, the Session manages *the* active database instance.
*   **Role**: Lifecycle management for standalone tools like the CLI [src/lib/include/idasql/database.hpp:18-22]().

### idasql_plugmod_t
The IDA plugin object that manages the IDASQL lifecycle within the IDA GUI. It hosts the `QueryEngine`, the HTTP server, and the MCP server.
*   **Role**: Bridges IDA's main thread (via `execute_sync`) with background query requests [src/plugin/main.cpp:150-164]().

### Logic to Code Mapping: Query Execution
The following diagram illustrates how a Natural Language intent or SQL string moves through the system to interact with IDA SDK entities.

**Diagram: Query Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/AI Agent"] -- "Intent: 'Show functions'" --> Agent["LLM / Agent Skills"]
    end

    subgraph "Code Entity Space"
        Agent -- "SQL: SELECT * FROM funcs" --> CLI["idasql_cli.hpp"]
        Agent -- "POST /query" --> HTTP["IDAHTTPServer"]
        
        CLI --> QE["QueryEngine::query()"]
        HTTP --> QE
        
        QE -- "xsql::Database::exec()" --> VTab["Virtual Table (e.g., funcs)"]
        
        subgraph "IDA SDK Integration"
            VTab -- "Enumerate" --> IDASDK["IDA SDK (e.g., get_func)"]
            IDASDK -- "ea_t" --> IDB[".idb / .i64 Database"]
        end
    end
    
    QE -- "QueryResult" --> User
```
**Sources:** [src/lib/include/idasql/database.hpp:165-166](), [src/plugin/main.cpp:166-186](), [src/common/http_server.cpp:88-96](), [README.md:30-38]().

---

## Domain Specific Terms

### Inode
In the context of IDA's `dirtree` (directory tree) system, an inode is a unique identifier for a leaf (e.g., a function or bookmark). In IDASQL, these are often mapped to addresses or ordinals.
*   **Code Pointers**: `BookmarkRow::inode` [src/lib/src/symbols_bookmarks.cpp:57-59]().

### lochist_entry_t
An IDA SDK structure representing an entry in the location history. IDASQL uses this to anchor bookmarks to specific locations or types.
*   **Implementation**: `make_ltype_loc` creates an entry anchored at a local-type ordinal [src/lib/src/types_bookmarks.cpp:22-39]().

### tiplace_t / idaplace_t
IDA SDK "place" classes used to define coordinates in different views (Disassembly vs. Local Types).
*   **Technical Note**: `tiplace_t` virtuals are GUI-side; IDASQL shims these for headless use by cloning templates [src/lib/src/types_bookmarks.cpp:13-17]().

---

## System Components

### HTTP / MCP Servers
IDASQL provides remote access via two protocols:
1.  **HTTP REST**: A standard JSON API for executing queries [src/common/http_server.cpp:18-26]().
2.  **MCP (Model Context Protocol)**: A specialized protocol for AI agents to discover "skills" (tools) [src/plugin/main.cpp:83-85]().

### Mapping: Component Architecture
This diagram bridges the high-level system components to the specific classes implementing them.

**Diagram: System Component Mapping**
```mermaid
graph LR
    subgraph "External Access"
        C1["HTTP Client"] <--> S1["IDAHTTPServer"]
        C2["AI Agent (MCP)"] <--> S2["IDAMCPServer"]
    end

    subgraph "Plugin Lifecycle (main.cpp)"
        S1 --> P["idasql_plugmod_t"]
        S2 --> P
        P --> Q["QueryEngine"]
    end

    subgraph "IDA Runtime"
        Q --> DB["xsql::Database"]
        DB --> VT["VTable (e.g., symbols_bookmarks.cpp)"]
        VT --> SDK["IDA SDK Functions"]
    end
```
**Sources:** [src/plugin/main.cpp:150-164](), [src/common/http_server.cpp:82-83](), [src/lib/include/idasql/database.hpp:209-212]().

---

## Technical Abbreviations
| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **AA** | Auto-Analysis | The background process IDA uses to identify code/data. IDASQL calls `idasql_auto_wait()` to synchronize with this [src/lib/src/ida_compat.hpp:71-76](). |
| **MCP** | Model Context Protocol | Used for AI agent integration [CMakeLists.txt:84-87](). |
| **QE** | Query Engine | The internal shorthand for `idasql::QueryEngine`. |
| **xsql** | Extended SQL | The underlying library (`libxsql`) providing the virtual table framework [CMakeLists.txt:68-74](). |

**Sources:** [src/lib/src/ida_compat.hpp:71-76](), [CMakeLists.txt:84-87](), [src/lib/include/idasql/database.hpp:150-153]().