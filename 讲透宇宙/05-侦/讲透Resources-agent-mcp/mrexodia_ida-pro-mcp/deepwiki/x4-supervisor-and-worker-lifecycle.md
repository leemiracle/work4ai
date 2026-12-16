<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/ida-pro-mcp · extra page Supervisor and Worker Lifecycle · fetched 2026-11-16 -->

# Supervisor and Worker Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/mainthread.py](src/ida_pro_mcp/ida_mcp/mainthread.py)
- [src/ida_pro_mcp/idalib_supervisor.py](src/ida_pro_mcp/idalib_supervisor.py)
- [src/ida_pro_mcp/worker_lifecycle.py](src/ida_pro_mcp/worker_lifecycle.py)
- [tests/test_idalib_supervisor.py](tests/test_idalib_supervisor.py)
- [tests/test_mainthread_pump.py](tests/test_mainthread_pump.py)
- [tests/test_worker_lifecycle.py](tests/test_worker_lifecycle.py)

</details>



## Purpose and Scope

This section covers the architecture and implementation of `src/ida_pro_mcp/idalib_supervisor.py`, which serves as the public `idalib-mcp` entry point. The supervisor process acts as an intermediary layer between MCP clients and individual, headless IDA database sessions. By isolating each database session inside a dedicated `idalib_server` worker subprocess, the supervisor prevents multi-database corruption, manages worker lifecycles through idle timeouts and health checks, and correctly routes session-scoped tool calls.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:1-6]()

---

## 1. Worker and Session Architecture

The supervisor manages state using the `WorkerSession` dataclass and associated TypedDict contracts (`IdalibSessionInfo`, `IdalibSessionListInfo`). Each `WorkerSession` instance tracks the process handle, host, port, metadata, and liveness states for a single headless IDA worker.

```mermaid
graph TD
    Supervisor["IdalibSupervisor"] -->|Spawns| WS["WorkerSession"]
    WS -->|Contains| P["subprocess.Popen"]
    WS -->|Maintains| WL["WorkerLifecycle"]
    WS -->|Tracks| SI["IdalibSessionInfo"]
```
Sources: [src/ida_pro_mcp/idalib_supervisor.py:137-199]()

---

## 2. Worker Spawning, Adoption, and Instance Discovery

When an MCP client issues an `idb_open` request, the supervisor spawns a new headless worker subprocess running `idalib_server`. Alternatively, the supervisor can adopt existing running GUI or headless instances via host-local discovery registries implemented in `ida_mcp/discovery.py`.

* **Spawning**: The supervisor initiates a background process running the worker module, allocating a TCP port for JSON-RPC transport.
* **Adoption**: Through `_import_discovery()`, the supervisor queries running instances and wraps them into session structures, allowing unified management of both GUI-attached and headless workers.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:115-135]()

---

## 3. Health Classification and Probing

Because an active IDA analysis locks the main thread, worker responsiveness must be carefully evaluated to distinguish between a fully dead process and a busy analysis job. The supervisor defines several thresholds for TCP connectivity and RPC pings:

* `WORKER_TCP_HEALTH_TIMEOUT_SEC`: Timeout for low-level TCP socket probes.
* `WORKER_RPC_HEALTH_TIMEOUT_SEC`: Timeout for JSON-RPC ping requests.
* `WORKER_WEDGED_GRACE_SEC`: Tolerance duration for a live-but-silent worker before classifying it as wedged.
* `WORKER_OPEN_TIMEOUT_SEC`: Upper bound on binary opening and auto-analysis to prevent infinite hostile-binary loops.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:72-96]()

---

## 4. Idle TTL and Self-Shutdown (`WorkerLifecycle`)

To prevent abandoned worker subprocesses from lingering indefinitely, `src/ida_pro_mcp/worker_lifecycle.py` implements an idle timeout watchdog (`WorkerLifecycle`).

```mermaid
graph TD
    WL["WorkerLifecycle"] -->|PollInterval| CSR["check_shutdown_reason"]
    CSR -->|IdleExceeded| FS["_fire_shutdown"]
    FS -->|Invokes| CB["on_shutdown"]
```
* **Idle TTL**: Workers automatically shut down if no requests are received for `idle_ttl_sec` seconds (default 600.0s).
* **Busy Probes**: A busy probe callback ensures that long-running tool executions do not trigger a false-positive idle shutdown.
* **Clamping**: TTL adjustments enforce a strict minimum threshold (`MIN_IDLE_TTL_SEC`).

Sources: [src/ida_pro_mcp/worker_lifecycle.py:20-100](), [tests/test_worker_lifecycle.py:1-119]()

---

## 5. Partial-Database Cleanup and File Routing

When IDA opens a binary, it creates temporary and partial database files (`.id0`, `.id1`, `.id2`, `.nam`, `.til`). 
* `PARTIAL_DATABASE_EXTENSIONS`: Defines temporary file extensions (`.id0`, `.id1`, `.id2`, `.nam`, `.til`).
* **Cleanup Logic**: If an open or initialization sequence fails mid-flight, `_cleanup_partial_database` purges only newly created partial database parts, leaving pre-existing database states intact.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:87-87](), [tests/test_idalib_supervisor.py:178-199]()

---

## 6. Tool Routing and Request Forwarding

All forwarded tool calls require a valid session context via the `database` argument (`_DATABASE_ARG`). 
* **Management Tools**: `idb_open`, `idb_list`, and `idb_close` (`IDB_MANAGEMENT_TOOLS`) are handled directly by the supervisor.
* **Routing**: All other tool requests are translated into JSON-RPC payloads and forwarded to the target worker process over its assigned TCP port. If the `database` parameter is omitted, the supervisor rejects the request with `_DATABASE_REQUIRED_ERROR`.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:32-57]()

---

