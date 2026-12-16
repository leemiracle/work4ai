<!-- source: DeepWiki mcp.deepwiki.com · repo whoisqwerz/pocket_disasm · page 2 MCP Router & Session Architecture · fetched 2026-11-16 -->

# MCP Router & Session Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_disasm/router.py](pocket_disasm/router.py)
- [pocket_disasm/supervisor.py](pocket_disasm/supervisor.py)

</details>



This page outlines the core architectural components responsible for multiplexing a single public Model Context Protocol (MCP) HTTP endpoint across isolated, multi-process IDALib background workers. Pocket Disasm decouples binary analysis so that multiple coding agents can simultaneously inspect, query, and decompile distinct binaries without blocking or sharing global state.

For deep technical specifications, refer to the child pages:
- [Unified Router and idb_* Tools](#2.1)
- [Multi-Session Supervisor](#2.2)
- [IDALib Worker Backend](#2.3)
- [MCP HTTP Transport](#2.4)

---

## 2.1 Unified Router and idb_* Tools

The unified router intercepts incoming MCP requests at a single HTTP endpoint and inspects transport session identifiers to bind clients to specific binary sessions (`pocket_disasm/router.py:110-158`). It injects specialized management tools (`idb_open`, `idb_list`, `idb_select`, `idb_close`, `idb_health`, `idb_wait`, `idb_save`, `idb_logs`) into the tool registry while forwarding standard tool and resource requests to the appropriate background worker `[pocket_disasm/router.py:21-108]`.

### Diagram: Router Tool Routing & Code Entities

Title: "Unified Router Component Mapping"

```mermaid
flowchart TD
    ClientReq["Incoming MCP Request"] --> Router["UnifiedMcpRouter (pocket_disasm/router.py)"]
    Router --> Check{"Tool Type?"}
    Check -->|Management Tool| Mgmt["idb_* Functions (idb_open, idb_select, etc.)"]
    Check -->|Analysis Tool| Forward["McpHttpClient Forwarding (pocket_disasm/transport.py)"]
    Mgmt --> Supervisor["MultiSessionSupervisor (pocket_disasm/supervisor.py)"]
    Forward --> Backend["BackendProcess (pocket_disasm/backend.py)"]
```

Sources: `pocket_disasm/router.py:21-158`, `pocket_disasm/supervisor.py:64-138`

For detailed information on session binding, tool catalogs, and argument forwarding, see [Unified Router and idb_* Tools](#2.1).

---

## 2.2 Multi-Session Supervisor

The `MultiSessionSupervisor` class owns and orchestrates independent IDALib execution contexts, preventing analysis calls from serializing across a single global interpreter lock or process `[pocket_disasm/supervisor.py:64-97]`. It manages workspace directory creation, dynamic TCP port allocation via socket probing, and process lifecycle states through `WorkerSession` objects `[pocket_disasm/supervisor.py:22-62]`.

### Diagram: Supervisor and Worker Lifecycle Entities

Title: "Supervisor Workflow and Lifecycle States"

```mermaid
stateDiagram-v2
    [*] --> starting: MultiSessionSupervisor.open_async()
    starting --> ready: _start_worker() succeeds
    starting --> failed: _start_worker() raises exception
    ready --> closed: close(name) called
    failed --> closed: close(name) called
    closed --> [*]
```

Sources: `pocket_disasm/supervisor.py:35-186`

For detailed information on port reservation, thread pooling, and waiting on auto-analysis, see [Multi-Session Supervisor](#2.2).

---

## 2.3 IDALib Worker Backend

Each isolated analysis target runs inside a dedicated child process spawned via `BackendProcess` (`pocket_disasm/backend.py`). The backend interfaces directly with IDALib, provisions per-worker log streams, monitors process health, and exposes internal JSON-RPC endpoints that the router communicates with `[pocket_disasm/supervisor.py:126-133]`.

For detailed information on worker process bootstrapping, status endpoints, and log collection, see [IDALib Worker Backend](#2.3).

---

## 2.4 MCP HTTP Transport

Communication between the unified router and individual IDALib worker backends is handled via JSON-RPC 2.0 messages over HTTP transport (`pocket_disasm/transport.py`). The transport layer manages HTTP client sessions, parses Server-Sent Events (SSE) data streams, handles request framing headers, and translates protocol errors into structured exceptions.

For detailed information on transport clients, JSON-RPC framing, and error handling, see [MCP HTTP Transport](#2.4).

---

