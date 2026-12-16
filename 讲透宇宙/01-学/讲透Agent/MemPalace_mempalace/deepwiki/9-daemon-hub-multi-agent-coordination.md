<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 9 Daemon, Hub & Multi-Agent Coordination · fetched 2026-11-13 -->

# Daemon, Hub & Multi-Agent Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli-write-routing.md](docs/cli-write-routing.md)
- [mempalace/cli/_hub.py](mempalace/cli/_hub.py)
- [mempalace/cli/cmd_mine.py](mempalace/cli/cmd_mine.py)
- [mempalace/daemon.py](mempalace/daemon.py)
- [mempalace/hub_client.py](mempalace/hub_client.py)
- [mempalace/kg_normalize.py](mempalace/kg_normalize.py)
- [mempalace/logstream.py](mempalace/logstream.py)
- [mempalace/mcp_proxy.py](mempalace/mcp_proxy.py)
- [mempalace/mcp_server/runtime.py](mempalace/mcp_server/runtime.py)
- [mempalace/replica.py](mempalace/replica.py)
- [mempalace/rooms.py](mempalace/rooms.py)
- [mempalace/server_registry.py](mempalace/server_registry.py)
- [mempalace/service.py](mempalace/service.py)
- [mempalace/tunnels_tool.py](mempalace/tunnels_tool.py)
- [mempalace/wing_split.py](mempalace/wing_split.py)
- [tests/test_cli_logstream.py](tests/test_cli_logstream.py)
- [tests/test_cli_write_routing.py](tests/test_cli_write_routing.py)
- [tests/test_daemon.py](tests/test_daemon.py)
- [tests/test_fsio_writers.py](tests/test_fsio_writers.py)
- [tests/test_hub_client.py](tests/test_hub_client.py)
- [tests/test_hub_forward.py](tests/test_hub_forward.py)
- [tests/test_logstream.py](tests/test_logstream.py)
- [tests/test_mcp_mine.py](tests/test_mcp_mine.py)
- [tests/test_mcp_proxy.py](tests/test_mcp_proxy.py)
- [tests/test_stray_byte_consumers.py](tests/test_stray_byte_consumers.py)

</details>



## Purpose and Scope

MemPalace provides robust infrastructure for long-running services, multi-agent fleet synchronization, and concurrent background operations. When multiple AI coding agents operate simultaneously on the same project palace, coordination primitives are required to prevent SQLite write lock contentions, split-brain vector index updates, and missed transcript capture [tests/test_hub_forward.py:1-12](). 

This parent page surveys the long-running daemon architecture, the shared HTTP hub transport, exact-content agent coordination via append-only logstreams, and remote server deployments.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Agent Fleet"
        A1["AI Agent A (stdio)"]
        A2["AI Agent B (stdio)"]
        A3["Save Hooks / CLI"]
    end

    subgraph "CodeEntitySpace: Coordination Services"
        P["mempalace/mcp_proxy.py"]
        H["mempalace/server_registry.py"]
        D["mempalace/daemon.py"]
        S["mempalace/service.py"]
        L["logstream.sqlite3"]
    end

    A1 -->|"JSON-RPC proxy"| P
    A2 -->|"JSON-RPC proxy"| P
    P -->|"HTTP forwarding"| H
    A3 -->|"Write routing"| D
    D -->|"Executes jobs"| S
    A1 -.->|"Event exchange"| L
    A2 -.->|"Event exchange"| L

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Fleet-wide coordination linking agent harnesses to internal daemon, proxy, and logstream code entities.*
Sources: `mempalace/mcp_proxy.py:1-20`, `mempalace/server_registry.py:1-23`, `mempalace/daemon.py:1-10`, `mempalace/service.py:1-10`, `mempalace/logstream.py:1-31`

---

## 9.1. Daemon & Write Routing

For details, see [Daemon & Write Routing](#9.1).

To avoid blocking interactive agent sessions with heavy vector embedding computations or project mining operations, MemPalace includes an optional local daemon service [mempalace/daemon.py:1-6](). Managed via `mempalace daemon`, the service listens on a local loopback port, maintaining a durable job queue in `queue.sqlite3` and enforcing per-palace writer leases.

The companion `mempalace/service.py` module exposes a transport-neutral execution surface (`execute_job`) that safely handles background `mine`, `sync`, `sweep`, `diary_write`, and `mcp_tool` tasks without polluting interactive terminal buffers [mempalace/service.py:1-118](). Clients can select write routing policies (`direct`, `prefer`, or `require`) to govern whether tasks run inline or dispatch to the background daemon.

```mermaid
graph LR
    subgraph "CodeEntitySpace: Write Routing"
        CLI["cmd_mine() mempalace/cli/cmd_mine.py"]
        Routing["_resolve_cli_write_routing_or_exit()"]
        Direct["Direct Execution (Local Locks)"]
        Daemon["daemon.py QueueStore / Submit"]
    end

    CLI --> Routing
    Routing -->|"use_daemon=False"| Direct
    Routing -->|"use_daemon=True"| Daemon

    classDef default stroke:#000,fill:none;
```
*Diagram 2: CLI write routing decision path between direct execution and background daemon queuing.*
Sources: `mempalace/cli/cmd_mine.py:45-57`, `mempalace/daemon.py:189-210`

Sources: `mempalace/daemon.py:1-50`, `mempalace/service.py:1-118`, `mempalace/cli/cmd_mine.py:45-57`

---

## 9.2. Agent Logstream & Task Coordination

For details, see [Agent Logstream & Task Coordination](#9.2).

When multiple agents cooperate on a shared codebase, they exchange structured instructions, delegation requests, and patch artifacts via an append-only event store located at `logstream.sqlite3` within the active palace directory [mempalace/logstream.py:1-15](). Implemented according to RFC 003, the logstream operates independently of Chroma vector collections, relying purely on SQLite WAL mode and robust concurrency primitives.

Agents use event append, list, wait, and ack semantics to pass tasks back and forth without human intervention [mempalace/logstream.py:20-31](). Cursors (`since_event_id`), structured metadata validation, and artifact attachments (such as git patches or JSON payloads) provide an exact, immutable communication backbone for multi-agent workflows [tests/test_cli_logstream.py:1-15]().

```mermaid
graph TD
    subgraph "CodeEntitySpace: Logstream Operations"
        LS["Logstream mempalace/logstream.py"]
        Append["append_event()"]
        Wait["wait_events()"]
        Ack["ack_event()"]
        DB["logstream.sqlite3"]
    end

    LS --> Append
    LS --> Wait
    LS --> Ack
    Append --> DB
    Wait --> DB
    Ack --> DB

    classDef default stroke:#000,fill:none;
```
*Diagram 3: Logstream event coordination API interacting with the append-only SQLite backend.*
Sources: `mempalace/logstream.py:1-31`, `tests/test_logstream.py:25-35`

Sources: `mempalace/logstream.py:1-45`, `tests/test_cli_logstream.py:1-20`, `tests/test_logstream.py:1-35`

---

## 9.3. Remote Server & Deployment

For details, see [Remote Server & Deployment](#9.3).

To support shared team palaces and centralized agent memory servers, MemPalace provides an HTTP transport via `mempalace serve` [tests/test_hub_forward.py:3-12](). The HTTP hub holds the primary writer lease for the palace, automatically registering its live endpoint and auth token in `serverinfo.json` under `~/.mempalace/server/` [mempalace/server_registry.py:1-23]().

Lightweight stdio MCP proxies (`mempalace/mcp_proxy.py` and `mempalace/mcp_server/runtime.py`) detect the running hub and transparently forward JSON-RPC tool calls over HTTP [mempalace/mcp_proxy.py:1-20](). This eliminates redundant memory overhead across dozens of concurrent agent sessions while supporting robust containerized deployments via systemd unit files, Docker images, and docker-compose configurations.

```mermaid
graph LR
    subgraph "CodeEntitySpace: Remote Serving"
        Proxy["_dispatch_stdio_request() mempalace/mcp_server/runtime.py"]
        Hub["HubClient.discover() mempalace/hub_client.py"]
        Reg["server_registry.py serverinfo.json"]
        Server["mempalace serve HTTP Transport"]
    end

    Proxy --> Hub
    Hub --> Reg
    Reg --> Server

    classDef default stroke:#000,fill:none;
```
*Diagram 4: Stdio proxy forwarding request flow targeting the remote HTTP hub.*
Sources: `mempalace/mcp_server/runtime.py:74-88`, `mempalace/hub_client.py:1-35`, `mempalace/server_registry.py:1-23`

Sources: `mempalace/server_registry.py:1-35`, `mempalace/mcp_proxy.py:1-20`, `mempalace/mcp_server/runtime.py:38-105`, `tests/test_hub_forward.py:1-25`

---

