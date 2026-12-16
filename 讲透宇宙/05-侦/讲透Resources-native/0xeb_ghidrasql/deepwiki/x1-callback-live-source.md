<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · extra page Callback Live Source · fetched 2026-11-16 -->

# Callback Live Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/src/source_callbacks.cpp](src/lib/src/source_callbacks.cpp)

</details>



The `CallbackLiveSource` is a concrete implementation of the `ghidrasql::Source` abstract base class that enables the integration of custom backends without requiring the developer to subclass `Source`. It acts as a bridge, delegating data retrieval and modification requests to a set of user-defined functional callbacks.

### Purpose and Scope
This implementation is designed for scenarios where the data source is not a remote Ghidra instance (which would use `LibGhidraSource`), but rather an in-process engine, a mock for testing, or a different reverse engineering tool. It provides a standardized way to map external data into the `ghidrasql::model` row formats.

---

### Implementation Overview

The core of this functionality is defined in `src/lib/src/source_callbacks.cpp`. The `CallbackLiveSource` class is marked `final` and stores a `SourceCallbacks` structure containing the function pointers or lambdas used for data operations [[src/lib/src/source_callbacks.cpp:13-17]]().

#### Data Flow: Source to Callbacks
The following diagram illustrates how a call to the `Source` interface is dispatched through `CallbackLiveSource`.

**Diagram: Callback Dispatch Mechanism**
```mermaid
graph TD
    subgraph "Query Engine Space"
        QE["QueryEngine"] -- "calls" --> S["Source::read_functions()"]
    end

    subgraph "CallbackLiveSource (Internal)"
        S -- "delegates" --> CLS["CallbackLiveSource::read_functions()"]
        CLS -- "invokes" --> RT["read_rows helper template"]
        RT -- "executes" --> CB["callbacks_.read_functions"]
    end

    subgraph "External Backend"
        CB -- "fetches data" --> EXT["Custom Logic / External API"]
        EXT -- "returns" --> CB
    end
    
    CB -- "populates" --> VEC["std::vector<model::FunctionRow>"]
```
**Sources:** [[src/lib/src/source_callbacks.cpp:13-25]]()

---

### Key Helper Templates

To reduce boilerplate code, `CallbackLiveSource` utilizes two primary helper templates: `read_rows` and `call_write`.

#### 1. read_rows Template
This template handles the standard pattern of checking if a callback exists and executing it to populate a vector of rows.

*   **Logic**: If the callback is provided, it is executed. If the callback is null, it returns `false`, signaling that the data is unavailable [[src/lib/src/source_callbacks.cpp:218-223]]().
*   **Usage**: Used for bulk read operations like `read_project_files`, `read_functions`, and `read_symbols` [[src/lib/src/source_callbacks.cpp:19-40]]().

#### 2. call_write Template
This template manages write-back operations (INSERT/UPDATE/DELETE).

*   **Logic**: It wraps the execution of a write callback. If the callback is null, it returns `false`, effectively making the virtual table read-only for that specific operation [[src/lib/src/source_callbacks.cpp:226-231]]().
*   **Usage**: Used for operations such as `write_symbol`, `write_function`, and `write_type` [[src/lib/src/source_callbacks.cpp:202-214]]().

---

### Address-Granularity Fallback

A significant feature of `CallbackLiveSource` is its handling of point-queries (queries at a specific address) versus bulk queries.

For functions like `read_function_at`, `read_symbols_at`, and `read_instruction_at`, the implementation follows a specific fallback logic:
1.  **Check Callback**: If a specific "at address" callback is defined (e.g., `callbacks_.read_function_at`), it is called directly [[src/lib/src/source_callbacks.cpp:28-30]]().
2.  **Base Fallback**: If no specific callback is defined, it calls the base `Source::read_X_at` implementation [[src/lib/src/source_callbacks.cpp:31]]().
3.  **Source Logic**: The base `Source` class typically implements "at address" lookups by calling the bulk `read_X` method and filtering the results manually.

This allows backends to provide optimized single-address lookups if their underlying data structure supports it (e.g., an indexed map), while still working correctly if only a bulk fetcher is provided.

**Diagram: Address-Specific Lookup Fallback**
```mermaid
flowchart TD
    START["Call read_symbols_at(address, out)"] --> CHECK_CB{"Is callbacks_.read_symbols_at set?"}
    CHECK_CB -- "Yes" --> EXEC_CB["Execute Custom Callback"]
    CHECK_CB -- "No" --> BASE_FALLBACK["Call Source::read_symbols_at()"]
    
    subgraph "Source Base Class"
        BASE_FALLBACK --> BULK_READ["Call read_symbols()"]
        BULK_READ --> FILTER["Filter vector for address"]
    end
    
    EXEC_CB --> END["Return Result"]
    FILTER --> END
```
**Sources:** [[src/lib/src/source_callbacks.cpp:42-47]](), [[src/lib/src/source_callbacks.cpp:127-132]]()

---

### The SourceCallbacks Structure

The `SourceCallbacks` struct is the configuration object used to instantiate a `CallbackLiveSource`. It contains optional members for every data model supported by GhidraSQL.

| Category | Callback Examples | Model Type |
| :--- | :--- | :--- |
| **Project** | `read_project_files` | `model::ProjectFileRow` |
| **Code** | `read_functions`, `read_instructions` | `model::FunctionRow`, `model::InstructionRow` |
| **Graph** | `read_cfg_edges`, `read_call_edges` | `model::CfgEdgeRow`, `model::CallEdgeRow` |
| **Types** | `read_types`, `read_type_members` | `model::TypeRow`, `model::TypeMemberRow` |
| **Writes** | `write_symbol`, `write_function` | `model::SymbolRow`, `model::FunctionRow` |

**Sources:** [[src/lib/src/source_callbacks.cpp:19-214]]()

### Wiring a Custom Backend

To wire a custom backend, a developer uses the factory function `create_callback_live_source`. This avoids direct instantiation of the internal `CallbackLiveSource` class.

```cpp
// Example Wiring
ghidrasql::SourceCallbacks my_callbacks;
my_callbacks.read_functions = [](std::vector<ghidrasql::model::FunctionRow>& out) {
    // Custom logic to populate 'out'
    return true;
};

auto source = ghidrasql::create_callback_live_source(std::move(my_callbacks));
```
**Sources:** [[src/lib/src/source_callbacks.cpp:236-239]]()

---

### Freshness and Metadata
The `CallbackLiveSource` also provides hooks for session management and cache invalidation:
*   **Freshness**: The `get_freshness_token` callback allows the backend to signal when data has changed, triggering the `QueryEngine` to invalidate its caches [[src/lib/src/source_callbacks.cpp:191-196]]().
*   **Program Info**: The `get_program_info` callback provides metadata about the current binary being analyzed [[src/lib/src/source_callbacks.cpp:184-189]]().

**Sources:** [[src/lib/src/source_callbacks.cpp:184-196]]()

---

