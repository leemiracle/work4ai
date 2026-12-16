<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · page 5 Handler Layer · fetched 2026-11-16 -->

# Handler Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PluginEntry.cpp](src/PluginEntry.cpp)
- [src/handlers/EventCallbackHandler.cpp](src/handlers/EventCallbackHandler.cpp)

</details>



The **Handler Layer** (located in `src/handlers/`) serves as the mediation tier between the [Core Infrastructure](#2.2) and the [Business Logic Layer](#4). These classes are thin adapters responsible for translating JSON-RPC requests into concrete debugger actions and serializing the results back to the client.

### Role and Responsibilities

Each handler typically follows a standardized execution pipeline for every incoming request:
1.  **Parameter Validation**: Extracting and validating types from the `nlohmann::json` request object.
2.  **Permission Checking**: Consulting the `PermissionChecker` to ensure the requested operation (e.g., `memory.write`) is allowed by the current configuration [src/core/PermissionChecker.h:18-25]().
3.  **Business Delegation**: Calling the appropriate singleton manager (e.g., `DebugController`, `MemoryManager`) to perform the work.
4.  **Result Serialization**: Converting C++ structs and data buffers into JSON responses.

### Request Flow Overview

The following diagram illustrates how handlers bridge the gap between the communication layer and the x64dbg SDK.

**Handler Request Pipeline**
```mermaid
graph TD
    subgraph "Communication Layer"
        A["MCPHttpServer / TCPServer"] --> B["MethodDispatcher"]
    end

    subgraph "Handler Layer (src/handlers/)"
        B --> C["Handler::HandleMethod"]
        C --> D{"Validate JSON & Permissions"}
        D -- "Denied" --> E["Throw PermissionDeniedException"]
        D -- "Allowed" --> F["Call Business Manager"]
    end

    subgraph "Business Layer (src/business/)"
        F --> G["Manager Singleton"]
        G --> H["x64dbg SDK / Win32 API"]
    end

    H --> G
    G --> F
    F --> I["Serialize to JSON"]
    I --> B
```
Sources: [src/core/MethodDispatcher.cpp:85-110](), [src/core/PermissionChecker.cpp:35-50]()

### Handler Groups

The x64dbg-mcp plugin organizes its 60+ tools into several specialized handler groups.

| Handler Class | Namespace | Key Responsibility |
| :--- | :--- | :--- |
| `DebugHandler` | `debug.*` | Controls execution flow (run, pause, step). |
| `RegisterHandler` | `register.*` | Accesses and modifies CPU registers. |
| `MemoryHandler` | `memory.*` | Handles memory I/O with various encodings. |
| `BreakpointHandler` | `breakpoint.*` | Manages SW/HW/Memory breakpoints. |
| `DisassemblyHandler` | `disassembly.*` | Provides instruction decoding and analysis. |
| `DumpHandler` | `dump.*` | PE reconstruction and unpacking logic. |
| `ScriptHandler` | `script.*` | Executes x64dbg scripts and batch commands. |
| `EventCallbackHandler`| N/A | Broadcasts debugger events via SSE. |

### Event Notification System

The `EventCallbackHandler` is a unique component that does not primarily respond to RPC calls but instead listens for x64dbg events (breakpoints, exceptions, module loads) and broadcasts them to connected clients via Server-Sent Events (SSE).

**Code Entity Mapping: Event Dispatch**
```mermaid
graph LR
    subgraph "x64dbg Callbacks (src/PluginEntry.cpp)"
        CB1["CB_Breakpoint"]
        CB2["CB_Exception"]
        CB3["CB_LoadDll"]
    end

    subgraph "EventCallbackHandler (src/handlers/)"
        ECH["EventCallbackHandler::Instance()"]
        CB1 -->|"OnBreakpoint()"| ECH
        CB2 -->|"OnException()"| ECH
        CB3 -->|"OnModuleLoad()"| ECH
    end

    subgraph "Transport"
        ECH -->|"BroadcastEvent()"| SSE["MCPHttpServer (SSE)"]
    end
```
Sources: [src/PluginEntry.cpp:149-220](), [src/handlers/EventCallbackHandler.cpp:60-112]()

---

### Detailed Handler Documentation

For specific implementation details and supported JSON-RPC methods, refer to the following child pages:

#### [Debug, Register, and State Handlers](#5.1)
Covers the core execution controls (`debug.run`, `debug.step_into`) and register access. It also details the `ContextHandler` which facilitates snapshot-based state comparisons.

#### [Memory, Script, and Stack Handlers](#5.2)
Details the memory manipulation tools, including hex/base64 encoding logic and permission gating for write operations. Explains the script execution engine for running native x64dbg commands.

#### [Disassembly, Symbol, Module, and Thread Handlers](#5.3)
Focuses on static and dynamic analysis tools, including symbol resolution (name to address), module enumeration, and multi-thread context management.

#### [Dump and Breakpoint Handlers](#5.4)
Explains the complex PE dumping and reconstruction pipeline (`dump.auto_unpack`) and the comprehensive breakpoint management system (Software, Hardware, and Memory).

Sources: [src/PluginEntry.cpp:9-20]()

---

