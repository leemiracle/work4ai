<!-- source: DeepWiki mcp.deepwiki.com · repo cellebrite-labs/ghidra-rpc · page 3 Daemon & Server Runtime · fetched 2026-11-16 -->

# Daemon & Server Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra_rpc/daemon.py](ghidra_rpc/daemon.py)
- [ghidra_rpc/server/main.py](ghidra_rpc/server/main.py)

</details>



The daemon and server runtime components manage the lifecycle of the embedded Ghidra JVM process, expose an IPC transport endpoint, serialize client JSON-RPC requests, and dispatch them to specific tool handlers under an execution context [ghidra_rpc/daemon.py:1-32, ghidra_rpc/server/main.py:1-40](). 

This page serves as a high-level parent overview of the runtime architecture. For low-level implementation details, consult the following child pages:
- **Daemon Lifecycle**: Lifecycle flags, detachment, process startup polling, and logging (`ghidra_rpc/daemon.py`) [ghidra_rpc/daemon.py:1-208]().
- **Server Dispatch & Handler Registry**: Socket server, threading model, command registration, and `_HANDLER_LOCK` serialization (`ghidra_rpc/server/main.py`) [ghidra_rpc/server/main.py:1-183]().
- **Execution Contexts (Headless & GUI)**: `HeadlessContext`, `GuiContext`, PyGhidra initialization, and transaction management (`ghidra_rpc/server/launcher.py`) [ghidra_rpc/daemon.py:39-44]().

---

## 3.1 Daemon Lifecycle

The daemon management layer handles starting, checking, and stopping the background process hosting the Ghidra JVM [ghidra_rpc/daemon.py:1-180](). The entry point function `is_running` verifies daemon responsiveness via a ping request [ghidra_rpc/daemon.py:14-24](). Foreground sessions run via `start_blocking`, while background daemons are spawned using `start_background` with platform-specific detachment flags [ghidra_rpc/daemon.py:27-144]().

Title: Daemon Lifecycle and Process Management
```mermaid
graph TD
    A["CLI Command"] --> B["ghidra_rpc.daemon:start_background"]
    B --> C["ghidra_rpc.daemon:start_blocking"]
    C --> D["ghidra_rpc.server.launcher:create_headless_context"]
    C --> E["ghidra_rpc.server.launcher:create_gui_context"]
    C --> F["ghidra_rpc.server.main:run_server"]
    F --> G["ghidra_rpc.transport:listen"]
```
For deep technical details on process detachment, environment forwarding, and startup timeout polling, see [Daemon Lifecycle](#3.1).

Sources: `ghidra_rpc/daemon.py`

---

## 3.2 Server Dispatch & Handler Registry

The server runtime coordinates client connections through local IPC sockets, parsing newline-delimited JSON envelopes and invoking registered tool handlers [ghidra_rpc/server/main.py:1-41](). Each incoming client connection is dispatched to a dedicated daemon thread (`_handle_connection`), ensuring the server remains responsive to concurrent status checks [ghidra_rpc/server/main.py:42-179](). To prevent concurrent write conflicts within Ghidra's transaction subsystem, all tool handlers are serialized under a global threading lock (`_HANDLER_LOCK`) [ghidra_rpc/server/main.py:28-35, ghidra_rpc/server/main.py:111-112]().

Title: Server Dispatch and Handler Flow
```mermaid
graph TD
    A["Socket Connection"] --> B["ghidra_rpc.server.main:_handle_connection"]
    B --> C{"Command Type"}
    C -->|ping| D["Return Alive Status"]
    C -->|stop| E["Set shutdown_event"]
    C -->|Registered Tool| F["ghidra_rpc.server.main:_HANDLER_LOCK"]
    F --> G["ghidra_rpc.server.tools:register_all_tools"]
    G --> H["Execute Handler & Return JSON Response"]
```
For complete details on socket binding, authentication tokens, thread-per-connection handling, and tool registration, see [Server Dispatch & Handler Registry](#3.2).

Sources: `ghidra_rpc/server/main.py`

---

## 3.3 Execution Contexts (Headless & GUI)

Execution contexts provide the bridge between the Python RPC layer and Ghidra's internal APIs. Depending on whether the session runs in headless mode or interactive GUI mode, the daemon initializes either a headless project context or attaches to the Swing Event Dispatch Thread (`EDT`) [ghidra_rpc/daemon.py:39-44](). These contexts manage project loading, binary analysis, and program state access across tool modules [ghidra_rpc/daemon.py:39-44]().

Title: Execution Context Initialization
```mermaid
graph TD
    A["ghidra_rpc.daemon:start_blocking"] --> B{"Session Mode"}
    B -->|headless| C["ghidra_rpc.server.launcher:create_headless_context"]
    B -->|gui| D["ghidra_rpc.server.launcher:create_gui_context"]
    C --> E["HeadlessContext"]
    D --> F["GuiContext"]
```
For comprehensive information on `ProgramInfo`, decompiler pools, GUI thread safety, and transaction boundaries, see [Execution Contexts (Headless & GUI)](#3.3).

Sources: `ghidra_rpc/daemon.py`, `ghidra_rpc/server/main.py`

---

