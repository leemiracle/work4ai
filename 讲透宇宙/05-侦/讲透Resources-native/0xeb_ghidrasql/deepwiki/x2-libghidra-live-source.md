<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · extra page LibGhidra Live Source · fetched 2026-11-16 -->

# LibGhidra Live Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/lib/src/source_libghidra.cpp](src/lib/src/source_libghidra.cpp)

</details>



The `LibGhidraSource` is the primary concrete implementation of the `ghidrasql::Source` abstract interface. It facilitates "live" interaction with a running Ghidra instance by acting as a bridge between the GhidraSQL query engine and the `LibGhidraHost` extension via HTTP RPC.

## Overview

`LibGhidraSource` translates relational data requests into Remote Procedure Calls (RPCs) using the `libghidra::client`. It handles the complexities of session management, data pagination, and the mapping of Ghidra-specific data structures into the `ghidrasql::model` row formats used by virtual tables.

### Key Characteristics
- **HTTP RPC Backend**: Communicates with the `LibGhidraHost` Ghidra extension using `libghidra::client::HttpClient` [src/lib/src/source_libghidra.cpp:37-47]().
- **Thread Safety**: All public methods are synchronized using a internal `std::mutex` (`mu_`) to ensure safe concurrent access from the SQLite engine [src/lib/src/source_libghidra.cpp:52,58,82]().
- **Automatic Persistence**: Supports an `auto_save_interval` to periodically trigger Ghidra's "Save Program" action during active sessions.
- **Stateless Mapping**: Converts raw RPC response objects (e.g., `libghidra::Function`) into flat relational models (e.g., `model::FunctionRow`) [src/lib/src/source_libghidra.cpp:91-93]().

---

## Data Flow & Architecture

The following diagram illustrates how a request for data (e.g., listing functions) flows from the `LibGhidraSource` through the RPC layer to the Ghidra backend.

### RPC Execution Flow
```mermaid
sequenceDiagram
    participant QE as "QueryEngine"
    participant LS as "LibGhidraSource"
    participant LC as "libghidra::client::HttpClient"
    participant GH as "LibGhidraHost (Ghidra)"

    QE->>LS: read_functions(out)
    activate LS
    LS->>LS: ensure_session_open_locked()
    LS->>LS: paginate_locked()
    loop For each Page
        LS->>LC: ListFunctions(min, max, limit, offset)
        activate LC
        LC->>GH: HTTP POST /ListFunctions
        GH-->>LC: JSON Response (Function list)
        deactivate LC
        LS->>LS: map_function(rpc_row)
        LS->>LS: append to out
    end
    LS-->>QE: return true
    deactivate LS
```
**Sources:** [src/lib/src/source_libghidra.cpp:80-96](), [src/lib/src/source_libghidra.cpp:1095-1115]()

---

## Implementation Details

### Session and Project Management
`LibGhidraSource` maintains the lifecycle of the connection to Ghidra. It distinguishes between a "Project" being open and a specific "Program" (Session) being active.

- `ensure_project_open_locked()`: Verifies that the client can connect to the base URL and that a project context is available [src/lib/src/source_libghidra.cpp:1080-1093]().
- `ensure_session_open_locked()`: Ensures a specific program is loaded. If `options_.program_path` is set, it attempts to open that program automatically if no session is active [src/lib/src/source_libghidra.cpp:1095-1115]().

### Pagination Logic
To prevent memory exhaustion and network timeouts when dealing with large binaries (e.g., 100k+ functions), the source implements a generic `paginate_locked` helper.

| Function | Default Page Size | Implementation Detail |
| :--- | :--- | :--- |
| `read_functions` | 2048 | Uses `ListFunctions` with offset/limit [src/lib/src/source_libghidra.cpp:84-86]() |
| `read_segments` | 256 | Uses `ListMemoryBlocks` [src/lib/src/source_libghidra.cpp:119-120]() |
| `read_symbols` | 4096 | Uses `ListSymbols` [src/lib/src/source_libghidra.cpp:218-220]() |

**Sources:** [src/lib/src/source_libghidra.cpp:84-95](), [src/lib/src/source_libghidra.cpp:1117-1132]()

---

## Code Entity Mapping

This section bridges the gap between the `Source` interface requirements and the internal helper functions that perform the work.

### Mapping Functions
The class uses several private `map_*` functions to transform `libghidra` RPC types into `ghidrasql::model` types.

| Code Entity | Target Model | Source File:Lines |
| :--- | :--- | :--- |
| `map_function` | `model::FunctionRow` | [src/lib/src/source_libghidra.cpp:1016-1033]() |
| `map_symbol` | `model::SymbolRow` | [src/lib/src/source_libghidra.cpp:1035-1052]() |
| `map_type` | `model::TypeRow` | [src/lib/src/source_libghidra.cpp:1054-1065]() |

### Internal Logic Diagram
The following diagram maps high-level concepts to specific code symbols within `source_libghidra.cpp`.

```mermaid
graph TD
    subgraph "Interface Implementation"
        IF["Source Interface"] --> |"read_functions()"| RF["LibGhidraSource::read_functions"]
        IF --> |"write_function()"| WF["LibGhidraSource::write_function"]
    end

    subgraph "Internal State & Helpers"
        RF --> PL["paginate_locked"]
        PL --> MF["map_function"]
        WF --> ESR["ensure_session_open_locked"]
        ESR --> MU["mu_ (std::mutex)"]
    end

    subgraph "External Communication"
        PL --> RPC["client_.ListFunctions"]
        WF --> WRPC["client_.UpdateFunction"]
    end

    subgraph "libghidra::client"
        RPC --> HTTP["HttpClient"]
        WRPC --> HTTP
    end
```
**Sources:** [src/lib/src/source_libghidra.cpp:30-100](), [src/lib/src/source_libghidra.cpp:1016-1033](), [src/lib/src/source_libghidra.cpp:1095-1115]()

---

## Error Handling and Propagation

Errors encountered during HTTP communication or Ghidra-side processing are captured and stored in `last_error_`.

1. **Capture**: The helper `ok_or_record_error_locked` checks the `libghidra::client::Response` object [src/lib/src/source_libghidra.cpp:1147-1157]().
2. **Persistence**: If a response contains an error, the error message is formatted with the calling function name and stored in `last_error_` [src/lib/src/source_libghidra.cpp:1152-1154]().
3. **Propagation**: The SQLite virtual table implementation calls `Source::last_error()` to retrieve the message and set the SQLite error string via `sqlite3_mprintf`.

**Sources:** [src/lib/src/source_libghidra.cpp:51-54](), [src/lib/src/source_libghidra.cpp:1147-1157]()

## Automatic Persistence

The `LibGhidraSource` implements an auto-save mechanism to prevent data loss in the Ghidra project during long-running analysis sessions.

- **Trigger**: During any write operation (e.g., `write_function`), the source checks if `options_.auto_save_interval` (seconds) has elapsed since the last save [src/lib/src/source_libghidra.cpp:1134-1145]().
- **Action**: If the interval has passed, it invokes `client_.SaveProgram()` and updates the `last_auto_save_` timestamp [src/lib/src/source_libghidra.cpp:1141-1144]().

**Sources:** [src/lib/src/source_libghidra.cpp:1134-1145]()

---

