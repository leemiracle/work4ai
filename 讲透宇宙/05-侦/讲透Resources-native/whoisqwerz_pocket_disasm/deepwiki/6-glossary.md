<!-- source: DeepWiki mcp.deepwiki.com · repo whoisqwerz/pocket_disasm · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_disasm/daemon.py](pocket_disasm/daemon.py)
- [pocket_disasm/router.py](pocket_disasm/router.py)
- [pocket_disasm/transport.py](pocket_disasm/transport.py)
- [pocket_disasm/ui.py](pocket_disasm/ui.py)
- [tests/test_daemon.py](tests/test_daemon.py)

</details>



## Purpose and Scope

This page provides formal technical definitions, implementation details, symbol pointers, and architectural roles for key terms, classes, functions, and transport protocols used across the `pocket_disasm` codebase. Each entry maps high-level natural language concepts to their exact code implementations.

---

## Technical Definitions & Code References

### Activity Line
A real-time status reporting mechanism within the Terminal Control Center (TUI) and diagnostic event stream that logs asynchronous worker tasks, startup states, and lifecycle transitions.
- **Symbol / File Pointers**: `pocket_disasm/ui.py` [pocket_disasm/ui.py:1-1053](), `pocket_disasm/diagnostics.py` [pocket_disasm/diagnostics.py:1-53]()

### BackendProcess
The process manager class responsible for spawning, monitoring, and terminating individual `ida-pro-mcp` worker instances configured against `idalib`. It manages per-worker temporary directories, local ports, standard output/error stream capture, and health probes.
- **Symbol / File Pointers**: `BackendProcess` in `pocket_disasm/backend.py` [pocket_disasm/backend.py:1-167]()

### BinRoot / ProductRoot
Refers to the installation directory of IDA Pro / IDALib (`ida_dir`), containing binaries, plugins, and specifically `idalib.dll` or shared library equivalents required to initialize headles IDA analysis sessions.
- **Symbol / File Pointers**: `discover_ida_dir`, `is_ida_dir` in `pocket_disasm/config.py` [pocket_disasm/config.py:1-179]()

### Control Center
The interactive Textual-based Terminal User Interface (TUI) providing dashboard visualization, worker telemetry, log inspection, configuration editing, agent integration management, and daemon lifecycle controls.
- **Symbol / File Pointers**: `PocketDisasmApp` in `pocket_disasm/ui.py` [pocket_disasm/ui.py:1-1053]()

### DaemonState
A dataclass capturing the current operating state of the background Pocket Disasm router daemon, including its OS process ID (`pid`), HTTP MCP endpoint URL (`endpoint`), running status boolean (`running`), and the probing mechanism used to detect it (`source`).
- **Symbol / File Pointers**: `DaemonState` in `pocket_disasm/daemon.py:16-22` [pocket_disasm/daemon.py:16-22]()

### Doctor
A diagnostic validation subsystem that verifies Python environment integrity, IDA directory presence, `idalib` loadability, and MCP transport connectivity.
- **Symbol / File Pointers**: `pocket_disasm/diagnostics.py` [pocket_disasm/diagnostics.py:1-53]()

### Half-Block Art
An ASCII/Unicode rendering utility that downsamples full-color HTML-formatted character art canvases into high-density half-block terminal character grids using RGB ANSI color sequences.
- **Symbol / File Pointers**: `render_halfblock_art` in `pocket_disasm/ui.py:164-184` [pocket_disasm/ui.py:164-184]()

### idb_* Tools
A suite of session-management MCP tools (`idb_open`, `idb_list`, `idb_select`, `idb_health`, `idb_wait`, `idb_save`, `idb_logs`, `idb_close`) exposed by the unified router to allow coding agents to control independent binary analysis sessions.
- **Symbol / File Pointers**: `idb_open`, `idb_list`, `idb_select`, `idb_close`, `idb_health`, `idb_wait`, `idb_save`, `idb_logs` in `pocket_disasm/router.py:21-108` [pocket_disasm/router.py:21-108]()

### IDALib
Hex-Rays' library mode API for IDA Pro, allowing headless programmatic interaction with IDA databases, decompilers, and analysis pipelines without launching the interactive Qt GUI.
- **Symbol / File Pointers**: `idalib` imported/used via `ida-pro-mcp` and `pocket_disasm/backend.py` [pocket_disasm/backend.py:1-167]()

### integrations.json / Integrations
The configuration management subsystem that injects the Pocket Disasm MCP endpoint into AI coding assistant configuration files (e.g., Claude Code, Cursor, VS Code, Windsurf, Codex) across global or project scopes.
- **Symbol / File Pointers**: `integrate_targets`, `integration_status` in `pocket_disasm/integrations.py` [pocket_disasm/integrations.py:1-200]()

### JSON-RPC
The lightweight remote procedure call protocol used for framing MCP method calls (`tools/call`, `resources/read`, `initialize`) over HTTP POST requests.
- **Symbol / File Pointers**: `McpHttpClient.request` in `pocket_disasm/transport.py:89-100` [pocket_disasm/transport.py:89-100]()

### MCP (Model Context Protocol)
An open standard protocol developed for securely connecting AI models to external data sources and tools, forming the communication layer between coding agents and Pocket Disasm.
- **Symbol / File Pointers**: `UnifiedMcpRouter` in `pocket_disasm/router.py:110-322` [pocket_disasm/router.py:110-321]()

### Pidfile
A runtime file storing the process ID (`pid`) of the active background router daemon, enabling reliable process probing, signaling, and stale process cleanup.
- **Symbol / File Pointers**: `pidfile_path`, `read_pidfile`, `write_pidfile` in `pocket_disasm/daemon.py:24-40` [pocket_disasm/daemon.py:24-40]()

### Router (`UnifiedMcpRouter`)
The core HTTP and MCP request multiplexer that exposes a single public endpoint (`/mcp`), binds transport sessions to individual binary databases, and routes tool calls to the appropriate worker backend.
- **Symbol / File Pointers**: `UnifiedMcpRouter` in `pocket_disasm/router.py:110-322` [pocket_disasm/router.py:110-321]()

### Session Capacity (`max_workers`)
The upper concurrency limit bounding the number of active `BackendProcess` worker instances that can run simultaneously. Configurable from 1 to 128 (default: 8).
- **Symbol / File Pointers**: `Settings.max_workers` in `pocket_disasm/config.py` [pocket_disasm/config.py:1-179](), `MultiSessionSupervisor` in `pocket_disasm/supervisor.py` [pocket_disasm/supervisor.py:1-200]()

### SSE (Server-Sent Events)
A unidirectional transport protocol over HTTP used by MCP streams to push asynchronous notifications and event streams back to clients, parsed via utility functions in the transport layer.
- **Symbol / File Pointers**: `parse_mcp_response` in `pocket_disasm/transport.py:14-28` [pocket_disasm/transport.py:14-28]()

### Supervisor (`MultiSessionSupervisor`)
The orchestration layer responsible for pooling, port allocation, background worker spawning, idle eviction, and lifecycle management across all active `WorkerSession` instances.
- **Symbol / File Pointers**: `MultiSessionSupervisor` in `pocket_disasm/supervisor.py` [pocket_disasm/supervisor.py:1-200]()

### WorkerSession
A domain object representing an active binary session, encapsulating its unique name/identifier, underlying `BackendProcess`, current state (`starting`, `ready`, `failed`, `closed`), and temporary workspace path.
- **Symbol / File Pointers**: `WorkerSession` in `pocket_disasm/supervisor.py` [pocket_disasm/supervisor.py:1-200]()

---

## Concept-to-Code Entity Mapping

The following diagram bridges natural language architectural concepts to their precise classes and functions in the codebase.

```mermaid
graph TD
    ConceptRouter[""Concept: Unified Router""] --> CodeRouter[""pocket_disasm/router.py:UnifiedMcpRouter""]
    ConceptSupervisor[""Concept: Supervisor""] --> CodeSupervisor[""pocket_disasm/supervisor.py:MultiSessionSupervisor""]
    ConceptSession[""Concept: WorkerSession""] --> CodeSession[""pocket_disasm/supervisor.py:WorkerSession""]
    ConceptBackend[""Concept: BackendProcess""] --> CodeBackend[""pocket_disasm/backend.py:BackendProcess""]
    ConceptDaemon[""Concept: DaemonState""] --> CodeDaemon[""pocket_disasm/daemon.py:DaemonState""]
    ConceptTransport[""Concept: MCP HTTP Transport""] --> CodeTransport[""pocket_disasm/transport.py:McpHttpClient""]

    classDef concept fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef code fill:#f1f1f1,stroke:#333,stroke-width:1px;
    class ConceptRouter,ConceptSupervisor,ConceptSession,ConceptBackend,ConceptDaemon,ConceptTransport concept;
    class CodeRouter,CodeSupervisor,CodeSession,CodeBackend,CodeDaemon,CodeTransport code;
```

Sources: `pocket_disasm/router.py`, `pocket_disasm/supervisor.py`, `pocket_disasm/backend.py`, `pocket_disasm/daemon.py`, `pocket_disasm/transport.py`