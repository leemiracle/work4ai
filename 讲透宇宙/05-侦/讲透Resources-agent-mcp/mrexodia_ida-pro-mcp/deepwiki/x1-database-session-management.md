<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · extra page Database Session Management · fetched 2026-11-16 -->

# Database Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/__init__.py](src/ida_pro_mcp/ida_mcp/__init__.py)
- [src/ida_pro_mcp/idalib_server.py](src/ida_pro_mcp/idalib_server.py)
- [src/ida_pro_mcp/idalib_session_manager.py](src/ida_pro_mcp/idalib_session_manager.py)
- [tests/test_idalib_session_manager.py](tests/test_idalib_session_manager.py)

</details>



## Purpose and Scope

This page details the implementation of database session management in the `ida-pro-mcp` codebase, centered around `src/ida_pro_mcp/idalib_session_manager.py` and its integration within the headless worker server (`src/ida_pro_mcp/idalib_server.py`). Unlike the interactive GUI plugin mode—which operates strictly on whatever database is currently loaded in the IDA Pro desktop workspace—the headless `idalib` worker mode supports multi-binary state management, enabling a single worker process to open, switch between, and close multiple IDA database sessions dynamically [src/ida_pro_mcp/idalib_session_manager.py:1-6]().

Sources: [src/ida_pro_mcp/idalib_session_manager.py:1-6](), [src/ida_pro_mcp/idalib_server.py:1-29]()

---

## Architectural Role & Backend Modes

In headless mode, IDA Pro is loaded as a Python library (`idalib`) rather than an interactive application. Because `idalib` binds to a single active database instance at any given time, the session manager acts as a virtualization layer. It maintains a registry of loaded binaries and swaps the active database in the underlying `idapro` module on demand [src/ida_pro_mcp/idalib_session_manager.py:48-59]().

```mermaid
graph TD
    Client["MCPClient"] -->|"JSON-RPC idb_open/idb_list"| Server["idalib_server.py"]
    Server -->|"Main-Thread Pump _PUMP.submit"| SessionManager["IDASessionManager"]
    SessionManager -->|"idapro.open_database"| Idalib["idalib / idapro"]
    SessionManager -->|"ida_auto.auto_wait"| Analysis["ida_auto"]
    SessionManager -->|"invalidate_strings_cache"| Caches["api_core.py"]

    style Client fill:#fff,stroke:#000,stroke-width:1px
    style Server fill:#fff,stroke:#000,stroke-width:1px
    style SessionManager fill:#fff,stroke:#000,stroke-width:1px
    style Idalib fill:#fff,stroke:#000,stroke-width:1px
    style Analysis fill:#fff,stroke:#000,stroke-width:1px
    style Caches fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/ida_pro_mcp/idalib_session_manager.py:48-107](), [src/ida_pro_mcp/idalib_server.py:102-165]()

---

## Core Data Structures

Session state is encapsulated by two primary classes defined in `src/ida_pro_mcp/idalib_session_manager.py`:

1. **`IDASession`**: A dataclass representing an individual opened binary database. It records identifiers, file paths, timestamps, analysis status, and custom metadata [src/ida_pro_mcp/idalib_session_manager.py:24-45]().
2. **`IDASessionManager`**: A thread-safe coordinator protected by a reentrant lock (`threading.RLock`) that tracks all known sessions and the currently active session ID (`_active_session_id`) [src/ida_pro_mcp/idalib_session_manager.py:48-59]().

| Field / Attribute | Type | Description |
| :--- | :--- | :--- |
| `session_id` | `str` | Unique short UUID (8 characters) or custom identifier [src/ida_pro_mcp/idalib_session_manager.py:28](), [src/ida_pro_mcp/idalib_session_manager.py:82]() |
| `input_path` | `Path` | Resolved filesystem path to the binary [src/ida_pro_mcp/idalib_session_manager.py:29](), [src/ida_pro_mcp/idalib_session_manager.py:69]() |
| `created_at` | `datetime` | Timestamp when the session was created [src/ida_pro_mcp/idalib_session_manager.py:30]() |
| `last_accessed` | `datetime` | Timestamp when the session was last activated or opened [src/ida_pro_mcp/idalib_session_manager.py:31]() |
| `is_analyzing` | `bool` | Flag indicating whether auto-analysis is currently running [src/ida_pro_mcp/idalib_session_manager.py:32]() |
| `metadata` | `Dict[str, Any]` | Extensible dictionary for session attributes [src/ida_pro_mcp/idalib_session_manager.py:33]() |

Sources: [src/ida_pro_mcp/idalib_session_manager.py:24-60]()

---

## Session Lifecycle and Semantics

The session manager implements methods covering the full lifecycle of database sessions: opening, listing, activating, and closing.

### Opening Binaries (`open_binary`)
When `IDASessionManager.open_binary()` is invoked:
1. It checks if the binary path is already open. If so, it updates `last_accessed` and returns the existing `session_id` [src/ida_pro_mcp/idalib_session_manager.py:74-79]().
2. If new, it closes any currently active database (`_close_active_database`) and invokes `idapro.open_database()` [src/ida_pro_mcp/idalib_session_manager.py:86](), [src/ida_pro_mcp/idalib_session_manager.py:172-177]().
3. If `run_auto_analysis` is enabled, it blocks on `ida_auto.auto_wait()` to ensure complete disassembly and function identification before returning [src/ida_pro_mcp/idalib_session_manager.py:98-104]().

### Session Activation and Switching (`activate_session`)
When switching between open sessions via `activate_session()`, the manager updates the underlying `idalib` context to point to the requested session's file path [src/ida_pro_mcp/idalib_session_manager.py:126-134](), [src/ida_pro_mcp/idalib_session_manager.py:162-170](). 

Crucially, whenever an active database is replaced, closed, or switched away from, the manager calls `invalidate_strings_cache()` from `api_core.py`. This regression safeguard ensures that process-global string caches do not leak results from a previously loaded binary into queries for the newly activated binary [src/ida_pro_mcp/idalib_session_manager.py:19](), [tests/test_idalib_session_manager.py:3-5]().

Sources: [src/ida_pro_mcp/idalib_session_manager.py:62-181](), [tests/test_idalib_session_manager.py:1-146]()

---

## MCP Tool Integration

Session operations are exposed to MCP clients as tool endpoints defined in `src/ida_pro_mcp/idalib_server.py`:

```mermaid
graph TD
    ToolCall["MCP tools/call"] -->|"Dispatch"| IdbOpen["idb_open"]
    ToolCall -->|"Dispatch"| IdbList["idb_list"]
    
    IdbOpen -->|"Check Main Thread via _PUMP"| PumpCheck["_PUMP.active and not _PUMP.on_main_thread()"]
    PumpCheck -->|True| ThreadSubmit["_PUMP.submit(idb_open)"]
    PumpCheck -->|False| MgrOpen["IDASessionManager.open_binary"]
    
    MgrOpen -->|"activate_session"| Activate["Activate Session"]
    MgrOpen -->|"server_warmup"| Warmup["Build Caches & Init Hex-Rays"]
    Warmup --> ReturnOpen["Return IdalibOpenResult"]

    IdbList --> MgrList["IDASessionManager.list_sessions"]
    MgrList --> ReturnList["Return IdalibListResult"]

    style ToolCall fill:#fff,stroke:#000,stroke-width:1px
    style IdbOpen fill:#fff,stroke:#000,stroke-width:1px
    style IdbList fill:#fff,stroke:#000,stroke-width:1px
    style PumpCheck fill:#fff,stroke:#000,stroke-width:1px
    style ThreadSubmit fill:#fff,stroke:#000,stroke-width:1px
    style MgrOpen fill:#fff,stroke:#000,stroke-width:1px
    style Activate fill:#fff,stroke:#000,stroke-width:1px
    style Warmup fill:#fff,stroke:#000,stroke-width:1px
    style ReturnOpen fill:#fff,stroke:#000,stroke-width:1px
    style MgrList fill:#fff,stroke:#000,stroke-width:1px
    style ReturnList fill:#fff,stroke:#000,stroke-width:1px
```

- **`idb_open`**: Opens a binary, runs auto-analysis, initializes optional Hex-Rays decompiler and core symbol caches, and registers the instance with the host-local discovery registry [src/ida_pro_mcp/idalib_server.py:102-165]().
- **`idb_list`**: Queries `IDASessionManager.list_sessions()` to return all active sessions and their active status flags [src/ida_pro_mcp/idalib_server.py:167-177]().

Sources: [src/ida_pro_mcp/idalib_server.py:102-177]()

---

## Code-to-System Mapping

The following diagram bridges natural language operations to the concrete code entities implementing session management:

```mermaid
graph LR
    NLOpen["Open Binary Request"] --> CodeOpen["idalib_server.py:idb_open()"]
    CodeOpen --> CodeMgrOpen["idalib_session_manager.py:IDASessionManager.open_binary()"]
    CodeMgrOpen --> CodeIdapro["idapro.open_database()"]
    CodeMgrOpen --> CodeAuto["ida_auto.auto_wait()"]

    NLList["List Sessions Request"] --> CodeList["idalib_server.py:idb_list()"]
    CodeList --> CodeMgrList["idalib_session_manager.py:IDASessionManager.list_sessions()"]

    NLSwitch["Switch / Activate Session"] --> CodeActivate["idalib_session_manager.py:IDASessionManager.activate_session()"]
    CodeActivate --> CodeInvalidate["api_core.py:invalidate_strings_cache()"]

    style NLOpen fill:#fff,stroke:#000,stroke-width:1px
    style CodeOpen fill:#fff,stroke:#000,stroke-width:1px
    style CodeMgrOpen fill:#fff,stroke:#000,stroke-width:1px
    style CodeIdapro fill:#fff,stroke:#000,stroke-width:1px
    style CodeAuto fill:#fff,stroke:#000,stroke-width:1px
    style NLList fill:#fff,stroke:#000,stroke-width:1px
    style CodeList fill:#fff,stroke:#000,stroke-width:1px
    style CodeMgrList fill:#fff,stroke:#000,stroke-width:1px
    style NLSwitch fill:#fff,stroke:#000,stroke-width:1px
    style CodeActivate fill:#fff,stroke:#000,stroke-width:1px
    style CodeInvalidate fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/ida_pro_mcp/idalib_session_manager.py:62-135](), [src/ida_pro_mcp/idalib_server.py:102-177]()

---

